"""Rejeu des requêtes épinglées et filtres globaux des tableaux de bord (F35, F36)."""

from __future__ import annotations

import pytest
from pipeline_fakes import CATALOG, RESULT_MARSEILLE, SQL_MARSEILLE, FakeDatabase
from pydantic import ValidationError

from nl2sql.engine import DatabaseUnavailableError
from nl2sql.fake import FakeEngine, Scenario, load_fixture
from nl2sql.replay import FilterName, Filters, ReplayError, apply_filters, replay
from nl2sql.sandbox import QueryResult, SandboxError
from nl2sql.validator import validate_sql

NICE = Filters(ecoles=("NICE",))
QUESTION = "Combien d'enseignants-chercheurs ?"


def _valid(sql: str) -> str:
    """La requête filtrée passe le validateur, comme toute requête exécutée."""
    return validate_sql(sql, CATALOG.names).sql


# --- Réécriture --------------------------------------------------------------------------


def test_sans_filtre_la_requete_est_inchangee() -> None:
    assert apply_filters(SQL_MARSEILLE, Filters()).sql == SQL_MARSEILLE


def test_filtre_ecole_sur_le_code() -> None:
    filtered = apply_filters("SELECT ecole, hdr FROM recherche_innovation WHERE campagne = 2026", NICE)
    assert filtered.applied == (FilterName.ECOLE,)
    assert "campagne = 2026 AND ecole IN (SELECT ecole FROM ecoles WHERE ecole IN ('NICE'))" in filtered.sql
    _valid(filtered.sql)


def test_filtre_ecole_sur_le_nom_affiche() -> None:
    filtered = apply_filters(
        "SELECT nom_ecole AS etablissement, nom_ecole, hdr FROM recherche_innovation", NICE
    )
    assert "nom_ecole IN (SELECT nom FROM ecoles WHERE ecole IN ('NICE'))" in filtered.sql
    _valid(filtered.sql)


def test_le_filtre_passe_avant_la_limite() -> None:
    """« Top 5 » filtré sur le réseau : les 5 premières du réseau, pas celles du top 5 qui en sont."""
    filtered = apply_filters(
        "SELECT r.ecole, r.hdr FROM recherche_innovation AS r ORDER BY r.hdr DESC LIMIT 5",
        Filters(reseau_polytech=True),
    )
    assert (
        filtered.sql.index("WHERE r.ecole IN")
        < filtered.sql.index("ORDER BY")
        < filtered.sql.index("LIMIT 5")
    )
    assert not filtered.after_limit
    _valid(filtered.sql)


def test_ecole_et_reseau_font_une_seule_condition() -> None:
    filtered = apply_filters("SELECT ecole FROM personnels", Filters(ecoles=("NICE",), reseau_polytech=True))
    assert filtered.applied == (FilterName.ECOLE, FilterName.RESEAU_POLYTECH)
    assert filtered.sql.count("FROM ecoles") == 1
    assert "reseau_polytech" in filtered.sql


def test_cle_de_regroupement_filtree_dans_la_requete() -> None:
    sql = "SELECT campagne, source, SUM(hdr) AS hdr FROM recherche_innovation GROUP BY campagne, source"
    filtered = apply_filters(sql, Filters(campagnes=(2025, 2026), sources=("cti",)))
    assert filtered.applied == (FilterName.CAMPAGNE, FilterName.SOURCE)
    assert filtered.sql.index("WHERE") < filtered.sql.index("GROUP BY")
    assert "IN ('2025', '2026')" in filtered.sql
    _valid(filtered.sql)


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT ecole, RANK() OVER (ORDER BY hdr DESC) AS rang FROM recherche_innovation",
        "SELECT ecole FROM personnels UNION SELECT ecole FROM effectifs",
        "SELECT DISTINCT ON (ecole) ecole, campagne FROM personnels ORDER BY ecole, campagne DESC",
        "SELECT ecole, SUM(hdr) AS hdr FROM recherche_innovation GROUP BY ROLLUP (ecole)",
        "SELECT UPPER(ecole) AS ecole, hdr FROM recherche_innovation",
    ],
    ids=["fenêtre", "union", "distinct on", "rollup", "colonne calculée"],
)
def test_requete_non_decomposable_filtree_par_l_exterieur(sql: str) -> None:
    filtered = apply_filters(sql, NICE)
    assert filtered.applied == (FilterName.ECOLE,)
    assert "AS filtrage WHERE" in filtered.sql
    assert not filtered.after_limit
    _valid(filtered.sql)


def test_ecole_renommee_dans_une_cte_filtree_sur_le_code_et_le_nom() -> None:
    sql = "WITH t AS (SELECT nom_ecole AS ecole, hdr FROM recherche_innovation) SELECT ecole, hdr FROM t"
    filtered = apply_filters(sql, NICE)
    assert "SELECT ecole FROM ecoles" in filtered.sql
    assert "SELECT nom FROM ecoles" in filtered.sql
    _valid(filtered.sql)


def test_filtre_exterieur_apres_une_limite_signale() -> None:
    sql = "SELECT ecole, RANK() OVER (ORDER BY hdr DESC) AS rang FROM recherche_innovation LIMIT 5"
    assert apply_filters(sql, NICE).after_limit
    # Le plafond ajouté par le validateur n'est pas une limite voulue par la question.
    assert not apply_filters(sql.replace("LIMIT 5", "LIMIT 1001"), NICE).after_limit


def test_filtre_sans_colonne_exposee_ignore() -> None:
    sql = "SELECT AVG(hdr) AS moyenne FROM recherche_innovation WHERE campagne = 2026"
    filtered = apply_filters(sql, Filters(ecoles=("NICE",), campagnes=(2025,)))
    assert filtered.sql == sql
    assert filtered.applied == ()
    assert filtered.ignored == (FilterName.ECOLE, FilterName.CAMPAGNE)


@pytest.mark.parametrize(
    "values",
    [{"ecoles": ("NICE') OR 1=1 --",)}, {"ecoles": ("nice",)}, {"campagnes": (1,)}, {"sources": ("autre",)}],
)
def test_valeurs_de_filtre_verifiees(values: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        Filters.model_validate(values)


# --- Rejeu -------------------------------------------------------------------------------


def test_rejeu_rend_resultat_graphique_et_sources() -> None:
    database = FakeDatabase()
    data = replay(SQL_MARSEILLE, QUESTION, Filters(), CATALOG, database)
    assert data.result.rows == RESULT_MARSEILLE.rows
    assert data.chart_suggestion is not None
    assert data.chart_suggestion.type == "kpi"
    assert [(s.document_id, s.page) for s in data.sources] == [(26, 5)]
    assert data.warnings == []


def test_rejeu_reflete_les_nouvelles_valeurs() -> None:
    """F35 : la requête est stockée, pas le résultat."""
    database = FakeDatabase(answers={"personnels": RESULT_MARSEILLE})
    first = replay(SQL_MARSEILLE, QUESTION, Filters(), CATALOG, database)
    database.answers["personnels"] = QueryResult(
        RESULT_MARSEILLE.columns, [["Polytech Marseille", 2026, 7]], False
    )
    assert (
        first.result.rows[0][2]
        != replay(SQL_MARSEILLE, QUESTION, Filters(), CATALOG, database).result.rows[0][2]
    )


def test_rejeu_filtre_signale_les_filtres_ignores() -> None:
    database = FakeDatabase()
    data = replay(SQL_MARSEILLE, QUESTION, Filters(campagnes=(2026,), sources=("cti",)), CATALOG, database)
    assert data.filters_applied == [FilterName.CAMPAGNE]
    assert data.filters_ignored == [FilterName.SOURCE]
    assert [w.code for w in data.warnings] == ["filter_ignored"]
    assert "'2026'" in database.queries[0]


def test_filtre_abandonne_si_la_requete_devient_trop_complexe() -> None:
    ctes = ", ".join(f"c{i} AS (SELECT ecole FROM personnels)" for i in range(7))
    data = replay(f"WITH {ctes} SELECT ecole FROM c0", QUESTION, NICE, CATALOG, FakeDatabase())
    assert data.filters_applied == []
    assert data.filters_ignored == [FilterName.ECOLE]


def test_resultat_sans_source_signale() -> None:
    data = replay(SQL_MARSEILLE, QUESTION, Filters(), CATALOG, FakeDatabase(provenance=[]))
    assert data.sources == []
    assert [w.code for w in data.warnings] == ["no_source"]


@pytest.mark.parametrize(
    "sql", ["DELETE FROM personnels", "SELECT * FROM app.utilisateurs", "SELECT 1; SELECT 2"]
)
def test_requete_stockee_revalidee(sql: str) -> None:
    """Une requête altérée en base (schéma `app` compromis) n'atteint jamais l'exécuteur."""
    database = FakeDatabase()
    with pytest.raises(ReplayError):
        replay(sql, QUESTION, Filters(), CATALOG, database)
    assert database.queries == []


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("connexion_impossible", DatabaseUnavailableError),
        ("delai_depasse", ReplayError),
        ("colonne_inconnue", ReplayError),
    ],
)
def test_echecs_d_execution_traduits(code: str, expected: type[Exception]) -> None:
    database = FakeDatabase(answers={"personnels": SandboxError(code, "détail interne")})
    with pytest.raises(expected) as caught:
        replay(SQL_MARSEILLE, QUESTION, Filters(), CATALOG, database)
    assert "détail interne" not in str(caught.value)


def test_moteur_simule_rejoue_la_reponse_enregistree() -> None:
    recorded = load_fixture(Scenario.ANSWERED_SERIES)
    data = FakeEngine().replay(recorded.sql or "", QUESTION, NICE)
    assert data.result == recorded.result
    assert data.filters_ignored == [FilterName.ECOLE]
