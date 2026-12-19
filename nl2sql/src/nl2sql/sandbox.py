"""Exécution en bac à sable du SQL validé (SPEC F17, NF7 ; menaces T3 à T6).

Seconde ligne de défense : la connexion se fait avec le rôle `nl2sql_reader`
(migrations 0003 et 0004), qui ne lit que les vues `analytics` et dont les
transactions sont en lecture seule avec un délai de 5 s. Un rôle ordinaire peut
lever ses propres réglages : chaque exécution les réimpose donc localement, et
ajoute ses propres garanties :

- requête refusée si elle ne porte pas le sceau de `validate_sql` (texte modifié
  depuis la validation, ou objet fabriqué ailleurs) ;
- session refusée si elle n'est pas, à tous égards, celle du rôle `nl2sql_reader`
  (utilisateur courant et de session, sans privilège de superutilisateur) ;
- transaction `READ ONLY` ; délais, mémoire, `search_path`, chaînes standard et
  encodage fixés pour la transaction ;
- requête enveloppée dans `SELECT r.* FROM (<requête>) AS r … LIMIT n` : au plus
  `max_rows + 1` lignes (la dernière signale la troncature) et `MAX_ROW_BYTES`
  octets par ligne, vérifiés par PostgreSQL avant l'envoi, sans se fier au
  validateur. L'enveloppe suppose une requête bien formée, ce que garantissent la
  régénération par sqlglot et le sceau ; un texte malformé pourrait en sortir ;
- envoi par le protocole étendu, qui n'accepte qu'une instruction ;
- messages d'erreur transmis seulement quand ils ne citent pas de données (classes
  SQLSTATE de syntaxe, de droits, de délai) ; sinon un message générique ;
- transaction toujours annulée, connexion toujours fermée.
"""

from __future__ import annotations

import math
import os
import threading
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Any

import psycopg
from psycopg import errors

from nl2sql.validator import ValidatedSQL

READER_URL_ENV = "NL2SQL_DATABASE_URL"
READER_ROLE = "nl2sql_reader"
TIMEOUT_MS = 5000
# Le rôle admet 10 connexions : 8 requêtes à la fois par processus, le reste attend son tour et
# laisse de quoi relire le catalogue. Une question passe l'essentiel de son temps chez le modèle.
MAX_CONNECTIONS = 8
SLOT_WAIT_S = 5.0  # comme une requête : l'attente compte dans le délai d'une question ou d'un widget
_slots = threading.BoundedSemaphore(MAX_CONNECTIONS)
MAX_ROW_BYTES = 64 * 1024  # par ligne, en texte ; au plus ~64 Mio pour 1001 lignes
_OVERSIZE_MARK = "nl2sql_ligne_trop_volumineuse"

# SQL standard n'a pas de fonction pour lever une erreur : la conversion en entier d'un
# texte marqué échoue, et seulement pour une ligne trop grosse (CASE est évalué à la
# demande, et l'expression dépend de la ligne, donc n'est pas pré-calculée). `r.*` désigne
# la ligne entière même si la requête a une colonne nommée comme l'alias. Le retour à la
# ligne avant « ) » neutralise un commentaire `--` final.
_ENVELOPE = (
    "SELECT r.* FROM ({sql}\n) AS r WHERE CASE WHEN octet_length(r.*::text) > {max_bytes} "
    "THEN ('nl2sql_ligne_trop_volumineuse:' || octet_length(r.*::text))::int IS NULL "
    "ELSE true END LIMIT {limit}"
)

# Réglages du rôle (migration 0003) réimposés pour la transaction ; temp_file_limit, réservé
# aux superutilisateurs, ne peut pas être levé par le rôle lui-même.
_SETTINGS = {
    "lock_timeout": "1s",
    "idle_in_transaction_session_timeout": "10s",
    "work_mem": "16MB",
    "search_path": "analytics",
    # Sans elles, sqlglot et PostgreSQL ne liraient pas les chaînes de la même façon.
    "standard_conforming_strings": "on",
    "backslash_quote": "safe_encoding",
}
_SESSION_CHECK = (
    "SELECT current_user, session_user, current_setting('is_superuser'), "
    "current_setting('client_encoding'), current_setting('server_encoding')"
)

# Classes SQLSTATE dont le message ne cite que la requête (identifiants, types) ou l'état de
# la transaction, jamais une valeur lue : 42 syntaxe et droits, 25 transaction, 57 délai,
# 54 limites. Les autres (22 conversion des données…) peuvent citer une valeur.
_SAFE_SQLSTATE_CLASSES = ("42", "25", "57", "54")
# Messages fixes, sans donnée, pour les autres SQLSTATE fréquents (auto-correction).
_GENERIC_MESSAGES = {
    "22P02": "conversion impossible d'une valeur : vérifier les types et les conversions",
    "22012": "division par zéro : protéger le dénominateur (NULLIF(x, 0))",
    "22003": "valeur hors des limites du type numérique",
    "22007": "date ou heure mal formée : vérifier le format",
    "22008": "date ou heure hors limites",
    "21000": "une sous-requête renvoie plusieurs lignes là où une seule est attendue",
}
MAX_EXACT_DIGITS = 15  # au-delà, un nombre est rendu en texte (JSON et float n'en gardent pas plus)


# Erreurs d'infrastructure : ni le modèle ni l'auteur de la requête n'y peuvent rien.
INFRASTRUCTURE_CODES = frozenset(
    {"connexion_impossible", "role_incorrect", "encodage_incorrect", "requete_non_validee"}
)


class SandboxError(RuntimeError):
    """Échec d'exécution. `code` est stable ; `detail` sert à l'auto-correction et ne cite aucune donnée.

    `sqlstate` permet de journaliser l'erreur PostgreSQL sans son message, qui n'est
    jamais conservé (pas de `__cause__`) : il pourrait citer une valeur lue.
    """

    def __init__(self, code: str, detail: str, sqlstate: str | None = None) -> None:
        super().__init__(f"{code} : {detail}")
        self.code = code
        self.detail = detail
        self.sqlstate = sqlstate


@dataclass(frozen=True)
class QueryResult:
    columns: list[str]
    rows: list[list[Any]]
    truncated: bool

    @property
    def row_count(self) -> int:
        return len(self.rows)


def reader_url(url: str | None = None) -> str:
    raw = url or os.environ.get(READER_URL_ENV)
    if not raw:
        msg = f"{READER_URL_ENV} n'est pas définie (connexion du rôle nl2sql_reader)"
        raise RuntimeError(msg)
    return raw.replace("postgresql+psycopg://", "postgresql://", 1)


def envelope(sql: str, max_rows: int) -> str:
    """Requête réellement envoyée : plafonds de lignes et de taille appliqués par le serveur."""
    return _ENVELOPE.format(sql=sql, max_bytes=MAX_ROW_BYTES, limit=max_rows + 1)


def _plain(value: Any) -> Any:
    """Valeurs sérialisables en JSON (contrat de réponse)."""
    if isinstance(value, Decimal):
        if not value.is_finite():
            return str(value)  # « Infinity », « NaN » : pas d'équivalent JSON
        if abs(value) >= Decimal(10) ** MAX_EXACT_DIGITS:
            return str(value)  # un int géant ferait échouer json.dumps, un float deviendrait inf
        return int(value) if value == value.to_integral_value() else float(value)
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, datetime | date):
        return value.isoformat()
    return value


_ERRORS: tuple[tuple[type[Exception], str], ...] = (
    (errors.QueryCanceled, "delai_depasse"),
    (errors.ReadOnlySqlTransaction, "ecriture_refusee"),
    (errors.InsufficientPrivilege, "droits_insuffisants"),
    (errors.UndefinedTable, "table_inconnue"),
    (errors.UndefinedColumn, "colonne_inconnue"),
    (errors.UndefinedFunction, "fonction_inconnue"),
    (errors.SyntaxError, "syntaxe"),
    (errors.ProgramLimitExceeded, "resultat_trop_volumineux"),
    (errors.OutOfMemory, "resultat_trop_volumineux"),
    (errors.DataError, "erreur_donnees"),
)


def _sandbox_error(error: psycopg.Error) -> SandboxError:
    message = error.diag.message_primary or ""
    sqlstate = error.sqlstate or "inconnu"
    if _OVERSIZE_MARK in message:
        detail = f"une ligne du résultat dépasse {MAX_ROW_BYTES} octets"
        return SandboxError("resultat_trop_volumineux", detail, sqlstate)
    code = next((c for kind, c in _ERRORS if isinstance(error, kind)), "erreur_execution")
    if message and sqlstate.startswith(_SAFE_SQLSTATE_CLASSES):
        return SandboxError(code, message, sqlstate)
    # Le message pourrait citer une valeur lue (« invalid input syntax for type integer: "…" »).
    generic = _GENERIC_MESSAGES.get(sqlstate, "erreur PostgreSQL pendant l'exécution")
    return SandboxError(code, f"{generic} (SQLSTATE {sqlstate})", sqlstate)


def _prepare_session(cur: psycopg.Cursor[Any], timeout_ms: int) -> None:
    cur.execute(_SESSION_CHECK)
    session = cur.fetchone()
    if session is None or session[:3] != (READER_ROLE, READER_ROLE, "off"):
        # Une URL mal configurée (compte propriétaire, `options=-c role=…`) ne doit pas lever
        # la seconde défense.
        raise SandboxError("role_incorrect", f"connexion attendue avec le seul rôle {READER_ROLE}")
    if session[3] != "UTF8" or session[4] != "UTF8":
        raise SandboxError("encodage_incorrect", "client et serveur doivent être en UTF8")
    cur.execute("SELECT set_config('statement_timeout', %s, true)", (f"{timeout_ms}ms",))
    for name, value in _SETTINGS.items():
        cur.execute("SELECT set_config(%s, %s, true)", (name, value))


def execute(query: ValidatedSQL, *, url: str | None = None, timeout_ms: int = TIMEOUT_MS) -> QueryResult:
    """Exécute une requête validée (scellée par `validate_sql`) avec le rôle `nl2sql_reader`."""
    if not query.is_authentic():
        raise SandboxError("requete_non_validee", "seule une requête produite par validate_sql s'exécute")
    if not 0 < timeout_ms <= TIMEOUT_MS:
        msg = f"timeout_ms doit être compris entre 1 et {TIMEOUT_MS}"
        raise ValueError(msg)
    if not _slots.acquire(timeout=SLOT_WAIT_S):
        raise SandboxError("connexion_impossible", "toutes les connexions du rôle de lecture sont occupées")
    try:
        return _execute(query, url, timeout_ms)
    finally:
        _slots.release()


def _execute(query: ValidatedSQL, url: str | None, timeout_ms: int) -> QueryResult:
    try:
        conn = psycopg.connect(reader_url(url), autocommit=False, connect_timeout=5, client_encoding="UTF8")
    except psycopg.Error:
        # Le message de libpq peut citer l'URL (hôte, utilisateur, voire un fragment du mot
        # de passe si elle est mal formée) : rien n'en est repris.
        raise SandboxError(
            "connexion_impossible", f"connexion au rôle de lecture impossible (vérifier {READER_URL_ENV})"
        ) from None
    try:
        conn.read_only = True
        with conn.cursor() as cur:
            _prepare_session(cur, timeout_ms)
            # Le format binaire impose le protocole étendu, qui n'accepte qu'une instruction ;
            # en protocole simple, « SELECT 1; DELETE … » serait exécuté en entier.
            cur.execute(envelope(query.sql, query.max_rows).encode(), binary=True, prepare=False)
            columns = [c.name for c in cur.description or []]
            fetched = cur.fetchall()
    except psycopg.Error as error:
        raise _sandbox_error(error) from None
    finally:
        try:
            conn.rollback()
        except psycopg.Error:
            pass  # connexion perdue : l'erreur d'origine prime, la fermeture suit
        finally:
            conn.close()
    rows = [[_plain(v) for v in row] for row in fetched[: query.max_rows]]
    return QueryResult(columns=columns, rows=rows, truncated=len(fetched) > query.max_rows)
