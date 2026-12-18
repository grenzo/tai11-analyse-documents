"""Migration 0005 : schéma `app`, pgvector et droits exacts des rôles de connexion (ADR 0007).

Chaque rôle n'a que ce dont il a besoin : l'API (`app_rw`) le schéma `app`, l'ingestion
(`ingest_rw`) les schémas `raw` et `core`, le moteur (`nl2sql_reader`) les vues `analytics`.
"""

from __future__ import annotations

import pytest
from sqlalchemy import Engine, text

pytestmark = pytest.mark.integration

PRIVILEGES = ("SELECT", "INSERT", "UPDATE", "DELETE", "TRUNCATE")
SCHEMAS = ("raw", "core", "analytics", "app", "depot", "public")
EXPECTED_USAGE = {
    "app_rw": {"app", "depot"},
    "ingest_rw": {"raw", "core", "depot"},
    "nl2sql_reader": {"analytics"},
}
EXPECTED_TABLE_RIGHTS = {
    # Lecture-écriture sans TRUNCATE (qui contournerait les déclencheurs et les clés étrangères).
    "app_rw": {"app": {"SELECT", "INSERT", "UPDATE", "DELETE"}},
    "ingest_rw": {
        "raw": {"SELECT", "INSERT", "UPDATE", "DELETE"},
        "core": {"SELECT", "INSERT", "UPDATE", "DELETE"},
    },
}


def _tables(conn: object, schema: str) -> list[str]:
    rows = conn.execute(  # type: ignore[attr-defined]
        text("SELECT tablename FROM pg_tables WHERE schemaname = :s"), {"s": schema}
    )
    return [f"{schema}.{row[0]}" for row in rows]


def test_app_schema_and_vector_extension(empty_db: Engine) -> None:
    with empty_db.connect() as conn:
        tables = {t.removeprefix("app.") for t in _tables(conn, "app")}
        vector = conn.execute(
            text("SELECT extnamespace::regnamespace::text FROM pg_extension WHERE extname = 'vector'")
        ).scalar_one()
        roles = conn.execute(text("SELECT code FROM app.roles ORDER BY code")).scalars().all()
    assert tables == {
        "roles",
        "utilisateurs",
        "sessions",
        "tentatives_connexion",
        "journal_questions",
        "retours",
        "tableaux_de_bord",
        "widgets",
        "partages",
        "exemples_few_shot",
    }
    assert vector == "app"
    assert roles == ["admin", "editeur", "lecteur"]


@pytest.mark.parametrize("role", sorted(EXPECTED_USAGE))
def test_each_role_has_exactly_its_schemas(empty_db: Engine, role: str) -> None:
    with empty_db.connect() as conn:
        usage = {
            schema
            for schema in SCHEMAS
            if conn.execute(
                text("SELECT has_schema_privilege(:r, :s, 'USAGE')"), {"r": role, "s": schema}
            ).scalar()
        }
        creates = [
            schema
            for schema in SCHEMAS
            if conn.execute(
                text("SELECT has_schema_privilege(:r, :s, 'CREATE')"), {"r": role, "s": schema}
            ).scalar()
        ]
    # `public` reste ouvert en lecture à PUBLIC (alembic_version) : seul compte ce qui est accordé en plus.
    assert usage - {"public"} == EXPECTED_USAGE[role]
    assert creates == []


@pytest.mark.parametrize("role", sorted(EXPECTED_TABLE_RIGHTS))
def test_table_rights_of_the_connection_roles(empty_db: Engine, role: str) -> None:
    with empty_db.connect() as conn:
        for schema in ("raw", "core", "app"):
            expected = EXPECTED_TABLE_RIGHTS[role].get(schema, set())
            for table in _tables(conn, schema):
                granted = {
                    privilege
                    for privilege in PRIVILEGES
                    if conn.execute(
                        text("SELECT has_table_privilege(:r, :t, :p)"),
                        {"r": role, "t": table, "p": privilege},
                    ).scalar()
                }
                if table == "app.roles":  # liste fixe, gérée par les migrations
                    assert granted == ({"SELECT"} if expected else set()), (role, table)
                else:
                    assert granted == expected, (role, table)


def test_deposit_queue_rights(empty_db: Engine) -> None:
    """L'API demande et lit ; le worker note l'issue. Aucun des deux ne fait le travail de l'autre."""
    described = {"type", "sha256", "nom_fichier", "document_id", "compte_id"}
    columns = described | {"statut", "resultat", "detail", "tentatives", "cree_le", "fini_le"}
    with empty_db.connect() as conn:

        def has(role: str, table: str, privilege: str) -> bool:
            return bool(
                conn.execute(
                    text("SELECT has_table_privilege(:r, :t, :p)"), {"r": role, "t": table, "p": privilege}
                ).scalar()
            )

        def granted(role: str, privilege: str) -> set[str]:
            return {
                column
                for column in columns
                if conn.execute(
                    text("SELECT has_column_privilege(:r, 'depot.demandes', :c, :p)"),
                    {"r": role, "c": column, "p": privilege},
                ).scalar()
            }

        assert granted("app_rw", "INSERT") == described
        assert granted("app_rw", "UPDATE") == set()
        assert granted("ingest_rw", "INSERT") == set()
        assert granted("ingest_rw", "UPDATE") == columns - described - {"cree_le"} | {"document_id"}
        for role in ("app_rw", "ingest_rw", "nl2sql_reader"):
            assert not has(role, "depot.demandes", "DELETE")
            assert has(role, "depot.demandes", "SELECT") == (role != "nl2sql_reader")
            for view in ("depot.documents", "depot.anomalies"):
                assert has(role, view, "SELECT") == (role == "app_rw")


@pytest.mark.parametrize("role", ["app_rw", "ingest_rw"])
def test_connection_roles_are_unprivileged(empty_db: Engine, role: str) -> None:
    with empty_db.connect() as conn:
        attributes = conn.execute(
            text(
                "SELECT rolsuper, rolcreaterole, rolcreatedb, rolbypassrls, rolreplication, rolinherit, "
                "(SELECT count(*) FROM pg_auth_members m WHERE m.member = r.oid), "
                "has_database_privilege(r.rolname, current_database(), 'CONNECT'), "
                "has_database_privilege(r.rolname, current_database(), 'TEMPORARY'), "
                "rolconfig FROM pg_roles r WHERE rolname = :r"
            ),
            {"r": role},
        ).one()
    assert tuple(attributes[:9]) == (False, False, False, False, False, False, 0, True, False)
    settings = set(attributes[9])
    assert {"idle_in_transaction_session_timeout=60s", "lock_timeout=10s"} <= settings
    assert any(setting.startswith("statement_timeout=") for setting in settings)


def test_downgrade_keeps_the_roles_and_drops_the_schema(empty_db: Engine, test_database_url: str) -> None:
    from alembic import command  # noqa: PLC0415

    from ingestion.cli import alembic_config  # noqa: PLC0415

    config = alembic_config(test_database_url)
    command.downgrade(config, "0004")
    try:
        with empty_db.connect() as conn:
            state = conn.execute(
                text(
                    "SELECT (SELECT count(*) FROM pg_namespace WHERE nspname = 'app'), "
                    "(SELECT count(*) FROM pg_extension WHERE extname = 'vector'), "
                    "(SELECT count(*) FROM pg_roles WHERE rolname IN ('app_rw', 'ingest_rw')), "
                    "has_schema_privilege('ingest_rw', 'core', 'USAGE'), "
                    "has_database_privilege('app_rw', current_database(), 'CONNECT')"
                )
            ).one()
        assert tuple(state) == (0, 0, 2, False, False)
    finally:
        command.upgrade(config, "head")
