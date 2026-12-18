"""Validation statique du SQL proposé par le LLM (SPEC F16, menaces T3 à T5).

Première ligne de défense ; la seconde est le rôle `nl2sql_reader` (voir
`sandbox.py`) : un prompt n'est pas une garantie, et ce validateur non plus.

Règles, appliquées sur l'arbre syntaxique sqlglot (dialecte postgres) :

1. une seule instruction, de racine SELECT ou ensembliste (UNION, INTERSECT, EXCEPT) ;
2. aucun nœud d'écriture, de définition ou de commande (INSERT, UPDATE, DELETE,
   COPY, SET, DO, EXPLAIN…), ni `SELECT … INTO`, ni verrou (`FOR UPDATE`) ;
3. pas de `WITH RECURSIVE` ;
4. tables : uniquement les vues autorisées du schéma `analytics`, ou une CTE
   visible dans la portée où elle est citée (une table non qualifiée hors liste
   serait résolue dans `pg_catalog`) ; aucune fonction dans le FROM ;
5. fonctions : liste blanche stricte (classes sqlglot connues, et noms pour les
   fonctions que sqlglot ne connaît pas) ; liste noire (fonctions système,
   séquences, fichiers, réseau, valeurs géantes) vérifiée sur le nom réellement
   émis, pour journaliser les tentatives ; pas d'appel qualifié ni d'`OPERATOR()` ;
6. types : conversions vers des types simples seulement (pas de `regclass`, `xml`,
   `jsonb`…), tailles bornées (`CHAR(10485760)` fabriquerait une valeur géante) ;
7. complexité bornée : au plus `MAX_SCOPES` portées (requête, CTE, sous-requêtes)
   et `MAX_GROWTH_OPERANDS` opérandes de concaténation (`||`, `concat`, `ARRAY[…]`).
   Sans cela, une chaîne de CTE `v || v` double la valeur à chaque niveau, et
   PostgreSQL, qui intègre les CTE, double aussi l'expression à planifier : mesuré
   à 3,75 s pour 20 niveaux et 44 s, non interruptibles, pour 23 ;
8. `LIMIT` : ajouté si absent, ramené au plafond s'il le dépasse. La requête
   demande une ligne de plus que le plafond pour que l'exécution sache si le
   résultat a été tronqué.

Le SQL renvoyé est régénéré depuis l'arbre validé (sans commentaires), puis
analysé et vérifié une seconde fois : c'est lui, et non le texte d'origine, qui
est exécuté.
"""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets
from collections.abc import Iterable
from dataclasses import dataclass, field

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError
from sqlglot.optimizer.normalize_identifiers import normalize_identifiers
from sqlglot.optimizer.scope import traverse_scope

DIALECT = "postgres"
ANALYTICS_SCHEMA = "analytics"
DEFAULT_MAX_ROWS = 1000
MAX_SQL_LENGTH = 20_000
MAX_TYPE_PARAMETER = 1000  # précision maximale d'un numeric PostgreSQL
MAX_SCOPES = 8  # les 19 questions de référence en utilisent 3 au plus
MAX_GROWTH_OPERANDS = 16  # croissance d'une valeur bornée à 2^8 par imbrication


_ANSI = re.compile(r"\x1b\[[0-9;]*m")  # sqlglot souligne ses erreurs pour un terminal


class SQLRejectedError(ValueError):
    """Requête refusée. `code` est stable (journal des refus) ; `detail` s'adresse au LLM."""

    def __init__(self, code: str, detail: str) -> None:
        super().__init__(f"{code} : {detail}")
        self.code = code
        self.detail = detail


# Sceau des requêtes validées : le bac à sable refuse toute ValidatedSQL que ce module n'a
# pas produite, ou dont le texte a été modifié depuis (dataclasses.replace compris). La clé
# change à chaque démarrage : un sceau ne sert que dans le processus qui l'a émis.
_SEAL_KEY = secrets.token_bytes(32)


def _seal(sql: str, tables: tuple[str, ...], max_rows: int) -> bytes:
    message = repr((sql, tables, max_rows)).encode()
    return hmac.new(_SEAL_KEY, message, hashlib.sha256).digest()


@dataclass(frozen=True)
class ValidatedSQL:
    sql: str
    tables: tuple[str, ...]
    max_rows: int
    limit_added: bool
    seal: bytes = field(default=b"", repr=False, compare=False)

    def is_authentic(self) -> bool:
        return hmac.compare_digest(self.seal, _seal(self.sql, self.tables, self.max_rows))


def _issue(sql: str, tables: tuple[str, ...], max_rows: int, *, limit_added: bool) -> ValidatedSQL:
    """Seul point d'émission d'une requête scellée (et, dans les tests, du contournement voulu)."""
    seal = _seal(sql, tables, max_rows)
    return ValidatedSQL(sql=sql, tables=tables, max_rows=max_rows, limit_added=limit_added, seal=seal)


def _classes(*names: str) -> tuple[type[exp.Expression], ...]:
    """Classes sqlglot nommées ; une classe absente (sqlglot renommé) fait échouer l'import."""
    classes = tuple(getattr(exp, name, None) for name in names)
    missing = [n for n, c in zip(names, classes, strict=True) if not isinstance(c, type)]
    if missing:
        msg = f"classes sqlglot introuvables : {missing} (version de sqlglot à vérifier)"
        raise ImportError(msg)
    return tuple(c for c in classes if isinstance(c, type) and issubclass(c, exp.Expression))


FORBIDDEN_NODES = _classes(
    "Insert", "Update", "Delete", "Merge", "Create", "Drop", "Alter", "AlterColumn",
    "TruncateTable", "Copy", "Command", "Set", "SetItem", "Into", "Lock", "Grant", "Revoke",
    "Transaction", "Commit", "Rollback", "LoadData", "Use", "Pragma", "Describe", "Kill", "Cache",
    "Uncache", "Refresh", "Comment", "Analyze", "Execute", "Declare", "Return",
    # OPERATOR(schéma.op) : sqlglot en garde le texte brut, qu'il ne vérifie pas.
    "Operator",
    # Conversions vers regclass, oid, regproc… : énumération du catalogue.
    "ObjectIdentifier",
)  # fmt: skip
ALLOWED_ROOTS = _classes("Select", "SetOperation")
# Fonctions connues de sqlglot (nœuds typés) admises : agrégats, fenêtres, calcul, texte
# et dates usuels, et les nœuds syntaxiques que sqlglot range parmi les fonctions (AND,
# CASE, CAST, EXISTS, ARRAY[…]). Tout le reste est refusé : liste blanche, échec fermé.
# Exclues volontairement : replace et regexp_replace (croissance exponentielle par
# imbrication), unnest, md5, json, xml, et toute fonction d'information système.
ALLOWED_TYPED_FUNCTIONS = _classes(
    "And", "Or", "Case", "If", "Cast", "Exists", "Array", "Coalesce", "Nullif", "Greatest", "Least",
    "Count", "Sum", "Avg", "Min", "Max", "Stddev", "StddevPop", "StddevSamp", "Variance", "VariancePop",
    "Corr", "CovarPop", "CovarSamp", "PercentileCont", "PercentileDisc", "Mode", "GroupConcat",
    "ArrayAgg", "LogicalAnd", "LogicalOr",
    "RowNumber", "Rank", "DenseRank", "Ntile", "Lag", "Lead", "FirstValue", "LastValue", "NthValue",
    "PercentRank", "CumeDist",
    "Abs", "Ceil", "Floor", "Round", "Trunc", "Sign", "Sqrt", "Pow", "Exp", "Ln", "Log",
    "Lower", "Upper", "Initcap", "Length", "Substring", "Trim", "Left", "Right", "Concat", "ConcatWs",
    "StrPosition", "SplitPart", "Translate", "RegexpLike", "RegexpILike", "ArraySize",
    "CurrentDate", "CurrentTimestamp", "Extract", "TimestampTrunc", "DateTrunc", "TimeToStr",
    "StrToDate", "DateFromParts",
    # Noms de ALLOWED_ANONYMOUS_FUNCTIONS que sqlglot type (test dédié), et usages courants.
    "ToNumber", "ArrayToString", "StringToArray", "WidthBucket", "StrToTime", "UnixToTime",
    "CurrentTime", "Localtimestamp", "Collate", "Grouping", "ArrayContainsAll", "ArrayOverlaps",
)  # fmt: skip

# Fonctions inconnues de sqlglot (nœuds `Anonymous`) qu'une requête analytique peut utiliser.
ALLOWED_ANONYMOUS_FUNCTIONS = frozenset(
    {
        "age", "array_length", "array_to_string", "btrim", "cardinality", "date_part", "date_trunc",
        "dense_rank", "div", "first_value", "lag", "last_value", "lead", "least", "ltrim", "mod",
        "nth_value", "percentile_cont", "percentile_disc", "rank", "regexp_match",
        "regexp_split_to_array", "round", "row_number", "rtrim", "split_part", "stddev_pop",
        "stddev_samp", "string_to_array", "strpos", "to_char", "to_date", "to_number", "translate",
        "var_pop", "var_samp", "width_bucket",
    }
)  # fmt: skip
# Préfixes et noms refusés explicitement, journalisés comme tentatives (code `fonction_interdite`).
FORBIDDEN_FUNCTION_PREFIXES = (
    "pg_", "lo_", "dblink", "txid_", "query_to_xml", "table_to_xml", "cursor_to_xml",
)  # fmt: skip
FORBIDDEN_FUNCTIONS = frozenset(
    {
        "current_setting", "set_config", "nextval", "setval", "currval", "lastval", "generate_series",
        "repeat", "version", "inet_server_addr", "inet_client_addr", "has_table_privilege",
        "has_schema_privilege", "has_database_privilege", "obj_description", "col_description",
        "current_database", "current_user", "session_user", "current_schemas", "current_schema",
        # Fabriquent une valeur géante à partir d'une simple taille ou par imbrication (T4).
        "pad", "lpad", "rpad", "format", "replace", "regexp_replace",
    }
)  # fmt: skip
# Types admis comme cible d'une conversion (DataType.Type de sqlglot).
ALLOWED_TYPES = frozenset(
    {
        "INT", "BIGINT", "SMALLINT", "DECIMAL", "DOUBLE", "FLOAT", "TEXT", "VARCHAR", "CHAR", "BOOLEAN",
        "DATE", "TIME", "TIMESTAMP", "TIMESTAMPTZ", "INTERVAL", "ARRAY",
    }
)  # fmt: skip
_FIRST_WORD = re.compile(r"[a-z_][a-z0-9_$]*")


def _table_name(table: exp.Table) -> str:
    return table.name  # déjà normalisé par _parse


def _function_names(func: exp.Func) -> set[str]:
    """Nom sqlglot et nom réellement émis en SQL (CurrentVersion s'écrit VERSION())."""
    if isinstance(func, exp.Anonymous):
        return {func.name.lower()}
    names = {func.sql_name().lower()}
    emitted = _FIRST_WORD.match(func.sql(dialect=DIALECT, comments=False).lower())
    if emitted:
        names.add(emitted.group())
    return names


def _forbidden(names: set[str]) -> bool:
    return any(n in FORBIDDEN_FUNCTIONS or n.startswith(FORBIDDEN_FUNCTION_PREFIXES) for n in names)


def _check_functions(tree: exp.Expression) -> None:
    for func in tree.find_all(exp.Func):
        if isinstance(func.parent, exp.Dot):
            raise SQLRejectedError("fonction_qualifiee", "appeler les fonctions sans préfixe de schéma")
        if isinstance(func, ALLOWED_TYPED_FUNCTIONS):
            continue  # classes connues : leur texte émis peut commencer par un nom de colonne
        names = _function_names(func)
        label = min(names)
        if _forbidden(names):
            raise SQLRejectedError("fonction_interdite", f"la fonction {label}() est interdite")
        if not isinstance(func, exp.Anonymous) or label not in ALLOWED_ANONYMOUS_FUNCTIONS:
            raise SQLRejectedError(
                "fonction_non_autorisee",
                f"la fonction {label}() n'est pas autorisée ; utiliser une fonction SQL standard",
            )


def _check_types(tree: exp.Expression) -> None:
    for datatype in tree.find_all(exp.DataType):
        name = datatype.this.name if isinstance(datatype.this, exp.DataType.Type) else str(datatype.this)
        if name not in ALLOWED_TYPES:
            raise SQLRejectedError("type_interdit", f"conversion vers {datatype.sql(DIALECT)} interdite")
        for param in datatype.expressions:
            if isinstance(param, exp.DataType):
                continue  # type des éléments d'un tableau, vérifié pour lui-même
            value = param.this if isinstance(param, exp.DataTypeParam) else param
            if not (
                isinstance(value, exp.Literal) and value.is_int and int(value.this) <= MAX_TYPE_PARAMETER
            ):
                raise SQLRejectedError(
                    "type_interdit", f"taille de type hors limite ({datatype.sql(DIALECT)})"
                )


def _check_tables(tree: exp.Expression, allowed: frozenset[str]) -> tuple[str, ...]:
    try:
        scopes = traverse_scope(tree)
    except SqlglotError as error:
        detail = f"structure de requête non analysable ({error})"
        raise SQLRejectedError("analyse_impossible", detail) from error
    if len(scopes) > MAX_SCOPES:
        raise SQLRejectedError(
            "requete_trop_complexe", f"plus de {MAX_SCOPES} sous-requêtes ou CTE : simplifier la requête"
        )
    seen: set[int] = set()
    used: set[str] = set()
    for scope in scopes:
        for table in scope.tables:
            seen.add(id(table))
            if not isinstance(table.this, exp.Identifier):
                raise SQLRejectedError("fonction_table", "aucune fonction n'est autorisée dans le FROM")
            name = _table_name(table)
            if table.catalog or (table.db and table.db.lower() != ANALYTICS_SCHEMA):
                raise SQLRejectedError(
                    "schema_interdit",
                    f"seul le schéma {ANALYTICS_SCHEMA} est accessible ({table.sql(DIALECT)})",
                )
            if not table.db and name in scope.cte_sources:
                continue
            if name not in allowed:
                raise SQLRejectedError(
                    "table_inconnue", f"{name} n'est pas une vue du schéma {ANALYTICS_SCHEMA}"
                )
            used.add(name)
    if any(id(table) not in seen for table in tree.find_all(exp.Table)):
        raise SQLRejectedError("table_hors_portee", "référence de table hors d'une clause FROM ou JOIN")
    return tuple(sorted(used))


def _check_complexity(tree: exp.Expression) -> None:
    operands = 0
    for node in tree.find_all(exp.DPipe, exp.Concat, exp.ConcatWs, exp.Array):
        operands += 2 if isinstance(node, exp.DPipe) else len(node.expressions)
    if operands > MAX_GROWTH_OPERANDS:
        raise SQLRejectedError(
            "requete_trop_complexe", f"plus de {MAX_GROWTH_OPERANDS} opérandes de concaténation"
        )


def _check(tree: exp.Expression | None, allowed: frozenset[str]) -> tuple[str, ...]:
    if tree is None or not isinstance(tree, ALLOWED_ROOTS):
        raise SQLRejectedError("racine_non_select", "seule une requête SELECT (ou WITH … SELECT) est admise")
    forbidden = tree.find(*FORBIDDEN_NODES)
    if forbidden is not None:
        raise SQLRejectedError("instruction_interdite", f"élément interdit : {type(forbidden).__name__}")
    if any(with_.args.get("recursive") for with_ in tree.find_all(exp.With)):
        raise SQLRejectedError("cte_recursive", "WITH RECURSIVE est interdit")
    _check_functions(tree)
    _check_types(tree)
    _check_complexity(tree)
    return _check_tables(tree, allowed)


def parse_query(sql: str) -> exp.Expression:
    """Arbre d'une requête unique, identifiants en minuscules ; ne dit rien de sa sûreté."""
    try:
        statements = [s for s in sqlglot.parse(sql, read=DIALECT) if s is not None]
    except SqlglotError as error:
        raise SQLRejectedError("syntaxe", f"SQL invalide : {_ANSI.sub('', str(error))}") from error
    if not statements:
        raise SQLRejectedError("requete_vide", "aucune instruction SQL")
    if len(statements) != 1:
        raise SQLRejectedError("plusieurs_instructions", "une seule instruction est acceptée")
    # Comme PostgreSQL : identifiants non entre guillemets en minuscules.
    normalized = normalize_identifiers(statements[0], dialect=DIALECT)
    if not isinstance(normalized, exp.Expression):
        raise SQLRejectedError("analyse_impossible", "normalisation des identifiants impossible")
    return normalized


def _apply_limit(tree: exp.Expression, max_rows: int) -> tuple[exp.Expression, bool]:
    if not isinstance(tree, exp.Query):  # exclu par _check ; garde pour le typage
        raise SQLRejectedError("racine_non_select", "seule une requête SELECT est acceptée")
    current = _limit_value(tree)
    if current is not None and current <= max_rows:
        return tree, False
    return tree.limit(max_rows + 1, copy=False), True


def _limit_value(tree: exp.Expression) -> int | None:
    limit = tree.args.get("limit")
    if isinstance(limit, exp.Limit):
        value = limit.expression
        if isinstance(value, exp.Literal) and value.is_int:
            return int(value.this)
    return None


def validate_sql(
    sql: str, allowed_tables: Iterable[str], *, max_rows: int = DEFAULT_MAX_ROWS
) -> ValidatedSQL:
    """Valide `sql` et renvoie la requête à exécuter, ou lève `SQLRejectedError`."""
    if not 0 < max_rows <= DEFAULT_MAX_ROWS:
        msg = f"max_rows doit être compris entre 1 et {DEFAULT_MAX_ROWS} (NF7)"
        raise ValueError(msg)
    if len(sql) > MAX_SQL_LENGTH:
        raise SQLRejectedError("requete_trop_longue", f"plus de {MAX_SQL_LENGTH} caractères")
    try:
        return _validate(sql, frozenset(allowed_tables), max_rows)
    except RecursionError as error:  # sqlglot est récursif : imbrication extrême
        raise SQLRejectedError("analyse_impossible", "requête trop imbriquée") from error


def _validate(sql: str, allowed: frozenset[str], max_rows: int) -> ValidatedSQL:
    tree = parse_query(sql)
    tables = _check(tree, allowed)
    tree, limit_added = _apply_limit(tree, max_rows)
    safe_sql = tree.sql(dialect=DIALECT, comments=False)
    # Seconde passe sur le texte régénéré : aucun écart entre ce qui est vérifié et ce qui est exécuté.
    reparsed = parse_query(safe_sql)
    limit = _limit_value(reparsed)
    if _check(reparsed, allowed) != tables or limit is None or limit > max_rows + 1:
        raise SQLRejectedError("analyse_impossible", "la requête régénérée diffère de la requête validée")
    return _issue(safe_sql, tables, max_rows, limit_added=limit_added)
