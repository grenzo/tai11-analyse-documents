"""Environnement Alembic : URL depuis DATABASE_URL, métadonnées de ingestion.db."""

from __future__ import annotations

from alembic import context
from sqlalchemy import Connection, create_engine

from ingestion.db import database_url, metadata

config = context.config
target_metadata = metadata


def include_name(name: str | None, type_: str, _parent_names: object) -> bool:
    # Seuls les schémas gérés ici sont comparés (le schéma `app` appartient au backend).
    if type_ == "schema":
        return name in {"raw", "core"}
    return True


def run_migrations_online() -> None:
    connection = config.attributes.get("connection")
    if connection is not None:
        _run(connection)
        return
    engine = create_engine(config.attributes.get("url") or database_url())
    with engine.connect() as conn:
        _run(conn)


def _run(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        include_schemas=True,
        include_name=include_name,
        version_table_schema="public",
        compare_server_default=True,
    )
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    msg = "Le mode hors ligne n'est pas pris en charge"
    raise SystemExit(msg)
run_migrations_online()
