"""Tableaux de bord : épingler, disposer, rafraîchir, filtrer, partager (F33 à F37).

Droits (T8) : l'éditeur crée des tableaux et ne modifie que les siens ; un compte avec qui un
tableau est partagé le lit et le rafraîchit, sans rien y changer. Tout autre compte reçoit
`403`, administrateur compris. Un propriétaire redevenu lecteur garde le droit de retirer ses
partages et de supprimer ses tableaux ; ceux d'un compte fermé ne sont plus partagés.
"""

from __future__ import annotations

import threading
import uuid
from collections import Counter
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated

from fastapi import APIRouter, Body, Depends, Query, Request, status
from sqlalchemy import Connection, Engine

from nl2sql.contract import ChartSuggestion, ChartType
from nl2sql.engine import Engine as QuestionEngine
from nl2sql.filters import Campaign, Filters, SchoolCode
from nl2sql.replay import Replay
from tai_api import dashboards
from tai_api.accounts import Session
from tai_api.auth import Editor, Reader, get_db, get_settings
from tai_api.dashboards import Dashboard, LimitReachedError, Position, Share, Widget
from tai_api.errors import ApiError, forbidden, not_found, problems
from tai_api.routes.questions import get_engine, pseudonym_of
from tai_api.schemas import (
    DashboardDetail,
    DashboardOut,
    DashboardTitle,
    LayoutItem,
    RowId,
    ShareCreate,
    ShareOut,
    SourceCode,
    WidgetOut,
    WidgetPin,
    WidgetUpdate,
)
from tai_api.settings import Settings

router = APIRouter(prefix="/api/v1/dashboards", tags=["tableaux de bord"])
ERRORS = (401, 403, 404)
Db = Annotated[Engine, Depends(get_db)]
# Rejeux admis ensemble dans ce processus, en cours ou en attente : au-delà, 503 `busy`, pour que
# les tableaux de bord n'occupent pas tous les fils de l'API.
MAX_PENDING = 16
MAX_PENDING_PER_USER = 4  # un seul compte ne peut pas prendre toutes les places
WAIT_S = 10.0


class ReplaySlots:
    """Places de rejeu d'un processus : `running` à la fois, le reste attend ; bornes par compte et total."""

    def __init__(self, running: int) -> None:
        self._running = threading.BoundedSemaphore(running)
        self._lock = threading.Lock()
        self._pending: Counter[int] = Counter()

    @contextmanager
    def take(self, user_id: int) -> Iterator[None]:
        with self._lock:
            if self._pending[user_id] >= MAX_PENDING_PER_USER:
                raise ApiError(
                    429,
                    "too_many_refreshes",
                    "Trop de widgets à la fois",
                    f"Au plus {MAX_PENDING_PER_USER} widgets rafraîchis à la fois par compte.",
                    headers={"Retry-After": "2"},
                )
            if self._pending.total() >= MAX_PENDING:
                raise _busy()
            self._pending[user_id] += 1
        try:
            if not self._running.acquire(timeout=WAIT_S):
                raise _busy()
            try:
                yield
            finally:
                self._running.release()
        finally:
            with self._lock:
                self._pending[user_id] -= 1
                if not self._pending[user_id]:
                    del self._pending[user_id]


def _busy() -> ApiError:
    return ApiError(
        503,
        "busy",
        "Service occupé",
        "Trop de widgets en cours de rafraîchissement : réessayez dans un instant.",
        headers={"Retry-After": "5"},
    )


def _limit_reached(what: str, limit: int) -> ApiError:
    return ApiError(409, "limit_reached", "Limite atteinte", f"Au plus {limit} {what}.")


def _out(dashboard: Dashboard, session: Session) -> DashboardOut:
    return DashboardOut(
        id=dashboard.id,
        titre=dashboard.titre,
        proprietaire=dashboard.proprietaire,
        a_moi=dashboard.proprietaire_id == session.user.id,
        nb_widgets=dashboard.nb_widgets,
        modifie_le=dashboard.modifie_le,
    )


def _widget_out(widget: Widget) -> WidgetOut:
    return WidgetOut(
        id=widget.id,
        titre=widget.titre,
        question=widget.question,
        sql=widget.sql,
        graphique=widget.graphique,
        niveau_confiance=widget.niveau_confiance,
        x=widget.x,
        y=widget.y,
        largeur=widget.largeur,
        hauteur=widget.hauteur,
    )


def _share_out(share: Share) -> ShareOut:
    return ShareOut(utilisateur_id=share.utilisateur_id, email=share.email, nom=share.nom)


def _readable(conn: Connection, dashboard_id: uuid.UUID, session: Session) -> Dashboard:
    """Tableau que ce compte peut lire : le sien, ou partagé avec lui (F37)."""
    dashboard = dashboards.find(conn, dashboard_id)
    if dashboard is None:
        raise not_found("Tableau de bord")
    if dashboard.proprietaire_id != session.user.id and not dashboards.is_shared_with(
        conn, dashboard_id, session.user.id
    ):
        raise forbidden()
    return dashboard


def _owned(conn: Connection, dashboard_id: uuid.UUID, session: Session) -> Dashboard:
    """Tableau que ce compte peut modifier : le sien seulement. Verrouillé jusqu'à la fin de la
    transaction : il ne disparaît pas pendant qu'on lui ajoute un widget ou un partage."""
    dashboard = dashboards.find(conn, dashboard_id, lock=True)
    if dashboard is None:
        raise not_found("Tableau de bord")
    if dashboard.proprietaire_id != session.user.id:
        raise forbidden()
    return dashboard


# --- Tableaux de bord --------------------------------------------------------------------


@router.get("", responses=problems(*ERRORS))
def list_dashboards(session: Reader, db: Db) -> list[DashboardOut]:
    """Ses tableaux de bord et ceux partagés avec soi, les plus récents d'abord."""
    with db.begin() as conn:
        return [_out(dashboard, session) for dashboard in dashboards.list_for(conn, session.user.id)]


@router.post("", status_code=status.HTTP_201_CREATED, responses=problems(*ERRORS, 409))
def create_dashboard(body: DashboardTitle, session: Editor, db: Db) -> DashboardDetail:
    """Crée un tableau de bord vide."""
    with db.begin() as conn:
        try:
            created = dashboards.create(conn, session.user.id, body.titre)
        except LimitReachedError:
            raise _limit_reached("tableaux de bord par compte", dashboards.MAX_DASHBOARDS) from None
        dashboard = _owned(conn, created, session)
    return DashboardDetail(**_out(dashboard, session).model_dump(), widgets=[])


@router.get("/{dashboard_id}", responses=problems(*ERRORS))
def get_dashboard(dashboard_id: uuid.UUID, session: Reader, db: Db) -> DashboardDetail:
    """Un tableau de bord et ses widgets (disposition, requête, graphique), sans leurs données."""
    with db.begin() as conn:
        dashboard = _readable(conn, dashboard_id, session)
        widgets = dashboards.list_widgets(conn, dashboard_id)
    return DashboardDetail(
        **_out(dashboard, session).model_dump(), widgets=[_widget_out(widget) for widget in widgets]
    )


@router.patch("/{dashboard_id}", responses=problems(*ERRORS))
def rename_dashboard(dashboard_id: uuid.UUID, body: DashboardTitle, session: Editor, db: Db) -> DashboardOut:
    """Renomme son tableau de bord (F34)."""
    with db.begin() as conn:
        _owned(conn, dashboard_id, session)
        dashboards.rename(conn, dashboard_id, body.titre)
        return _out(_owned(conn, dashboard_id, session), session)


@router.delete("/{dashboard_id}", status_code=status.HTTP_204_NO_CONTENT, responses=problems(*ERRORS))
def delete_dashboard(dashboard_id: uuid.UUID, session: Reader, db: Db) -> None:
    """Supprime son tableau de bord, ses widgets et ses partages, même si on n'est plus éditeur."""
    with db.begin() as conn:
        _owned(conn, dashboard_id, session)
        dashboards.remove(conn, dashboard_id)


@router.put("/{dashboard_id}/layout", status_code=status.HTTP_204_NO_CONTENT, responses=problems(*ERRORS))
def save_layout(
    dashboard_id: uuid.UUID,
    body: Annotated[list[LayoutItem], Body(max_length=dashboards.MAX_WIDGETS)],
    session: Editor,
    db: Db,
) -> None:
    """Enregistre la position et la taille des widgets (F34), toutes ensemble ou aucune."""
    positions = [
        Position(id=item.id, x=item.x, y=item.y, largeur=item.largeur, hauteur=item.hauteur) for item in body
    ]
    with db.begin() as conn:
        _owned(conn, dashboard_id, session)
        if not dashboards.arrange(conn, dashboard_id, positions):
            raise not_found("Widget")


# --- Widgets -----------------------------------------------------------------------------


@router.post("/{dashboard_id}/widgets", status_code=status.HTTP_201_CREATED, responses=problems(*ERRORS, 409))
def pin_answer(
    dashboard_id: uuid.UUID,
    body: WidgetPin,
    session: Editor,
    db: Db,
    settings: Annotated[Settings, Depends(get_settings)],
) -> WidgetOut:
    """Épingle une de ses réponses (F33). La requête SQL est reprise du journal, pas du navigateur."""
    with db.begin() as conn:
        _owned(conn, dashboard_id, session)
        answer = dashboards.pinnable(conn, body.request_id, pseudonym_of(settings, session))
        if answer is None:
            raise not_found("Réponse")  # inconnue, sans résultat ou d'un autre compte
        chart = body.graphique.suggestion() if body.graphique else ChartSuggestion(type=ChartType.TABLE)
        try:
            widget = dashboards.pin(conn, dashboard_id, answer, body.titre or answer.question[:200], chart)
        except LimitReachedError:
            raise _limit_reached("widgets par tableau de bord", dashboards.MAX_WIDGETS) from None
    return _widget_out(widget)


@router.patch("/{dashboard_id}/widgets/{widget_id}", responses=problems(*ERRORS))
def update_widget(
    dashboard_id: uuid.UUID, widget_id: uuid.UUID, body: WidgetUpdate, session: Editor, db: Db
) -> WidgetOut:
    """Change le titre ou le graphique d'un widget."""
    with db.begin() as conn:
        _owned(conn, dashboard_id, session)
        chart = body.graphique.suggestion() if body.graphique else None
        widget = dashboards.update_widget(conn, dashboard_id, widget_id, title=body.titre, chart=chart)
    if widget is None:
        raise not_found("Widget")
    return _widget_out(widget)


@router.delete(
    "/{dashboard_id}/widgets/{widget_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=problems(*ERRORS),
)
def delete_widget(dashboard_id: uuid.UUID, widget_id: uuid.UUID, session: Editor, db: Db) -> None:
    """Retire un widget."""
    with db.begin() as conn:
        _owned(conn, dashboard_id, session)
        if not dashboards.remove_widget(conn, dashboard_id, widget_id):
            raise not_found("Widget")


def _readable_widget(dashboard_id: uuid.UUID, widget_id: uuid.UUID, session: Reader, db: Db) -> Widget:
    """Dépendance : widget d'un tableau que ce compte peut lire."""
    with db.begin() as conn:
        _readable(conn, dashboard_id, session)
        widget = dashboards.find_widget(conn, dashboard_id, widget_id)
    if widget is None:
        raise not_found("Widget")
    return widget


def _filters(
    ecole: Annotated[list[SchoolCode] | None, Query(max_length=50)] = None,
    campagne: Annotated[list[Campaign] | None, Query(max_length=20)] = None,
    source: Annotated[list[SourceCode] | None, Query(max_length=2)] = None,
    *,
    reseau_polytech: bool = False,
) -> Filters:
    """Dépendance : filtres globaux (F36), répétables dans l'URL (`?ecole=NICE&ecole=LILLE`)."""
    return Filters(
        ecoles=tuple(ecole or ()),
        campagnes=tuple(campagne or ()),
        sources=tuple(source or ()),
        reseau_polytech=reseau_polytech,
    )


@router.get("/{dashboard_id}/widgets/{widget_id}/data", responses=problems(*ERRORS, 409, 429, 503))
def widget_data(
    request: Request,
    session: Reader,
    widget: Annotated[Widget, Depends(_readable_widget)],
    filters: Annotated[Filters, Depends(_filters)],
    engine: Annotated[QuestionEngine, Depends(get_engine)],
) -> Replay:
    """Rejoue la requête du widget sur les données actuelles (F35), avec les filtres globaux (F36).

    Un filtre que la requête ne permet pas d'appliquer est listé dans `filters_ignored`.
    """
    slots: ReplaySlots = request.app.state.replay_slots
    with slots.take(session.user.id):
        return engine.replay(widget.sql, widget.question, filters)


# --- Partages (F37) ----------------------------------------------------------------------


@router.get("/{dashboard_id}/shares", responses=problems(*ERRORS))
def list_shares(dashboard_id: uuid.UUID, session: Reader, db: Db) -> list[ShareOut]:
    """Comptes qui peuvent lire son tableau de bord."""
    with db.begin() as conn:
        _owned(conn, dashboard_id, session)
        return [_share_out(share) for share in dashboards.list_shares(conn, dashboard_id)]


@router.post("/{dashboard_id}/shares", status_code=status.HTTP_201_CREATED, responses=problems(*ERRORS, 409))
def add_share(dashboard_id: uuid.UUID, body: ShareCreate, session: Editor, db: Db) -> ShareOut:
    """Partage son tableau de bord en lecture avec un compte, désigné par son adresse."""
    with db.begin() as conn:
        _owned(conn, dashboard_id, session)
        if body.email == session.user.email:
            raise ApiError(409, "own_dashboard", "Partage inutile", "Ce tableau de bord est déjà le vôtre.")
        try:
            share = dashboards.share(conn, dashboard_id, body.email)
        except LimitReachedError:
            raise _limit_reached("partages par tableau de bord", dashboards.MAX_SHARES) from None
    if share is None:
        raise not_found("Compte")
    return _share_out(share)


@router.delete(
    "/{dashboard_id}/shares/{user_id}", status_code=status.HTTP_204_NO_CONTENT, responses=problems(*ERRORS)
)
def remove_share(dashboard_id: uuid.UUID, user_id: RowId, session: Reader, db: Db) -> None:
    """Retire un partage de son tableau, même si on n'est plus éditeur."""
    with db.begin() as conn:
        _owned(conn, dashboard_id, session)
        if not dashboards.unshare(conn, dashboard_id, user_id):
            raise not_found("Partage")
