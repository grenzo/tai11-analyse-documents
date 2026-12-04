"""Provenance (F28) : requêtes dérivées, niveau le plus externe, titres des documents."""

from __future__ import annotations

import json
from importlib import resources

import pytest
from pipeline_fakes import CATALOG, FakeDatabase
from vues_analytics import ANALYTICS_VIEWS

from nl2sql.provenance import (
    MAX_SOURCES,
    DocumentInfo,
    collect_sources,
    describe_documents,
    find_sources,
    provenance_queries,
)
from nl2sql.sandbox import QueryResult, SandboxError, execute
from nl2sql.schema import SchemaCatalog
from nl2sql.validator import validate_sql


def queries(sql: str) -> list[tuple[int, str]]:
    return provenance_queries(validate_sql(sql, CATALOG.names).sql, CATALOG)


def test_select_simple_garde_tri_et_limite() -> None:
    ((depth, query),) = queries(
        "SELECT nom_ecole, salaire_brut_median_eur FROM salaires ORDER BY 2 DESC LIMIT 5"
    )
    assert depth == 0
    assert "salaires.document_id AS prov_document_id, salaires.page AS prov_page" in query
    assert "ORDER BY 2 DESC LIMIT 5) AS provenance" in query


def test_select_agrege_cite_les_lignes_filtrees() -> None:
    ((_, query),) = queries("SELECT avg(doctorants) FROM recherche_innovation WHERE campagne = 2026")
    assert query.startswith("SELECT DISTINCT prov_document_id, prov_page FROM (SELECT recherche_innovation")
    assert "WHERE campagne = 2026) AS provenance" in query
    assert "avg" not in query


def test_vue_documents_cite_la_couverture_et_vues_sans_document_ignorees() -> None:
    ((_, query),) = queries("SELECT nom_fichier FROM documents WHERE ecole = 'NICE'")
    assert "1 AS prov_page" in query
    assert queries("SELECT code FROM catalogue_indicateurs") == []


def test_jointures_cte_et_sous_requetes() -> None:
    joined = queries(
        "SELECT p.nom_ecole FROM personnels p JOIN recherche_innovation r ON r.ecole = p.ecole AND r.campagne = p.campagne"
    )
    assert [query.count("p.document_id") + query.count("r.document_id") for _, query in joined] == [1, 1]
    cte = queries(
        "WITH d AS (SELECT ecole, effectif FROM effectifs) SELECT ecole FROM d ORDER BY effectif LIMIT 3"
    )
    assert [depth for depth, _ in cte] == [1]
    assert cte[0][1].startswith("WITH d AS")
    nested = queries(
        "SELECT nom_ecole FROM personnels WHERE enseignants_chercheurs = (SELECT max(enseignants_chercheurs) FROM personnels)"
    )
    assert [depth for depth, _ in nested] == [0, 1]


def test_sql_illisible() -> None:
    assert provenance_queries("SELECT (", CATALOG) == []


def test_niveau_le_plus_externe_seulement() -> None:
    sql = validate_sql(
        "SELECT nom_ecole FROM personnels WHERE enseignants_chercheurs = (SELECT max(enseignants_chercheurs) FROM personnels)",
        CATALOG.names,
    ).sql
    database = FakeDatabase(provenance=[[37, 5], [37, 5], [0, 3], ["x", 1]])
    assert find_sources(sql, CATALOG, database) == [(37, 5)]
    assert len(database.queries) == 1


def test_niveau_suivant_si_le_premier_echoue_et_plafond() -> None:
    class Failing(FakeDatabase):
        def __call__(self, query):  # type: ignore[no-untyped-def]
            if len(self.queries) == 0:
                self.queries.append(query.sql)
                raise SandboxError("colonne_inconnue", "colonne absente")
            return super().__call__(query)

    sql = validate_sql(
        "SELECT nom_ecole FROM personnels WHERE enseignants_chercheurs = (SELECT max(enseignants_chercheurs) FROM personnels)",
        CATALOG.names,
    ).sql
    database = Failing(provenance=[[document, 1] for document in range(1, 60)])
    sources = find_sources(sql, CATALOG, database)
    assert len(sources) == MAX_SOURCES
    assert sources[0] == (1, 1)


def test_titres_des_documents() -> None:
    database = FakeDatabase(documents=[[26, "Polytech Marseille", "cti", 2026], [None, "x", "y", 1]])
    infos = describe_documents([26, 26], CATALOG, database)
    assert infos == {26: DocumentInfo(26, "Polytech Marseille", "cti", 2026)}
    assert infos[26].title == "Fiche CTI — Polytech Marseille — campagne 2026"
    assert database.queries == [
        "SELECT document_id, nom_ecole, source, campagne FROM documents WHERE document_id IN (26) LIMIT 2"
    ]
    assert describe_documents([], CATALOG, database) == {}
    assert describe_documents([1], SchemaCatalog(()), database) == {}


def test_titres_illisibles() -> None:
    def broken(_query: object) -> QueryResult:
        raise SandboxError("delai_depasse", "trop long")

    assert describe_documents([1], CATALOG, broken) == {}


@pytest.mark.integration
def test_requetes_de_provenance_executables_en_base(reader_url: str) -> None:
    """Base de test vide : chaque requête dérivée des exemples doit au moins s'exécuter."""
    seed = resources.files("nl2sql").joinpath("examples", "seed.jsonl").read_text(encoding="utf-8")
    for line in seed.splitlines():
        sql = validate_sql(json.loads(line)["sql"], ANALYTICS_VIEWS).sql
        execute(validate_sql(sql, ANALYTICS_VIEWS), url=reader_url)
        for _, query in provenance_queries(sql, CATALOG):
            execute(validate_sql(query, ANALYTICS_VIEWS), url=reader_url)


def test_sources_tronquees_signalees() -> None:
    sql = validate_sql("SELECT count(*) FROM effectifs WHERE campagne = 2026", CATALOG.names).sql
    many = FakeDatabase(provenance=[[document, 2] for document in range(1, 30)])
    found = collect_sources(sql, CATALOG, many)
    assert (len(found.pairs), found.truncated) == (MAX_SOURCES, True)
    few = collect_sources(sql, CATALOG, FakeDatabase(provenance=[[4, 2], [5, 3]]))
    assert (few.pairs, few.truncated) == ([(4, 2), (5, 3)], False)
