"""Comptes, sessions et tentatives de connexion (F41, NF8), sur le schéma `app`."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import Connection, delete, func, insert, select, text, update
from sqlalchemy.exc import IntegrityError

from tai_api import security
from tai_api.db import sessions, tentatives_connexion, utilisateurs


class Role:
    ADMIN = "admin"
    EDITEUR = "editeur"
    LECTEUR = "lecteur"
    ALL = (ADMIN, EDITEUR, LECTEUR)


@dataclass(frozen=True)
class User:
    id: int
    email: str
    nom: str
    role: str
    actif: bool


@dataclass(frozen=True)
class Session:
    token: str  # à poser dans le cookie ; seul son SHA-256 est en base
    csrf: str
    user: User
    expires: datetime


class EmailTakenError(ValueError):
    pass


MAX_SESSIONS = 10  # sessions ouvertes par compte (plusieurs navigateurs, pas des milliers)


def check_connection_role(conn: Connection) -> None:
    """Refuse de démarrer si l'API se connecte avec un rôle trop puissant (superutilisateur,
    propriétaire du schéma) au lieu de `app_rw` : la séparation des rôles ne vaudrait plus rien."""
    row = conn.execute(
        text(
            "SELECT r.rolsuper OR r.rolbypassrls OR r.rolcreaterole, "
            "has_schema_privilege(current_user, 'app', 'CREATE'), "
            "has_schema_privilege(current_user, 'core', 'USAGE') "
            "FROM pg_roles r WHERE r.rolname = current_user"
        )
    ).one()
    if any(row):
        msg = (
            "TAI_DATABASE_URL doit utiliser le rôle app_rw (migration 0005) : le rôle courant est "
            "superutilisateur, propriétaire du schéma app ou lit les données d'ingestion"
        )
        raise RuntimeError(msg)


def normalize_email(email: str) -> str:
    return email.strip().lower()


def _user(row: object) -> User:
    return User(row.id, row.email, row.nom, row.role, row.actif)  # type: ignore[attr-defined]


_USER_COLUMNS = (
    utilisateurs.c.id,
    utilisateurs.c.email,
    utilisateurs.c.nom,
    utilisateurs.c.role,
    utilisateurs.c.actif,
)


def create_user(conn: Connection, email: str, password: str, role: str, nom: str = "") -> User:
    if role not in Role.ALL:
        msg = f"rôle inconnu : {role}"
        raise ValueError(msg)
    email = normalize_email(email)
    if conn.execute(select(utilisateurs.c.id).where(utilisateurs.c.email == email)).first():
        raise EmailTakenError(email)
    statement = (
        insert(utilisateurs)
        .values(email=email, nom=nom.strip(), role=role, mot_de_passe=security.hash_password(password))
        .returning(*_USER_COLUMNS)
    )
    try:
        row = conn.execute(statement).one()
    except IntegrityError:  # création concurrente de la même adresse
        raise EmailTakenError(email) from None
    return _user(row)


def list_users(conn: Connection) -> list[User]:
    return [_user(row) for row in conn.execute(select(*_USER_COLUMNS).order_by(utilisateurs.c.id))]


def get_user(conn: Connection, user_id: int) -> User | None:
    row = conn.execute(select(*_USER_COLUMNS).where(utilisateurs.c.id == user_id)).first()
    return _user(row) if row else None


def update_user(
    conn: Connection,
    user_id: int,
    *,
    role: str | None = None,
    actif: bool | None = None,
    nom: str | None = None,
    password: str | None = None,
) -> User | None:
    values: dict[str, object] = {}
    if role is not None:
        if role not in Role.ALL:
            msg = f"rôle inconnu : {role}"
            raise ValueError(msg)
        values["role"] = role
    if actif is not None:
        values["actif"] = actif
    if nom is not None:
        values["nom"] = nom.strip()
    if password is not None:
        values["mot_de_passe"] = security.hash_password(password)
    if values:
        conn.execute(update(utilisateurs).where(utilisateurs.c.id == user_id).values(**values))
    if actif is False or role is not None or password is not None:
        # Droits changés ou compte fermé : les sessions ouvertes ne survivent pas.
        conn.execute(delete(sessions).where(sessions.c.utilisateur_id == user_id))
    return get_user(conn, user_id)


def lock_users(conn: Connection) -> None:
    """Sérialise les changements de rôle ou d'état : deux administrateurs qui se rétrogradent
    en même temps ne peuvent pas tous deux passer le contrôle du dernier administrateur."""
    conn.execute(select(func.pg_advisory_xact_lock(func.hashtextextended("comptes", 0))))


def count_admins(conn: Connection) -> int:
    query = select(func.count()).where(utilisateurs.c.role == Role.ADMIN, utilisateurs.c.actif)
    return int(conn.execute(query).scalar_one())


# --- Connexion -------------------------------------------------------------------------


def lock_login(conn: Connection, email: str) -> bool:
    """Verrou de la transaction sur cette adresse : une seule tentative à la fois (NF8).

    Sans lui, des tentatives lancées en parallèle liraient toutes le même compteur
    d'échecs avant qu'aucune ne soit notée. Non bloquant : une tentative concurrente est
    refusée tout de suite au lieu d'occuper une connexion de la réserve.
    """
    key = func.hashtextextended(f"connexion:{email}", 0)
    return bool(conn.execute(select(func.pg_try_advisory_xact_lock(key))).scalar_one())


def recent_failures(conn: Connection, *, email: str, ip: str, since: datetime) -> tuple[int, int]:
    """Échecs récents pour cette adresse et pour cette IP (NF8)."""
    failed = tentatives_connexion.c.succes.is_(False) & (tentatives_connexion.c.cree_le >= since)
    by_email = conn.execute(select(func.count()).where(failed, tentatives_connexion.c.email == email))
    by_ip = conn.execute(select(func.count()).where(failed, tentatives_connexion.c.ip == ip)) if ip else None
    return int(by_email.scalar_one()), int(by_ip.scalar_one()) if by_ip else 0


def authenticate(conn: Connection, email: str, password: str, *, ip: str) -> User | None:
    """Compte actif dont le mot de passe correspond, ou None ; chaque tentative est notée."""
    email = normalize_email(email)
    row = conn.execute(
        select(*_USER_COLUMNS, utilisateurs.c.mot_de_passe).where(utilisateurs.c.email == email)
    ).first()
    ok = security.verify_password(row.mot_de_passe if row else None, password) and bool(row and row.actif)
    conn.execute(insert(tentatives_connexion).values(email=email[:320], ip=ip[:64], succes=ok))
    if not ok or row is None:
        return None
    if security.needs_rehash(row.mot_de_passe):
        new_hash = security.rehash(password)
        conn.execute(update(utilisateurs).where(utilisateurs.c.id == row.id).values(mot_de_passe=new_hash))
    return _user(row)


def open_session(conn: Connection, user: User, *, hours: int) -> Session:
    token, csrf = security.new_token(), security.new_token()
    expires = conn.execute(
        insert(sessions)
        .values(
            id=security.token_id(token),
            utilisateur_id=user.id,
            csrf=csrf,
            expire_le=func.now() + timedelta(hours=hours),
        )
        .returning(sessions.c.expire_le)
    ).scalar_one()
    # Au plus MAX_SESSIONS par compte : les plus anciennes sont fermées, les expirées supprimées.
    keep = (
        select(sessions.c.id)
        .where(sessions.c.utilisateur_id == user.id, sessions.c.expire_le > func.now())
        .order_by(sessions.c.cree_le.desc(), sessions.c.expire_le.desc())
        .limit(MAX_SESSIONS)
    )
    conn.execute(delete(sessions).where(sessions.c.utilisateur_id == user.id, sessions.c.id.not_in(keep)))
    return Session(token=token, csrf=csrf, user=user, expires=expires)


def find_session(conn: Connection, token: str) -> Session | None:
    row = conn.execute(
        select(*_USER_COLUMNS, sessions.c.csrf, sessions.c.expire_le)
        .join(utilisateurs, utilisateurs.c.id == sessions.c.utilisateur_id)
        .where(
            sessions.c.id == security.token_id(token), sessions.c.expire_le > func.now(), utilisateurs.c.actif
        )
    ).first()
    if row is None:
        return None
    return Session(token=token, csrf=row.csrf, user=_user(row), expires=row.expire_le)


def close_session(conn: Connection, token: str) -> None:
    conn.execute(delete(sessions).where(sessions.c.id == security.token_id(token)))
