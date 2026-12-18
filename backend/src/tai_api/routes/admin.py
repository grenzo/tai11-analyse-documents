"""Administration : comptes et rôles (F41), indicateurs (F43), retours négatifs à traiter."""

from __future__ import annotations

import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import Engine

from tai_api import accounts, journal, security
from tai_api.accounts import Role, User
from tai_api.auth import Admin, get_db
from tai_api.errors import ApiError, not_found, problems
from tai_api.schemas import FeedbackOut, RowId, StatisticsOut, UserCreate, UserOut, UserUpdate

router = APIRouter(prefix="/api/v1/admin", tags=["administration"])
ADMIN_ERRORS = (401, 403, 404)


def user_out(user: User) -> UserOut:
    return UserOut(id=user.id, email=user.email, nom=user.nom, role=user.role, actif=user.actif)  # type: ignore[arg-type]


def last_admin() -> ApiError:
    return ApiError(
        409, "last_admin", "Dernier administrateur", "Il doit rester au moins un administrateur actif."
    )


def busy() -> ApiError:
    return ApiError(503, "busy", "Service occupé", "Trop de calculs de mots de passe en cours : réessayez.")


@router.get("/users", responses=problems(*ADMIN_ERRORS))
def list_users(_: Admin, db: Annotated[Engine, Depends(get_db)]) -> list[UserOut]:
    """Tous les comptes, actifs ou fermés."""
    with db.begin() as conn:
        return [user_out(user) for user in accounts.list_users(conn)]


@router.post("/users", status_code=status.HTTP_201_CREATED, responses=problems(*ADMIN_ERRORS, 409, 503))
def create_user(body: UserCreate, _: Admin, db: Annotated[Engine, Depends(get_db)]) -> UserOut:
    """Crée un compte (mot de passe de 12 caractères au moins, haché en argon2id)."""
    try:
        with db.begin() as conn:
            return user_out(accounts.create_user(conn, body.email, body.password, body.role, body.nom))
    except accounts.EmailTakenError:
        raise ApiError(
            409, "email_taken", "Adresse déjà prise", "Un compte utilise déjà cette adresse."
        ) from None
    except security.BusyError:
        raise busy() from None


@router.patch("/users/{user_id}", responses=problems(*ADMIN_ERRORS, 409, 503))
def update_user(
    user_id: RowId, body: UserUpdate, _: Admin, db: Annotated[Engine, Depends(get_db)]
) -> UserOut:
    """Change le rôle, le nom, l'état ou le mot de passe ; les sessions du compte sont fermées
    si ses droits changent. Le dernier administrateur actif ne peut être ni rétrogradé ni fermé."""
    try:
        with db.begin() as conn:
            accounts.lock_users(conn)
            target = accounts.get_user(conn, user_id)
            if target is None:
                raise not_found("Compte")
            demoted = body.role is not None and body.role != Role.ADMIN
            closing = target.role == Role.ADMIN and target.actif and (demoted or body.actif is False)
            if closing and accounts.count_admins(conn) <= 1:
                raise last_admin()
            updated = accounts.update_user(
                conn, user_id, role=body.role, actif=body.actif, nom=body.nom, password=body.password
            )
    except security.BusyError:
        raise busy() from None
    if updated is None:  # supprimé entre-temps
        raise not_found("Compte")
    return user_out(updated)


@router.get("/stats", responses=problems(*ADMIN_ERRORS))
def stats(
    _: Admin, db: Annotated[Engine, Depends(get_db)], days: Annotated[int, Query(ge=1, le=366)] = 30
) -> StatisticsOut:
    """Taux de succès et d'abstention, coût, latences p50/p95 sur les derniers jours (F43)."""
    with db.begin() as conn:
        s = journal.statistics(conn, days)
    handled = s.questions - s.errors
    return StatisticsOut(
        depuis=s.since,
        questions=s.questions,
        repondues=s.answered,
        vides=s.empty,
        clarifications=s.clarifications,
        abstentions=s.abstentions,
        erreurs=s.errors,
        taux_succes=(s.answered + s.empty) / s.questions if s.questions else None,
        taux_abstention=s.abstentions / handled if handled else None,
        cout_usd=s.cost_usd,
        latence_p50_ms=s.latency_p50_ms,
        latence_p95_ms=s.latency_p95_ms,
        retours_negatifs_a_traiter=s.negative_feedback,
    )


@router.get("/feedback", responses=problems(*ADMIN_ERRORS))
def pending_feedback(
    _: Admin,
    db: Annotated[Engine, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    note: Annotated[Literal["-1", "1"], Query(description="-1 : négatifs ; 1 : positifs.")] = "-1",
) -> list[FeedbackOut]:
    """Retours à traiter, les plus récents d'abord : négatifs (F43), ou positifs à promouvoir (F31)."""
    with db.begin() as conn:
        items = journal.pending_feedback(conn, note=int(note), limit=limit)
    return [
        FeedbackOut(
            request_id=item.request_id,
            question=item.question,
            statut=item.statut,
            sql=item.sql,
            commentaire=item.commentaire,
            cree_le=item.cree_le,
        )
        for item in items
    ]


@router.post(
    "/feedback/{request_id}/handled",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=problems(*ADMIN_ERRORS),
)
def mark_handled(request_id: uuid.UUID, _: Admin, db: Annotated[Engine, Depends(get_db)]) -> None:
    """Marque un retour comme traité."""
    with db.begin() as conn:
        if not journal.mark_handled(conn, request_id):
            raise not_found("Retour")
