"""Rejeu d'une requête enregistrée, pour les widgets des tableaux de bord (F35, F36).

Un widget garde la requête SQL validée d'une réponse, pas son résultat. La rejouer ne
demande rien au LLM : la requête repasse par `validate_sql` (le sceau d'une requête validée
ne survit pas au processus qui l'a émis, et le schéma a pu changer), puis par le bac à
sable, et ses sources sont recalculées. Les filtres globaux sont écrits par `filters.py`.

Ce que le rejeu ne peut pas garantir, il le dit : filtre sans effet, filtre appliqué après un
classement, école demandée sans ligne, résultat sans source.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable, Mapping, Sequence, Set
from typing import Annotated

from pydantic import Field

from nl2sql import answer
from nl2sql.contract import (
    ChartSuggestion,
    ResponseWarning,
    Result,
    Source,
    WarningCode,
    _Model,
)
from nl2sql.engine import DatabaseUnavailableError, EngineError
from nl2sql.filters import LABELS, FilteredSQL, FilterName, Filters, apply_filters, documents_matching
from nl2sql.provenance import cite
from nl2sql.sandbox import INFRASTRUCTURE_CODES, QueryResult, SandboxError
from nl2sql.schema import SchemaCatalog
from nl2sql.validator import DEFAULT_MAX_ROWS, SQLRejectedError, ValidatedSQL, validate_sql

logger = logging.getLogger(__name__)

Executor = Callable[[ValidatedSQL], QueryResult]
# Au-delà, les requêtes de provenance restantes sont abandonnées : un widget tient une place de
# rejeu quelques secondes, pas une minute.
SOURCES_BUDGET_S = 8.0

DATABASE_MESSAGE = "La base de données ne répond pas ; réessayez plus tard."
FAILED_MESSAGE = (
    "La requête enregistrée de ce widget ne s'exécute plus sur le schéma actuel : reposez la question."
)
TIMEOUT_MESSAGE = "La requête de ce widget a dépassé le délai maximal ; réessayez plus tard."
NO_SOURCE_MESSAGE = "Ce résultat n'a pas pu être relié à une page des fiches : à vérifier avant usage."
AFTER_SELECTION_MESSAGE = (
    "Le filtre s'applique aux lignes déjà choisies par la question (classement, limite ou comparaison), "
    "pas à toutes les données."
)


class Replay(_Model):
    """Données à jour d'un widget : résultat, graphique possible, sources et avertissements."""

    result: Result
    chart_suggestion: ChartSuggestion | None = None
    sources: list[Source] = Field(default_factory=list)
    warnings: list[ResponseWarning] = Field(default_factory=list)
    filters_applied: list[FilterName] = Field(default_factory=list)
    filters_ignored: Annotated[
        list[FilterName],
        Field(description="Filtres demandés que la requête du widget ne permet pas d'appliquer."),
    ] = Field(default_factory=list)


class ReplayError(EngineError):
    code = "replay_failed"
    http_status = 409
    title = "Widget à refaire"


class _Budget:
    """Exécuteur des requêtes de provenance, qui refuse d'en lancer une nouvelle passé le délai."""

    def __init__(self, executor: Executor, seconds: float, monotonic: Callable[[], float]) -> None:
        self._executor, self._monotonic = executor, monotonic
        self._deadline = monotonic() + seconds
        self.spent = False

    def __call__(self, query: ValidatedSQL) -> QueryResult:
        if self._monotonic() > self._deadline:
            self.spent = True
            raise SandboxError("delai_depasse", "délai de la provenance dépassé")
        return self._executor(query)


def ignored_warning(ignored: Sequence[FilterName]) -> ResponseWarning:
    names = ", ".join(LABELS[name] for name in ignored)
    plural = "s" if len(ignored) > 1 else ""
    message = (
        f"Filtre{plural} sans effet sur ce widget ({names}) : sa requête n'expose pas cette information."
    )
    return ResponseWarning(code=WarningCode.FILTER_IGNORED, message=message)


def _validated(sql: str, catalog: SchemaCatalog, max_rows: int) -> ValidatedSQL:
    try:
        return validate_sql(sql, catalog.names, max_rows=max_rows)
    except SQLRejectedError as error:
        # Schéma modifié, ou table des widgets altérée (T3) : le code suffit au diagnostic.
        logger.warning("requête de widget refusée au rejeu : %s", error.code)
        raise ReplayError(FAILED_MESSAGE) from None


def _run(query: ValidatedSQL, executor: Executor) -> QueryResult:
    try:
        return executor(query)
    except SandboxError as error:
        if error.code in INFRASTRUCTURE_CODES:
            logger.error("rejeu impossible : %s", error.code)
            raise DatabaseUnavailableError(DATABASE_MESSAGE) from None
        logger.info("requête de widget en échec : %s", error.code)
        detail = TIMEOUT_MESSAGE if error.code == "delai_depasse" else FAILED_MESSAGE
        raise ReplayError(detail) from None


def _wanted(sql: str, filters: Filters, applied: tuple[FilterName, ...]) -> dict[str, set[str]]:
    """Écoles et campagnes qui devraient avoir une ligne : celles de la requête, croisées avec les filtres."""
    wanted = answer.requested_values(sql)
    chosen = {
        FilterName.ECOLE: ("ecole", set(filters.ecoles)),
        FilterName.CAMPAGNE: ("campagne", {str(year) for year in filters.campagnes}),
    }
    for name, (column, values) in chosen.items():
        if name in applied:
            wanted[column] = wanted[column] & values if column in wanted else values
    if FilterName.RESEAU_POLYTECH in applied:
        wanted.pop("ecole", None)  # une école hors du réseau est absente à juste titre
    return wanted


def replay(
    sql: str,
    question: str,
    filters: Filters,
    catalog: SchemaCatalog,
    executor: Executor,
    *,
    max_rows: int = DEFAULT_MAX_ROWS,
    known: Mapping[str, Set[str]] | None = None,
    monotonic: Callable[[], float] = time.monotonic,
) -> Replay:
    """Rejoue une requête enregistrée, avec les filtres applicables ; lève `EngineError` en cas d'échec."""
    query = _validated(sql, catalog, max_rows)
    filtered = apply_filters(sql, filters, catalog, max_rows=max_rows)
    if filtered.applied:
        try:
            query = validate_sql(filtered.sql, catalog.names, max_rows=max_rows)
        except SQLRejectedError:
            # Une requête déjà au plafond de complexité : mieux vaut un filtre ignoré, et dit.
            filtered = FilteredSQL(sql, ignored=filters.requested)
    data = _run(query, executor)
    columns = answer.columns_of(data)
    budget = _Budget(executor, SOURCES_BUDGET_S, monotonic)
    within = documents_matching(filters, filtered.applied)
    cited = cite(query.sql, catalog, budget, within=within) if data.row_count else None
    warnings = answer.warnings_for(
        question,
        data,
        columns,
        cited.documents if cited else [],
        max_rows,
        sql=sql,
        known=known,
        filtered=_wanted(sql, filters, filtered.applied) if filtered.applied else None,
    )
    if cited is not None and not cited.sources:
        warnings.append(ResponseWarning(code=WarningCode.NO_SOURCE, message=NO_SOURCE_MESSAGE))
    elif cited is not None and (cited.truncated or budget.spent):
        warnings.append(
            ResponseWarning(code=WarningCode.SOURCES_TRUNCATED, message=answer.SOURCES_TRUNCATED_MESSAGE)
        )
    if filtered.after_selection:
        warnings.append(ResponseWarning(code=WarningCode.FILTER_AFTER_LIMIT, message=AFTER_SELECTION_MESSAGE))
    if filtered.ignored:
        warnings.append(ignored_warning(filtered.ignored))
    return Replay(
        result=Result(columns=columns, rows=data.rows, row_count=data.row_count, truncated=data.truncated),
        chart_suggestion=answer.suggest_chart(data, columns),
        sources=cited.sources if cited else [],
        warnings=warnings,
        filters_applied=list(filtered.applied),
        filters_ignored=list(filtered.ignored),
    )
