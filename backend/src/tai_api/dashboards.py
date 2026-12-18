"""Tableaux de bord, widgets et partages (F33 à F37), sur le schéma `app`.

Un tableau de bord appartient à un compte ; les autres n'y accèdent que par un partage
explicite, en lecture (T8). L'administrateur n'a pas d'accès particulier.
"""

from __future__ import annotations

import uuid
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from sqlalchemy import ColumnElement, Connection, Select, Table, delete, func, insert, or_, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert

from nl2sql.contract import ChartSuggestion, ChartType
from tai_api.db import journal_questions, partages, tableaux_de_bord, utilisateurs, widgets

MAX_DASHBOARDS = 50  # par compte
MAX_WIDGETS = 30  # par tableau de bord
MAX_SHARES = 100  # par tableau de bord
GRID_COLUMNS = 12
MAX_Y = 1000
# Taille initiale (largeur, hauteur) d'un widget épinglé ; le propriétaire la change ensuite.
KPI_SIZE = (3, 3)
DEFAULT_SIZE = (6, 6)


class LimitReachedError(RuntimeError):
    """Nombre maximal de tableaux de bord, de widgets ou de partages atteint."""


@dataclass(frozen=True)
class Dashboard:
    id: uuid.UUID
    titre: str
    proprietaire_id: int
    proprietaire: str  # nom affiché, ou adresse à défaut
    nb_widgets: int
    modifie_le: datetime


@dataclass(frozen=True)
class Widget:
    id: uuid.UUID
    titre: str
    question: str
    sql: str
    graphique: ChartSuggestion
    niveau_confiance: str | None
    x: int
    y: int
    largeur: int
    hauteur: int


@dataclass(frozen=True)
class Pinnable:
    """Réponse du journal qu'un widget peut reprendre."""

    question: str
    sql: str
    niveau_confiance: str | None


@dataclass(frozen=True)
class Position:
    id: uuid.UUID
    x: int
    y: int
    largeur: int
    hauteur: int


@dataclass(frozen=True)
class Share:
    utilisateur_id: int
    email: str
    nom: str


def _lock(conn: Connection, key: str) -> None:
    """Sérialise « compter puis insérer » jusqu'à la fin de la transaction."""
    conn.execute(select(func.pg_advisory_xact_lock(func.hashtextextended(key, 0))))


def _count(conn: Connection, table: Table, condition: ColumnElement[bool]) -> int:
    count: int = conn.execute(select(func.count()).select_from(table).where(condition)).scalar_one()
    return count


def _dashboard(row: Any) -> Dashboard:
    return Dashboard(*row)


# --- Tableaux de bord --------------------------------------------------------------------


def _dashboards() -> Select[Any]:
    nb_widgets = select(func.count()).where(widgets.c.tableau_id == tableaux_de_bord.c.id).scalar_subquery()
    return select(
        tableaux_de_bord.c.id,
        tableaux_de_bord.c.titre,
        tableaux_de_bord.c.proprietaire_id,
        func.coalesce(func.nullif(utilisateurs.c.nom, ""), utilisateurs.c.email),
        nb_widgets,
        tableaux_de_bord.c.modifie_le,
    ).join(utilisateurs, utilisateurs.c.id == tableaux_de_bord.c.proprietaire_id)


def _shared_with(user_id: int) -> Select[Any]:
    """Tableaux partagés avec ce compte, tant que le compte du propriétaire est ouvert."""
    owner = tableaux_de_bord.join(utilisateurs, utilisateurs.c.id == tableaux_de_bord.c.proprietaire_id)
    return (
        select(partages.c.tableau_id)
        .join(owner, tableaux_de_bord.c.id == partages.c.tableau_id)
        .where(partages.c.utilisateur_id == user_id, utilisateurs.c.actif)
        .correlate(None)
    )


def list_for(conn: Connection, user_id: int) -> list[Dashboard]:
    """Tableaux du compte et tableaux partagés avec lui, les plus récemment modifiés d'abord."""
    rows = conn.execute(
        _dashboards()
        .where(
            or_(
                tableaux_de_bord.c.proprietaire_id == user_id,
                tableaux_de_bord.c.id.in_(_shared_with(user_id)),
            )
        )
        .order_by(tableaux_de_bord.c.modifie_le.desc(), tableaux_de_bord.c.id)
    )
    return [_dashboard(row) for row in rows]


def find(conn: Connection, dashboard_id: uuid.UUID, *, lock: bool = False) -> Dashboard | None:
    query = _dashboards().where(tableaux_de_bord.c.id == dashboard_id)
    if lock:
        query = query.with_for_update(of=tableaux_de_bord)
    row = conn.execute(query).first()
    return _dashboard(row) if row else None


def is_shared_with(conn: Connection, dashboard_id: uuid.UUID, user_id: int) -> bool:
    query = _shared_with(user_id).where(partages.c.tableau_id == dashboard_id)
    return conn.execute(query).first() is not None


def create(conn: Connection, owner_id: int, title: str) -> uuid.UUID:
    _lock(conn, f"tableaux:{owner_id}")
    owned = _count(conn, tableaux_de_bord, tableaux_de_bord.c.proprietaire_id == owner_id)
    if owned >= MAX_DASHBOARDS:
        raise LimitReachedError
    created: uuid.UUID = conn.execute(
        insert(tableaux_de_bord)
        .values(proprietaire_id=owner_id, titre=title)
        .returning(tableaux_de_bord.c.id)
    ).scalar_one()
    return created


def rename(conn: Connection, dashboard_id: uuid.UUID, title: str) -> None:
    conn.execute(
        update(tableaux_de_bord)
        .where(tableaux_de_bord.c.id == dashboard_id)
        .values(titre=title, modifie_le=func.now())
    )


def remove(conn: Connection, dashboard_id: uuid.UUID) -> None:
    conn.execute(delete(tableaux_de_bord).where(tableaux_de_bord.c.id == dashboard_id))


def _touch(conn: Connection, dashboard_id: uuid.UUID) -> None:
    conn.execute(
        update(tableaux_de_bord).where(tableaux_de_bord.c.id == dashboard_id).values(modifie_le=func.now())
    )


# --- Widgets -----------------------------------------------------------------------------

_WIDGET = (
    widgets.c.id,
    widgets.c.titre,
    widgets.c.question,
    widgets.c.sql,
    widgets.c.graphique,
    widgets.c.niveau_confiance,
    widgets.c.x,
    widgets.c.y,
    widgets.c.largeur,
    widgets.c.hauteur,
)


def _widget(row: Sequence[object]) -> Widget:
    values = list(row)
    values[4] = ChartSuggestion.model_validate(values[4])
    return Widget(*values)  # type: ignore[arg-type]


def list_widgets(conn: Connection, dashboard_id: uuid.UUID) -> list[Widget]:
    rows = conn.execute(
        select(*_WIDGET)
        .where(widgets.c.tableau_id == dashboard_id)
        .order_by(widgets.c.y, widgets.c.x, widgets.c.cree_le)
    )
    return [_widget(tuple(row)) for row in rows]


def find_widget(conn: Connection, dashboard_id: uuid.UUID, widget_id: uuid.UUID) -> Widget | None:
    row = conn.execute(
        select(*_WIDGET).where(widgets.c.tableau_id == dashboard_id, widgets.c.id == widget_id)
    ).first()
    return _widget(tuple(row)) if row else None


def pinnable(conn: Connection, request_id: uuid.UUID, pseudonym: str) -> Pinnable | None:
    """Réponse non vide de cet utilisateur dans le journal ; None si elle n'est pas à lui.

    La requête épinglée vient du journal, écrit par le serveur, et jamais du navigateur.
    """
    row = conn.execute(
        select(
            journal_questions.c.question, journal_questions.c.sql, journal_questions.c.niveau_confiance
        ).where(
            journal_questions.c.request_id == request_id,
            journal_questions.c.utilisateur == pseudonym,
            journal_questions.c.statut == "answered",
            journal_questions.c.sql.is_not(None),
        )
    ).first()
    return Pinnable(*row) if row else None


def pin(
    conn: Connection, dashboard_id: uuid.UUID, answer: Pinnable, title: str, chart: ChartSuggestion
) -> Widget:
    """Ajoute un widget sous les autres."""
    _lock(conn, f"widgets:{dashboard_id}")
    mine = widgets.c.tableau_id == dashboard_id
    count, bottom = conn.execute(
        select(func.count(), func.coalesce(func.max(widgets.c.y + widgets.c.hauteur), 0)).where(mine)
    ).one()
    if count >= MAX_WIDGETS:
        raise LimitReachedError
    width, height = KPI_SIZE if chart.type is ChartType.KPI else DEFAULT_SIZE
    row = conn.execute(
        insert(widgets)
        .values(
            tableau_id=dashboard_id,
            titre=title,
            question=answer.question,
            sql=answer.sql,
            graphique=chart.model_dump(mode="json"),
            niveau_confiance=answer.niveau_confiance,
            x=0,
            y=min(int(bottom), MAX_Y),
            largeur=width,
            hauteur=height,
        )
        .returning(*_WIDGET)
    ).one()
    _touch(conn, dashboard_id)
    return _widget(tuple(row))


def update_widget(
    conn: Connection,
    dashboard_id: uuid.UUID,
    widget_id: uuid.UUID,
    *,
    title: str | None,
    chart: ChartSuggestion | None,
) -> Widget | None:
    values: dict[str, object] = {}
    if title is not None:
        values["titre"] = title
    if chart is not None:
        values["graphique"] = chart.model_dump(mode="json")
    if not values:
        return find_widget(conn, dashboard_id, widget_id)
    row = conn.execute(
        update(widgets)
        .where(widgets.c.tableau_id == dashboard_id, widgets.c.id == widget_id)
        .values(**values)
        .returning(*_WIDGET)
    ).first()
    if row is None:
        return None
    _touch(conn, dashboard_id)
    return _widget(tuple(row))


def remove_widget(conn: Connection, dashboard_id: uuid.UUID, widget_id: uuid.UUID) -> bool:
    removed = conn.execute(
        delete(widgets).where(widgets.c.tableau_id == dashboard_id, widgets.c.id == widget_id)
    ).rowcount
    if removed:
        _touch(conn, dashboard_id)
    return removed > 0


def arrange(conn: Connection, dashboard_id: uuid.UUID, positions: Sequence[Position]) -> bool:
    """Enregistre la disposition (F34) ; faux, sans rien changer, si un widget n'est pas du tableau."""
    known = set(
        conn.execute(select(widgets.c.id).where(widgets.c.tableau_id == dashboard_id).with_for_update())
        .scalars()
        .all()
    )
    if any(position.id not in known for position in positions):
        return False
    for position in positions:
        conn.execute(
            update(widgets)
            .where(widgets.c.tableau_id == dashboard_id, widgets.c.id == position.id)
            .values(x=position.x, y=position.y, largeur=position.largeur, hauteur=position.hauteur)
        )
    _touch(conn, dashboard_id)
    return True


# --- Partages (F37) ----------------------------------------------------------------------


def list_shares(conn: Connection, dashboard_id: uuid.UUID) -> list[Share]:
    rows = conn.execute(
        select(utilisateurs.c.id, utilisateurs.c.email, utilisateurs.c.nom)
        .join(partages, partages.c.utilisateur_id == utilisateurs.c.id)
        .where(partages.c.tableau_id == dashboard_id)
        .order_by(utilisateurs.c.email)
    )
    return [Share(*row) for row in rows]


def share(conn: Connection, dashboard_id: uuid.UUID, email: str) -> Share | None:
    """Partage en lecture avec un compte actif ; None si l'adresse n'en désigne aucun."""
    target = conn.execute(
        select(utilisateurs.c.id, utilisateurs.c.email, utilisateurs.c.nom).where(
            utilisateurs.c.email == email, utilisateurs.c.actif
        )
    ).first()
    if target is None:
        return None
    _lock(conn, f"partages:{dashboard_id}")
    already = partages.c.tableau_id == dashboard_id, partages.c.utilisateur_id == target.id
    if conn.execute(select(partages.c.tableau_id).where(*already)).first() is None:
        shares = _count(conn, partages, partages.c.tableau_id == dashboard_id)
        if shares >= MAX_SHARES:
            raise LimitReachedError
    conn.execute(
        pg_insert(partages).values(tableau_id=dashboard_id, utilisateur_id=target.id).on_conflict_do_nothing()
    )
    return Share(*target)


def unshare(conn: Connection, dashboard_id: uuid.UUID, user_id: int) -> bool:
    removed = conn.execute(
        delete(partages).where(partages.c.tableau_id == dashboard_id, partages.c.utilisateur_id == user_id)
    ).rowcount
    return removed > 0
