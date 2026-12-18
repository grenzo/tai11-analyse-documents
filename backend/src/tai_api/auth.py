"""Dépendances d'authentification : session par cookie, CSRF, rôles (F41, NF8, T8 ; ADR 0007).

- Le cookie de session porte un jeton aléatoire de 256 bits ; la base n'en garde que le
  SHA-256. Cookie `HttpOnly`, `SameSite=Strict`, `Secure` (préfixe `__Host-`) hors développement.
- Toute requête qui écrit (POST, PATCH, PUT, DELETE) avec une session doit porter
  l'en-tête `X-CSRF-Token`, égal au jeton CSRF de la session (renvoyé par la connexion et
  par `GET /api/v1/auth/me`). La connexion elle-même n'a pas de session : FastAPI n'y lit
  que du JSON, qu'un formulaire d'un autre site ne peut pas envoyer sans pré-vol CORS.
- Les rôles sont ordonnés : lecteur < éditeur < administrateur.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, Request, Response
from sqlalchemy import Engine

from tai_api import accounts, security
from tai_api.accounts import Role, Session
from tai_api.errors import ApiError, accounts_disabled, forbidden, unauthenticated
from tai_api.settings import Settings

CSRF_HEADER = "X-CSRF-Token"
UNSAFE_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})
RANK = {Role.LECTEUR: 0, Role.EDITEUR: 1, Role.ADMIN: 2}


def cookie_name(settings: Settings) -> str:
    # `__Host-` : le navigateur refuse le cookie s'il n'est pas Secure, sur `/`, sans domaine.
    return "__Host-tai_session" if settings.cookie_secure else "tai_session"


def get_settings(request: Request) -> Settings:
    settings: Settings = request.app.state.settings
    return settings


def get_db(request: Request) -> Engine:
    """Base du schéma `app` ; 404 `accounts_disabled` en mode démonstration."""
    db: Engine | None = request.app.state.db
    if db is None:
        raise accounts_disabled()
    return db


def set_session_cookie(response: Response, settings: Settings, session: Session) -> None:
    response.set_cookie(
        cookie_name(settings),
        session.token,
        max_age=settings.session_hours * 3600,
        path="/",
        secure=settings.cookie_secure,
        httponly=True,
        samesite="strict",
    )


def clear_session_cookie(response: Response, settings: Settings) -> None:
    response.delete_cookie(
        cookie_name(settings), path="/", secure=settings.cookie_secure, httponly=True, samesite="strict"
    )


def optional_session(request: Request) -> Session | None:
    """Session du cookie, ou None (pas de cookie, jeton inconnu ou expiré, compte fermé)."""
    db: Engine | None = request.app.state.db
    if db is None:
        return None
    token = request.cookies.get(cookie_name(get_settings(request)))
    if not token or len(token) > 128:
        return None
    with db.begin() as conn:
        session = accounts.find_session(conn, token)
    if session is not None and request.method in UNSAFE_METHODS:
        sent = request.headers.get(CSRF_HEADER, "")
        if not sent or not security.same(sent, session.csrf):
            raise ApiError(
                403, "csrf_failed", "Requête refusée", f"En-tête {CSRF_HEADER} absent ou invalide."
            )
    return session


def current_session(
    session: Annotated[Session | None, Depends(optional_session)], db: Annotated[Engine, Depends(get_db)]
) -> Session:
    del db  # dépendance gardée pour le 404 du mode démonstration
    if session is None:
        raise unauthenticated()
    return session


def require(role: str) -> Callable[[Session], Session]:
    """Dépendance : session d'un compte de rang au moins égal à `role`."""
    minimum = RANK[role]

    def dependency(session: Annotated[Session, Depends(current_session)]) -> Session:
        if RANK.get(session.user.role, -1) < minimum:
            raise forbidden()
        return session

    return dependency


Reader = Annotated[Session, Depends(require(Role.LECTEUR))]
Editor = Annotated[Session, Depends(require(Role.EDITEUR))]
Admin = Annotated[Session, Depends(require(Role.ADMIN))]
