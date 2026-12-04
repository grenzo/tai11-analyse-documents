"""Doublures des tests du client LLM : transport simulé, horloge factice, configuration."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from tai_llm import DiskCache, HttpRequest, HttpResponse, LLMClient, LLMConfig, Message, UsageLedger

SECRET = "sk-test-NE-DOIT-JAMAIS-APPARAITRE"  # noqa: S105 — fausse clé, cherchée partout par les tests
KEY_ENV = "TEST_LLM_API_KEY"
BASE_URL = "https://llm.example.test/v1"
RETURNED_MODEL = "vendor/model-1-20261201"
MESSAGES = [
    Message(role="system", content="Tu traduis des questions en SQL."),
    Message(role="user", content="Combien d'élèves en 2024 ?"),
]


def make_config(
    *,
    api: str = "openai",
    price_in: float = 0.0,
    price_out: float = 0.0,
    budget: float = 0.0,
    provider_budget: float = 0.0,
    max_wait_s: float = 30.0,
    structured: str = "json_schema",
    **model: Any,
) -> LLMConfig:
    return LLMConfig.model_validate(
        {
            "daily_budget_usd": budget,
            "max_wait_s": max_wait_s,
            "providers": {
                "test": {
                    "api": api,
                    "base_url": BASE_URL,
                    "api_key_env": KEY_ENV,
                    "daily_budget_usd": provider_budget,
                    "max_retries": 2,
                }
            },
            "models": {
                "m": {
                    "provider": "test",
                    "model": "vendor/model-1",
                    "price_in_per_mtok": price_in,
                    "price_out_per_mtok": price_out,
                    "structured_output": structured,
                    "max_output_tokens": 1000,
                    **model,
                }
            },
        }
    )


def openai_response(
    text: str = '{"tables": ["effectifs"]}',
    *,
    tokens_in: int = 100,
    tokens_out: int = 20,
    finish: str = "stop",
    status: int = 200,
    headers: dict[str, str] | None = None,
) -> HttpResponse:
    payload = {
        "id": "chatcmpl-1",
        "model": RETURNED_MODEL,
        "system_fingerprint": "fp_abc123",
        "choices": [{"index": 0, "message": {"role": "assistant", "content": text}, "finish_reason": finish}],
        "usage": {"prompt_tokens": tokens_in, "completion_tokens": tokens_out},
    }
    return HttpResponse(status, headers or {}, json.dumps(payload).encode())


def error_response(
    status: int, message: str = "erreur", headers: dict[str, str] | None = None
) -> HttpResponse:
    return HttpResponse(status, headers or {}, json.dumps({"error": {"message": message}}).encode())


class FakeTransport:
    """Rend les réponses dans l'ordre (la dernière se répète) et garde les requêtes reçues."""

    def __init__(self, *responses: HttpResponse | Exception) -> None:
        self.responses = list(responses) or [openai_response()]
        self.requests: list[HttpRequest] = []

    def __call__(self, request: HttpRequest) -> HttpResponse:
        self.requests.append(request)
        item = self.responses.pop(0) if len(self.responses) > 1 else self.responses[0]
        if isinstance(item, Exception):
            raise item
        return item

    def body(self, index: int = -1) -> dict[str, Any]:
        return dict(json.loads(self.requests[index].body))


class FakeClock:
    def __init__(self) -> None:
        self.now = 1_800_000_000.0
        self.sleeps: list[float] = []

    def time(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


def make_client(
    tmp_path: Path,
    transport: FakeTransport,
    config: LLMConfig | None = None,
    *,
    env: dict[str, str] | None = None,
    clock: FakeClock | None = None,
    cache: bool = True,
) -> LLMClient:
    clock = clock or FakeClock()
    return LLMClient(
        config or make_config(),
        ledger=UsageLedger(tmp_path / "usage.sqlite3"),
        cache=DiskCache(tmp_path / "responses") if cache else None,
        transport=transport,
        env={KEY_ENV: SECRET} if env is None else env,
        clock=clock.time,
        monotonic=clock.time,
        sleep=clock.sleep,
    )


def question(index: int) -> list[Message]:
    """Messages distincts : chaque appel manque le cache."""
    return [Message(role="user", content=f"Question numéro {index} ?")]
