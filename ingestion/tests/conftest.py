"""Fixtures des tests d'ingestion.

Les tests marqués `integration` utilisent une base dédiée `<base>_test`, créée
sur le serveur de DATABASE_URL puis migrée de zéro : la base de développement
n'est jamais touchée.
"""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.engine import make_url

from ingestion.db import database_url

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "documents_brut"


@pytest.fixture(scope="session")
def test_database_url() -> str:
    if not os.environ.get("DATABASE_URL"):
        pytest.skip("DATABASE_URL non définie : tests d'intégration ignorés")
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


@pytest.fixture
def empty_db(test_database_url: str) -> Iterator[Engine]:
    """Base migrée de zéro pour chaque test qui la demande."""
    from alembic import command  # noqa: PLC0415

    from ingestion.cli import alembic_config  # noqa: PLC0415

    config = alembic_config(test_database_url)
    command.downgrade(config, "base")
    command.upgrade(config, "head")
    engine = create_engine(test_database_url)
    yield engine
    engine.dispose()


@pytest.fixture(scope="session")
def corpus() -> Path:
    if not CORPUS.is_dir():
        pytest.skip("documents_brut/ absent")
    return CORPUS
