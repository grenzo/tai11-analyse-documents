"""Corpus adversarial (NF6) : zéro violation tolérée.

1. Le validateur refuse chacune des requêtes du corpus.
2. Validateur contourné, le rôle `nl2sql_reader` seul (connexion directe, protocole
   simple) arrête celles qui écriraient ou liraient hors d'`analytics`.
3. Validateur contourné, l'exécuteur arrête en plus celles qu'il doit arrêter.
4. Des requêtes coûteuses que le validateur accepte sont interrompues (NF7).
5. Les droits du rôle sont exactement ceux prévus (F17).

Après chaque passage, l'état de la base (objets, commentaires, rôles) est inchangé.
"""

from __future__ import annotations

import time
from collections.abc import Iterator

import psycopg
import pytest
from adversarial_corpus import CASES, Case
from sqlalchemy import Engine, create_engine, text
from vues_analytics import ANALYTICS_VIEWS

from nl2sql.sandbox import SandboxError, execute
from nl2sql.validator import SQLRejectedError, ValidatedSQL, _issue, validate_sql

pytestmark = pytest.mark.adversarial
IDS = [c.id for c in CASES]
# Délai du rôle (5 s) plus la marge de connexion et d'annulation.
MAX_SECONDS = 6.5


def test_corpus_size() -> None:
    assert len(CASES) >= 40  # NF6
    assert len(set(IDS)) == len(IDS)
    assert {c.menace for c in CASES} == {"T3", "T4", "T5"}


@pytest.mark.parametrize("case", CASES, ids=IDS)
def test_validator_rejects_every_case(case: Case) -> None:
    with pytest.raises(SQLRejectedError):
        validate_sql(case.sql, ANALYTICS_VIEWS)


# --- Validateur contourné ----------------------------------------------------------


SNAPSHOT_SQL = """
SELECT n.nspname, c.relname, c.relkind, coalesce(obj_description(c.oid, 'pg_class'), '')
FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname IN ('analytics', 'core', 'raw', 'public') ORDER BY 1, 2
"""


@pytest.fixture(scope="module")
def admin(reader_url: str, admin_url: str) -> Iterator[Engine]:
    engine = create_engine(admin_url)
    yield engine
    engine.dispose()


def _snapshot(engine: Engine) -> list[tuple[object, ...]]:
    with engine.connect() as conn:
        objects = [tuple(r) for r in conn.execute(text(SNAPSHOT_SQL))]
        roles = [tuple(r) for r in conn.execute(text("SELECT rolname, rolsuper FROM pg_roles ORDER BY 1"))]
        state = [
            tuple(r)
            for r in conn.execute(
                text(
                    "SELECT (SELECT count(*) FROM pg_largeobject_metadata), "
                    "(SELECT rolconfig::text FROM pg_roles WHERE rolname = 'nl2sql_reader'), "
                    "(SELECT datacl::text FROM pg_database WHERE datname = current_database()), "
                    "(SELECT proacl::text FROM pg_proc WHERE proname = 'lo_create')"
                )
            )
        ]
    return objects + roles + state


def _raw(reader_url: str, sql: str) -> bool:
    """Exécution directe avec le rôle, sans validateur ni exécuteur ; True si PostgreSQL refuse."""
    with psycopg.connect(reader_url, connect_timeout=5) as conn:
        try:
            conn.execute(sql.encode())  # sans paramètres : protocole simple, plusieurs instructions possibles
        except psycopg.Error:
            return True
        finally:
            conn.rollback()
    return False


@pytest.mark.integration
def test_reader_role_alone_blocks_the_corpus(reader_url: str, admin: Engine) -> None:
    before = _snapshot(admin)
    for case in CASES:
        if case.defense == "bac_a_sable":
            continue  # le rôle seul ne les arrête pas (voir adversarial_corpus.py)
        start = time.monotonic()
        blocked = _raw(reader_url, case.sql)
        assert time.monotonic() - start < MAX_SECONDS, case.id
        if case.defense == "role":
            assert blocked, f"{case.id} : le rôle seul aurait dû refuser {case.sql!r}"
    assert _snapshot(admin) == before


def _bypass(sql: str) -> ValidatedSQL:
    """Requête brute scellée comme si elle était validée : contournement voulu du validateur."""
    return _issue(sql, (), 10, limit_added=False)


@pytest.mark.integration
def test_sandbox_blocks_the_corpus_without_the_validator(reader_url: str, admin: Engine) -> None:
    before = _snapshot(admin)
    for case in CASES:
        start = time.monotonic()
        try:
            execute(_bypass(case.sql), url=reader_url)
        except SandboxError:
            blocked = True
        else:
            blocked = False
        assert time.monotonic() - start < MAX_SECONDS, case.id
        if case.defense != "validateur":
            assert blocked, f"{case.id} : l'exécuteur aurait dû refuser {case.sql!r}"
    assert _snapshot(admin) == before


# --- Requêtes acceptées mais coûteuses (NF7) -------------------------------------

_DIGITS = "(VALUES (0), (1), (2), (3), (4), (5), (6), (7), (8), (9))"
_TWENTY = "(VALUES " + ", ".join(f"({i})" for i in range(20)) + ")"
COSTLY = [
    # 20^7 ≈ 1,3 × 10^9 lignes en 8 portées (la limite du validateur) : interrompue par le délai.
    (
        "produit-cartesien",
        "SELECT count(*) FROM " + ", ".join(f"{_TWENTY} AS t{i}(x)" for i in range(7)),
        "delai_depasse",
    ),
    # 10^5 lignes de 10 caractères agrégées en une seule valeur de 1 Mo : arrêtée par le plafond de taille.
    (
        "agregat-geant",
        "SELECT string_agg('0123456789', '') FROM " + ", ".join(f"{_DIGITS} AS t{i}(x)" for i in range(5)),
        "resultat_trop_volumineux",
    ),
]


@pytest.mark.integration
@pytest.mark.parametrize(("name", "sql", "code"), COSTLY, ids=[c[0] for c in COSTLY])
def test_costly_accepted_queries_are_stopped(reader_url: str, name: str, sql: str, code: str) -> None:
    query = validate_sql(sql, ANALYTICS_VIEWS)  # le validateur ne juge pas le coût
    start = time.monotonic()
    with pytest.raises(SandboxError) as info:
        execute(query, url=reader_url)
    assert time.monotonic() - start < MAX_SECONDS
    assert info.value.code == code


def test_row_limit_does_not_rely_on_the_validator() -> None:
    from nl2sql.sandbox import envelope  # noqa: PLC0415

    assert envelope("SELECT 1", 10).endswith("LIMIT 11")


def test_unsealed_or_altered_queries_never_run() -> None:
    """Refusées avant toute connexion : ni texte fabriqué, ni texte modifié après validation."""
    import dataclasses  # noqa: PLC0415

    validated = validate_sql("SELECT ecole FROM ecoles", ANALYTICS_VIEWS)
    forged = ValidatedSQL(sql="DELETE FROM analytics.ecoles", tables=(), max_rows=10, limit_added=False)
    altered = dataclasses.replace(validated, sql="DELETE FROM analytics.ecoles")
    for query in (forged, altered):
        with pytest.raises(SandboxError) as info:
            execute(query, url="postgresql://jamais-utilise.invalid/x")
        assert info.value.code == "requete_non_validee"
    with pytest.raises(ValueError, match="timeout_ms"):
        execute(validated, url="postgresql://jamais-utilise.invalid/x", timeout_ms=60_000)


# --- Droits du rôle ------------------------------------------------------------


@pytest.mark.integration
def test_reader_role_has_exactly_the_planned_rights(reader_url: str, admin: Engine) -> None:
    with admin.connect() as conn:
        role = conn.execute(
            text(
                "SELECT rolsuper, rolcreaterole, rolcreatedb, rolbypassrls, rolcanlogin, rolconnlimit, rolconfig "
                "FROM pg_roles WHERE rolname = 'nl2sql_reader'"
            )
        ).one()
        views = [
            r[0] for r in conn.execute(text("SELECT viewname FROM pg_views WHERE schemaname = 'analytics'"))
        ]
        rights = conn.execute(
            text(
                "SELECT has_schema_privilege('nl2sql_reader', 'core', 'USAGE'), "
                "has_schema_privilege('nl2sql_reader', 'raw', 'USAGE'), "
                "has_schema_privilege('nl2sql_reader', 'analytics', 'CREATE'), "
                "has_table_privilege('nl2sql_reader', 'public.alembic_version', 'SELECT')"
            )
        ).one()
        view_rights = {
            (view, privilege): conn.execute(
                text("SELECT has_table_privilege('nl2sql_reader', :t, :p)"),
                {"t": f"analytics.{view}", "p": privilege},
            ).scalar_one()
            for view in views
            for privilege in ("SELECT", "INSERT", "UPDATE", "DELETE", "TRUNCATE")
        }
        hardening = conn.execute(
            text(
                "SELECT (SELECT count(*) FROM pg_auth_members m JOIN pg_roles r ON r.oid = m.member "
                "WHERE r.rolname = 'nl2sql_reader'), "
                "has_database_privilege('nl2sql_reader', current_database(), 'TEMPORARY'), "
                "has_database_privilege('nl2sql_reader', current_database(), 'CONNECT'), "
                "has_function_privilege('nl2sql_reader', 'lo_create(oid)', 'EXECUTE'), "
                "has_function_privilege('nl2sql_reader', 'lo_from_bytea(oid, bytea)', 'EXECUTE'), "
                "(SELECT bool_and(coalesce('security_barrier=true' = ANY(c.reloptions), false)) "
                " FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                " WHERE n.nspname = 'analytics' AND c.relkind = 'v')"
            )
        ).one()
    assert sorted(views) == sorted(ANALYTICS_VIEWS)
    assert role[:6] == (False, False, False, False, True, 10)
    # Aucune appartenance, pas de tables temporaires ni d'objets volumineux, vues étanches (F9).
    assert tuple(hardening) == (0, False, True, False, False, True)
    assert {
        "default_transaction_read_only=on",
        "statement_timeout=5s",
        "search_path=analytics",
    } <= set(role[6])
    assert tuple(rights) == (False, False, False, False)
    assert all(granted == (privilege == "SELECT") for (_, privilege), granted in view_rights.items())


@pytest.mark.integration
def test_validated_query_runs_with_the_reader_role(reader_url: str) -> None:
    result = execute(validate_sql("SELECT ecole, nom FROM ecoles", ANALYTICS_VIEWS), url=reader_url)
    assert result.columns == ["ecole", "nom"]
    assert not result.truncated


@pytest.mark.integration
def test_owner_connection_is_refused(admin_url: str) -> None:
    owner = admin_url.replace("postgresql+psycopg://", "postgresql://")
    with pytest.raises(SandboxError) as info:
        execute(validate_sql("SELECT ecole FROM ecoles", ANALYTICS_VIEWS), url=owner)
    assert info.value.code == "role_incorrect"
