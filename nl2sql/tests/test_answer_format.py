"""Mise en forme du résultat : types de colonnes, unités, graphique suggéré, avertissements."""

from __future__ import annotations

import pytest

from nl2sql.answer import (
    column_type,
    columns_of,
    requested_values,
    suggest_chart,
    unit_of,
    warnings_for,
)
from nl2sql.contract import ChartType, ColumnType
from nl2sql.provenance import DocumentInfo
from nl2sql.sandbox import QueryResult


def result(columns: list[str], rows: list[list[object]], truncated: bool = False) -> QueryResult:
    return QueryResult(columns=columns, rows=rows, truncated=truncated)


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ([1, None, 3], ColumnType.INTEGER),
        ([1, 2.5], ColumnType.NUMBER),
        ([True, False], ColumnType.BOOLEAN),
        (["2026-09-01"], ColumnType.DATE),
        (["Lyon", 3], ColumnType.TEXT),
        ([None, None], ColumnType.TEXT),
        ([], ColumnType.TEXT),
    ],
)
def test_type_de_colonne(values: list[object], expected: ColumnType) -> None:
    assert column_type(values) is expected


def test_unites_deduites_du_nom() -> None:
    assert [unit_of(name) for name in ("part_femmes_pct", "frais_annuels_eur", "duree_moyenne_ans", "x")] == [
        "%",
        "€",
        "ans",
        None,
    ]
    columns = columns_of(result(["nom_pct", "libelle_pct"], [[12.5, "n.c."]]))
    assert [(c.type, c.unit) for c in columns] == [(ColumnType.NUMBER, "%"), (ColumnType.TEXT, None)]


def chart(columns: list[str], rows: list[list[object]]):  # type: ignore[no-untyped-def]
    data = result(columns, rows)
    return suggest_chart(data, columns_of(data))


def test_graphiques_suggeres() -> None:
    assert chart(["nom_ecole", "effectif"], []) is None
    kpi = chart(["nom_ecole", "campagne", "effectif"], [["Lyon", 2026, 10]])
    assert kpi is not None
    assert (kpi.type, kpi.y) == (ChartType.KPI, "effectif")
    line = chart(
        ["campagne", "nom_ecole", "effectif"], [[2025, "Lyon", 1], [2026, "Lyon", 2], [2026, "Nice", 3]]
    )
    assert line is not None
    assert (line.type, line.x, line.y, line.series) == (
        ChartType.LINE,
        "campagne",
        "effectif",
        "nom_ecole",
    )
    bar = chart(
        ["formation", "nom_ecole", "voie", "salaire"],
        [["Info", "Lyon", "FISE", 1], ["Info", "Nice", "FISE", 2]],
    )
    assert bar is not None
    assert (bar.type, bar.x, bar.series) == (
        ChartType.BAR,
        "nom_ecole",
        None,
    )  # une seule formation : pas de série
    many = chart(["nom_ecole", "effectif"], [[f"E{i}", i] for i in range(30)])
    assert many is not None
    assert many.type is ChartType.TABLE
    text = chart(["nom_ecole", "nom_fichier"], [["Lyon", "a.pdf"], ["Nice", "b.pdf"]])
    assert text is not None
    assert text.type is ChartType.TABLE


def codes(question: str, data: QueryResult, documents: list[DocumentInfo] | None = None) -> list[str]:
    return [w.code for w in warnings_for(question, data, columns_of(data), documents or [], 1000)]


def test_avertissements() -> None:
    assert codes("q", result(["x"], [[1]], truncated=True)) == ["truncated"]
    assert codes("q", result(["x"], [])) == ["empty_result"]
    assert codes("q", result(["nom_ecole", "effectif", "vide"], [["Lyon", None, None]])) == ["missing_data"]
    assert codes("q", result(["nom_ecole", "formation"], [["Lyon", None]])) == []
    mixed = result(["nom_ecole", "campagne", "effectif"], [["Lyon", 2025, 1], ["Nice", 2026, 2]])
    assert codes("Compare Lyon et Nice", mixed) == ["mixed_campaigns"]
    assert codes("Évolution de Lyon depuis 2025", mixed) == []
    assert codes("Lyon en 2025 et Nice en 2026", mixed) == []
    documents = [DocumentInfo(1, "Lyon", "cti", 2025), DocumentInfo(2, "Nice", "cti", 2026)]
    assert codes("Compare Lyon et Nice", result(["nom_ecole", "effectif"], [["Lyon", 1]]), documents) == [
        "mixed_campaigns"
    ]


@pytest.mark.parametrize(
    ("sql", "expected"),
    [
        (
            "SELECT ecole FROM effectifs WHERE ecole IN ('MARSEILLE', 'nice') AND campagne = 2026",
            {"ecole": {"MARSEILLE", "NICE"}, "campagne": {"2026"}},
        ),
        ("SELECT * FROM (SELECT * FROM effectifs WHERE 'LYON' = ecole) AS s", {"ecole": {"LYON"}}),
        ("WITH t AS (SELECT * FROM effectifs WHERE ecole = 'TOURS') SELECT * FROM t", {"ecole": {"TOURS"}}),
        # Comparaison à une école de référence : elle n'a pas à figurer dans le résultat.
        (
            "SELECT ecole FROM personnels WHERE enseignants_chercheurs > "
            "(SELECT enseignants_chercheurs FROM personnels WHERE ecole = 'MARSEILLE')",
            {},
        ),
        ("SELECT ecole FROM effectifs WHERE ecole NOT IN ('A', 'B')", {}),
        ("SELECT ecole FROM effectifs WHERE ecole IN (SELECT ecole FROM ecoles)", {}),
        ("pas du SQL (", {}),
    ],
)
def test_ecoles_et_campagnes_demandees(sql: str, expected: dict[str, set[str]]) -> None:
    assert requested_values(sql) == expected


def test_avertissement_ecole_ou_campagne_sans_donnee() -> None:
    """F29 : trois écoles demandées, une sans donnée ; deux campagnes, une absente."""
    sql = (
        "SELECT ecole, campagne, effectif FROM effectifs "
        "WHERE ecole IN ('MARSEILLE', 'LYON', 'NICE') AND campagne IN (2025, 2026)"
    )
    rows = result(["ecole", "campagne", "effectif"], [["MARSEILLE", 2026, 900], ["LYON", 2026, 1200]])
    warnings = warnings_for("Effectifs 2025 et 2026 ?", rows, columns_of(rows), [], 1000, sql=sql)
    missing = [w.message for w in warnings if w.code == "missing_data"]
    assert missing == ["Aucune donnée dans les fiches pour : école NICE ; campagne 2025."]
    single = result(["ecole", "effectif"], [["MARSEILLE", 900]])
    sql_one = "SELECT ecole, effectif FROM effectifs WHERE ecole = 'MARSEILLE'"
    assert warnings_for("q", single, columns_of(single), [], 1000, sql=sql_one) == []
