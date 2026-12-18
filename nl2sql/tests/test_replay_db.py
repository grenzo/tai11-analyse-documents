"""Rejeu et filtres des widgets sur les vraies vues, remplies depuis trois fiches (F35, F36, F28).

Chaque requête filtrée par `filters.py` doit rendre les mêmes lignes qu'une requête de référence,
écrite à la main avec le filtre à sa place.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from pipeline_fakes import FakeLLM, generation
from sqlalchemy import Engine, create_engine, text

from nl2sql.contract import QuestionRequest
from nl2sql.engine import SQLRefusedError
from nl2sql.filters import FilterName, Filters
from nl2sql.pipeline import PipelineEngine
from nl2sql.prompts import Generation
from nl2sql.replay import Replay, replay
from nl2sql.sandbox import execute
from nl2sql.schema import SchemaCatalog

pytestmark = pytest.mark.integration

CORPUS = Path(__file__).resolve().parents[2] / "documents_brut"
# Une école du réseau Polytech sur deux campagnes, une école hors du réseau.
DOCUMENTS = ("ANGERS-cti-2025.pdf", "ANGERS-cti-2026.pdf", "ENSIM-cti-2025.pdf")
ANGERS = Filters(ecoles=("ANGERS",))
RESEAU = Filters(reseau_polytech=True)
Y2025 = Filters(campagnes=(2025,))
Run = Callable[[str, Filters], Replay]


@pytest.fixture(scope="module")
def filled(admin_url: str, reader_url: str) -> Iterator[Engine]:
    """Base de test remplie par le vrai pipeline d'ingestion, vidée ensuite."""
    del reader_url  # migrations et rôle de lecture d'abord
    if not CORPUS.is_dir():
        pytest.skip("documents_brut/ absent")
    from ingestion.facts import load_document_facts, sync_catalogue  # noqa: PLC0415
    from ingestion.pipeline import ingest_paths, sync_reference_data  # noqa: PLC0415

    engine = create_engine(admin_url)
    with engine.begin() as conn:
        sync_reference_data(conn)
        sync_catalogue(conn)
    ingest_paths(engine, [CORPUS / name for name in DOCUMENTS], facts=load_document_facts, workers=3)
    yield engine
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE raw.documents, core.dim_formation, core.fait_valeur CASCADE"))
    engine.dispose()


@pytest.fixture(scope="module")
def run(filled: Engine, reader_url: str) -> Run:
    del filled
    catalog = SchemaCatalog.from_database(reader_url, samples=False)

    def call(sql: str, filters: Filters) -> Replay:
        return replay(sql, "Question de test", filters, catalog, lambda query: execute(query, url=reader_url))

    return call


HDR = "SELECT ecole, campagne, hdr FROM recherche_innovation"


@pytest.mark.parametrize(
    ("sql", "filters", "reference"),
    [
        (HDR, ANGERS, f"{HDR} WHERE ecole = 'ANGERS'"),
        (HDR, RESEAU, f"{HDR} WHERE reseau_polytech"),
        (HDR, Y2025, f"{HDR} WHERE campagne = 2025"),
        (
            "SELECT nom_ecole, hdr FROM recherche_innovation",
            ANGERS,
            "SELECT nom_ecole, hdr FROM recherche_innovation WHERE ecole = 'ANGERS'",
        ),
        (
            "SELECT e.nom AS nom_ecole, p.hdr FROM recherche_innovation p JOIN ecoles e ON e.ecole = p.ecole",
            ANGERS,
            "SELECT nom_ecole, hdr FROM recherche_innovation WHERE ecole = 'ANGERS'",
        ),
        (
            "SELECT e.nom_officiel AS ecole, p.hdr FROM recherche_innovation p "
            "JOIN ecoles e ON e.ecole = p.ecole",
            RESEAU,
            "SELECT e.nom_officiel AS ecole, p.hdr FROM recherche_innovation p "
            "JOIN ecoles e ON e.ecole = p.ecole WHERE p.reseau_polytech",
        ),
        (
            "WITH t AS (SELECT nom_ecole AS ecole, campagne, hdr FROM recherche_innovation) "
            "SELECT ecole, hdr FROM t",
            ANGERS,
            "SELECT nom_ecole AS ecole, hdr FROM recherche_innovation WHERE ecole = 'ANGERS'",
        ),
        (
            "WITH ecoles AS (SELECT DISTINCT ecole FROM personnels) SELECT ecole FROM ecoles",
            ANGERS,
            "SELECT DISTINCT ecole FROM personnels WHERE ecole = 'ANGERS'",
        ),
        (
            "SELECT ecole, SUM(hdr) AS hdr FROM recherche_innovation GROUP BY ecole",
            RESEAU,
            "SELECT ecole, SUM(hdr) AS hdr FROM recherche_innovation WHERE reseau_polytech GROUP BY ecole",
        ),
        (
            "SELECT ecole, campagne, hdr FROM recherche_innovation ORDER BY campagne, ecole DESC LIMIT 1",
            RESEAU,
            "SELECT ecole, campagne, hdr FROM recherche_innovation WHERE reseau_polytech "
            "ORDER BY campagne, ecole DESC LIMIT 1",
        ),
        (
            "SELECT ecole, campagne FROM personnels UNION SELECT ecole, campagne FROM recherche_innovation",
            Y2025,
            "SELECT DISTINCT ecole, campagne FROM personnels WHERE campagne = 2025",
        ),
        (
            "SELECT ecole, campagne, RANK() OVER (ORDER BY campagne, ecole) AS rang FROM personnels",
            ANGERS,
            "SELECT * FROM (SELECT ecole, campagne, RANK() OVER (ORDER BY campagne, ecole) AS rang "
            "FROM personnels) AS t WHERE ecole = 'ANGERS'",
        ),
        ("SELECT * FROM ecoles", RESEAU, "SELECT * FROM ecoles WHERE reseau_polytech"),
    ],
    ids=[
        "code", "réseau", "campagne", "nom affiché", "jointure", "nom officiel", "cte renommée",
        "cte homonyme", "regroupement", "limite", "union", "fenêtre", "étoile",
    ],
)  # fmt: skip
def test_lignes_filtrees_comme_la_requete_de_reference(
    run: Run, sql: str, filters: Filters, reference: str
) -> None:
    unfiltered, filtered, expected = run(sql, Filters()), run(sql, filters), run(reference, Filters())
    assert filtered.filters_ignored == []
    assert filtered.result.row_count > 0
    assert sorted(filtered.result.rows, key=repr) == sorted(expected.result.rows, key=repr)
    assert filtered.result.rows != unfiltered.result.rows  # le filtre a un effet


def test_sources_du_widget_filtre(run: Run) -> None:
    """F28 : un classement filtré sur une école ne cite que les fiches de cette école."""
    sql = "SELECT ecole, hdr, RANK() OVER (ORDER BY hdr DESC) AS rang FROM recherche_innovation"
    assert any("ENSIM" in source.title for source in run(sql, Filters()).sources)
    filtered = run(sql, Filters(ecoles=("ANGERS",), reseau_polytech=True))
    assert filtered.filters_applied == [FilterName.ECOLE, FilterName.RESEAU_POLYTECH]
    assert filtered.sources
    assert all("Angers" in source.title for source in filtered.sources)


def test_exemple_verifie_puis_montre_au_llm(filled: Engine, reader_url: str) -> None:
    """F31, F44, de bout en bout : SQL exécuté sous `nl2sql_reader`, exemple en base, prompt du moteur."""
    from starlette.datastructures import State  # noqa: PLC0415

    from tai_api import examples  # noqa: PLC0415
    from tai_api.freshness import EngineRefresher  # noqa: PLC0415

    llm = FakeLLM({Generation: [generation()]})
    catalog = SchemaCatalog.from_database(reader_url, samples=False)
    engine = PipelineEngine(
        catalog, llm, executor=lambda query: execute(query, url=reader_url), allow_request_strategy=True
    )  # type: ignore[arg-type]
    checked = engine.check(f"{HDR} WHERE ecole = 'ANGERS' -- à vérifier")
    assert (checked.sql, checked.row_count) == (f"{HDR} WHERE ecole = 'ANGERS'", 2)
    for refused in ("SELECT hdr FROM personnels_inconnus", "SELECT nexistepas FROM recherche_innovation"):
        with pytest.raises(SQLRefusedError):
            engine.check(refused)

    app = State({"engine": engine})
    refresher = EngineRefresher(filled)
    try:
        with filled.begin() as conn:
            examples.add(conn, "Combien de HDR à Angers ?", checked.sql, checked.row_count)
        refresher.current(app).ask(QuestionRequest(question="Combien de HDR à Nice ?", strategy="s2"))
    finally:
        with filled.begin() as conn:
            conn.execute(text("DELETE FROM app.exemples_few_shot"))
    assert checked.sql in llm.of(Generation)[0].messages[0].content


def test_le_widget_suit_une_nouvelle_ingestion(run: Run, filled: Engine) -> None:
    """F35 : après ré-ingestion, le widget montre les nouvelles valeurs."""
    from ingestion.facts import load_document_facts  # noqa: PLC0415

    sql = "SELECT SUM(enseignants_chercheurs) AS total FROM personnels WHERE ecole = 'ENSIM'"
    before = run(sql, Filters()).result.rows[0][0]
    assert isinstance(before, int | float)
    assert before > 0
    with filled.begin() as conn:
        document = conn.execute(text("SELECT id FROM raw.documents WHERE ecole = 'ENSIM'")).scalar_one()
        conn.execute(text("DELETE FROM core.fait_valeur WHERE document_id = :id"), {"id": document})
    assert run(sql, Filters()).result.rows[0][0] is None
    with filled.begin() as conn:
        load_document_facts(conn, document)
    assert run(sql, Filters()).result.rows[0][0] == before
