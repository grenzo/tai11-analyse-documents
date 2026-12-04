"""Connexion, déconnexion et compte courant (F41, NF8)."""

from __future__ import annotations

import ipaddress
import threading
from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy import Engine, func, select

from tai_api import accounts, security
from tai_api.accounts import Session
from tai_api.auth import (
    clear_session_cookie,
    cookie_name,
    current_session,
    get_db,
    get_settings,
    set_session_cookie,
)
from tai_api.errors import ApiError, problems
from tai_api.schemas import LoginRequest, SessionOut, UserOut
from tai_api.settings import Settings

router = APIRouter(prefix="/api/v1/auth", tags=["comptes"])
# Connexions traitées en même temps par processus, prises avant toute connexion à la base :
# une rafale de tentatives n'occupe ni toute la réserve de connexions ni tous les fils.
_LOGIN_SLOTS = threading.BoundedSemaphore(4)
_LOGIN_WAIT_S = 2.0
UNKNOWN_IP = "inconnue"


def session_out(session: Session) -> SessionOut:
    user = session.user
    return SessionOut(
        user=UserOut(id=user.id, email=user.email, nom=user.nom, role=user.role, actif=user.actif),  # type: ignore[arg-type]
        csrf_token=session.csrf,
        expires_at=session.expires,
    )


def client_ip(request: Request) -> str:
    """Clé de la limite par IP : l'adresse du client, ramenée à son /64 en IPv6.

    Derrière le proxy de production, uvicorn ne croit `X-Forwarded-For` que pour les adresses
    de `--forwarded-allow-ips` (l'IP du proxy, jamais `*`) ; sans cela, tous les clients
    partageraient l'IP du proxy. Un client sans adresse (socket Unix) compte comme « inconnue ».
    """
    host = request.client.host if request.client else ""
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return host[:64] or UNKNOWN_IP
    if address.version == 6:
        return str(ipaddress.ip_network(f"{address}/64", strict=False))
    return str(address)


def busy() -> ApiError:
    return ApiError(
        503, "busy", "Service occupé", "Trop de connexions simultanées : réessayez dans un instant."
    )


@router.post("/login", responses=problems(401, 404, 415, 429, 503))
def login(
    body: LoginRequest,
    request: Request,
    response: Response,
    db: Annotated[Engine, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> SessionOut:
    """Ouvre une session : cookie HttpOnly et jeton CSRF (10 échecs par 15 min et par adresse, NF8)."""
    media_type = request.headers.get("content-type", "").split(";")[0].strip().lower()
    if media_type != "application/json":  # CSRF de connexion : seul le JSON exige un pré-vol CORS
        raise ApiError(415, "unsupported_media_type", "Format refusé", "Corps attendu en application/json.")
    if not _LOGIN_SLOTS.acquire(timeout=_LOGIN_WAIT_S):
        raise busy()
    try:
        return _login(body, request, response, db, settings)
    finally:
        _LOGIN_SLOTS.release()


def _login(
    body: LoginRequest, request: Request, response: Response, db: Engine, settings: Settings
) -> SessionOut:
    email, ip = accounts.normalize_email(body.email), client_ip(request)
    window = timedelta(minutes=settings.login_window_minutes)
    too_many = ApiError(
        429,
        "too_many_attempts",
        "Trop de tentatives",
        "Trop d'échecs de connexion : réessayez plus tard.",
        headers={"Retry-After": str(int(window.total_seconds()))},
    )
    with db.begin() as conn:
        if not accounts.lock_login(conn, email):
            raise too_many
        since = conn.execute(select(func.now() - window)).scalar_one()
        by_email, by_ip = accounts.recent_failures(conn, email=email, ip=ip, since=since)
        if by_email >= settings.login_attempts or by_ip >= settings.login_attempts_per_ip:
            raise too_many
        try:
            user = accounts.authenticate(conn, email, body.password, ip=ip)
        except security.BusyError:
            raise busy() from None
    if user is None:
        # Un seul message, que le compte existe, soit fermé ou que le mot de passe soit faux.
        raise ApiError(401, "invalid_credentials", "Connexion refusée", "Adresse ou mot de passe incorrect.")
    with db.begin() as conn:
        previous = request.cookies.get(cookie_name(settings))
        if previous:
            accounts.close_session(conn, previous)  # pas de fixation de session
        session = accounts.open_session(conn, user, hours=settings.session_hours)
    set_session_cookie(response, settings, session)
    return session_out(session)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT, responses=problems(401, 403, 404))
def logout(
    response: Response,
    session: Annotated[Session, Depends(current_session)],
    db: Annotated[Engine, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> None:
    """Ferme la session courante (jeton CSRF requis)."""
    with db.begin() as conn:
        accounts.close_session(conn, session.token)
    clear_session_cookie(response, settings)


@router.get("/me", responses=problems(401, 404))
def me(session: Annotated[Session, Depends(current_session)]) -> SessionOut:
    """Compte connecté et jeton CSRF, pour reprendre la session après un rechargement de page."""
    return session_out(session)
