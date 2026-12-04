"""Fixtures des tests du moteur.

Tests d'intégration (marqueur `integration`) : base dédiée `<base>_test` sur le
serveur de DATABASE_URL, migrée de zéro avec les migrations du paquet
`ingestion`, et rôle `nl2sql_reader` doté de son mot de passe. La base de
développement n'est jamais touchée.
"""

from __future__ import annotations

import os

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

# Rôle commun au serveur : même mot de passe par défaut qu'en développement (compose.dev.yaml),
# appliqué seulement sur un serveur local ; ailleurs, NL2SQL_READER_PASSWORD est exigée.
DEFAULT_READER_PASSWORD = "tai11-reader-dev"
LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1", "db"})


def reader_password(host: str | None) -> str:
    password = os.environ.get("NL2SQL_READER_PASSWORD")
    if password:
        return password
    if host not in LOCAL_HOSTS:
        pytest.skip("NL2SQL_READER_PASSWORD requise hors serveur local (rôle commun à tout le serveur)")
    return DEFAULT_READER_PASSWORD


@pytest.fixture(scope="session")
def admin_url() -> str:
    """URL SQLAlchemy du propriétaire sur la base de test (créée si besoin)."""
    if not os.environ.get("DATABASE_URL"):
        pytest.skip("DATABASE_URL non définie : tests d'intégration ignorés")
    from ingestion.db import database_url  # noqa: PLC0415

    url = make_url(database_url())
    test_url = url.set(database=f"{url.database}_test")
    admin = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        exists = conn.execute(
            text("SELECT 1 FROM pg_database WHERE datname = :n"), {"n": test_url.database}
        ).first()
        if not exists:
            conn.execute(text(f'CREATE DATABASE "{test_url.database}"'))
    admin.dispose()
    return test_url.render_as_string(hide_password=False)


@pytest.fixture(scope="session")
def reader_url(admin_url: str) -> str:
    """Base de test migrée (vues vides) et URL de connexion du rôle `nl2sql_reader`."""
    from alembic import command  # noqa: PLC0415

    from ingestion.cli import alembic_config  # noqa: PLC0415
    from ingestion.db import configure_reader_role  # noqa: PLC0415

    config = alembic_config(admin_url)
    command.downgrade(config, "base")
    command.upgrade(config, "head")
    password = reader_password(make_url(admin_url).host)
    engine = create_engine(admin_url)
    with engine.begin() as conn:
        configure_reader_role(conn, password)
    engine.dispose()
    url = make_url(admin_url).set(drivername="postgresql", username="nl2sql_reader", password=password)
    return url.render_as_string(hide_password=False)
