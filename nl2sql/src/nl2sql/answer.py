"""Mise en forme du résultat pour le contrat : colonnes typées, graphique suggéré, avertissements."""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping, Sequence, Set
from typing import Any

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

from nl2sql.contract import ChartSuggestion, ChartType, Column, ColumnType, ResponseWarning, WarningCode
from nl2sql.fewshot import normalize
from nl2sql.provenance import DocumentInfo
from nl2sql.sandbox import QueryResult
from nl2sql.validator import DIALECT

_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}")
_UNITS = (("_pct", "%"), ("_eur", "€"), ("_ans", "ans"), ("_mois", "mois"), ("_etp", "ETP"))
# Colonnes numériques qui identifient une ligne plutôt qu'elles ne mesurent quelque chose.
IDENTIFIERS = frozenset({"campagne", "annee", "document_id", "page"})
LABEL_PREFERENCE = ("nom_ecole", "ecole", "formation", "libelle_annee", "libelle", "voie", "sexe")
LABELS = frozenset(LABEL_PREFERENCE) | {"indicateur_libelle", "valeur_texte", "promotion", "perimetre"}
MAX_BAR_ROWS = 25
_EVOLUTION = re.compile(r"\b(evolu\w*|progress\w*|chang\w*|entre|depuis|tendance)\b")
_YEAR = re.compile(r"\b20[12]\d\b")
# Colonnes dont les valeurs demandées doivent se retrouver dans le résultat (F29). Un littéral
# écrit par le LLM n'est recopié dans un avertissement que s'il a la forme d'un code (T14).
_CODE = {"ecole": re.compile(r"^[A-Z0-9-]{1,40}$"), "campagne": re.compile(r"^20[0-9]{2}$")}
MAX_LISTED = 10
SOURCES_TRUNCATED_MESSAGE = (
    "Seules les premières pages sources sont citées : le calcul s'appuie sur d'autres pages des fiches."
)
FILTERED: dict[str, Callable[[str], str]] = {"ecole": str.upper, "campagne": str}


def column_type(values: Sequence[Any]) -> ColumnType:
    present = [value for value in values if value is not None]
    if not present:
        return ColumnType.TEXT
    if all(isinstance(value, bool) for value in present):
        return ColumnType.BOOLEAN
    if all(isinstance(value, int) and not isinstance(value, bool) for value in present):
        return ColumnType.INTEGER
    if all(isinstance(value, int | float) and not isinstance(value, bool) for value in present):
        return ColumnType.NUMBER
    if all(isinstance(value, str) and _ISO_DATE.match(value) for value in present):
        return ColumnType.DATE
    return ColumnType.TEXT


def unit_of(name: str) -> str | None:
    return next((unit for suffix, unit in _UNITS if name.endswith(suffix)), None)


def columns_of(result: QueryResult) -> list[Column]:
    columns = []
    for index, name in enumerate(result.columns):
        kind = column_type([row[index] for row in result.rows])
        numeric = kind in (ColumnType.INTEGER, ColumnType.NUMBER)
        columns.append(Column(name=name, type=kind, unit=unit_of(name) if numeric else None))
    return columns


def _distinct(result: QueryResult, name: str) -> int:
    index = result.columns.index(name)
    return len({repr(row[index]) for row in result.rows})


def suggest_chart(result: QueryResult, columns: Sequence[Column]) -> ChartSuggestion | None:
    if result.row_count == 0:
        return None
    measures = [
        c.name
        for c in columns
        if c.type in (ColumnType.INTEGER, ColumnType.NUMBER) and c.name not in IDENTIFIERS
    ]
    labels = [c.name for c in columns if c.type is ColumnType.TEXT]
    rank = {name: position for position, name in enumerate(LABEL_PREFERENCE)}
    labels.sort(key=lambda name: rank.get(name, len(rank)))
    if not measures:
        return ChartSuggestion(type=ChartType.TABLE)
    if result.row_count == 1:
        return ChartSuggestion(type=ChartType.KPI, y=measures[0])
    names = [c.name for c in columns]
    if "campagne" in names and _distinct(result, "campagne") > 1:
        series = next((name for name in labels if _distinct(result, name) > 1), None)
        return ChartSuggestion(type=ChartType.LINE, x="campagne", y=measures[0], series=series)
    if labels and result.row_count <= MAX_BAR_ROWS:
        series = next((name for name in labels[1:] if _distinct(result, name) > 1), None)
        return ChartSuggestion(type=ChartType.BAR, x=labels[0], y=measures[0], series=series)
    return ChartSuggestion(type=ChartType.TABLE)


def _campaigns(result: QueryResult, documents: Sequence[DocumentInfo]) -> set[int]:
    if "campagne" in result.columns:
        index = result.columns.index("campagne")
        return {row[index] for row in result.rows if isinstance(row[index], int)}
    return {document.campagne for document in documents}


def _value_scope(node: exp.Expr, tree: exp.Expr) -> bool:
    """Le filtre décide-t-il des lignes du résultat ? Faux dans une sous-requête de comparaison
    (« plus que Marseille ») : l'école citée n'a pas à figurer dans le résultat."""
    select = node.find_ancestor(exp.Select)
    while select is not None and select is not tree:
        parent = select.parent
        derived = isinstance(parent, exp.Subquery) and isinstance(parent.parent, exp.From | exp.Join)
        if not (derived or isinstance(parent, exp.CTE | exp.SetOperation)):
            return False
        select = select.find_ancestor(exp.Select)
    return True


def requested_values(sql: str) -> dict[str, set[str]]:
    """Écoles et campagnes fixées par un filtre positif (`=` ou `IN` sur des constantes)."""
    try:
        tree = sqlglot.parse_one(sql, read=DIALECT)
    except SqlglotError:
        return {}
    found: dict[str, set[str]] = {}
    for node in tree.find_all(exp.EQ, exp.In):
        if node.find_ancestor(exp.Not) is not None or not _value_scope(node, tree):
            continue
        if isinstance(node, exp.EQ):
            left, right = node.this, node.expression
            if isinstance(right, exp.Column):
                left, right = right, left
            values = [right]
        else:
            left, values = node.this, list(node.expressions)
        if not isinstance(left, exp.Column) or left.name not in FILTERED or not values:
            continue
        if all(isinstance(value, exp.Literal) for value in values):
            found.setdefault(left.name, set()).update(FILTERED[left.name](v.this) for v in values)
    return found


def _name_key(text: str) -> str:
    return f" {normalize(text).replace('-', ' ')} "


def _present(result: QueryResult, column: str, wanted: Set[str]) -> set[str] | None:
    """Valeurs demandées présentes dans le résultat ; None si le résultat ne permet pas de le dire.

    Le moteur affiche souvent `nom_ecole` (« Polytech Annecy-Chambéry ») plutôt que le code :
    un code est alors présent si son nom figure dans l'un des noms affichés.
    """
    if column in result.columns:
        index = result.columns.index(column)
        return {FILTERED[column](str(row[index])) for row in result.rows if row[index] is not None}
    if column == "ecole" and "nom_ecole" in result.columns:
        index = result.columns.index("nom_ecole")
        names = [_name_key(str(row[index])) for row in result.rows if row[index] is not None]
        return {code for code in wanted if any(_name_key(code) in name for name in names)}
    return None


def _missing(
    result: QueryResult, requested: Mapping[str, Set[str]], known: Mapping[str, Set[str]]
) -> list[str]:
    """Écoles ou campagnes demandées qui n'ont aucune ligne dans le résultat (F29).

    `known` restreint aux codes du catalogue quand il en a : un littéral inventé n'est pas cité.
    """
    missing = []
    for column, wanted in requested.items():
        if len(wanted) < 2:
            continue  # une seule valeur demandée et des lignes : elle est présente
        present = _present(result, column, wanted)
        if present is None:
            continue
        allowed = known.get(column)
        absent = sorted(
            value
            for value in wanted - present
            if _CODE[column].match(value) and (not allowed or value in allowed)
        )[:MAX_LISTED]
        if absent:
            label = "école" if column == "ecole" else "campagne"
            missing.append(f"{label}{'s' if len(absent) > 1 else ''} {', '.join(absent)}")
    return missing


def warnings_for(
    question: str,
    result: QueryResult,
    columns: Sequence[Column],
    documents: Sequence[DocumentInfo],
    max_rows: int,
    *,
    sql: str | None = None,
    known: Mapping[str, Set[str]] | None = None,
    filtered: Mapping[str, Set[str]] | None = None,
) -> list[ResponseWarning]:
    """Avertissements d'un résultat (F29).

    `filtered` : des filtres de tableau de bord s'appliquent (F36) ; écoles et campagnes attendues,
    à la place de celles du SQL. Une ligne absente peut alors l'être à cause du filtre.
    """
    warnings = []
    if result.truncated:
        warnings.append(
            ResponseWarning(code=WarningCode.TRUNCATED, message=f"Le résultat est coupé à {max_rows} lignes.")
        )
    if result.row_count == 0:
        message = (
            "Aucune ligne ne correspond : la donnée manque peut-être pour cette école ou cette campagne."
            if filtered is None
            else "Aucune ligne de ce widget ne correspond aux filtres : sa question porte peut-être sur "
            "une autre école ou une autre campagne."
        )
        warnings.append(ResponseWarning(code=WarningCode.EMPTY_RESULT, message=message))
        return warnings
    numeric = (ColumnType.INTEGER, ColumnType.NUMBER)
    # Une colonne entièrement vide n'a pas de type (texte par défaut) : elle compte aussi,
    # sauf si c'est un libellé (formation nulle pour une valeur qui vaut pour toute l'école).
    measures = [
        i
        for i, c in enumerate(columns)
        if c.name not in IDENTIFIERS
        and (c.type in numeric or (c.name not in LABELS and all(row[i] is None for row in result.rows)))
    ]
    if any(row[i] is None for row in result.rows for i in measures):
        message = "Certaines valeurs sont absentes des fiches (cases vides ou non renseignées)."
        warnings.append(ResponseWarning(code=WarningCode.MISSING_DATA, message=message))
    requested = filtered if filtered is not None else requested_values(sql) if sql else {}
    if missing := _missing(result, requested, known or {}):
        listing = " ; ".join(missing)
        message = (
            f"Aucune donnée dans les fiches pour : {listing}."
            if filtered is None
            else f"Aucune ligne dans ce widget pour : {listing} (donnée absente, ou écartée par la question)."
        )
        warnings.append(ResponseWarning(code=WarningCode.MISSING_DATA, message=message))
    campaigns = _campaigns(result, documents)
    asked = normalize(question)
    intended = _EVOLUTION.search(asked) or len(set(_YEAR.findall(asked))) > 1
    if len(campaigns) > 1 and not intended:
        listing = ", ".join(str(year) for year in sorted(campaigns))
        message = (
            f"Les valeurs viennent de campagnes différentes ({listing}) : la comparaison mêle des années."
        )
        warnings.append(ResponseWarning(code=WarningCode.MIXED_CAMPAIGNS, message=message))
    return warnings
