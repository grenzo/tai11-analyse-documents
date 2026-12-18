"""Fixtures du backend.

Tests d'intégration (marqueur `integration`) : base dédiée `<base>_test` sur le serveur de
DATABASE_URL, migrée avec la chaîne Alembic commune ; l'API s'y connecte avec le rôle
`app_rw` (migration 0005), doté ici de son mot de passe. Les tables du schéma `app` sont
vidées avant chaque test. La base de développement n'est jamais touchée.
"""

from __future__ import annotations

import os
from collections.abc import Callable, Iterator

import pytest
from api_fixtures import SECRET, Api
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.engine import make_url

APP_TABLES = (
    "app.exemples_few_shot, app.partages, app.widgets, "
    "app.tableaux_de_bord, app.retours, app.journal_questions, app.sessions, "
    "app.tentatives_connexion, app.utilisateurs"
)


def app_password() -> str:
    """Mot de passe d'`app_rw`, rôle commun à tout le serveur : jamais de valeur par défaut, pour
    qu'un lancement des tests sur un serveur partagé ne remplace pas le vrai par un mot connu."""
    password = os.environ.get("APP_RW_PASSWORD")
    if not password:
        pytest.skip("APP_RW_PASSWORD non définie : tests d'intégration de l'API ignorés")
    return password


@pytest.fixture(scope="session")
def owner_url() -> str:
    """URL SQLAlchemy du propriétaire sur la base de test, créée et migrée si besoin."""
    if not os.environ.get("DATABASE_URL"):
        pytest.skip("DATABASE_URL non définie : tests d'intégration ignorés")
    from alembic import command  # noqa: PLC0415

    from ingestion.cli import alembic_config  # noqa: PLC0415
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
    rendered = test_url.render_as_string(hide_password=False)
    command.upgrade(alembic_config(rendered), "head")
    return rendered


@pytest.fixture(scope="session")
def app_url(owner_url: str) -> str:
    """URL de connexion du rôle `app_rw` sur la base de test."""
    from ingestion.db import APP_ROLE, configure_role  # noqa: PLC0415

    password = app_password()
    engine = create_engine(owner_url)
    with engine.begin() as conn:
        configure_role(conn, APP_ROLE, password)
    engine.dispose()
    url = make_url(owner_url).set(drivername="postgresql", username=APP_ROLE, password=password)
    return url.render_as_string(hide_password=False)


@pytest.fixture
def owner(owner_url: str) -> Iterator[Engine]:
    """Connexion propriétaire, schéma `app` vidé (sauf la liste des rôles)."""
    engine = create_engine(owner_url)
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE {APP_TABLES} RESTART IDENTITY CASCADE"))
    yield engine
    engine.dispose()


@pytest.fixture
def make_api(app_url: str, owner: Engine) -> Iterator[Callable[..., Api]]:
    from tai_api.app import create_app  # noqa: PLC0415
    from tai_api.settings import Settings  # noqa: PLC0415

    del owner  # vidage des tables avant le test
    created: list[TestClient] = []

    def factory(**overrides: object) -> Api:
        options: dict[str, object] = {
            "database_url": app_url,
            "pseudonym_secret": SECRET,
            "cookie_secure": False,
            **overrides,
        }
        app = create_app(Settings(**options))  # type: ignore[arg-type]
        client = TestClient(app)
        created.append(client)
        return Api(client=client, db=app.state.db)

    yield factory
    for client in created:
        client.app.state.db.dispose()  # type: ignore[attr-defined]


@pytest.fixture
def api(make_api: Callable[..., Api]) -> Api:
    return make_api()
