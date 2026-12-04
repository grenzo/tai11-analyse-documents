"""Primitives de sécurité : mots de passe argon2id, jetons de session, pseudonymes (ADR 0007)."""

from __future__ import annotations

import hashlib
import hmac
import secrets
import threading
from collections.abc import Iterator
from contextlib import contextmanager

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

# Paramètres minimaux de l'OWASP pour argon2id : 19 Mio, 2 passes, 1 fil. Le serveur est
# modeste (mémoire partagée avec PostgreSQL et le modèle local) : au plus `_SLOTS` calculs à
# la fois, soit moins de 100 Mio, et une attente bornée plutôt qu'une file sans fin.
_HASHER = PasswordHasher(time_cost=2, memory_cost=19 * 1024, parallelism=1)
_SLOTS = threading.BoundedSemaphore(4)
_SLOT_WAIT_S = 5.0
# Empreinte d'un mot de passe jetable : vérifiée quand l'adresse est inconnue, pour que
# la durée de la réponse ne révèle pas quels comptes existent.
_DUMMY = _HASHER.hash(secrets.token_urlsafe(16))
MIN_PASSWORD_LENGTH = 12
MAX_PASSWORD_LENGTH = 256


class WeakPasswordError(ValueError):
    pass


class BusyError(RuntimeError):
    """Trop de calculs argon2id en cours : la requête est refusée plutôt que mise en file."""


@contextmanager
def _slot() -> Iterator[None]:
    if not _SLOTS.acquire(timeout=_SLOT_WAIT_S):
        raise BusyError
    try:
        yield
    finally:
        _SLOTS.release()


def check_password_policy(password: str) -> None:
    if len(password) < MIN_PASSWORD_LENGTH:
        msg = f"le mot de passe doit compter au moins {MIN_PASSWORD_LENGTH} caractères"
        raise WeakPasswordError(msg)
    if len(password) > MAX_PASSWORD_LENGTH:
        msg = f"le mot de passe ne doit pas dépasser {MAX_PASSWORD_LENGTH} caractères"
        raise WeakPasswordError(msg)


def hash_password(password: str) -> str:
    check_password_policy(password)
    with _slot():
        return _HASHER.hash(password)


def verify_password(stored: str | None, password: str) -> bool:
    """Vrai si le mot de passe correspond ; durée comparable quand le compte n'existe pas."""
    if len(password) > MAX_PASSWORD_LENGTH:
        return False
    with _slot():
        try:
            return _HASHER.verify(stored or _DUMMY, password) and stored is not None
        except (VerificationError, InvalidHashError):
            return False


def needs_rehash(stored: str) -> bool:
    return _HASHER.check_needs_rehash(stored)


def rehash(password: str) -> str:
    """Nouvelle empreinte d'un mot de passe déjà vérifié (paramètres changés), sans la règle de
    longueur : un ancien mot de passe plus court ne doit pas faire échouer la connexion."""
    with _slot():
        return _HASHER.hash(password)


def new_token() -> str:
    """Jeton aléatoire de 256 bits (cookie de session, jeton CSRF)."""
    return secrets.token_urlsafe(32)


def token_id(token: str) -> str:
    """Identifiant stocké d'un jeton de session : son SHA-256, le jeton lui-même n'est jamais écrit."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def same(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def pseudonym(secret: str, user_id: int) -> str:
    """Pseudonyme stable d'un utilisateur dans le journal (F42) : HMAC-SHA256, non réversible sans la clé."""
    digest = hmac.new(secret.encode("utf-8"), f"utilisateur:{user_id}".encode(), hashlib.sha256)
    return digest.hexdigest()[:32]


ANONYMOUS = "anonyme"
