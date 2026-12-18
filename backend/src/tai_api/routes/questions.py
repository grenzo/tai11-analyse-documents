"""Questions (contrat §8.1) et retours 👍/👎 : journal pseudonymisé et limite de débit (F42, NF8)."""

from __future__ import annotations

import threading
import time
import uuid
from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy import Engine

from nl2sql.contract import QuestionRequest, QuestionResponse
from nl2sql.engine import Engine as QuestionEngine
from nl2sql.engine import EngineError
from tai_api import journal, security
from tai_api.accounts import Session
from tai_api.auth import Reader, get_db, get_settings, optional_session
from tai_api.errors import ApiError, not_found, problems, unauthenticated
from tai_api.freshness import EngineRefresher
from tai_api.schemas import FeedbackRequest
from tai_api.settings import Settings

router = APIRouter(prefix="/api/v1/questions", tags=["questions"])
WINDOW = timedelta(hours=1)


def get_engine(request: Request) -> QuestionEngine:
    """Dépendance FastAPI : le moteur de l'application, à jour des imports et des exemples.

    À déclarer après le contrôle d'accès : la mise à jour coûte, un anonyme ne doit pas la lancer.
    """
    refresher: EngineRefresher = request.app.state.refresher
    return refresher.current(request.app.state)


def asker(request: Request, session: Annotated[Session | None, Depends(optional_session)]) -> Session | None:
    """Session de la personne qui pose la question ; None seulement en mode démonstration."""
    if request.app.state.db is not None and session is None:
        raise unauthenticated()
    return session


def pseudonym_of(settings: Settings, session: Session) -> str:
    secret = settings.pseudonym_secret
    if secret is None:  # exclu par Settings quand les comptes sont actifs
        msg = "TAI_PSEUDONYM_SECRET manquante"
        raise RuntimeError(msg)
    return security.pseudonym(secret.get_secret_value(), session.user.id)


@router.post("", responses=problems(400, 401, 403, 429, 500, 503))
def ask(
    body: QuestionRequest,
    request: Request,
    session: Annotated[Session | None, Depends(asker)],
    engine: Annotated[QuestionEngine, Depends(get_engine)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> QuestionResponse:
    """Pose une question en français et renvoie la réponse complète (F19, F23 à F30).

    Avec des comptes : session et jeton CSRF requis, 30 questions par heure et 2 à la fois
    par utilisateur (NF8), chaque question inscrite au journal sous un pseudonyme (F42).
    Dans tous les modes, au plus `TAI_ENGINE_CONCURRENCY` questions en cours par processus.
    """
    db: Engine | None = request.app.state.db
    slots: threading.BoundedSemaphore = request.app.state.engine_slots
    if not slots.acquire(blocking=False):
        raise ApiError(
            503,
            "busy",
            "Service occupé",
            "Trop de questions en cours sur le serveur : réessayez dans un instant.",
            headers={"Retry-After": "5"},
        )
    try:
        if db is None or session is None:
            return engine.ask(body)  # mode démonstration : ni comptes ni journal
        return _ask_and_journal(body, engine, db, pseudonym_of(settings, session), settings)
    finally:
        slots.release()


def _ask_and_journal(
    body: QuestionRequest, engine: QuestionEngine, db: Engine, user: str, settings: Settings
) -> QuestionResponse:
    with db.begin() as conn:
        reservation = journal.reserve(
            conn,
            user,
            body.question,
            limit=settings.questions_per_hour,
            window=WINDOW,
            in_flight=settings.questions_in_flight,
        )
    if reservation.row_id is None:
        if reservation.in_flight:
            raise ApiError(
                429,
                "question_in_progress",
                "Question déjà en cours",
                f"Au plus {settings.questions_in_flight} questions à la fois : attendez la réponse.",
                headers={"Retry-After": str(reservation.retry_after_s)},
            )
        raise ApiError(
            429,
            "rate_limited",
            "Limite de questions atteinte",
            f"Au plus {settings.questions_per_hour} questions par heure : réessayez plus tard.",
            headers={"Retry-After": str(reservation.retry_after_s)},
        )
    start = time.monotonic()
    try:
        response = engine.ask(body)
    except Exception as exc:
        code = exc.code if isinstance(exc, EngineError) else "internal_error"
        with db.begin() as conn:
            journal.fail(conn, reservation.row_id, code, int((time.monotonic() - start) * 1000))
        raise
    with db.begin() as conn:
        journal.complete(conn, reservation.row_id, response)
    return response


@router.post(
    "/{request_id}/feedback", status_code=status.HTTP_204_NO_CONTENT, responses=problems(401, 403, 404)
)
def feedback(
    request_id: uuid.UUID,
    body: FeedbackRequest,
    session: Reader,
    db: Annotated[Engine, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> None:
    """Retour 👍/👎 sur une de ses propres questions (F42) ; un nouveau retour remplace le précédent."""
    with db.begin() as conn:
        if journal.owner_of(conn, request_id) != pseudonym_of(settings, session):
            raise not_found("Question")  # 404 aussi pour la question d'un autre : rien à deviner
        journal.give_feedback(conn, request_id, body.note, body.commentaire.strip())
