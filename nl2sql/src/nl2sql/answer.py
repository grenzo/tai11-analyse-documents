"""Mise en forme du résultat pour le contrat : colonnes typées, graphique suggéré, avertissements."""

from __future__ import annotations

import re
from collections.abc import Sequence
from typing import Any

from nl2sql.contract import ChartSuggestion, ChartType, Column, ColumnType, ResponseWarning, WarningCode
from nl2sql.fewshot import normalize
from nl2sql.provenance import DocumentInfo
from nl2sql.sandbox import QueryResult

_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}")
_UNITS = (("_pct", "%"), ("_eur", "€"), ("_ans", "ans"), ("_mois", "mois"), ("_etp", "ETP"))
# Colonnes numériques qui identifient une ligne plutôt qu'elles ne mesurent quelque chose.
IDENTIFIERS = frozenset({"campagne", "annee", "document_id", "page"})
LABEL_PREFERENCE = ("nom_ecole", "ecole", "formation", "libelle_annee", "libelle", "voie", "sexe")
LABELS = frozenset(LABEL_PREFERENCE) | {"indicateur_libelle", "valeur_texte", "promotion", "perimetre"}
MAX_BAR_ROWS = 25
_EVOLUTION = re.compile(r"\b(evolu\w*|progress\w*|chang\w*|entre|depuis|tendance)\b")
_YEAR = re.compile(r"\b20[12]\d\b")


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


def warnings_for(
    question: str,
    result: QueryResult,
    columns: Sequence[Column],
    documents: Sequence[DocumentInfo],
    max_rows: int,
) -> list[ResponseWarning]:
    warnings = []
    if result.truncated:
        warnings.append(
            ResponseWarning(code=WarningCode.TRUNCATED, message=f"Le résultat est coupé à {max_rows} lignes.")
        )
    if result.row_count == 0:
        message = (
            "Aucune ligne ne correspond : la donnée manque peut-être pour cette école ou cette campagne."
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
