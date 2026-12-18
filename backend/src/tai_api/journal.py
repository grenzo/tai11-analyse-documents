"""Journal des questions (F42), retours (F42), statistiques d'administration (F43), purge (NF9)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import Connection, delete, func, insert, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert

from nl2sql.contract import QuestionResponse
from tai_api.db import journal_questions, retours, sessions, tentatives_connexion

ERROR_STATUS = "erreur"


PENDING_STATUS = "en_cours"


# Au-delà, une ligne `en_cours` est tenue pour abandonnée (processus arrêté pendant la question) :
# l'échéance d'une question est de 90 s (NL2SQL_DEADLINE_S).
IN_FLIGHT_WINDOW = timedelta(minutes=5)


@dataclass(frozen=True)
class Reservation:
    row_id: int | None  # ligne réservée dans le journal, ou None si une limite est atteinte
    retry_after_s: int = 0
    in_flight: bool = False  # refus dû aux questions déjà en cours, et non à la limite horaire


def reserve(
    conn: Connection, user: str, question: str, *, limit: int, window: timedelta, in_flight: int = 2
) -> Reservation:
    """Réserve une place dans la limite de débit (NF8) et ouvre la ligne du journal (F42).

    Un verrou consultatif par utilisateur, tenu jusqu'à la fin de la transaction, rend le
    couple « compter puis insérer » atomique : deux questions simultanées ne passent pas
    toutes deux la dernière place. La question est ensuite posée hors transaction.
    Au plus `in_flight` questions de l'utilisateur peuvent être en cours en même temps.
    """
    conn.execute(select(func.pg_advisory_xact_lock(func.hashtextextended(f"journal:{user}", 0))))
    now = conn.execute(select(func.now())).scalar_one()
    pending = conn.execute(
        select(func.count()).where(
            journal_questions.c.utilisateur == user,
            journal_questions.c.statut == PENDING_STATUS,
            journal_questions.c.cree_le >= now - IN_FLIGHT_WINDOW,
        )
    ).scalar_one()
    if pending >= in_flight:
        return Reservation(None, 5, in_flight=True)
    count, oldest = questions_since(conn, user, now - window)
    if count >= limit:
        retry = (oldest + window - now).total_seconds() if oldest else window.total_seconds()
        return Reservation(None, max(1, int(retry) + 1))
    row_id = conn.execute(
        insert(journal_questions)
        .values(request_id=uuid.uuid4(), utilisateur=user, question=question, statut=PENDING_STATUS)
        .returning(journal_questions.c.id)
    ).scalar_one()
    return Reservation(int(row_id))


def complete(conn: Connection, row_id: int, response: QuestionResponse) -> None:
    meta, confidence = response.meta, response.confidence
    conn.execute(
        update(journal_questions)
        .where(journal_questions.c.id == row_id)
        .values(
            request_id=uuid.UUID(meta.request_id),
            statut=response.status.value,
            strategie=meta.strategy,
            empreinte=meta.strategy_hash,
            modele=meta.model,
            sql=response.sql,
            confiance=confidence.score if confidence else None,
            niveau_confiance=confidence.level.value if confidence else None,
            latence_ms=meta.latency_ms,
            tokens_in=meta.tokens_in,
            tokens_out=meta.tokens_out,
            cout_usd=meta.cost_usd,
        )
    )


def fail(conn: Connection, row_id: int, code: str, latency_ms: int) -> None:
    """Question sans réponse (quota, panne) : elle reste comptée dans la limite de débit."""
    conn.execute(
        update(journal_questions)
        .where(journal_questions.c.id == row_id)
        .values(statut=ERROR_STATUS, erreur=code, latence_ms=latency_ms)
    )


def questions_since(conn: Connection, user: str, since: datetime) -> tuple[int, datetime | None]:
    """Nombre de questions de l'utilisateur depuis `since`, et la plus ancienne d'entre elles."""
    row = conn.execute(
        select(func.count(), func.min(journal_questions.c.cree_le)).where(
            journal_questions.c.utilisateur == user, journal_questions.c.cree_le >= since
        )
    ).one()
    return int(row[0]), row[1]


def owner_of(conn: Connection, request_id: uuid.UUID) -> str | None:
    query = select(journal_questions.c.utilisateur).where(journal_questions.c.request_id == request_id)
    return conn.execute(query).scalar_one_or_none()


def give_feedback(conn: Connection, request_id: uuid.UUID, note: int, comment: str) -> None:
    """Un retour par question ; un nouveau retour remplace le précédent et repasse « à traiter »."""
    statement = pg_insert(retours).values(request_id=request_id, note=note, commentaire=comment)
    conn.execute(
        statement.on_conflict_do_update(
            index_elements=[retours.c.request_id],
            set_={"note": note, "commentaire": comment, "traite": False, "cree_le": func.now()},
        )
    )


@dataclass(frozen=True)
class FeedbackItem:
    request_id: uuid.UUID
    question: str
    statut: str
    sql: str | None
    commentaire: str
    cree_le: datetime


def pending_feedback(conn: Connection, *, note: int = -1, limit: int = 50) -> list[FeedbackItem]:
    """Retours à traiter d'une note donnée, les plus récents d'abord (F43 ; F31 pour les positifs)."""
    rows = conn.execute(
        select(
            retours.c.request_id,
            journal_questions.c.question,
            journal_questions.c.statut,
            journal_questions.c.sql,
            retours.c.commentaire,
            retours.c.cree_le,
        )
        .join(journal_questions, journal_questions.c.request_id == retours.c.request_id)
        .where(retours.c.note == note, retours.c.traite.is_(False))
        .order_by(retours.c.cree_le.desc())
        .limit(limit)
    )
    return [FeedbackItem(*row) for row in rows]


def mark_handled(conn: Connection, request_id: uuid.UUID) -> bool:
    result = conn.execute(update(retours).where(retours.c.request_id == request_id).values(traite=True))
    return result.rowcount > 0


@dataclass(frozen=True)
class Statistics:
    since: datetime
    questions: int
    answered: int
    empty: int
    clarifications: int
    abstentions: int
    errors: int
    cost_usd: float
    latency_p50_ms: int | None
    latency_p95_ms: int | None
    negative_feedback: int


def statistics(conn: Connection, days: int) -> Statistics:
    """Indicateurs de la page d'administration sur les `days` derniers jours (F43)."""
    since = conn.execute(select(func.now() - timedelta(days=days))).scalar_one()
    status = journal_questions.c.statut
    recent = (journal_questions.c.cree_le >= since) & (status != PENDING_STATUS)
    row = conn.execute(
        select(
            func.count(),
            func.count().filter(status == "answered"),
            func.count().filter(status == "empty"),
            func.count().filter(status == "clarification"),
            func.count().filter(status == "abstention"),
            func.count().filter(status == ERROR_STATUS),
            func.coalesce(func.sum(journal_questions.c.cout_usd), 0),
            func.percentile_disc(0.5)
            .within_group(journal_questions.c.latence_ms)
            .filter(status != ERROR_STATUS),
            func.percentile_disc(0.95)
            .within_group(journal_questions.c.latence_ms)
            .filter(status != ERROR_STATUS),
        ).where(recent)
    ).one()
    negatives = conn.execute(
        select(func.count()).where(retours.c.note == -1, retours.c.traite.is_(False))
    ).scalar_one()
    return Statistics(
        since=since,
        questions=int(row[0]),
        answered=int(row[1]),
        empty=int(row[2]),
        clarifications=int(row[3]),
        abstentions=int(row[4]),
        errors=int(row[5]),
        cost_usd=float(row[6]),
        latency_p50_ms=None if row[7] is None else int(row[7]),
        latency_p95_ms=None if row[8] is None else int(row[8]),
        negative_feedback=int(negatives),
    )


@dataclass(frozen=True)
class Purged:
    questions: int
    sessions: int
    attempts: int


def purge(conn: Connection, *, retention_days: int) -> Purged:
    """Applique la conservation (NF9) : journal et retours au-delà de 12 mois, sessions expirées,
    tentatives de connexion de plus d'un jour."""
    questions = conn.execute(
        delete(journal_questions).where(
            journal_questions.c.cree_le < func.now() - timedelta(days=retention_days)
        )
    ).rowcount
    expired = conn.execute(delete(sessions).where(sessions.c.expire_le <= func.now())).rowcount
    attempts = conn.execute(
        delete(tentatives_connexion).where(tentatives_connexion.c.cree_le < func.now() - timedelta(days=1))
    ).rowcount
    return Purged(questions=questions, sessions=expired, attempts=attempts)
