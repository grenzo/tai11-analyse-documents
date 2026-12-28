"""Provenance des réponses (F28) : la page du PDF d'où vient chaque valeur.

Les vues `analytics` portent `document_id` et `page` sur chaque ligne. Après la requête
principale, on en dérive des requêtes de provenance, sans rien demander au LLM :

- pour chaque SELECT de l'arbre et chaque vue lue dans son FROM ou ses jointures, une
  requête qui garde les mêmes sources, jointures et filtres et rend `document_id` et
  `page` ;
- un SELECT sans agrégat garde aussi son tri et sa limite (le « top 5 » cite ses cinq
  lignes) ; un SELECT agrégé cite toutes les lignes qui passent ses filtres ;
- `personnels` et `recherche_innovation` réunissent sur une ligne des rubriques de pages
  différentes, et leur colonne `page` n'est que la première : la page citée est celle des
  rubriques dont la requête utilise les colonnes (`INDICATORS`), lue dans `indicateurs` ;
- la vue `documents` (sans colonne `page`) cite la page 1, la couverture de la fiche ;
- seul le niveau le plus externe qui produit des sources est cité : pour « l'école qui a
  le maximum », la ligne retenue, et non toutes celles qu'a parcourues la sous-requête.
  Les branches d'un UNION sont au même niveau.

Limite connue : un SELECT agrégé (« les 3 écoles qui ont le plus de… ») cite les lignes
qui passent ses filtres, y compris celles des groupes écartés par son tri et sa limite.
Au-delà de MAX_SOURCES couples, la liste est coupée et `Sources.truncated` le signale :
le pipeline émet alors l'avertissement `sources_truncated`.

Chaque requête dérivée repasse par le validateur et le bac à sable, comme celle du LLM.
Une requête qui échoue (sous-requête corrélée sortie de son contexte, par exemple) est
ignorée ; si aucune source ne sort, le pipeline s'abstient plutôt que de répondre sans
source vérifiable.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

from nl2sql.contract import Source
from nl2sql.engine import DATABASE_MESSAGE, DatabaseUnavailableError
from nl2sql.sandbox import INFRASTRUCTURE_CODES, QueryResult, SandboxError
from nl2sql.schema import SCHEMA, SchemaCatalog
from nl2sql.validator import DIALECT, SQLRejectedError, ValidatedSQL, validate_sql

logger = logging.getLogger(__name__)

MAX_SOURCES = 20
MAX_QUERIES = 6
_DOC = "prov_document_id"
_PAGE = "prov_page"

_FACT = "prov_fait"
# Rubriques (source, code) d'où vient chaque colonne des vues à une ligne par fiche dont les
# rubriques s'étalent sur plusieurs pages. À tenir à jour avec la définition des vues (migrations) ;
# un test vérifie qu'aucune colonne ne manque.
INDICATORS: dict[str, dict[str, tuple[tuple[str, str], ...]]] = {
    "personnels": {
        "enseignants_chercheurs": (("cti", "I.18.a"),),
        "enseignants_chercheurs_etp": (("cti", "I.18.b"),),
        "enseignants_sans_recherche": (("cti", "I.17.a"),),
        "enseignants_sans_recherche_etp": (("cti", "I.17.b"),),
        "intervenants_socioeco_moins_64h": (("cti", "I.19"),),
        "intervenants_socioeco_64h_et_plus": (("cti", "I.19"),),
        "intervenants_enseignement_moins_64h": (("cti", "I.20"),),
        "intervenants_enseignement_64h_et_plus": (("cti", "I.20"),),
        "intervenants_recherche_moins_64h": (("cti", "I.21"),),
        "intervenants_recherche_64h_et_plus": (("cti", "I.21"),),
    },
    "recherche_innovation": {
        "chercheurs_permanents": (("cti", "III.1"),),
        "hdr": (("cti", "III.2"),),
        "doctorants": (("cti", "III.3"),),
        "doctorants_cotutelle": (("cti", "III.4"),),
        "theses_soutenues": (("cti", "III.5"),),
        "unites_recherche": (("cti", "III.6"),),
        "createurs_entreprise_3_ans": (("cti", "VI.2"), ("defi", "IV.3")),
        "etudiants_entrepreneurs": (("cti", "VI.4"),),
        "brevets": (("defi", "II.4"),),
        "startups": (("defi", "II.5"),),
        "heures_projet_min": (("defi", "IV.2"),),
        "ects_projet": (("defi", "IV.2"),),
    },
}

Executor = Callable[[ValidatedSQL], QueryResult]


@dataclass(frozen=True)
class DocumentInfo:
    document_id: int
    nom_ecole: str
    source: str
    campagne: int

    @property
    def title(self) -> str:
        return f"Fiche {self.source.upper()} — {self.nom_ecole} — campagne {self.campagne}"


def _aggregated(select: exp.Select) -> bool:
    if select.args.get("group") or select.args.get("having") or select.args.get("distinct"):
        return True
    return any(
        isinstance(node, exp.AggFunc) and not node.find_ancestor(exp.Window)
        for projection in select.expressions
        for node in projection.find_all(exp.AggFunc)
    )


def _indicators(select: exp.Select, view: str, alias: str) -> list[tuple[str, str]]:
    """Rubriques des colonnes de `view` que `select` utilise ; vide si la page de la vue suffit."""
    columns = INDICATORS.get(view, {})
    if any(projection.is_star for projection in select.expressions):
        used = set(columns)
    else:
        used = {column.name for column in select.find_all(exp.Column) if column.table in ("", alias)}
    return sorted({code for name in used & set(columns) for code in columns[name]})


def _fact_page(outer: exp.Select, indicators: list[tuple[str, str]]) -> exp.Select:
    """Remplace la page de la vue par celle de chaque rubrique citée (à défaut, garde la première)."""

    def fact(name: str) -> exp.Column:
        return exp.column(name, table=_FACT)

    codes = exp.or_(
        *(
            exp.and_(
                fact("source").eq(exp.Literal.string(source)),
                fact("indicateur_code").eq(exp.Literal.string(code)),
            )
            for source, code in indicators
        )
    )
    matching = exp.and_(
        fact("document_id").eq(exp.column(_DOC)), fact("valeur_num").is_(exp.null()).not_(), codes
    )
    page = exp.func("coalesce", fact("page"), exp.column(_PAGE)).as_(_PAGE)
    return outer.select(exp.column(_DOC), page, append=False).join(
        exp.table_("indicateurs", db=SCHEMA, alias=_FACT), on=matching, join_type="left"
    )


def _piece(
    select: exp.Select,
    alias: str,
    *,
    has_page: bool,
    with_: exp.With | None,
    within: exp.Select | None,
    indicators: list[tuple[str, str]],
) -> exp.Select:
    document = exp.column("document_id", table=alias).as_(_DOC)
    page = (exp.column("page", table=alias) if has_page else exp.Literal.number(1)).as_(_PAGE)
    if _aggregated(select):
        inner = exp.Select(expressions=[document, page])
        for key in ("from_", "joins", "where"):
            value = select.args.get(key)
            if value:
                inner.set(key, [item.copy() for item in value] if isinstance(value, list) else value.copy())
    else:
        inner = select.copy()
        inner.set("with_", None)
        inner.set("expressions", [*inner.expressions, document, page])
    outer = (
        exp.select(exp.column(_DOC), exp.column(_PAGE))
        .distinct()
        .from_(inner.subquery("provenance"))
        .order_by(exp.column(_DOC), exp.column(_PAGE))
    )
    if indicators:
        outer = _fact_page(outer, indicators)
    if within is not None:
        outer = outer.where(exp.In(this=exp.column(_DOC), query=within.copy().subquery()))
    if with_ is not None:
        outer.set("with_", with_.copy())
    return outer


def _depth(node: exp.Expression) -> int:
    depth, parent = 0, node.parent
    while parent is not None:
        depth += isinstance(parent, exp.Select)
        parent = parent.parent
    return depth


def provenance_queries(
    sql: str, catalog: SchemaCatalog, *, within: exp.Select | None = None
) -> list[tuple[int, str]]:
    """Requêtes de provenance dérivées de `sql` (déjà validée), avec leur profondeur dans l'arbre.

    `within` : requête des seuls documents à citer (widget filtré, F36).
    """
    try:
        tree = sqlglot.parse_one(sql, read=DIALECT)
    except SqlglotError:
        return []
    with_ = tree.args.get("with_")
    ctes = {cte.alias_or_name for cte in tree.find_all(exp.CTE)}
    facts = catalog.view("indicateurs") is not None
    queries: list[tuple[int, str]] = []
    for select in tree.find_all(exp.Select):
        from_ = select.args.get("from_")
        if from_ is None:
            continue
        sources = [from_.this, *(join.this for join in select.args.get("joins") or [])]
        for source in sources:
            if not isinstance(source, exp.Table) or (source.name in ctes and not source.db):
                continue
            view = catalog.view(source.name)
            if view is None or view.column("document_id") is None:
                continue
            indicators = _indicators(select, view.name, source.alias_or_name) if facts else []
            has_page = view.column("page") is not None
            piece = _piece(
                select,
                source.alias_or_name,
                has_page=has_page,
                with_=with_,
                within=within,
                indicators=indicators,
            )
            entry = (_depth(select), piece.sql(dialect=DIALECT))
            if entry not in queries:
                queries.append(entry)
    return sorted(queries, key=lambda item: item[0])[:MAX_QUERIES]


def _pairs(result: QueryResult) -> Iterable[tuple[int, int]]:
    for row in result.rows:
        document, page = row[0], row[1]
        if isinstance(document, int) and isinstance(page, int) and document >= 1 and page >= 1:
            yield document, page


@dataclass(frozen=True)
class Sources:
    pairs: list[tuple[int, int]]
    truncated: bool = False  # plus de MAX_SOURCES couples : seuls les premiers sont cités


def _raise_if_unavailable(error: Exception) -> None:
    """Une base injoignable est une panne à dire, pas une réponse « sans source » (abstention à tort)."""
    if isinstance(error, SandboxError) and error.code in INFRASTRUCTURE_CODES:
        logger.error("provenance impossible : %s", error.code)
        raise DatabaseUnavailableError(DATABASE_MESSAGE) from None


def find_sources(sql: str, catalog: SchemaCatalog, executor: Executor) -> list[tuple[int, int]]:
    """Couples (document, page) du niveau le plus externe qui en produit, au plus MAX_SOURCES, triés."""
    return collect_sources(sql, catalog, executor).pairs


def collect_sources(
    sql: str, catalog: SchemaCatalog, executor: Executor, *, within: exp.Select | None = None
) -> Sources:
    found: dict[int, set[tuple[int, int]]] = {}
    clipped: set[int] = set()
    for depth, query in provenance_queries(sql, catalog, within=within):
        if found and min(found) < depth:
            break  # un niveau plus externe a déjà donné ses sources
        try:
            result = executor(validate_sql(query, catalog.names, max_rows=MAX_SOURCES * 5))
        except (SQLRejectedError, SandboxError) as error:
            _raise_if_unavailable(error)
            logger.info("requête de provenance ignorée : %s", error)
            continue
        pairs = set(_pairs(result))
        if pairs:
            found.setdefault(depth, set()).update(pairs)
            if result.truncated:
                clipped.add(depth)
    if not found:
        return Sources([])
    depth = min(found)
    ordered = sorted(found[depth])
    return Sources(ordered[:MAX_SOURCES], truncated=len(ordered) > MAX_SOURCES or depth in clipped)


def describe_documents(
    ids: Iterable[int], catalog: SchemaCatalog, executor: Executor
) -> dict[int, DocumentInfo]:
    """Titre des documents cités, lu dans la vue `documents` (avec le rôle de lecture)."""
    wanted = sorted({int(document) for document in ids})
    if not wanted or catalog.view("documents") is None:
        return {}
    listing = ", ".join(str(document) for document in wanted)
    query = f"SELECT document_id, nom_ecole, source, campagne FROM documents WHERE document_id IN ({listing})"  # noqa: S608 — entiers seulement
    try:
        result = executor(validate_sql(query, catalog.names, max_rows=len(wanted)))
    except (SQLRejectedError, SandboxError) as error:
        _raise_if_unavailable(error)
        logger.warning("titres des documents illisibles : %s", error)
        return {}
    infos = {}
    for document, nom_ecole, source, campagne in result.rows:
        if isinstance(document, int):
            infos[document] = DocumentInfo(document, str(nom_ecole), str(source), int(campagne))
    return infos


@dataclass(frozen=True)
class Cited:
    """Sources d'un résultat, prêtes pour le contrat, et documents dont elles viennent."""

    sources: list[Source] = field(default_factory=list)
    documents: list[DocumentInfo] = field(default_factory=list)
    truncated: bool = False


def cite(sql: str, catalog: SchemaCatalog, executor: Executor, *, within: exp.Select | None = None) -> Cited:
    """Pages des fiches d'où viennent les lignes de `sql` (F28), avec le titre de chaque document."""
    found = collect_sources(sql, catalog, executor, within=within)
    infos = describe_documents((document for document, _ in found.pairs), catalog, executor)
    sources = [
        Source(document_id=document, title=infos[document].title, page=page)
        for document, page in found.pairs
        if document in infos
    ]
    return Cited(sources, list(infos.values()), truncated=found.truncated)
