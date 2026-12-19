"""Routes v1 contre le moteur simulé : états de réponse et erreurs problem+json."""

from __future__ import annotations

import anyio.to_thread
import pytest
from fastapi.testclient import TestClient

from nl2sql.contract import QuestionResponse
from tai_api.app import THREADS, create_app
from tai_api.settings import EngineKind, Settings


@pytest.fixture
def client() -> TestClient:
    # Mode démonstration explicite, quel que soit l'environnement du terminal.
    settings = Settings(_env_file=None, engine=EngineKind.FAKE, database_url=None, pseudonym_secret=None)
    return TestClient(create_app(settings))


def test_health(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["contract"] == "1.0.0"
    assert response.json()["accounts"] == "off"


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("POST", "/api/v1/auth/login"),
        ("GET", "/api/v1/auth/me"),
        ("POST", "/api/v1/auth/logout"),
        ("GET", "/api/v1/admin/users"),
        ("GET", "/api/v1/admin/stats"),
        ("POST", "/api/v1/questions/00000000-0000-4000-8000-000000000000/feedback"),
    ],
)
def test_demo_mode_has_no_accounts(client: TestClient, method: str, path: str) -> None:
    """Sans TAI_DATABASE_URL : questions anonymes, et les routes de comptes répondent 404."""
    body = {"email": "a@exemple.fr", "password": "x"} if path.endswith("login") else {"note": 1}
    response = client.request(method, path, json=body if method == "POST" else None)
    assert response.status_code == 404
    assert response.json()["code"] == "accounts_disabled"


@pytest.mark.parametrize(
    ("question", "status"),
    [
        ("Combien d'enseignants-chercheurs à Marseille en 2026 ?", "answered"),
        ("Effectifs de Nice en 2019", "empty"),
        ("Quelle est la meilleure école ?", "clarification"),
        ("Quel temps fait-il ? météo", "abstention"),
    ],
)
def test_question_states(client: TestClient, question: str, status: str) -> None:
    response = client.post("/api/v1/questions", json={"question": question})
    assert response.status_code == 200
    body = QuestionResponse.model_validate(response.json())
    assert body.status == status
    assert body.question == question


@pytest.mark.parametrize(
    ("question", "status", "code"),
    [("Simule une panne", 503, "llm_unavailable"), ("Simule un quota", 429, "quota_exceeded")],
)
def test_engine_errors_are_problem_json(client: TestClient, question: str, status: int, code: str) -> None:
    response = client.post("/api/v1/questions", json={"question": question})
    assert response.status_code == status
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["code"] == code


@pytest.mark.parametrize("payload", [{}, {"question": ""}, {"question": "ok", "extra": 1}])
def test_invalid_requests_are_rejected(client: TestClient, payload: dict[str, object]) -> None:
    assert client.post("/api/v1/questions", json=payload).status_code == 422


def test_moteur_reel_construit_depuis_l_environnement(monkeypatch: pytest.MonkeyPatch) -> None:
    from tai_api import app as module  # noqa: PLC0415
    from tai_api.settings import EngineKind, Settings  # noqa: PLC0415

    sentinel = object()
    monkeypatch.setattr(module.PipelineEngine, "from_env", classmethod(lambda _cls: sentinel))
    assert (
        module.build_engine(Settings(engine=EngineKind.PIPELINE, allow_anonymous_pipeline=True)) is sentinel
    )


def test_strategie_non_livree_en_problem_json(monkeypatch: pytest.MonkeyPatch) -> None:
    from nl2sql.pipeline import PipelineEngine  # noqa: PLC0415
    from nl2sql.schema import SchemaCatalog  # noqa: PLC0415
    from tai_api import app as module  # noqa: PLC0415
    from tai_api.settings import EngineKind, Settings  # noqa: PLC0415

    engine = PipelineEngine(SchemaCatalog(()), None, allow_request_strategy=True)  # type: ignore[arg-type]
    monkeypatch.setattr(module.PipelineEngine, "from_env", classmethod(lambda _cls: engine))
    client = TestClient(create_app(Settings(engine=EngineKind.PIPELINE, allow_anonymous_pipeline=True)))
    response = client.post("/api/v1/questions", json={"question": "Combien ?", "strategy": "s7"})
    assert response.status_code == 400
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["code"] == "strategy_unavailable"


def test_twenty_simultaneous_questions_leave_threads_for_the_rest() -> None:
    """NF3 : questions et widgets en attente n'occupent jamais tous les fils."""
    app = create_app(Settings(engine=EngineKind.FAKE))

    @app.get("/fils")
    async def threads() -> float:
        return anyio.to_thread.current_default_thread_limiter().total_tokens

    with TestClient(app) as client:
        assert client.get("/fils").json() == THREADS
    assert Settings(engine=EngineKind.FAKE).engine_concurrency >= 20
