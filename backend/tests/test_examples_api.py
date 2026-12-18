"""Curation des exemples few-shot : droits, vérification du SQL, promotion, prise en compte (F31, F44)."""

from __future__ import annotations

import uuid
from collections.abc import Sequence

import pytest
from api_fixtures import Api
from fastapi.testclient import TestClient
from starlette.datastructures import State

from nl2sql.contract import QuestionRequest
from nl2sql.engine import CheckedSQL, SQLRefusedError
from nl2sql.fake import FakeEngine
from nl2sql.fewshot import Example
from tai_api import examples
from tai_api.accounts import Role
from tai_api.freshness import INTERVAL_S, EngineRefresher

pytestmark = pytest.mark.integration

ROOT = "/api/v1/admin/examples"
QUESTION = "Combien de brevets à Nice en 2026 ?"
SQL = "SELECT nom_ecole, brevets FROM recherche_innovation WHERE ecole = 'NICE' AND campagne = 2026"
BODY = {"question": QUESTION, "sql": SQL}


class CheckingEngine(FakeEngine):
    """Moteur simulé qui compte les vérifications et garde les exemples reçus."""

    def __init__(self, added: Sequence[Example] = ()) -> None:
        super().__init__()
        self.added = tuple(added)
        self.checked: list[str] = []

    def check(self, sql: str) -> CheckedSQL:
        if "inconnue" in sql:
            raise SQLRefusedError("table_inconnue : inconnue n'est pas une vue")
        self.checked.append(sql)
        return CheckedSQL(super().check(sql).sql, 3)

    def refreshed(self, added: Sequence[Example], *, reload_catalog: bool) -> FakeEngine:
        del reload_catalog
        return CheckingEngine(added)


@pytest.fixture
def engine(api: Api) -> CheckingEngine:
    engine = CheckingEngine()
    api.client.app.state.engine = engine  # type: ignore[attr-defined]
    # Déjà à jour : le moteur du test n'est pas remplacé en cours de route.
    refresher: EngineRefresher = api.client.app.state.refresher  # type: ignore[attr-defined]
    refresher._checked = float("inf")
    return engine


@pytest.fixture
def admin(api: Api, engine: CheckingEngine) -> TestClient:
    del engine
    return api.login(api.user(Role.ADMIN))


def test_only_the_admin_curates_examples(api: Api, admin: TestClient) -> None:
    example = admin.post(ROOT, json=BODY).json()["id"]
    clients = [
        (TestClient(api.client.app), 401),
        (api.login(api.user()), 403),
        (api.login(api.user(Role.EDITEUR)), 403),
    ]
    for client, status in clients:
        assert client.get(ROOT).status_code == status
        assert client.post(ROOT, json=BODY).status_code == status
        assert client.patch(f"{ROOT}/{example}", json={"actif": False}).status_code == status
        assert client.delete(f"{ROOT}/{example}").status_code == status
    assert [item["id"] for item in admin.get(ROOT).json()] == [example]


def test_an_example_is_checked_edited_set_aside_and_removed(
    admin: TestClient, engine: CheckingEngine
) -> None:
    created = admin.post(ROOT, json={"question": f"  {QUESTION} ", "sql": f"{SQL} -- à retirer"})
    assert created.status_code == 201, created.text
    example = created.json()
    assert (example["question"], example["sql"]) == (QUESTION, SQL)
    assert (example["nb_lignes"], example["actif"]) == (3, True)
    path = f"{ROOT}/{example['id']}"
    assert admin.patch(path, json={"question": "Brevets de Nice ?"}).json()["question"] == "Brevets de Nice ?"
    assert len(engine.checked) == 1  # question seule : rien à revérifier
    assert admin.patch(path, json={"sql": SQL.replace("2026", "2025")}).json()["sql"].endswith("2025")
    assert admin.patch(path, json={"actif": False}).json()["actif"] is False
    assert len(engine.checked) == 2
    assert admin.patch(path, json={"actif": True}).json()["actif"] is True
    assert len(engine.checked) == 3  # réactivé : le schéma a pu changer
    assert admin.delete(path).status_code == 204
    assert admin.delete(path).status_code == 404
    assert admin.delete(f"{ROOT}/{10**20}").status_code == 422  # hors de la base : pas une erreur 500
    assert admin.patch(path, json={"actif": False}).status_code == 404


def test_a_refused_query_is_not_stored(admin: TestClient) -> None:
    longer = f"SELECT {', '.join(['brevets::int'] * 100)} FROM recherche_innovation"  # noqa: S608 — normalisé en CAST(…)
    for sql in ("SELECT x FROM inconnue", "DELETE FROM personnels", "SELECT 1; SELECT 2", longer):
        refused = admin.post(ROOT, json={**BODY, "sql": sql})
        assert (refused.status_code, refused.json()["code"]) == (422, "sql_refused"), sql
        assert ("trop longue" in refused.json()["detail"]) is (sql == longer)
    assert admin.get(ROOT).json() == []


def test_duplicates_and_limit(admin: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    first = admin.post(ROOT, json=BODY).json()["id"]
    same = admin.post(ROOT, json={**BODY, "question": "combien de BREVETS a nice en 2026 ?"})
    assert (same.status_code, same.json()["code"]) == (409, "example_exists")
    other = admin.post(ROOT, json={**BODY, "question": "Autre question"}).json()["id"]
    taken = admin.patch(f"{ROOT}/{other}", json={"question": QUESTION})
    assert taken.json()["code"] == "example_exists"
    assert admin.patch(f"{ROOT}/{first}", json={"question": QUESTION.upper()}).status_code == 200
    monkeypatch.setattr(examples, "MAX_EXAMPLES", 2)
    full = admin.post(ROOT, json={**BODY, "question": "Une de trop"})
    assert (full.status_code, full.json()["code"]) == (409, "limit_reached")


def test_a_good_answer_is_promoted_without_keeping_its_author(api: Api, admin: TestClient) -> None:
    """F31 : l'administrateur part d'un retour positif ; l'exemple ne garde pas l'identifiant (F42)."""
    reader = api.login(api.user())
    asked = reader.post("/api/v1/questions", json={"question": "Combien d'enseignants à Marseille ?"}).json()
    request_id = asked["meta"]["request_id"]
    assert reader.post(f"/api/v1/questions/{request_id}/feedback", json={"note": 1}).status_code == 204
    assert admin.get("/api/v1/admin/feedback").json() == []
    (feedback,) = admin.get("/api/v1/admin/feedback?note=1").json()
    promoted = admin.post(
        ROOT, json={"question": feedback["question"], "sql": feedback["sql"], "request_id": request_id}
    )
    assert promoted.status_code == 201, promoted.text
    assert request_id not in promoted.text
    assert admin.get("/api/v1/admin/feedback?note=1").json() == []  # traité
    unknown = {**BODY, "request_id": str(uuid.uuid4())}
    assert admin.post(ROOT, json=unknown).status_code == 201  # retour déjà purgé : sans effet


def test_the_engine_receives_active_examples(api: Api, admin: TestClient) -> None:
    now = [0.0]
    refresher = EngineRefresher(api.db, monotonic=lambda: now[0])

    def added() -> list[str]:
        now[0] += INTERVAL_S
        current = refresher.current(State({"engine": CheckingEngine([Example("ancien", "q", "s")])}))
        assert isinstance(current, CheckingEngine)
        assert current.ask(QuestionRequest(question="Effectifs ?"))
        return [example.question for example in current.added]

    assert added() == []  # premier passage : les exemples de la base remplacent ceux du moteur
    assert added() == ["q"]  # rien n'a changé : moteur inchangé
    example = admin.post(ROOT, json=BODY).json()["id"]
    assert added() == [QUESTION]
    admin.patch(f"{ROOT}/{example}", json={"actif": False})
    assert added() == []
    admin.delete(f"{ROOT}/{example}")
    assert added() == []


def test_a_concurrent_change_is_not_overwritten(
    api: Api, admin: TestClient, engine: CheckingEngine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Pendant qu'un administrateur réactive l'exemple, un autre en corrige la requête."""
    path = f"{ROOT}/{admin.post(ROOT, json=BODY).json()['id']}"
    admin.patch(path, json={"actif": False})
    check = engine.check

    def slow(sql: str) -> CheckedSQL:
        monkeypatch.setattr(engine, "check", check)
        assert admin.patch(path, json={"sql": SQL.replace("2026", "2025")}).status_code == 200
        return check(sql)

    monkeypatch.setattr(engine, "check", slow)
    late = api.login(api.user(Role.ADMIN, "second@exemple.fr")).patch(path, json={"actif": True})
    assert (late.status_code, late.json()["code"]) == (409, "example_changed")
    (example,) = admin.get(ROOT).json()
    assert (example["sql"], example["actif"]) == (SQL.replace("2026", "2025"), False)


def test_an_anonymous_question_does_not_refresh_the_engine(
    api: Api, engine: CheckingEngine, monkeypatch: pytest.MonkeyPatch
) -> None:
    del engine

    def forbidden(_: object) -> None:
        raise AssertionError("mise à jour lancée par un anonyme")

    monkeypatch.setattr(api.client.app.state.refresher, "current", forbidden)  # type: ignore[attr-defined]
    anonymous = TestClient(api.client.app).post("/api/v1/questions", json={"question": "Effectifs ?"})
    assert anonymous.status_code == 401


def test_a_slow_request_cannot_bring_back_an_old_engine(api: Api) -> None:
    """Le moteur est lu sous le verrou : la mise à jour part toujours du plus récent."""
    now = [0.0]
    refresher = EngineRefresher(api.db, monotonic=lambda: now[0])
    app = State({"engine": CheckingEngine()})
    first = refresher.current(app)
    assert app.engine is first
    with api.db.begin() as conn:
        examples.add(conn, QUESTION, SQL, 1)
    now[0] += INTERVAL_S
    second = refresher.current(app)
    assert second is not first
    assert app.engine is second
