"""Aides des tests d'intégration de l'API (module à nom unique, importable par les tests)."""

from __future__ import annotations

from dataclasses import dataclass

from fastapi.testclient import TestClient
from sqlalchemy import Engine

from tai_api import accounts
from tai_api.accounts import Role, User

PASSWORD = "mot-de-passe-de-test"
SECRET = "clef-de-test-" * 4  # clé HMAC jetable, 48 caractères


@dataclass
class Api:
    """Application de test avec comptes, et fabrique de clients connectés."""

    client: TestClient
    db: Engine

    def user(self, role: str = Role.LECTEUR, email: str | None = None) -> User:
        with self.db.begin() as conn:
            return accounts.create_user(conn, email or f"{role}@exemple.fr", PASSWORD, role)

    def login(self, user: User) -> TestClient:
        """Nouveau client connecté sous ce compte, jeton CSRF posé dans ses en-têtes."""
        client = TestClient(self.client.app)
        response = client.post("/api/v1/auth/login", json={"email": user.email, "password": PASSWORD})
        assert response.status_code == 200, response.text
        client.headers["X-CSRF-Token"] = response.json()["csrf_token"]
        return client
