"""Primitives de sécurité et réglages : argon2id, jetons, pseudonymes (F42, NF8)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from tai_api import security
from tai_api.settings import EngineKind, Settings

SECRET = "s" * 32


def settings(**values: object) -> Settings:
    """Réglages indépendants du terminal et de .env (T11)."""
    base: dict[str, object] = {"engine": EngineKind.FAKE, "database_url": None, "pseudonym_secret": None}
    return Settings(_env_file=None, **{**base, **values})  # type: ignore[arg-type]


def test_argon2id_hash_and_verify() -> None:
    stored = security.hash_password("correct horse battery")
    assert stored.startswith("$argon2id$")
    assert "correct horse" not in stored
    assert security.verify_password(stored, "correct horse battery")
    assert not security.verify_password(stored, "correct horse batterY")
    assert not security.needs_rehash(stored)


def test_unknown_account_and_bad_hashes_never_verify() -> None:
    assert not security.verify_password(None, "n'importe quoi")
    assert not security.verify_password("pas-une-empreinte", "n'importe quoi")
    assert not security.verify_password(security.hash_password("x" * 12), "x" * 300)


@pytest.mark.parametrize("password", ["court", "x" * 11, "x" * 257])
def test_password_policy(password: str) -> None:
    with pytest.raises(security.WeakPasswordError):
        security.hash_password(password)


def test_rehash_ignores_the_length_policy() -> None:
    assert security.verify_password(security.rehash("court"), "court")


def test_tokens_are_random_and_stored_as_digests() -> None:
    first, second = security.new_token(), security.new_token()
    assert first != second
    assert len(first) >= 43  # 256 bits en base64url
    assert security.token_id(first) != first
    assert len(security.token_id(first)) == 64
    assert security.same(first, first)
    assert not security.same(first, second)


def test_pseudonym_is_stable_and_depends_on_the_secret() -> None:
    """F42 : même utilisateur, même pseudonyme ; sans la clé, rien ne relie le pseudonyme au compte."""
    assert security.pseudonym(SECRET, 7) == security.pseudonym(SECRET, 7)
    assert security.pseudonym(SECRET, 7) != security.pseudonym(SECRET, 8)
    assert security.pseudonym(SECRET, 7) != security.pseudonym("t" * 32, 7)


def test_settings_demo_mode_by_default() -> None:
    assert not settings(database_url=None, pseudonym_secret=None).accounts
    assert not settings(database_url="  ", pseudonym_secret="").accounts


def test_settings_accounts_require_a_long_secret() -> None:
    with pytest.raises(ValidationError, match="TAI_PSEUDONYM_SECRET"):
        settings(database_url="postgresql://u:p@h/db", pseudonym_secret="court")
    assert settings(database_url="postgresql://u:p@h/db", pseudonym_secret=SECRET).accounts


def test_real_engine_requires_accounts_unless_explicitly_allowed() -> None:
    """NF8, T7 : le vrai moteur coûte des appels au LLM ; pas d'accès anonyme hors développement."""
    with pytest.raises(ValidationError, match="TAI_DATABASE_URL"):
        settings(engine=EngineKind.PIPELINE, database_url=None)
    assert settings(engine=EngineKind.PIPELINE, database_url=None, allow_anonymous_pipeline=True)


@pytest.mark.parametrize(
    ("client", "expected"),
    [
        (("192.0.2.7", 1234), "192.0.2.7"),
        (("2001:db8:1:2:3:4:5:6", 1234), "2001:db8:1:2::/64"),
        (None, "inconnue"),
    ],
)
def test_client_ip_key(client: tuple[str, int] | None, expected: str) -> None:
    """Clé de la limite par IP : IPv6 ramenée à son /64, client sans adresse compté à part."""
    from starlette.requests import Request  # noqa: PLC0415

    from tai_api.routes.auth import client_ip  # noqa: PLC0415

    assert client_ip(Request({"type": "http", "client": client, "headers": []})) == expected


def test_settings_errors_do_not_echo_the_database_url() -> None:
    with pytest.raises(ValidationError) as error:
        settings(database_url="postgresql://app_rw:MotDePasseSecret@db/tai11", pseudonym_secret="court")
    assert "MotDePasseSecret" not in str(error.value)
