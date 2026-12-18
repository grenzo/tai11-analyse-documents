"""Rejeu des requêtes épinglées et filtres globaux des tableaux de bord (F35, F36)."""

from __future__ import annotations

import pytest
from pipeline_fakes import CATALOG, RESULT_MARSEILLE, SQL_MARSEILLE, FakeDatabase
from pydantic import ValidationError

from nl2sql.contract import WarningCode
from nl2sql.engine import DatabaseUnavailableError
from nl2sql.fake import FakeEngine, Scenario, load_fixture
from nl2sql.filters import FilteredSQL, FilterName, Filters
from nl2sql.filters import apply_filters as _apply
from nl2sql.replay import SOURCES_BUDGET_S, ReplayError, replay
from nl2sql.sandbox import QueryResult, SandboxError
from nl2sql.validator import validate_sql

NICE = Filters(ecoles=("NICE",))
QUESTION = "Combien d'enseignants-chercheurs ?"


def apply_filters(sql: str, filters: Filters) -> FilteredSQL:
    return _apply(sql, filters, CATALOG)


def _valid(sql: str) -> str:
    """La requête filtrée passe le validateur, comme toute requête exécutée."""
    return validate_sql(sql, CATALOG.names).sql


# --- Réécriture --------------------------------------------------------------------------


def test_sans_filtre_la_requete_est_inchangee() -> None:
    assert apply_filters(SQL_MARSEILLE, Filters()).sql == SQL_MARSEILLE


def test_filtre_ecole_sur_le_code() -> None:
    filtered = apply_filters("SELECT ecole, hdr FROM recherche_innovation WHERE campagne = 2026", NICE)
    assert filtered.applied == (FilterName.ECOLE,)
    assert (
        "campagne = 2026 AND ecole IN (SELECT ecole FROM analytics.ecoles WHERE ecole IN ('NICE'))"
        in filtered.sql
    )
    _valid(filtered.sql)


def test_filtre_ecole_sur_le_nom_affiche() -> None:
    filtered = apply_filters(
        "SELECT nom_ecole AS etablissement, nom_ecole, hdr FROM recherche_innovation", NICE
    )
    assert "nom_ecole IN (SELECT nom FROM analytics.ecoles WHERE ecole IN ('NICE'))" in filtered.sql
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
    assert not filtered.after_selection
    _valid(filtered.sql)


def test_ecole_et_reseau_font_une_seule_condition() -> None:
    filtered = apply_filters("SELECT ecole FROM personnels", Filters(ecoles=("NICE",), reseau_polytech=True))
    assert filtered.applied == (FilterName.ECOLE, FilterName.RESEAU_POLYTECH)
    assert filtered.sql.count("FROM analytics.ecoles") == 1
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
    ],
    ids=["fenêtre", "union", "distinct on", "rollup"],
)
def test_requete_non_decomposable_filtree_par_l_exterieur(sql: str) -> None:
    filtered = apply_filters(sql, NICE)
    assert filtered.applied == (FilterName.ECOLE,)
    assert "AS filtrage WHERE" in filtered.sql
    assert not filtered.after_selection
    _valid(filtered.sql)


@pytest.mark.parametrize(
    ("sql", "condition"),
    [
        (
            "SELECT e.nom AS ecole, p.hdr FROM recherche_innovation p JOIN ecoles e ON e.ecole = p.ecole",
            "e.nom IN (SELECT nom FROM analytics.ecoles",
        ),
        (
            "SELECT nom_officiel AS etablissement FROM ecoles",
            "nom_officiel IN (SELECT nom_officiel FROM analytics.ecoles",
        ),
        (
            "WITH t AS (SELECT nom_ecole AS ecole, hdr FROM recherche_innovation) SELECT ecole, hdr FROM t",
            "ecole IN (SELECT nom FROM analytics.ecoles",
        ),
        (
            "SELECT x.e FROM (SELECT nom_ecole, hdr FROM recherche_innovation) AS x(e, h)",
            "x.e IN (SELECT nom FROM analytics.ecoles",
        ),
        (
            "SELECT COALESCE(a.ecole, b.ecole) AS ecole FROM personnels a FULL JOIN effectifs b "
            "ON a.ecole = b.ecole",
            "filtrage.ecole IN (SELECT ecole FROM analytics.ecoles",
        ),
        ("SELECT p.* FROM personnels AS p", "p.ecole IN (SELECT ecole FROM analytics.ecoles"),
        (
            "WITH ecoles AS (SELECT DISTINCT ecole FROM effectifs) SELECT ecole FROM ecoles",
            "ecole IN (SELECT ecole FROM analytics.ecoles",
        ),
        (
            "SELECT ecole, hdr FROM recherche_innovation UNION ALL "
            "SELECT 'Moyenne' AS ecole, AVG(hdr) FROM recherche_innovation",
            "filtrage.ecole IN (SELECT ecole FROM analytics.ecoles",
        ),
    ],
    ids=[
        "jointure",
        "nom officiel",
        "cte",
        "alias",
        "coalesce",
        "étoile",
        "cte homonyme",
        "ligne de moyenne",
    ],
)
def test_le_filtre_suit_l_origine_de_la_colonne(sql: str, condition: str) -> None:
    """Le nom de la sortie ne dit pas si elle contient un code ou un nom d'école."""
    filtered = apply_filters(sql, NICE)
    assert filtered.applied == (FilterName.ECOLE,)
    assert condition in filtered.sql
    _valid(filtered.sql)


@pytest.mark.parametrize(
    ("sql", "filters"),
    [
        ("SELECT UPPER(nom_ecole) AS nom_ecole, hdr FROM recherche_innovation", NICE),
        ("SELECT STRING_AGG(ecole, ', ') AS ecole FROM personnels", NICE),
        ("SELECT ville AS ecole FROM ecoles", NICE),
        (
            "SELECT ecole, MAX(campagne) AS campagne, SUM(hdr) AS hdr FROM recherche_innovation GROUP BY ecole",
            Filters(campagnes=(2025,)),
        ),
        ("SELECT a.ecole, b.ecole FROM personnels a JOIN effectifs b ON a.ecole <> b.ecole", NICE),
    ],
    ids=["transformée", "liste", "autre colonne", "campagne agrégée", "deux colonnes du même nom"],
)
def test_colonne_calculee_filtre_ignore(sql: str, filters: Filters) -> None:
    filtered = apply_filters(sql, filters)
    assert (filtered.sql, filtered.applied) == (sql, ())


@pytest.mark.parametrize(
    ("sql", "expected"),
    [
        (
            "WITH t AS (SELECT ecole, hdr FROM recherche_innovation ORDER BY hdr DESC LIMIT 5) "
            "SELECT ecole, hdr FROM t",
            True,
        ),
        (
            "SELECT ecole FROM (SELECT ecole, RANK() OVER (ORDER BY hdr DESC) AS rang "
            "FROM recherche_innovation) AS t WHERE rang <= 5",
            True,
        ),
        (
            "SELECT ecole, hdr FROM recherche_innovation WHERE ecole IN "
            "(SELECT ecole FROM personnels ORDER BY enseignants_chercheurs DESC LIMIT 5)",
            True,
        ),
        (
            "SELECT ecole, hdr FROM recherche_innovation "
            "WHERE hdr = (SELECT MAX(hdr) FROM recherche_innovation)",
            True,
        ),
        ("(SELECT ecole FROM personnels LIMIT 3) UNION (SELECT ecole FROM effectifs)", True),
        # La campagne la plus récente ne dépend pas des écoles retenues.
        (
            "SELECT ecole, hdr FROM recherche_innovation "
            "WHERE campagne = (SELECT MAX(campagne) FROM documents)",
            False,
        ),
        # Moyenne affichée à côté de la valeur : elle ne choisit aucune ligne.
        (
            "SELECT ecole, hdr, (SELECT AVG(hdr) FROM recherche_innovation) AS moyenne "
            "FROM recherche_innovation",
            False,
        ),
    ],
    ids=["cte limitée", "rang", "in limité", "maximum", "branche limitée", "dernière campagne", "moyenne"],
)
def test_selection_interne_signalee(sql: str, expected: bool) -> None:
    filtered = apply_filters(sql, NICE)
    assert filtered.applied == (FilterName.ECOLE,)
    assert filtered.after_selection is expected
    _valid(filtered.sql)


def test_distinct_on_exact_seulement_pour_sa_cle() -> None:
    sql = "SELECT DISTINCT ON (ecole) ecole, campagne FROM personnels ORDER BY ecole, campagne DESC"
    assert not apply_filters(sql, NICE).after_selection
    # La campagne retenue est la dernière de chaque école : filtrer 2025 ne rend pas les fiches 2025.
    assert apply_filters(sql, Filters(campagnes=(2025,))).after_selection


def test_filtre_exterieur_apres_une_limite_signale() -> None:
    sql = "SELECT ecole, RANK() OVER (ORDER BY hdr DESC) AS rang FROM recherche_innovation LIMIT 5"
    assert apply_filters(sql, NICE).after_selection
    # Le plafond ajouté par le validateur n'est pas une limite voulue par la question.
    assert not apply_filters(sql.replace("LIMIT 5", "LIMIT 1001"), NICE).after_selection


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


def test_resultat_vide_a_cause_des_filtres() -> None:
    empty = QueryResult(RESULT_MARSEILLE.columns, [], False)
    data = replay(
        SQL_MARSEILLE, QUESTION, Filters(campagnes=(2025,)), CATALOG, FakeDatabase({"personnels": empty})
    )
    assert [w.code for w in data.warnings] == ["empty_result"]
    assert "ne correspond aux filtres" in data.warnings[0].message


def test_ecole_filtree_sans_ligne_signalee() -> None:
    """F29 : une école choisie dans le filtre et absente du widget est nommée."""
    sql = "SELECT ecole, enseignants_chercheurs FROM personnels WHERE ecole IN ('NICE', 'LILLE', 'TOURS')"
    rows = QueryResult(["ecole", "enseignants_chercheurs"], [["NICE", 60]], False)
    filters = Filters(ecoles=("NICE", "LILLE", "LYON"))
    data = replay(sql, QUESTION, filters, CATALOG, FakeDatabase({"personnels": rows}))
    message = next(w.message for w in data.warnings if w.code == "missing_data")
    assert "LILLE" in message
    assert "LYON" not in message  # la question ne la demandait pas
    assert "TOURS" not in message  # le filtre l'écarte


def test_sources_limitees_aux_documents_filtres() -> None:
    database = FakeDatabase()
    replay(SQL_MARSEILLE, QUESTION, Filters(campagnes=(2026,)), CATALOG, database)
    provenance = next(query for query in database.queries if "prov_document_id" in query)
    assert "prov_document_id IN (SELECT document_id FROM analytics.documents WHERE" in provenance


def test_provenance_abandonnee_passe_son_delai() -> None:
    clock = iter([0.0, SOURCES_BUDGET_S + 1])
    database = FakeDatabase()
    data = replay(
        SQL_MARSEILLE, QUESTION, Filters(), CATALOG, database, monotonic=lambda: next(clock, 1000.0)
    )
    assert data.result.rows == RESULT_MARSEILLE.rows
    assert [w.code for w in data.warnings] == ["no_source"]
    assert len(database.queries) == 1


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
    assert data.warnings[-1].code == WarningCode.FILTER_IGNORED
    assert "école" in data.warnings[-1].message
