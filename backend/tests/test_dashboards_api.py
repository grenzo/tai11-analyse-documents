"""Tableaux de bord contre PostgreSQL : droits, épinglage, disposition, rejeu, partage (F33 à F37, T8)."""

from __future__ import annotations

import uuid
from collections.abc import Callable
from contextlib import ExitStack
from typing import Any

import pytest
from api_fixtures import Api
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text

from nl2sql.engine import DatabaseUnavailableError
from nl2sql.fake import FakeEngine
from nl2sql.filters import Filters
from nl2sql.replay import Replay, ReplayError
from tai_api import dashboards
from tai_api.accounts import Role
from tai_api.routes.dashboards import MAX_PENDING, MAX_PENDING_PER_USER, ReplaySlots

pytestmark = pytest.mark.integration

ROOT = "/api/v1/dashboards"
ANSWERED = "Combien d'enseignants-chercheurs à Marseille en 2026 ?"
KPI = {"type": "kpi", "x": None, "y": "enseignants_chercheurs", "series": None}


def _dashboard(client: TestClient, titre: str = "Insertion") -> str:
    response = client.post(ROOT, json={"titre": titre})
    assert response.status_code == 201, response.text
    return str(response.json()["id"])


def _ask(client: TestClient, question: str = ANSWERED) -> str:
    response = client.post("/api/v1/questions", json={"question": question})
    assert response.status_code == 200, response.text
    return str(response.json()["meta"]["request_id"])


def _pin(client: TestClient, dashboard: str, **fields: object) -> dict[str, Any]:
    body = {"request_id": _ask(client), "graphique": KPI, **fields}
    response = client.post(f"{ROOT}/{dashboard}/widgets", json=body)
    assert response.status_code == 201, response.text
    result: dict[str, Any] = response.json()
    return result


@pytest.fixture
def editor(api: Api) -> TestClient:
    return api.login(api.user(Role.EDITEUR))


# --- Droits (F37, F41, T8) ---------------------------------------------------------------


def _calls(dashboard: str, widget: str) -> list[tuple[str, str, object, bool]]:
    """Toutes les routes d'un tableau existant ; le dernier champ dit si un destinataire y a droit."""
    base = f"{ROOT}/{dashboard}"
    place = {"id": widget, "x": 0, "y": 0, "largeur": 4, "hauteur": 4}
    return [
        ("GET", base, None, True),
        ("GET", f"{base}/widgets/{widget}/data", None, True),
        ("PATCH", base, {"titre": "Pris"}, False),
        ("PUT", f"{base}/layout", [place], False),
        ("POST", f"{base}/widgets", {"request_id": str(uuid.uuid4())}, False),
        ("PATCH", f"{base}/widgets/{widget}", {"titre": "Pris"}, False),
        ("DELETE", f"{base}/widgets/{widget}", None, False),
        ("GET", f"{base}/shares", None, False),
        ("POST", f"{base}/shares", {"email": "admin@exemple.fr"}, False),
        ("DELETE", f"{base}/shares/1", None, False),
        ("DELETE", base, None, False),
    ]


def test_a_private_dashboard_is_closed_to_every_other_account(api: Api, editor: TestClient) -> None:
    dashboard = _dashboard(editor)
    widget = _pin(editor, dashboard)["id"]
    others = {
        "lecteur": api.login(api.user()),
        "autre éditeur": api.login(api.user(Role.EDITEUR, email="autre@exemple.fr")),
        "admin": api.login(api.user(Role.ADMIN)),
    }
    anonymous = TestClient(api.client.app)
    for method, path, body, _ in _calls(dashboard, widget):
        assert anonymous.request(method, path, json=body).status_code == 401, (method, path)
        for name, client in others.items():
            response = client.request(method, path, json=body)
            assert response.status_code == 403, (name, method, path, response.text)
            assert response.json()["code"] == "forbidden"
    assert all(client.get(ROOT).json() == [] for client in others.values())
    assert editor.get(f"{ROOT}/{dashboard}").json()["titre"] == "Insertion"


@pytest.mark.parametrize("role", [Role.LECTEUR, Role.EDITEUR])
def test_a_recipient_reads_and_refreshes_but_changes_nothing(api: Api, editor: TestClient, role: str) -> None:
    dashboard = _dashboard(editor)
    widget = _pin(editor, dashboard)["id"]
    recipient = api.user(role, email="collegue@exemple.fr")
    client = api.login(recipient)
    shared = editor.post(f"{ROOT}/{dashboard}/shares", json={"email": " Collegue@Exemple.fr "})
    assert shared.status_code == 201
    assert shared.json() == {"utilisateur_id": recipient.id, "email": "collegue@exemple.fr", "nom": ""}
    for method, path, body, allowed in _calls(dashboard, widget):
        assert client.request(method, path, json=body).status_code == (200 if allowed else 403), (
            method,
            path,
        )
    listed = client.get(ROOT).json()
    assert [(item["id"], item["a_moi"], item["proprietaire"]) for item in listed] == [
        (dashboard, False, "editeur@exemple.fr")
    ]
    # Partage retiré : l'accès tombe aussitôt.
    assert editor.delete(f"{ROOT}/{dashboard}/shares/{recipient.id}").status_code == 204
    assert client.get(f"{ROOT}/{dashboard}").status_code == 403
    assert editor.delete(f"{ROOT}/{dashboard}/shares/{recipient.id}").status_code == 404


def test_readers_cannot_create_dashboards(api: Api) -> None:
    client = api.login(api.user())
    assert client.get(ROOT).status_code == 200
    assert client.post(ROOT, json={"titre": "x"}).status_code == 403


def test_unknown_resources_are_404(editor: TestClient) -> None:
    for method, path, body, _ in _calls(str(uuid.uuid4()), str(uuid.uuid4())):
        assert editor.request(method, path, json=body).status_code == 404, (method, path)
    mine, other = _dashboard(editor), _dashboard(editor, "Autre")
    widget = _pin(editor, other)["id"]
    # Un widget ne s'atteint que par son propre tableau.
    assert editor.get(f"{ROOT}/{mine}/widgets/{widget}/data").status_code == 404
    assert editor.delete(f"{ROOT}/{mine}/widgets/{widget}").status_code == 404
    assert editor.post(f"{ROOT}/{mine}/shares", json={"email": "inconnu@exemple.fr"}).status_code == 404


# --- Épinglage (F33) ---------------------------------------------------------------------


def test_pinned_widget_takes_its_query_from_the_journal(api: Api, editor: TestClient) -> None:
    dashboard = _dashboard(editor)
    widget = _pin(editor, dashboard)
    assert widget["titre"] == widget["question"] == ANSWERED
    assert "enseignants_chercheurs" in widget["sql"]
    assert widget["graphique"] == KPI
    assert widget["niveau_confiance"] == "élevée"
    forged = {"request_id": _ask(editor), "sql": "SELECT * FROM app.utilisateurs"}
    assert editor.post(f"{ROOT}/{dashboard}/widgets", json=forged).status_code == 422
    # Le widget ne garde aucun lien vers le journal pseudonymisé (F42).
    with api.db.begin() as conn:
        row = conn.execute(text("SELECT w::text FROM app.widgets AS w")).scalar_one()
        request_ids = conn.execute(text("SELECT request_id::text FROM app.journal_questions")).scalars()
        assert not any(request_id in row for request_id in request_ids)


def test_only_own_answers_with_a_result_can_be_pinned(api: Api, editor: TestClient) -> None:
    dashboard = _dashboard(editor)
    other = api.login(api.user(Role.EDITEUR, email="autre@exemple.fr"))
    requests = [_ask(other), _ask(editor, "Effectifs de Nice en 2019"), _ask(editor, "Quelle météo ?")]
    for request_id in [*requests, str(uuid.uuid4())]:
        response = editor.post(f"{ROOT}/{dashboard}/widgets", json={"request_id": request_id})
        assert response.status_code == 404
    assert editor.get(f"{ROOT}/{dashboard}").json()["widgets"] == []


def test_widgets_stack_and_can_be_edited_or_removed(editor: TestClient) -> None:
    dashboard = _dashboard(editor)
    first = _pin(editor, dashboard)
    second = _pin(editor, dashboard, titre=" Effectifs ", graphique=None)
    assert (first["largeur"], first["hauteur"]) == dashboards.KPI_SIZE
    assert (second["largeur"], second["hauteur"]) == dashboards.DEFAULT_SIZE
    assert second["y"] == first["y"] + first["hauteur"]
    assert (second["titre"], second["graphique"]["type"]) == ("Effectifs", "table")
    path = f"{ROOT}/{dashboard}/widgets/{second['id']}"
    changed = editor.patch(path, json={"titre": "Permanents", "graphique": {"type": "bar", "x": "ecole"}})
    assert changed.status_code == 200
    assert (changed.json()["titre"], changed.json()["graphique"]["x"]) == ("Permanents", "ecole")
    assert editor.patch(path, json={}).json() == changed.json()
    assert editor.patch(path, json={"titre": "  "}).status_code == 422
    assert editor.delete(path).status_code == 204
    assert [w["id"] for w in editor.get(f"{ROOT}/{dashboard}").json()["widgets"]] == [first["id"]]


# --- Disposition et titres (F34) ---------------------------------------------------------


def test_the_layout_is_reloaded_identically(editor: TestClient) -> None:
    dashboard = _dashboard(editor)
    ids = [_pin(editor, dashboard)["id"] for _ in range(3)]
    layout = [
        {"id": ids[0], "x": 6, "y": 0, "largeur": 6, "hauteur": 4},
        {"id": ids[1], "x": 0, "y": 0, "largeur": 6, "hauteur": 8},
        {"id": ids[2], "x": 0, "y": 8, "largeur": 12, "hauteur": 24},
    ]
    assert editor.put(f"{ROOT}/{dashboard}/layout", json=layout).status_code == 204
    reloaded = editor.get(f"{ROOT}/{dashboard}").json()["widgets"]
    found = [{key: widget[key] for key in layout[0]} for widget in reloaded]
    assert sorted(found, key=str) == sorted(layout, key=str)
    # Une disposition qui cite un widget étranger n'est pas appliquée en partie.
    moved = [{**layout[0], "x": 0}, {**layout[1], "id": str(uuid.uuid4())}]
    assert editor.put(f"{ROOT}/{dashboard}/layout", json=moved).status_code == 404
    assert editor.get(f"{ROOT}/{dashboard}").json()["widgets"] == reloaded


@pytest.mark.parametrize("bad", [{"x": 7, "largeur": 6}, {"largeur": 0}, {"hauteur": 25}, {"y": -1}])
def test_a_widget_stays_inside_the_grid(editor: TestClient, bad: dict[str, int]) -> None:
    item = {"id": str(uuid.uuid4()), "x": 0, "y": 0, "largeur": 6, "hauteur": 4, **bad}
    assert editor.put(f"{ROOT}/{_dashboard(editor)}/layout", json=[item]).status_code == 422


def test_rename_and_delete(api: Api, editor: TestClient) -> None:
    dashboard = _dashboard(editor, "  Avant ")
    _pin(editor, dashboard)
    assert editor.patch(f"{ROOT}/{dashboard}", json={"titre": "Après"}).json()["titre"] == "Après"
    assert editor.get(ROOT).json()[0]["nb_widgets"] == 1
    assert editor.delete(f"{ROOT}/{dashboard}").status_code == 204
    assert editor.get(ROOT).json() == []
    with api.db.begin() as conn:
        assert conn.execute(text("SELECT count(*) FROM app.widgets")).scalar_one() == 0


def test_numbers_are_capped(editor: TestClient, monkeypatch: pytest.MonkeyPatch, api: Api) -> None:
    monkeypatch.setattr(dashboards, "MAX_DASHBOARDS", 1)
    monkeypatch.setattr(dashboards, "MAX_WIDGETS", 1)
    monkeypatch.setattr(dashboards, "MAX_SHARES", 1)
    dashboard = _dashboard(editor)
    _pin(editor, dashboard)
    api.user(email="a@exemple.fr")
    api.user(email="b@exemple.fr")
    shares = f"{ROOT}/{dashboard}/shares"
    assert editor.post(shares, json={"email": "a@exemple.fr"}).status_code == 201
    assert editor.post(shares, json={"email": "a@exemple.fr"}).status_code == 201  # déjà partagé : sans effet
    refused = [
        editor.post(ROOT, json={"titre": "Trop"}),
        editor.post(f"{ROOT}/{dashboard}/widgets", json={"request_id": _ask(editor)}),
        editor.post(shares, json={"email": "b@exemple.fr"}),
    ]
    assert [(r.status_code, r.json()["code"]) for r in refused] == [(409, "limit_reached")] * 3
    own = editor.post(shares, json={"email": "editeur@exemple.fr"})
    assert (own.status_code, own.json()["code"]) == (409, "own_dashboard")


def test_closing_the_owner_account_row_removes_its_dashboards(
    api: Api, editor: TestClient, owner: Engine
) -> None:
    _pin(editor, _dashboard(editor))
    with owner.begin() as conn:
        conn.execute(text("DELETE FROM app.utilisateurs"))
        assert conn.execute(text("SELECT count(*) FROM app.tableaux_de_bord")).scalar_one() == 0


# --- Rejeu et filtres (F35, F36) ---------------------------------------------------------


class RecordingEngine(FakeEngine):
    """Moteur simulé qui note les rejeux demandés, ou échoue sur commande."""

    def __init__(self, error: Exception | None = None) -> None:
        super().__init__()
        self.error = error
        self.calls: list[tuple[str, str, Filters]] = []

    def replay(self, sql: str, question: str, filters: Filters) -> Replay:
        self.calls.append((sql, question, filters))
        if self.error is not None:
            raise self.error
        return super().replay(sql, question, filters)


def test_widget_data_is_replayed_with_the_filters(api: Api, editor: TestClient) -> None:
    engine = RecordingEngine()
    api.client.app.state.engine = engine  # type: ignore[attr-defined]
    dashboard = _dashboard(editor)
    widget = _pin(editor, dashboard)
    path = f"{ROOT}/{dashboard}/widgets/{widget['id']}/data"
    query = "?ecole=NICE&ecole=LILLE&campagne=2026&source=cti&reseau_polytech=true"
    response = editor.get(path + query)
    assert response.status_code == 200
    body = response.json()
    assert body["result"]["rows"]
    assert body["sources"]
    assert body["filters_ignored"] == ["ecole", "campagne", "source", "reseau_polytech"]
    expected = Filters(ecoles=("NICE", "LILLE"), campagnes=(2026,), sources=("cti",), reseau_polytech=True)
    assert engine.calls == [(widget["sql"], ANSWERED, expected)]
    for bad in ("?ecole=nice'", "?campagne=abc", "?source=autre", "?campagne=1"):
        assert editor.get(path + bad).status_code == 422
    assert len(engine.calls) == 1


@pytest.mark.parametrize(
    ("error", "status", "code"),
    [
        (ReplayError("à refaire"), 409, "replay_failed"),
        (DatabaseUnavailableError("en panne"), 503, "database_unavailable"),
    ],
)
def test_replay_failures_are_problems(
    api: Api, editor: TestClient, error: Exception, status: int, code: str
) -> None:
    api.client.app.state.engine = RecordingEngine(error)  # type: ignore[attr-defined]
    dashboard = _dashboard(editor)
    widget = _pin(editor, dashboard)["id"]
    response = editor.get(f"{ROOT}/{dashboard}/widgets/{widget}/data")
    assert (response.status_code, response.json()["code"]) == (status, code)


def test_replays_have_their_own_bounded_slots(make_api: Callable[..., Api]) -> None:
    api = make_api(replay_concurrency=1)
    client = api.login(api.user(Role.EDITEUR))
    dashboard = _dashboard(client)
    path = f"{ROOT}/{dashboard}/widgets/{_pin(client, dashboard)['id']}/data"
    slots: ReplaySlots = api.client.app.state.replay_slots  # type: ignore[attr-defined]
    with ExitStack() as held:
        for user_id in range(MAX_PENDING):
            slots._pending[-user_id - 1] += 1  # d'autres comptes attendent
        busy = client.get(path)
        assert (busy.status_code, busy.json()["code"]) == (503, "busy")
        assert _ask(client)  # les questions gardent leurs places
        slots._pending.clear()
        held.enter_context(slots.take(0))
    assert client.get(path).status_code == 200
    assert slots._pending.total() == 0


def test_one_account_cannot_take_every_replay_slot(make_api: Callable[..., Api]) -> None:
    api = make_api()
    user = api.user(Role.EDITEUR)
    client = api.login(user)
    dashboard = _dashboard(client)
    path = f"{ROOT}/{dashboard}/widgets/{_pin(client, dashboard)['id']}/data"
    slots: ReplaySlots = api.client.app.state.replay_slots  # type: ignore[attr-defined]
    slots._pending[user.id] = MAX_PENDING_PER_USER
    refused = client.get(path)
    assert (refused.status_code, refused.json()["code"]) == (429, "too_many_refreshes")
    slots._pending.clear()
    assert client.get(path).status_code == 200


def test_a_failed_replay_gives_its_slot_back(api: Api, editor: TestClient) -> None:
    api.client.app.state.engine = RecordingEngine(ReplayError("à refaire"))  # type: ignore[attr-defined]
    dashboard = _dashboard(editor)
    widget = _pin(editor, dashboard)["id"]
    statuses = {editor.get(f"{ROOT}/{dashboard}/widgets/{widget}/data").status_code for _ in range(8)}
    assert statuses == {409}


# --- Propriétaire rétrogradé ou parti (T8) -----------------------------------------------


def _shared(api: Api, editor: TestClient) -> tuple[str, TestClient, int]:
    dashboard = _dashboard(editor)
    reader = api.user()
    assert editor.post(f"{ROOT}/{dashboard}/shares", json={"email": reader.email}).status_code == 201
    return dashboard, api.login(reader), reader.id


def _set_owner(owner: Engine, *, role: str = Role.EDITEUR, actif: bool = True) -> None:
    with owner.begin() as conn:
        conn.execute(
            text(
                "UPDATE app.utilisateurs SET role = :role, actif = :actif WHERE email = 'editeur@exemple.fr'"
            ),
            {"role": role, "actif": actif},
        )


def test_a_former_editor_can_still_withdraw_access(api: Api, editor: TestClient, owner: Engine) -> None:
    dashboard, reader, reader_id = _shared(api, editor)
    _set_owner(owner, role=Role.LECTEUR)
    assert editor.patch(f"{ROOT}/{dashboard}", json={"titre": "Non"}).status_code == 403
    assert [s["utilisateur_id"] for s in editor.get(f"{ROOT}/{dashboard}/shares").json()] == [reader_id]
    assert editor.delete(f"{ROOT}/{dashboard}/shares/{reader_id}").status_code == 204
    assert reader.get(f"{ROOT}/{dashboard}").status_code == 403
    assert editor.delete(f"{ROOT}/{dashboard}").status_code == 204


def test_dashboards_of_a_closed_account_are_no_longer_shared(
    api: Api, editor: TestClient, owner: Engine
) -> None:
    dashboard, reader, _ = _shared(api, editor)
    assert reader.get(f"{ROOT}/{dashboard}").status_code == 200
    _set_owner(owner, actif=False)
    assert reader.get(f"{ROOT}/{dashboard}").status_code == 403
    assert reader.get(ROOT).json() == []


def test_oversized_or_unstorable_values_are_refused(editor: TestClient) -> None:
    dashboard = _dashboard(editor)
    path = f"{ROOT}/{dashboard}/widgets/{_pin(editor, dashboard)['id']}"
    for body in (
        {"graphique": {"type": "bar", "x": "a" * 64}},
        {"graphique": {"type": "bar", "x": "a\0b"}},
        {"titre": "a\0b"},
    ):
        assert editor.patch(path, json=body).status_code == 422
