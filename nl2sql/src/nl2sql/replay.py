"""Rejeu d'une requête enregistrée, pour les widgets des tableaux de bord (F35, F36).

Un widget garde la requête SQL validée d'une réponse, pas son résultat. La rejouer ne
demande rien au LLM : la requête repasse par `validate_sql` (le sceau d'une requête validée
ne survit pas au processus qui l'a émis, et le schéma a pu changer), puis par le bac à
sable, et ses sources sont recalculées.

Filtres globaux : un filtre ne s'applique qu'à un widget dont la requête **expose** la
colonne filtrée (`ecole` ou `nom_ecole`, `campagne`, `source`). Deux écritures :

- **avant la limite**, quand la colonne de sortie est une simple colonne du SELECT externe :
  la condition rejoint son WHERE. « Les 5 écoles qui… » filtré sur le réseau Polytech donne
  les 5 premières écoles du réseau. Dans un SELECT agrégé, une colonne de sortie simple est
  forcément une clé de regroupement : les groupes gardés ne changent pas de valeur ;
- **autour de la requête** sinon (UNION, fenêtre, DISTINCT ON, ROLLUP, colonne calculée) :
  on filtre les lignes obtenues, et un avertissement le dit si la requête avait sa limite.

Les valeurs des filtres sont typées et vérifiées (`Filters`), puis écrites comme littéraux par
sqlglot ; la requête filtrée est validée en entier, comme une requête du LLM.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated, Literal

import sqlglot
from pydantic import Field
from sqlglot import exp
from sqlglot.errors import SqlglotError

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
from nl2sql.provenance import cite
from nl2sql.sandbox import INFRASTRUCTURE_CODES, QueryResult, SandboxError
from nl2sql.schema import SchemaCatalog
from nl2sql.validator import DEFAULT_MAX_ROWS, DIALECT, SQLRejectedError, ValidatedSQL, validate_sql

Executor = Callable[[ValidatedSQL], QueryResult]

SchoolCode = Annotated[str, Field(pattern=r"^[A-Z0-9-]{1,40}$")]
Campaign = Annotated[int, Field(ge=2000, le=2100)]
_WRAPPED = "filtrage"

DATABASE_MESSAGE = "La base de données ne répond pas ; réessayez plus tard."
FAILED_MESSAGE = (
    "La requête enregistrée de ce widget ne s'exécute plus sur le schéma actuel : reposez la question."
)
TIMEOUT_MESSAGE = "La requête de ce widget a dépassé le délai maximal ; réessayez plus tard."
NO_SOURCE_MESSAGE = "Ce résultat n'a pas pu être relié à une page des fiches : à vérifier avant usage."
AFTER_LIMIT_MESSAGE = (
    "Le filtre s'applique aux lignes déjà retenues par la question (classement ou limite), "
    "pas à toutes les données."
)


class FilterName(StrEnum):
    ECOLE = "ecole"
    CAMPAGNE = "campagne"
    SOURCE = "source"
    RESEAU_POLYTECH = "reseau_polytech"


LABELS = {
    FilterName.ECOLE: "école",
    FilterName.CAMPAGNE: "campagne",
    FilterName.SOURCE: "source",
    FilterName.RESEAU_POLYTECH: "réseau Polytech",
}


class Filters(_Model):
    """Filtres globaux d'un tableau de bord (F36) ; une liste vide ne filtre pas."""

    ecoles: Annotated[tuple[SchoolCode, ...], Field(max_length=50)] = ()
    campagnes: Annotated[tuple[Campaign, ...], Field(max_length=20)] = ()
    sources: Annotated[tuple[Literal["cti", "defi"], ...], Field(max_length=2)] = ()
    reseau_polytech: bool = False

    @property
    def requested(self) -> tuple[FilterName, ...]:
        flags = (
            (FilterName.ECOLE, self.ecoles),
            (FilterName.CAMPAGNE, self.campagnes),
            (FilterName.SOURCE, self.sources),
            (FilterName.RESEAU_POLYTECH, self.reseau_polytech),
        )
        return tuple(name for name, value in flags if value)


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


@dataclass(frozen=True)
class FilteredSQL:
    sql: str
    applied: tuple[FilterName, ...] = ()
    ignored: tuple[FilterName, ...] = ()
    after_limit: bool = False


def _column(name: str, table: str | None = None) -> exp.Column:
    return exp.column(name, table=table) if table else exp.column(name)


def _one_of(target: exp.Expr, values: tuple[str, ...]) -> exp.Expr:
    return exp.In(this=target, expressions=[exp.Literal.string(value) for value in values])


def _schools(target: exp.Expr, column: str, filters: Filters) -> exp.Expr:
    """`target` figure parmi les codes (`ecole`) ou les noms (`nom`) des écoles retenues."""
    inner = exp.select(_column(column)).from_(exp.to_table("ecoles"))
    if filters.ecoles:
        inner = inner.where(_one_of(_column("ecole"), filters.ecoles))
    if filters.reseau_polytech:
        inner = inner.where(_column("reseau_polytech"))
    return exp.In(this=target, query=inner.subquery())


def _condition(name: FilterName, target: exp.Column, filters: Filters, *, direct: bool) -> exp.Expr:
    """Condition du filtre sur `target`. `direct` : la colonne vient telle quelle d'une vue, son nom
    dit donc ce qu'elle contient ; sinon (« nom_ecole AS ecole »), code et nom d'école sont admis."""
    if name is FilterName.CAMPAGNE:
        # En texte : la requête a pu convertir la campagne dans une sous-requête.
        return _one_of(
            exp.cast(target, "text", dialect=DIALECT), tuple(str(year) for year in filters.campagnes)
        )
    if name is FilterName.SOURCE:
        return _one_of(exp.func("lower", target), filters.sources)
    if direct:
        return _schools(target, "nom" if target.name == "nom_ecole" else "ecole", filters)
    return exp.or_(_schools(target, "ecole", filters), _schools(target.copy(), "nom", filters))


def _projections(tree: exp.Query) -> dict[str, exp.Expr]:
    """Colonnes de sortie ; celles d'un UNION sont nommées par sa première branche."""
    return {
        projection.alias_or_name: projection.unalias()
        for projection in tree.selects
        if projection.alias_or_name and not projection.is_star
    }


def _pushable(tree: exp.Query) -> bool:
    """Peut-on filtrer dans le WHERE externe sans changer les lignes gardées ?"""
    if not isinstance(tree, exp.Select):
        return False
    distinct, group = tree.args.get("distinct"), tree.args.get("group")
    if distinct is not None and distinct.args.get("on") is not None:
        return False
    if group is not None and group.find(exp.Rollup, exp.Cube, exp.GroupingSets) is not None:
        return False  # les sous-totaux changeraient
    # Une fenêtre compte les lignes voisines (rang, part du total) : les retirer la fausserait.
    parts = [*tree.expressions, *(tree.args.get(key) for key in ("order", "qualify", "windows"))]
    return not any(
        node.find(exp.Window)
        for part in parts
        for node in (part if isinstance(part, list) else [part])
        if isinstance(node, exp.Expr)
    )


def _reads_views_only(tree: exp.Query) -> bool:
    """Le FROM externe ne lit-il que des vues, sans CTE ni sous-requête qui renommerait une colonne ?"""
    from_ = tree.args.get("from_")
    if from_ is None or tree.args.get("with_") is not None:
        return False
    sources = [from_.this, *(join.this for join in tree.args.get("joins") or [])]
    return all(isinstance(source, exp.Table) for source in sources)


def _own_limit(tree: exp.Query, max_rows: int) -> bool:
    """La requête a-t-elle sa propre limite (« top 5 »), et non le plafond ajouté par le validateur ?"""
    if tree.args.get("offset") is not None or tree.args.get("fetch") is not None:
        return True
    limit = tree.args.get("limit")
    if not isinstance(limit, exp.Limit):
        return limit is not None
    value = limit.expression
    return not (isinstance(value, exp.Literal) and value.is_int and int(value.this) >= max_rows)


# Filtre -> colonnes de sortie qui permettent de l'appliquer, par préférence.
_EXPOSED = {
    FilterName.ECOLE: ("ecole", "nom_ecole"),
    FilterName.RESEAU_POLYTECH: ("ecole", "nom_ecole"),
    FilterName.CAMPAGNE: ("campagne",),
    FilterName.SOURCE: ("source",),
}


def apply_filters(sql: str, filters: Filters, *, max_rows: int = DEFAULT_MAX_ROWS) -> FilteredSQL:
    """Réécrit `sql` avec les filtres que ses colonnes de sortie permettent ; les autres sont ignorés."""
    requested = filters.requested
    if not requested:
        return FilteredSQL(sql)
    try:
        tree = sqlglot.parse_one(sql, read=DIALECT)
    except SqlglotError:
        return FilteredSQL(sql, ignored=requested)
    if not isinstance(tree, exp.Query):
        return FilteredSQL(sql, ignored=requested)
    outputs = _projections(tree)
    pushable = _pushable(tree)
    direct = _reads_views_only(tree)
    inside: list[exp.Expr] = []
    around: list[exp.Expr] = []
    applied: list[FilterName] = []
    schools_done = False
    for name in requested:
        output = next((column for column in _EXPOSED[name] if column in outputs), None)
        if output is None:
            continue
        applied.append(name)
        if name in (FilterName.ECOLE, FilterName.RESEAU_POLYTECH):
            if schools_done:
                continue  # une seule condition porte les deux filtres d'école
            schools_done = True
        source = outputs[output]
        if pushable and isinstance(source, exp.Column):
            inside.append(_condition(name, source.copy(), filters, direct=direct))
        else:
            around.append(_condition(name, _column(output, _WRAPPED), filters, direct=False))
    ignored = tuple(name for name in requested if name not in applied)
    if not applied:
        return FilteredSQL(sql, ignored=ignored)
    limited = _own_limit(tree, max_rows)
    query: exp.Query = tree
    if inside and isinstance(tree, exp.Select):
        query = tree.where(*inside, copy=False)
    if around:
        query = exp.select("*").from_(query.subquery(_WRAPPED)).where(*around)
    return FilteredSQL(
        query.sql(dialect=DIALECT),
        applied=tuple(applied),
        ignored=ignored,
        after_limit=bool(around) and limited,
    )


def _ignored_message(ignored: tuple[FilterName, ...]) -> str:
    names = ", ".join(LABELS[name] for name in ignored)
    plural = "s" if len(ignored) > 1 else ""
    return f"Filtre{plural} sans effet sur ce widget ({names}) : sa requête n'expose pas cette information."


def _run(sql: str, catalog: SchemaCatalog, executor: Executor, max_rows: int) -> tuple[str, QueryResult]:
    try:
        validated = validate_sql(sql, catalog.names, max_rows=max_rows)
        return validated.sql, executor(validated)
    except SQLRejectedError:
        raise ReplayError(FAILED_MESSAGE) from None
    except SandboxError as error:
        if error.code in INFRASTRUCTURE_CODES:
            raise DatabaseUnavailableError(DATABASE_MESSAGE) from None
        detail = TIMEOUT_MESSAGE if error.code == "delai_depasse" else FAILED_MESSAGE
        raise ReplayError(detail) from None


def replay(
    sql: str,
    question: str,
    filters: Filters,
    catalog: SchemaCatalog,
    executor: Executor,
    *,
    max_rows: int = DEFAULT_MAX_ROWS,
) -> Replay:
    """Rejoue une requête enregistrée, avec les filtres applicables ; lève `EngineError` en cas d'échec."""
    filtered = apply_filters(sql, filters, max_rows=max_rows)
    if filtered.applied:
        try:
            validate_sql(filtered.sql, catalog.names, max_rows=max_rows)
        except SQLRejectedError:
            # Une requête déjà au plafond de complexité : mieux vaut un filtre ignoré, et dit.
            filtered = FilteredSQL(sql, ignored=filters.requested)
    executed, data = _run(filtered.sql, catalog, executor, max_rows)
    columns = answer.columns_of(data)
    cited = cite(executed, catalog, executor) if data.row_count else None
    warnings = answer.warnings_for(
        question,
        data,
        columns,
        cited.documents if cited else [],
        max_rows,
        # Avec un filtre, les écoles et campagnes nommées par la requête n'ont plus à figurer
        # toutes dans le résultat.
        sql=None if filtered.applied else executed,
    )
    if cited is not None and not cited.sources:
        warnings.append(ResponseWarning(code=WarningCode.NO_SOURCE, message=NO_SOURCE_MESSAGE))
    if cited is not None and cited.truncated:
        warnings.append(
            ResponseWarning(code=WarningCode.SOURCES_TRUNCATED, message=answer.SOURCES_TRUNCATED_MESSAGE)
        )
    if filtered.after_limit:
        warnings.append(ResponseWarning(code=WarningCode.FILTER_AFTER_LIMIT, message=AFTER_LIMIT_MESSAGE))
    if filtered.ignored:
        warnings.append(
            ResponseWarning(code=WarningCode.FILTER_IGNORED, message=_ignored_message(filtered.ignored))
        )
    return Replay(
        result=Result(columns=columns, rows=data.rows, row_count=data.row_count, truncated=data.truncated),
        chart_suggestion=answer.suggest_chart(data, columns),
        sources=cited.sources if cited else [],
        warnings=warnings,
        filters_applied=list(filtered.applied),
        filters_ignored=list(filtered.ignored),
    )
