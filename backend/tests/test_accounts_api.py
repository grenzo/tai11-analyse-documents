"""Comptes, sessions, journal et administration contre PostgreSQL (F41 à F43, NF8, NF9, T8).

Matrice de droits testée par rôle (critère d'acceptation de F41) : chaque route est appelée
anonymement puis sous chaque rôle, et le code de réponse est comparé à la matrice attendue.
"""

from __future__ import annotations

import uuid
from collections.abc import Callable

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from api_fixtures import PASSWORD, SECRET, Api
from fastapi.testclient import TestClient
from sqlalchemy import Engine, select, text

from tai_api import db as schema
from tai_api import security
from tai_api.accounts import Role
from tai_api.cli import main as admin_cli

pytestmark = pytest.mark.integration

ANSWERED = "Combien d'enseignants-chercheurs à Marseille en 2026 ?"
ANON, LECTEUR, EDITEUR, ADMIN = "anonyme", Role.LECTEUR, Role.EDITEUR, Role.ADMIN
ROLES = (ANON, LECTEUR, EDITEUR, ADMIN)


def _client(api: Api, role: str) -> TestClient:
    if role == ANON:
        return TestClient(api.client.app)
    return api.login(api.user(role))


# --- Matrice de droits (F41) ------------------------------------------------------------

# (méthode, chemin, corps) -> code attendu pour anonyme, lecteur, éditeur, administrateur.
MATRIX: list[tuple[str, str, dict[str, object] | None, tuple[int, int, int, int]]] = [
    ("GET", "/api/health", None, (200, 200, 200, 200)),
    ("POST", "/api/v1/auth/login", {"email": "{email}", "password": PASSWORD}, (401, 200, 200, 200)),
    ("GET", "/api/v1/auth/me", None, (401, 200, 200, 200)),
    ("POST", "/api/v1/auth/logout", None, (401, 204, 204, 204)),
    ("POST", "/api/v1/questions", {"question": ANSWERED}, (401, 200, 200, 200)),
    ("POST", f"/api/v1/questions/{uuid.uuid4()}/feedback", {"note": 1}, (401, 404, 404, 404)),
    ("GET", "/api/v1/admin/users", None, (401, 403, 403, 200)),
    (
        "POST",
        "/api/v1/admin/users",
        {"email": "nouveau@exemple.fr", "role": "lecteur", "password": PASSWORD},
        (401, 403, 403, 201),
    ),
    ("PATCH", "/api/v1/admin/users/{self}", {"nom": "Nom"}, (401, 403, 403, 200)),
    ("GET", "/api/v1/admin/stats", None, (401, 403, 403, 200)),
    ("GET", "/api/v1/admin/feedback", None, (401, 403, 403, 200)),
    ("POST", f"/api/v1/admin/feedback/{uuid.uuid4()}/handled", None, (401, 403, 403, 404)),
]


@pytest.mark.parametrize(
    ("method", "path", "body", "expected"), MATRIX, ids=[f"{m} {p}" for m, p, _, _ in MATRIX]
)
def test_rights_matrix(
    api: Api, method: str, path: str, body: dict[str, object] | None, expected: tuple[int, ...]
) -> None:
    for role, status in zip(ROLES, expected, strict=True):
        client = _client(api, role)
        me = client.get("/api/v1/auth/me").json().get("user", {}) if role != ANON else {}
        url = path.replace("{self}", str(me.get("id", 1)))
        email = me.get("email", "inconnu@exemple.fr")
        payload = {k: email if v == "{email}" else v for k, v in body.items()} if body else None
        response = client.request(method, url, json=payload)
        assert response.status_code == status, (role, response.text)
        if status >= 400:
            assert response.headers["content-type"].startswith("application/problem+json")
        with api.db.begin() as conn:  # rôles suivants : comptes et données repartis de zéro
            conn.execute(text("DELETE FROM app.utilisateurs"))


# --- Connexion et sessions (NF8, T8) -------------------------------------------------------


def test_login_sets_a_hardened_cookie_and_stores_only_a_digest(api: Api) -> None:
    user = api.user()
    client = TestClient(api.client.app)
    response = client.post(
        "/api/v1/auth/login", json={"email": "  LECTEUR@Exemple.fr ", "password": PASSWORD}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["user"] == {"id": user.id, "email": user.email, "nom": "", "role": "lecteur", "actif": True}
    cookie = response.headers["set-cookie"]
    assert cookie.startswith("tai_session=")
    for flag in ("HttpOnly", "SameSite=strict", "Path=/"):
        assert flag.lower() in cookie.lower()
    token = client.cookies["tai_session"]
    with api.db.begin() as conn:
        stored = conn.execute(select(schema.sessions.c.id, schema.sessions.c.csrf)).one()
    assert stored.id == security.token_id(token) != token
    assert stored.csrf == body["csrf_token"]


def test_secure_cookie_uses_the_host_prefix(make_api: Callable[..., Api]) -> None:
    api = make_api(cookie_secure=True)
    user = api.user()
    client = TestClient(api.client.app, base_url="https://testserver")
    response = client.post("/api/v1/auth/login", json={"email": user.email, "password": PASSWORD})
    cookie = response.headers["set-cookie"]
    assert cookie.startswith("__Host-tai_session=")
    assert "secure" in cookie.lower()
    assert "domain" not in cookie.lower()
    assert client.get("/api/v1/auth/me").status_code == 200


@pytest.mark.parametrize("case", ["mauvais mot de passe", "adresse inconnue", "compte fermé"])
def test_refused_logins_look_the_same(api: Api, case: str) -> None:
    user = api.user()
    if case == "compte fermé":
        with api.db.begin() as conn:
            conn.execute(schema.utilisateurs.update().values(actif=False))
    email = "inconnu@exemple.fr" if case == "adresse inconnue" else user.email
    password = "mauvais-mot-de-passe" if case == "mauvais mot de passe" else PASSWORD
    response = TestClient(api.client.app).post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    )
    assert response.status_code == 401
    assert response.json()["code"] == "invalid_credentials"
    assert response.json()["detail"] == "Adresse ou mot de passe incorrect."
    assert "set-cookie" not in response.headers


def test_login_only_reads_json(api: Api) -> None:
    """Un formulaire d'un autre site (text/plain, sans pré-vol CORS) ne peut pas ouvrir de session."""
    user = api.user()
    response = TestClient(api.client.app).post(
        "/api/v1/auth/login",
        content=f'{{"email": "{user.email}", "password": "{PASSWORD}"}}',
        headers={"Content-Type": "text/plain"},
    )
    assert response.status_code == 422
    assert "set-cookie" not in response.headers


def test_login_without_content_type_is_refused(api: Api) -> None:
    """Un `fetch` en mode no-cors avec un corps brut n'a pas de pré-vol : il est refusé aussi."""
    user = api.user()
    response = TestClient(api.client.app).post(
        "/api/v1/auth/login", content=f'{{"email": "{user.email}", "password": "{PASSWORD}"}}'.encode()
    )
    assert response.status_code in {415, 422}
    assert "set-cookie" not in response.headers


def test_failed_logins_are_limited_per_address(make_api: Callable[..., Api]) -> None:
    api = make_api(login_attempts=3)
    user, other = api.user(), api.user(Role.EDITEUR)
    client = TestClient(api.client.app)
    for _ in range(3):
        response = client.post(
            "/api/v1/auth/login", json={"email": user.email, "password": "mauvais-mot-de-passe"}
        )
        assert response.status_code == 401
    blocked = client.post("/api/v1/auth/login", json={"email": user.email, "password": PASSWORD})
    assert blocked.status_code == 429
    assert blocked.json()["code"] == "too_many_attempts"
    assert int(blocked.headers["retry-after"]) == 15 * 60
    assert (
        client.post("/api/v1/auth/login", json={"email": other.email, "password": PASSWORD}).status_code
        == 200
    )


def test_failed_logins_are_limited_per_ip(make_api: Callable[..., Api]) -> None:
    api = make_api(login_attempts_per_ip=2)
    client = TestClient(api.client.app)
    for email in ("a@exemple.fr", "b@exemple.fr"):
        client.post("/api/v1/auth/login", json={"email": email, "password": "mauvais-mot-de-passe"})
    user = api.user()
    assert (
        client.post("/api/v1/auth/login", json={"email": user.email, "password": PASSWORD}).status_code == 429
    )


def test_writes_require_the_csrf_token(api: Api) -> None:
    client = api.login(api.user())
    token = client.headers.pop("X-CSRF-Token")
    assert client.get("/api/v1/auth/me").status_code == 200  # lecture : pas de jeton
    for headers in ({}, {"X-CSRF-Token": "faux"}, {"X-CSRF-Token": token + "x"}):
        response = client.post("/api/v1/questions", json={"question": ANSWERED}, headers=headers)
        assert response.status_code == 403
        assert response.json()["code"] == "csrf_failed"
    assert client.post(
        "/api/v1/questions", json={"question": ANSWERED}, headers={"X-CSRF-Token": token}
    ).is_success


def test_logout_closes_the_session(api: Api) -> None:
    client = api.login(api.user())
    token = client.cookies["tai_session"]
    assert client.post("/api/v1/auth/logout").status_code == 204
    replay = TestClient(api.client.app, cookies={"tai_session": token})
    assert replay.get("/api/v1/auth/me").status_code == 401


def test_a_new_login_replaces_the_previous_session(api: Api) -> None:
    user = api.user()
    client = api.login(user)
    old = client.cookies["tai_session"]
    client.post("/api/v1/auth/login", json={"email": user.email, "password": PASSWORD})
    assert client.cookies["tai_session"] != old
    assert TestClient(api.client.app, cookies={"tai_session": old}).get("/api/v1/auth/me").status_code == 401


def test_expired_sessions_are_refused(api: Api, owner: Engine) -> None:
    client = api.login(api.user())
    with owner.begin() as conn:
        conn.execute(text("UPDATE app.sessions SET expire_le = now() - interval '1 second'"))
    assert client.get("/api/v1/auth/me").status_code == 401


# --- Administration des comptes (F41) ------------------------------------------------------


def test_role_change_and_closing_end_the_sessions(api: Api) -> None:
    admin = api.login(api.user(Role.ADMIN))
    editor = api.user(Role.EDITEUR)
    editor_client = api.login(editor)
    response = admin.patch(f"/api/v1/admin/users/{editor.id}", json={"role": "lecteur"})
    assert response.status_code == 200
    assert response.json()["role"] == "lecteur"
    assert editor_client.get("/api/v1/auth/me").status_code == 401
    reader_client = api.login(editor)
    admin.patch(f"/api/v1/admin/users/{editor.id}", json={"actif": False})
    assert reader_client.get("/api/v1/auth/me").status_code == 401
    refused = TestClient(api.client.app).post(
        "/api/v1/auth/login", json={"email": editor.email, "password": PASSWORD}
    )
    assert refused.status_code == 401


def test_the_last_admin_cannot_be_demoted_or_closed(api: Api) -> None:
    admin = api.user(Role.ADMIN)
    client = api.login(admin)
    for change in ({"role": "editeur"}, {"actif": False}):
        response = client.patch(f"/api/v1/admin/users/{admin.id}", json=change)
        assert response.status_code == 409
        assert response.json()["code"] == "last_admin"
    second = api.user(Role.ADMIN, email="second@exemple.fr")
    assert client.patch(f"/api/v1/admin/users/{second.id}", json={"role": "editeur"}).status_code == 200


def test_user_creation_normalizes_and_refuses_duplicates(api: Api) -> None:
    client = api.login(api.user(Role.ADMIN))
    body = {"email": "Marc.Durand@Exemple.FR", "role": "editeur", "password": PASSWORD, "nom": " Marc "}
    created = client.post("/api/v1/admin/users", json=body)
    assert created.status_code == 201
    assert created.json()["email"] == "marc.durand@exemple.fr"
    assert created.json()["nom"] == "Marc"
    again = client.post("/api/v1/admin/users", json={**body, "email": "marc.durand@exemple.fr"})
    assert again.status_code == 409
    assert again.json()["code"] == "email_taken"
    short = client.post("/api/v1/admin/users", json={**body, "email": "x@exemple.fr", "password": "court"})
    assert short.status_code == 422
    listed = client.get("/api/v1/admin/users").json()
    assert all("mot_de_passe" not in user and "password" not in user for user in listed)


def test_unknown_user_is_404(api: Api) -> None:
    client = api.login(api.user(Role.ADMIN))
    assert client.patch("/api/v1/admin/users/999999", json={"nom": "x"}).status_code == 404


# --- Journal, limite de débit, retours (F42, F43, NF8) -------------------------------------


def test_a_question_creates_a_complete_pseudonymous_entry(api: Api) -> None:
    user = api.user()
    response = api.login(user).post("/api/v1/questions", json={"question": ANSWERED})
    assert response.status_code == 200
    meta = response.json()["meta"]
    with api.db.begin() as conn:
        row = conn.execute(select(schema.journal_questions)).one()
    assert str(row.request_id) == meta["request_id"]
    assert row.utilisateur == security.pseudonym(SECRET, user.id)
    assert user.email not in row.utilisateur
    assert str(user.id) != row.utilisateur
    assert row.question == ANSWERED
    assert row.statut == "answered"
    assert (row.strategie, row.empreinte, row.modele) == (
        meta["strategy"],
        meta["strategy_hash"],
        meta["model"],
    )
    assert row.sql == response.json()["sql"]
    assert row.latence_ms == meta["latency_ms"]
    assert row.niveau_confiance == response.json()["confidence"]["level"]
    assert (row.tokens_in, row.tokens_out) == (meta["tokens_in"], meta["tokens_out"])
    assert float(row.cout_usd) == pytest.approx(meta["cost_usd"])


def test_engine_failures_are_journaled(api: Api) -> None:
    response = api.login(api.user()).post("/api/v1/questions", json={"question": "Simule une panne"})
    assert response.status_code == 503
    with api.db.begin() as conn:
        row = conn.execute(select(schema.journal_questions)).one()
    assert (row.statut, row.erreur) == ("erreur", "llm_unavailable")


def test_questions_are_limited_per_user(make_api: Callable[..., Api]) -> None:
    api = make_api(questions_per_hour=2)
    client = api.login(api.user())
    assert client.post("/api/v1/questions", json={"question": "Simule une panne"}).status_code == 503
    assert client.post("/api/v1/questions", json={"question": ANSWERED}).status_code == 200
    limited = client.post("/api/v1/questions", json={"question": ANSWERED})
    assert limited.status_code == 429
    assert limited.json()["code"] == "rate_limited"
    assert 1 <= int(limited.headers["retry-after"]) <= 3601
    other = api.login(api.user(Role.EDITEUR))
    assert other.post("/api/v1/questions", json={"question": ANSWERED}).status_code == 200


def test_questions_in_flight_are_limited_per_user(api: Api, owner: Engine) -> None:
    user = api.user()
    client = api.login(user)
    with owner.begin() as conn:
        for _ in range(2):  # deux questions de cet utilisateur encore en cours
            conn.execute(
                text(
                    "INSERT INTO app.journal_questions (request_id, utilisateur, question, statut) "
                    "VALUES (gen_random_uuid(), :u, 'en cours', 'en_cours')"
                ),
                {"u": security.pseudonym(SECRET, user.id)},
            )
    refused = client.post("/api/v1/questions", json={"question": ANSWERED})
    assert refused.status_code == 429
    assert refused.json()["code"] == "question_in_progress"
    with owner.begin() as conn:  # abandonnées depuis plus de 5 minutes : ne comptent plus
        conn.execute(text("UPDATE app.journal_questions SET cree_le = now() - interval '6 minutes'"))
    assert client.post("/api/v1/questions", json={"question": ANSWERED}).status_code == 200


def test_engine_concurrency_is_bounded(make_api: Callable[..., Api]) -> None:
    api = make_api(engine_concurrency=1)
    client = api.login(api.user())
    slots = api.client.app.state.engine_slots  # type: ignore[attr-defined]
    assert slots.acquire(blocking=False)  # une question occupe la seule place
    try:
        busy = client.post("/api/v1/questions", json={"question": ANSWERED})
        assert busy.status_code == 503
        assert busy.json()["code"] == "busy"
    finally:
        slots.release()
    assert client.post("/api/v1/questions", json={"question": ANSWERED}).status_code == 200
    with api.db.begin() as conn:  # le refus n'a pas entamé la limite horaire
        assert conn.execute(text("SELECT count(*) FROM app.journal_questions")).scalar_one() == 1


def test_sessions_per_account_are_capped(api: Api) -> None:
    user = api.user()
    clients = [api.login(user) for _ in range(12)]
    with api.db.begin() as conn:
        assert conn.execute(text("SELECT count(*) FROM app.sessions")).scalar_one() == 10
    assert clients[0].get("/api/v1/auth/me").status_code == 401
    assert clients[-1].get("/api/v1/auth/me").status_code == 200


def test_api_refuses_a_privileged_database_role(owner_url: str) -> None:
    """L'API ne démarre pas avec le compte propriétaire : la séparation des rôles serait vaine."""
    from tai_api.app import create_app  # noqa: PLC0415
    from tai_api.settings import Settings  # noqa: PLC0415

    with pytest.raises(RuntimeError, match="app_rw"):
        create_app(Settings(_env_file=None, database_url=owner_url, pseudonym_secret=SECRET))


def test_feedback_on_own_questions_only(api: Api) -> None:
    author, other = api.login(api.user()), api.login(api.user(Role.EDITEUR))
    request_id = author.post("/api/v1/questions", json={"question": ANSWERED}).json()["meta"]["request_id"]
    path = f"/api/v1/questions/{request_id}/feedback"
    assert other.post(path, json={"note": -1}).status_code == 404
    assert author.post(path, json={"note": 1}).status_code == 204
    assert author.post(path, json={"note": -1, "commentaire": "  chiffre faux  "}).status_code == 204
    assert author.post(path, json={"note": 0}).status_code == 422
    admin = api.login(api.user(Role.ADMIN))
    items = admin.get("/api/v1/admin/feedback").json()
    assert [(item["request_id"], item["commentaire"]) for item in items] == [(request_id, "chiffre faux")]
    assert admin.post(f"/api/v1/admin/feedback/{request_id}/handled").status_code == 204
    assert admin.get("/api/v1/admin/feedback").json() == []
    # Un nouveau retour remet la question « à traiter ».
    assert author.post(path, json={"note": -1, "commentaire": "toujours faux"}).status_code == 204
    assert [item["commentaire"] for item in admin.get("/api/v1/admin/feedback").json()] == ["toujours faux"]


def test_admin_statistics(api: Api) -> None:
    client = api.login(api.user())
    for question in (ANSWERED, "Effectifs de Nice en 2019", "Quel temps fait-il ? météo", "Simule une panne"):
        client.post("/api/v1/questions", json={"question": question})
    stats = api.login(api.user(Role.ADMIN)).get("/api/v1/admin/stats", params={"days": 7}).json()
    assert (
        stats["questions"],
        stats["repondues"],
        stats["vides"],
        stats["abstentions"],
        stats["erreurs"],
    ) == (
        4,
        1,
        1,
        1,
        1,
    )
    assert stats["taux_succes"] == 0.5
    assert stats["taux_abstention"] == pytest.approx(1 / 3)
    assert stats["latence_p50_ms"] is not None
    assert stats["retours_negatifs_a_traiter"] == 0


# --- Conservation (NF9) et ligne de commande ------------------------------------------------


def test_purge_applies_the_retention(api: Api, owner: Engine, monkeypatch: pytest.MonkeyPatch) -> None:
    client = api.login(api.user())
    client.post("/api/v1/questions", json={"question": ANSWERED})
    with owner.begin() as conn:
        old = uuid.uuid4()
        conn.execute(
            text(
                "INSERT INTO app.journal_questions (request_id, utilisateur, question, statut, cree_le) "
                "VALUES (:id, 'ancien', 'question avec retour', 'answered', now() - interval '400 days')"
            ),
            {"id": old},
        )
        conn.execute(text("INSERT INTO app.retours (request_id, note) VALUES (:id, -1)"), {"id": old})
        conn.execute(
            text(
                "INSERT INTO app.journal_questions (request_id, utilisateur, question, statut, cree_le) "
                "VALUES (gen_random_uuid(), 'ancien', 'ancienne question', 'answered', "
                "now() - interval '366 days')"
            )
        )
        conn.execute(
            text(
                "INSERT INTO app.tentatives_connexion (email, succes, cree_le) "
                "VALUES ('x', false, now() - interval '2 days')"
            )
        )
        conn.execute(text("UPDATE app.sessions SET expire_le = now() - interval '1 minute'"))
    monkeypatch.setenv("TAI_DATABASE_URL", str(api.db.url.render_as_string(hide_password=False)))
    monkeypatch.setenv("TAI_PSEUDONYM_SECRET", SECRET)
    assert admin_cli(["purge"]) == 0
    with api.db.begin() as conn:
        questions = conn.execute(select(schema.journal_questions.c.question)).scalars().all()
        assert questions == [ANSWERED]
        assert conn.execute(text("SELECT count(*) FROM app.sessions")).scalar_one() == 0
        assert conn.execute(text("SELECT count(*) FROM app.retours")).scalar_one() == 0  # en cascade
        assert (
            conn.execute(text("SELECT count(*) FROM app.tentatives_connexion WHERE email = 'x'")).scalar_one()
            == 0
        )


def test_cli_creates_users_and_resets_passwords(api: Api, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TAI_DATABASE_URL", str(api.db.url.render_as_string(hide_password=False)))
    monkeypatch.setenv("TAI_PSEUDONYM_SECRET", SECRET)
    monkeypatch.setenv("TAI_NEW_PASSWORD", PASSWORD)
    assert admin_cli(["create-user", "--email", "Admin@Exemple.fr", "--role", "admin"]) == 0
    assert admin_cli(["create-user", "--email", "admin@exemple.fr"]) == 1
    client = TestClient(api.client.app)
    assert client.post(
        "/api/v1/auth/login", json={"email": "admin@exemple.fr", "password": PASSWORD}
    ).is_success
    monkeypatch.setenv("TAI_NEW_PASSWORD", "nouveau-mot-de-passe")
    assert admin_cli(["set-password", "--email", "admin@exemple.fr"]) == 0
    assert client.get("/api/v1/auth/me").status_code == 401  # sessions fermées
    assert admin_cli(["set-password", "--email", "personne@exemple.fr"]) == 1
    monkeypatch.setenv("TAI_NEW_PASSWORD", "court")
    assert admin_cli(["create-user", "--email", "b@exemple.fr"]) == 1


# --- Modèle et migration --------------------------------------------------------------------


def test_backend_model_matches_the_migrated_schema(owner: Engine) -> None:
    """`tai_api.db` (modèle) et la migration 0005 décrivent le même schéma `app`."""

    def only_app(name: str | None, kind: str, parent: dict[str, str | None]) -> bool:
        if kind == "schema":
            return name == "app"
        return parent.get("schema_name", "app") == "app"

    with owner.connect() as conn:
        context = MigrationContext.configure(
            conn, opts={"include_schemas": True, "include_name": only_app, "compare_server_default": False}
        )
        diff = compare_metadata(context, schema.metadata)
    assert diff == []
