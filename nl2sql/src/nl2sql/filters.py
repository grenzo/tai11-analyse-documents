"""Filtres globaux d'un tableau de bord (F36) : réécriture du SQL d'un widget.

Un filtre ne s'applique qu'à un widget dont la requête **expose** la dimension filtrée. Le nom de la
colonne de sortie ne suffit pas (`e.nom AS ecole`, `MAX(campagne) AS campagne`) : on remonte donc,
à travers CTE, sous-requêtes et UNION, jusqu'à la colonne de vue dont elle est la copie. Une colonne
calculée n'a pas d'origine : son filtre est ignoré, et signalé. Deux écritures :

- **dans la requête**, quand la sortie est une simple colonne du SELECT externe : la condition rejoint
  son WHERE, avant le tri et la limite. « Les 5 écoles qui… » filtré sur le réseau Polytech donne les
  5 premières du réseau. Dans un SELECT agrégé, une telle colonne est forcément une clé de
  regroupement : les groupes gardés ne changent pas de valeur ;
- **autour de la requête** sinon (UNION, fenêtre, DISTINCT ON, ROLLUP) : on filtre les lignes obtenues.

Dans les deux cas, si la requête a déjà choisi ses lignes en regardant les autres (limite, rang,
comparaison à un maximum), `after_selection` le dit : le filtre ne refait pas ce choix.

Les valeurs sont typées et vérifiées (`Filters`), puis écrites comme littéraux par sqlglot ; la
requête filtrée est validée en entier par l'appelant, comme une requête du LLM.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Annotated, Literal

import sqlglot
from pydantic import Field
from sqlglot import exp
from sqlglot.errors import SqlglotError
from sqlglot.optimizer.normalize_identifiers import normalize_identifiers

from nl2sql.contract import _Model
from nl2sql.schema import SchemaCatalog
from nl2sql.validator import ANALYTICS_SCHEMA, DEFAULT_MAX_ROWS, DIALECT

SchoolCode = Annotated[str, Field(pattern=r"^[A-Z0-9-]{1,40}$")]
Campaign = Annotated[int, Field(ge=2000, le=2100)]
_WRAPPED = "filtrage"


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


@dataclass(frozen=True)
class FilteredSQL:
    sql: str
    applied: tuple[FilterName, ...] = ()
    ignored: tuple[FilterName, ...] = ()
    after_selection: bool = False


# --- Origine des colonnes ----------------------------------------------------------------

CONSTANT = "<constante>"  # valeur écrite dans la requête ('Moyenne' AS ecole)
Outputs = list[tuple[str, str | None]]  # (nom de sortie, colonne de vue d'origine ou None)
_Env = Mapping[str, exp.CTE]


def _merge(origins: Iterable[str | None]) -> str | None:
    """Origine commune à plusieurs valeurs possibles ; une constante ne décide de rien."""
    distinct = set(origins)
    if len(distinct) > 1:
        distinct.discard(CONSTANT)
    return distinct.pop() if len(distinct) == 1 else None


def _renamed(outputs: Outputs, node: exp.Expr) -> Outputs:
    """Noms donnés par l'alias : `AS t(a, b)`."""
    alias = node.args.get("alias")
    names = [column.name for column in alias.args.get("columns") or []] if alias is not None else []
    return [(names[i] if i < len(names) else name, origin) for i, (name, origin) in enumerate(outputs)]


class _Resolver:
    def __init__(self, catalog: SchemaCatalog) -> None:
        self._catalog = catalog

    def outputs(self, query: exp.Expr, env: _Env) -> Outputs:
        """Colonnes de sortie d'une requête ; liste vide si on ne sait pas les énumérer."""
        with_ = query.args.get("with_")
        if with_ is not None:
            env = {**env, **{cte.alias: cte for cte in with_.expressions}}
        if isinstance(query, exp.Subquery):
            return _renamed(self.outputs(query.this, env), query)
        if isinstance(query, exp.SetOperation):
            left, right = self.outputs(query.this, env), self.outputs(query.expression, env)
            if len(left) != len(right):
                return [(name, None) for name, _ in left]
            return [
                (name, _merge((origin, other)))
                for (name, origin), (_, other) in zip(left, right, strict=True)
            ]
        if not isinstance(query, exp.Select):
            return []
        sources = self.sources(query, env)
        found: Outputs = []
        for projection in query.expressions:
            if projection.is_star:
                qualifier = projection.table if isinstance(projection, exp.Column) else ""
                for alias, columns in sources.items():
                    if qualifier in ("", alias):
                        found += columns
            else:
                found.append((projection.alias_or_name, self.origin(projection.unalias(), sources)))
        return found

    def sources(self, select: exp.Select, env: _Env) -> dict[str, Outputs]:
        from_ = select.args.get("from_")
        nodes = [from_.this] if from_ is not None else []
        nodes += [join.this for join in select.args.get("joins") or []]
        return {node.alias_or_name: self._source(node, env) for node in nodes}

    def _source(self, node: exp.Expr, env: _Env) -> Outputs:
        if not isinstance(node, exp.Table):
            return self.outputs(node, env)
        if node.name in env and not node.db:
            cte = env[node.name]
            # Une CTE ne se lit pas elle-même : la retirer garantit aussi que la remontée s'arrête.
            visible = {name: other for name, other in env.items() if name != node.name}
            return _renamed(_renamed(self.outputs(cte.this, visible), cte), node)
        view = self._catalog.view(node.name)
        return _renamed([(c.name, c.name) for c in view.columns], node) if view else []

    def origin(self, node: exp.Expr, sources: Mapping[str, Outputs]) -> str | None:
        if isinstance(node, exp.Literal | exp.Null):
            return CONSTANT
        if isinstance(node, exp.Paren | exp.Cast):
            return self.origin(node.this, sources)
        if isinstance(node, exp.Coalesce):
            return _merge(self.origin(part, sources) for part in (node.this, *node.expressions))
        if not isinstance(node, exp.Column):
            return None
        scopes = [sources.get(node.table, [])] if node.table else list(sources.values())
        return next((origin for scope in scopes for name, origin in scope if name == node.name), None)


# --- Conditions --------------------------------------------------------------------------

# Colonne de vue -> colonne de la vue `ecoles` qui contient les mêmes valeurs.
_SCHOOL_COLUMNS = {"ecole": "ecole", "nom_ecole": "nom", "nom": "nom", "nom_officiel": "nom_officiel"}


def _column(name: str, table: str | None = None) -> exp.Column:
    return exp.column(name, table=table) if table else exp.column(name)


def _view(name: str) -> exp.Table:
    # Qualifiée : une CTE de la requête peut porter le même nom.
    return exp.to_table(f"{ANALYTICS_SCHEMA}.{name}")


def _one_of(target: exp.Expr, values: Iterable[str]) -> exp.Expr:
    return exp.In(this=target, expressions=[exp.Literal.string(value) for value in values])


def _schools(target: exp.Expr, column: str, filters: Filters) -> exp.Expr:
    """`target` figure dans la colonne `column` des écoles retenues."""
    inner = exp.select(_column(column)).from_(_view("ecoles"))
    if filters.ecoles:
        inner = inner.where(_one_of(_column("ecole"), filters.ecoles))
    if filters.reseau_polytech:
        inner = inner.where(_column("reseau_polytech"))
    return exp.In(this=target, query=inner.subquery())


def _campaigns(target: exp.Expr, filters: Filters) -> exp.Expr:
    # En texte : la requête a pu convertir la campagne.
    return _one_of(exp.cast(target, "text", dialect=DIALECT), (str(year) for year in filters.campagnes))


def _condition(name: FilterName, target: exp.Expr, origin: str, filters: Filters) -> exp.Expr:
    if name is FilterName.CAMPAGNE:
        return _campaigns(target, filters)
    if name is FilterName.SOURCE:
        return _one_of(exp.func("lower", target), filters.sources)
    if origin == CONSTANT:
        # « 'NICE' AS ecole » : code ou nom, la requête ne dit pas lequel.
        return exp.or_(_schools(target, "ecole", filters), _schools(target.copy(), "nom", filters))
    return _schools(target, _SCHOOL_COLUMNS[origin], filters)


def documents_matching(filters: Filters, applied: Iterable[FilterName]) -> exp.Select | None:
    """Requête des documents compatibles avec les filtres appliqués, pour ne citer que ceux-là (F28)."""
    names = set(applied)
    if not names:
        return None
    query = exp.select(_column("document_id")).from_(_view("documents"))
    if FilterName.CAMPAGNE in names:
        query = query.where(_campaigns(_column("campagne"), filters))
    if FilterName.SOURCE in names:
        query = query.where(_one_of(_column("source"), filters.sources))
    if FilterName.RESEAU_POLYTECH in names:
        query = query.where(_schools(_column("ecole"), "ecole", filters))
    elif FilterName.ECOLE in names:
        query = query.where(_one_of(_column("ecole"), filters.ecoles))
    return query


# --- Forme de la requête -----------------------------------------------------------------


def _distinct_on(query: exp.Expr) -> exp.Expr | None:
    distinct = query.args.get("distinct")  # un simple booléen pour un UNION
    return distinct.args.get("on") if isinstance(distinct, exp.Distinct) else None


def _pushable(tree: exp.Query) -> bool:
    """Peut-on filtrer dans le WHERE externe sans changer les valeurs des lignes gardées ?"""
    if not isinstance(tree, exp.Select):
        return False
    if _distinct_on(tree) is not None:
        return False
    group = tree.args.get("group")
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


def own_limit(tree: exp.Query, max_rows: int) -> bool:
    """La requête a-t-elle sa propre limite (« top 5 »), et non le plafond ajouté par le validateur ?"""
    if tree.args.get("offset") is not None or tree.args.get("fetch") is not None:
        return True
    limit = tree.args.get("limit")
    if not isinstance(limit, exp.Limit):
        return limit is not None
    value = limit.expression
    return not (isinstance(value, exp.Literal) and value.is_int and int(value.this) >= max_rows)


def _limits(query: exp.Expr) -> bool:
    return any(query.args.get(key) is not None for key in ("limit", "offset", "fetch"))


def _selects_before(tree: exp.Query) -> bool:
    """Une partie interne choisit-elle des lignes en regardant les autres ?

    Dans une CTE, une sous-requête du FROM ou d'un IN : limite, fenêtre (rang) ou DISTINCT ON. Dans un
    prédicat : comparaison à un agrégat ou à une ligne choisie (« = (SELECT MAX(hdr) …) »), sauf la
    campagne la plus récente, qui ne dépend pas des lignes filtrées.
    """
    for query in tree.find_all(exp.Select, exp.SetOperation):
        if query is tree:
            continue
        container = query.parent
        while isinstance(container, exp.Subquery | exp.Paren | exp.SetOperation) and container is not tree:
            holder = container.parent
            if isinstance(container, exp.Subquery) and isinstance(holder, exp.From | exp.Join):
                break
            container = holder
        derived = container is tree or isinstance(container, exp.CTE | exp.Subquery | exp.In)
        ranked = isinstance(query, exp.Select) and any(
            window.find_ancestor(exp.Select) is query for window in query.find_all(exp.Window)
        )
        if derived and (_limits(query) or ranked or _distinct_on(query) is not None):
            return True
        clause = query.find_ancestor(exp.Where, exp.Having, exp.Join, exp.Select)
        predicate = clause is not None and not isinstance(clause, exp.Select)
        if not derived and predicate and isinstance(query, exp.Select):
            compared = {c.name for projection in query.expressions for c in projection.find_all(exp.Column)}
            aggregated = any(projection.find(exp.AggFunc) for projection in query.expressions)
            if compared != {"campagne"} and (aggregated or _limits(query)):
                return True
    return False


def _partitioned_by(tree: exp.Query, columns: Iterable[str]) -> bool:
    """Chaque colonne filtrée est-elle une clé du DISTINCT ON ? Retirer un groupe entier est exact."""
    on = _distinct_on(tree)
    if on is None:
        return True
    keys = {column.name for column in on.find_all(exp.Column)}
    return all(column in keys for column in columns)


# Filtre -> noms de sortie qui l'exposent ; l'école se reconnaît aussi à l'origine de la colonne.
_EXPOSED = {FilterName.CAMPAGNE: "campagne", FilterName.SOURCE: "source"}


def _exposed(name: FilterName, outputs: Outputs) -> tuple[int, str] | None:
    """Position et origine de la colonne de sortie qui porte le filtre."""
    if name in _EXPOSED:
        wanted = _EXPOSED[name]
        for index, (output, origin) in enumerate(outputs):
            if origin == wanted:
                return index, wanted
            if origin == CONSTANT and output == wanted:
                return index, CONSTANT
        return None
    # Le code d'abord, puis les noms, puis une constante nommée comme une école.
    for wanted in _SCHOOL_COLUMNS:
        for index, (_, origin) in enumerate(outputs):
            if origin == wanted:
                return index, wanted
    for index, (output, origin) in enumerate(outputs):
        if origin == CONSTANT and output in _SCHOOL_COLUMNS:
            return index, CONSTANT
    return None


def _inner_target(tree: exp.Query, output: str, sources: Mapping[str, Outputs]) -> exp.Column | None:
    """Colonne à filtrer dans le WHERE externe, si la sortie `output` en est la simple copie."""
    for projection in tree.selects:
        if projection.is_star:
            qualifier = projection.table if isinstance(projection, exp.Column) else ""
            for alias, columns in sources.items():
                if qualifier in ("", alias) and any(name == output for name, _ in columns):
                    return _column(output, alias)
        elif projection.alias_or_name == output:
            value = projection.unalias()
            return value.copy() if isinstance(value, exp.Column) else None
    return None


@dataclass
class _Plan:
    """Conditions à écrire, dans la requête ou autour."""

    inside: list[exp.Expr] = field(default_factory=list)
    around: list[exp.Expr] = field(default_factory=list)
    around_columns: list[str] = field(default_factory=list)
    applied: list[FilterName] = field(default_factory=list)


def _plan(tree: exp.Query, filters: Filters, catalog: SchemaCatalog) -> _Plan:
    resolver = _Resolver(catalog)
    outputs = resolver.outputs(tree, {})
    names = [name for name, _ in outputs]
    sources: dict[str, Outputs] = {}
    if isinstance(tree, exp.Select) and _pushable(tree):
        with_ = tree.args.get("with_")
        sources = resolver.sources(tree, {cte.alias: cte for cte in with_.expressions} if with_ else {})
    plan = _Plan()
    schools_done = False
    for name in filters.requested:
        found = _exposed(name, outputs)
        # Deux sorties du même nom : on ne saurait pas laquelle filtrer.
        if found is None or names.count(names[found[0]]) > 1:
            continue
        output, origin = names[found[0]], found[1]
        plan.applied.append(name)
        if name in (FilterName.ECOLE, FilterName.RESEAU_POLYTECH):
            if schools_done:
                continue  # une seule condition porte les deux filtres d'école
            schools_done = True
        target = _inner_target(tree, output, sources) if sources else None
        if target is not None:
            plan.inside.append(_condition(name, target, origin, filters))
        else:
            plan.around.append(_condition(name, _column(output, _WRAPPED), origin, filters))
            plan.around_columns.append(origin)
    return plan


def apply_filters(
    sql: str, filters: Filters, catalog: SchemaCatalog, *, max_rows: int = DEFAULT_MAX_ROWS
) -> FilteredSQL:
    """Réécrit `sql`, déjà validée, avec les filtres que ses sorties permettent ; les autres sont ignorés."""
    requested = filters.requested
    if not requested:
        return FilteredSQL(sql)
    try:
        tree = sqlglot.parse_one(sql, read=DIALECT)
    except SqlglotError:
        return FilteredSQL(sql, ignored=requested)
    if not isinstance(tree, exp.Query):
        return FilteredSQL(sql, ignored=requested)
    # Comme le validateur, et PostgreSQL : identifiants en minuscules s'ils sont sans guillemets.
    tree = normalize_identifiers(tree, dialect=DIALECT)
    plan = _plan(tree, filters, catalog)
    ignored = tuple(name for name in requested if name not in plan.applied)
    if not plan.applied:
        return FilteredSQL(sql, ignored=ignored)
    after_selection = _selects_before(tree) or (
        bool(plan.around) and (own_limit(tree, max_rows) or not _partitioned_by(tree, plan.around_columns))
    )
    query: exp.Query = tree
    if plan.inside and isinstance(tree, exp.Select):
        query = tree.where(*plan.inside, copy=False)
    if plan.around:
        query = exp.select("*").from_(query.subquery(_WRAPPED)).where(*plan.around)
    return FilteredSQL(
        query.sql(dialect=DIALECT),
        applied=tuple(plan.applied),
        ignored=ignored,
        after_selection=after_selection,
    )
