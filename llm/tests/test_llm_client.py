"""Client LLM : cache, coût, plafond, limiteur, reprise, sortie structurée (F21, F22, NF5, T7, T11, T14)."""

from __future__ import annotations

import contextlib
import json
import logging
import sqlite3
from collections.abc import Callable
from pathlib import Path

import pytest
from llm_fakes import (
    BASE_URL,
    KEY_ENV,
    MESSAGES,
    RETURNED_MODEL,
    SECRET,
    FakeClock,
    FakeTransport,
    error_response,
    make_client,
    make_config,
    openai_response,
    question,
)
from pydantic import BaseModel

from tai_llm import (
    HttpRequest,
    HttpResponse,
    LLMOutputError,
    LLMUnavailableError,
    Message,
    QuotaExceededError,
    TransportError,
    UsageLedger,
)


class Plan(BaseModel):
    tables: list[str]


def _statuses(tmp_path: Path) -> dict[str, int]:
    rows = UsageLedger(tmp_path / "usage.sqlite3").summary(0.0)
    return {row.status: row.calls for row in rows}


def _until_refused(call: Callable[[int], float]) -> tuple[int, float, QuotaExceededError]:
    """Appels successifs jusqu'au premier refus : nombre d'appels réussis, somme des coûts, refus."""
    total = 0.0
    for index in range(1000):
        try:
            total += call(index)
        except QuotaExceededError as error:
            return index, total, error
    pytest.fail("aucun refus après 1000 appels")


# --- Cache (critère d'acceptation de l'issue #14) ------------------------------------


def test_second_identical_call_does_not_touch_the_network(tmp_path: Path) -> None:
    transport = FakeTransport(openai_response())
    first = make_client(tmp_path, transport).complete("m", MESSAGES)
    second = make_client(tmp_path, transport).complete("m", MESSAGES)  # nouveau processus, même cache

    assert len(transport.requests) == 1
    assert not first.cached
    assert second.cached
    assert (second.text, second.model, second.tokens_in) == (first.text, first.model, first.tokens_in)
    assert second.cost_usd == 0
    assert _statuses(tmp_path) == {"ok": 1, "cache": 1}


@pytest.mark.parametrize(
    "change",
    [
        {"temperature": 0.7},
        {"max_tokens": 50},
        {"seed": 7},
        {"messages": [Message(role="user", content="Autre question ?")]},
    ],
)
def test_any_change_in_the_request_misses_the_cache(tmp_path: Path, change: dict[str, object]) -> None:
    transport = FakeTransport()
    client = make_client(tmp_path, transport)
    client.complete("m", MESSAGES)
    messages = change.pop("messages", MESSAGES)
    client.complete("m", messages, **change)  # type: ignore[arg-type]
    assert len(transport.requests) == 2


def test_cache_can_be_bypassed(tmp_path: Path) -> None:
    transport = FakeTransport()
    client = make_client(tmp_path, transport)
    client.complete("m", MESSAGES, use_cache=False)
    client.complete("m", MESSAGES, use_cache=False)
    assert not any((tmp_path / "responses").rglob("*.json"))  # ni lu, ni écrit
    client.complete("m", MESSAGES)
    assert client.complete("m", MESSAGES).cached
    assert len(transport.requests) == 3


def test_unreadable_cache_entry_counts_as_a_miss(tmp_path: Path) -> None:
    transport = FakeTransport()
    make_client(tmp_path, transport).complete("m", MESSAGES)
    for entry in (tmp_path / "responses").rglob("*.json"):
        entry.write_text("{tronqué", encoding="utf-8")
    assert not make_client(tmp_path, transport).complete("m", MESSAGES).cached
    assert len(transport.requests) == 2


# --- Identifiant exact, coût -----------------------------------------------------------


def test_exact_model_fingerprint_and_cost_are_recorded(tmp_path: Path) -> None:
    config = make_config(price_in=1.0, price_out=2.0, budget=1.0, provider_budget=1.0)
    completion = make_client(tmp_path, FakeTransport(), config).complete("m", MESSAGES, max_tokens=100)

    assert completion.model == RETURNED_MODEL
    assert completion.system_fingerprint == "fp_abc123"
    assert completion.cost_usd == pytest.approx((100 * 1.0 + 20 * 2.0) / 1_000_000)
    (row,) = UsageLedger(tmp_path / "usage.sqlite3").summary(0.0)
    assert (row.status, row.tokens_in, row.tokens_out) == ("ok", 100, 20)
    assert row.cost_usd == pytest.approx(completion.cost_usd)


# --- Plafond de dépense (critère d'acceptation de l'issue #14) -------------------------


def test_paid_model_is_refused_before_any_call_with_the_default_zero_budget(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    transport = FakeTransport()
    client = make_client(tmp_path, transport, make_config(price_in=0.5))
    with caplog.at_level(logging.WARNING, logger="tai_llm"), pytest.raises(QuotaExceededError) as info:
        client.complete("m", MESSAGES)

    assert info.value.limit == "budget_fournisseur"
    assert "0.00 $" in info.value.detail
    assert transport.requests == []
    assert "appel refusé" in caplog.text
    assert _statuses(tmp_path) == {"refused": 1}


def test_budget_is_never_exceeded(tmp_path: Path) -> None:
    config = make_config(price_in=10.0, price_out=10.0, budget=0.004, provider_budget=0.004)
    client = make_client(tmp_path, FakeTransport(), config)
    calls, spent, refusal = _until_refused(
        lambda index: client.complete("m", question(index), max_tokens=100).cost_usd
    )
    assert calls >= 2
    assert spent <= 0.004
    assert refusal.limit in {"budget_fournisseur", "budget_global"}


def test_global_budget_applies_across_providers(tmp_path: Path) -> None:
    config = make_config(price_in=10.0, budget=0.0, provider_budget=1.0)
    with pytest.raises(QuotaExceededError) as info:
        make_client(tmp_path, FakeTransport(), config).complete("m", MESSAGES)
    assert info.value.limit == "budget_global"


# --- Quotas journaliers et débit -------------------------------------------------------


def test_daily_token_quota_refuses_and_survives_a_restart(tmp_path: Path) -> None:
    clock = FakeClock()
    transport = FakeTransport()
    config = make_config(tokens_per_day=400)
    client = make_client(tmp_path, transport, config, clock=clock)
    calls, _, refusal = _until_refused(
        lambda index: client.complete("m", question(index), max_tokens=100).cost_usd
    )
    assert refusal.limit == "tokens_per_day"
    assert calls >= 2

    restarted = make_client(tmp_path, transport, config, clock=clock)
    with pytest.raises(QuotaExceededError):
        restarted.complete("m", question(100), max_tokens=100)
    clock.now += 86_400
    assert not restarted.complete("m", question(101), max_tokens=100).cached


def test_daily_request_quota(tmp_path: Path) -> None:
    client = make_client(tmp_path, FakeTransport(), make_config(requests_per_day=2))
    client.complete("m", question(1))
    client.complete("m", question(2))
    with pytest.raises(QuotaExceededError) as info:
        client.complete("m", question(3))
    assert info.value.limit == "requests_per_day"
    assert info.value.retry_after_s == pytest.approx(86_400)


def test_cached_answers_do_not_count_against_quotas(tmp_path: Path) -> None:
    client = make_client(tmp_path, FakeTransport(), make_config(requests_per_day=1))
    client.complete("m", MESSAGES)
    for _ in range(5):
        assert client.complete("m", MESSAGES).cached


def test_minute_limit_waits_then_proceeds(tmp_path: Path) -> None:
    clock = FakeClock()
    transport = FakeTransport()
    client = make_client(tmp_path, transport, make_config(requests_per_minute=2, max_wait_s=90), clock=clock)
    for index in range(3):
        client.complete("m", question(index))
    assert len(transport.requests) == 3
    assert sum(clock.sleeps) == pytest.approx(60, abs=0.01)
    assert client.waited_s == pytest.approx(60, abs=0.01)  # déductible de la latence par le banc


def test_minute_limit_refuses_when_the_wait_is_too_long(tmp_path: Path) -> None:
    transport = FakeTransport()
    client = make_client(tmp_path, transport, make_config(requests_per_minute=1, max_wait_s=5))
    client.complete("m", question(1))
    with pytest.raises(QuotaExceededError) as info:
        client.complete("m", question(2))
    assert info.value.limit == "requests_per_minute"
    assert info.value.retry_after_s == pytest.approx(60, abs=0.01)
    assert len(transport.requests) == 1


def test_tokens_per_minute_wait_uses_the_real_usage(tmp_path: Path) -> None:
    clock = FakeClock()
    transport = FakeTransport(openai_response(tokens_in=500, tokens_out=400))
    client = make_client(tmp_path, transport, make_config(tokens_per_minute=1000, max_wait_s=90), clock=clock)
    client.complete("m", question(1), max_tokens=100)
    client.complete("m", question(2), max_tokens=100)  # 900 tokens réels déjà comptés : attente
    assert sum(clock.sleeps) == pytest.approx(60, abs=0.01)


def test_call_larger_than_the_minute_token_limit_is_refused_at_once(tmp_path: Path) -> None:
    transport = FakeTransport()
    client = make_client(tmp_path, transport, make_config(tokens_per_minute=50))
    with pytest.raises(QuotaExceededError) as info:
        client.complete("m", MESSAGES, max_tokens=100)
    assert info.value.limit == "tokens_per_minute"
    assert transport.requests == []


# --- Reprise et erreurs du fournisseur ---------------------------------------------------


def test_transient_errors_are_retried(tmp_path: Path) -> None:
    clock = FakeClock()
    transport = FakeTransport(
        error_response(503), error_response(429, headers={"retry-after": "2"}), openai_response()
    )
    completion = make_client(tmp_path, transport, clock=clock).complete("m", MESSAGES)
    assert completion.text
    assert len(transport.requests) == 3
    assert clock.sleeps == [1.0, 2.0]
    assert _statuses(tmp_path) == {"ok": 1}


def test_network_failures_end_as_unavailable(tmp_path: Path) -> None:
    transport = FakeTransport(TransportError("connexion impossible : refusée"))
    with pytest.raises(LLMUnavailableError, match="échec après 3 envoi"):
        make_client(tmp_path, transport).complete("m", MESSAGES)
    assert len(transport.requests) == 3
    assert _statuses(tmp_path) == {"error": 1}


def test_provider_quota_with_a_long_retry_after_is_a_quota_error(tmp_path: Path) -> None:
    transport = FakeTransport(error_response(429, "Rate limit reached", headers={"retry-after": "3600"}))
    with pytest.raises(QuotaExceededError) as info:
        make_client(tmp_path, transport).complete("m", MESSAGES)
    assert info.value.limit == "fournisseur"
    assert info.value.retry_after_s == 3600
    assert "Rate limit reached" in info.value.detail
    assert len(transport.requests) == 1


def test_a_provider_refusal_is_remembered_until_retry_after(tmp_path: Path) -> None:
    """Retenu dans le journal : un second processus n'interroge pas non plus le fournisseur."""
    clock = FakeClock()
    transport = FakeTransport(error_response(429, headers={"retry-after": "3600"}), openai_response())
    with pytest.raises(QuotaExceededError):
        make_client(tmp_path, transport, clock=clock).complete("m", MESSAGES)
    clock.now += 600
    other = make_client(tmp_path, transport, clock=clock)
    with pytest.raises(QuotaExceededError) as info:
        other.complete("m", MESSAGES)
    assert (info.value.limit, info.value.retry_after_s) == ("fournisseur", 3000)
    assert len(transport.requests) == 1
    clock.now += 3001
    assert other.complete("m", MESSAGES).text
    assert len(transport.requests) == 2


def test_a_short_retry_after_does_not_block_the_next_call(tmp_path: Path) -> None:
    clock = FakeClock()
    short = error_response(429, headers={"retry-after": "20"})
    transport = FakeTransport(short, short, short, short, openai_response())
    client = make_client(tmp_path, transport, clock=clock)
    with pytest.raises(QuotaExceededError):
        client.complete("m", MESSAGES)
    assert client.complete("m", MESSAGES).text


def test_retries_after_a_refusal_stop_at_the_deadline(tmp_path: Path) -> None:
    """5 s au total : après une attente de 3 s, une seconde attente dépasserait l'échéance."""
    config = make_config(max_wait_s=4)
    provider = config.providers["test"].model_copy(update={"timeout_s": 1.0})
    config = config.model_copy(update={"providers": {"test": provider}})
    transport = FakeTransport(error_response(429, headers={"retry-after": "3"}))
    clock = FakeClock()
    with pytest.raises(QuotaExceededError):
        make_client(tmp_path, transport, config, clock=clock).complete("m", MESSAGES)
    assert len(transport.requests) == 2
    assert clock.sleeps == [3.0]


def test_cache_still_answers_while_the_provider_refuses(tmp_path: Path) -> None:
    transport = FakeTransport(openai_response(), error_response(429, headers={"retry-after": "3600"}))
    client = make_client(tmp_path, transport)
    client.complete("m", question(1))
    with pytest.raises(QuotaExceededError):
        client.complete("m", question(2))
    assert client.complete("m", question(1)).cached


def test_a_ledger_from_an_older_version_gets_the_missing_table(tmp_path: Path) -> None:
    path = tmp_path / "usage.sqlite3"
    UsageLedger(path)
    with contextlib.closing(sqlite3.connect(path)) as connection:
        connection.execute("DROP TABLE blocks")
    UsageLedger(path).block("m", 5.0)
    with UsageLedger(path).transaction() as tx:
        assert tx.blocked_until("m") == 5.0


def test_a_shorter_refusal_does_not_shorten_a_longer_one(tmp_path: Path) -> None:
    ledger = UsageLedger(tmp_path / "usage.sqlite3")
    ledger.block("m", 3600.0)
    ledger.block("m", 40.0)
    with ledger.transaction() as tx:
        assert tx.blocked_until("m") == 3600.0


def test_nothing_is_sent_nor_billed_when_a_pause_overruns_the_deadline(tmp_path: Path) -> None:
    clock = FakeClock()
    transport = FakeTransport(error_response(429), openai_response())
    client = make_client(
        tmp_path, transport, make_config(price_out=1.0, budget=1, provider_budget=1), clock=clock
    )
    client._sleep = lambda seconds: clock.sleep(seconds + 500)
    with pytest.raises(LLMUnavailableError, match="échéance dépassée après 1 envoi"):
        client.complete("m", MESSAGES)
    assert len(transport.requests) == 1
    (row,) = client.ledger.summary(0.0)
    assert row.cost_usd == 0


def test_an_absurd_retry_after_blocks_one_day_at_most(tmp_path: Path) -> None:
    clock = FakeClock()
    transport = FakeTransport(error_response(429, headers={"retry-after": "1e12"}), openai_response())
    client = make_client(tmp_path, transport, clock=clock)
    with pytest.raises(QuotaExceededError):
        client.complete("m", MESSAGES)
    clock.now += 86_401
    assert client.complete("m", MESSAGES).text


def test_all_sends_of_a_call_share_one_deadline(tmp_path: Path) -> None:
    """timeout_s (60) + max_wait_s (30) : la reprise n'a que le reste, et il n'y en a pas de troisième."""
    clock = FakeClock()
    timeouts: list[float] = []

    def slow(request: HttpRequest) -> HttpResponse:
        timeouts.append(request.timeout_s)
        clock.now += request.timeout_s
        raise TransportError("délai dépassé")

    start = clock.now
    client = make_client(tmp_path, FakeTransport(), clock=clock)
    client._transport = slow
    with pytest.raises(LLMUnavailableError, match="échec après 2 envoi"):
        client.complete("m", MESSAGES)
    assert timeouts == [60.0, 29.0]
    assert clock.now - start == 90.0


def test_key_is_masked_in_local_variables(tmp_path: Path) -> None:
    client = make_client(tmp_path, FakeTransport())
    provider = client.config.providers["test"]
    assert SECRET not in repr(client._api_key("test", provider))

    client._env = {KEY_ENV: SECRET + "\u00e9"}
    with pytest.raises(LLMUnavailableError) as info:
        client.complete("m", MESSAGES)
    frame = info.value.__traceback__
    while frame is not None:
        if "tai_llm" in frame.tb_frame.f_code.co_filename:
            shown = {name: repr(value) for name, value in frame.tb_frame.f_locals.items()}
            assert SECRET not in str(shown), frame.tb_frame.f_code.co_name
        frame = frame.tb_next


def test_rejected_key_is_not_retried(tmp_path: Path) -> None:
    transport = FakeTransport(error_response(401, "Invalid API Key"))
    with pytest.raises(LLMUnavailableError) as info:
        make_client(tmp_path, transport).complete("m", MESSAGES)
    assert KEY_ENV in info.value.detail
    assert len(transport.requests) == 1


def test_missing_key_fails_before_anything_is_reserved(tmp_path: Path) -> None:
    transport = FakeTransport()
    with pytest.raises(LLMUnavailableError, match=KEY_ENV):
        make_client(tmp_path, transport, env={}).complete("m", MESSAGES)
    assert transport.requests == []
    assert _statuses(tmp_path) == {}


def test_key_with_control_characters_is_refused(tmp_path: Path) -> None:
    with pytest.raises(LLMUnavailableError, match="ASCII imprimables"):
        make_client(tmp_path, FakeTransport(), env={KEY_ENV: "abc\r\nX-Injecte: 1"}).complete("m", MESSAGES)


def test_unexpected_response_shape_is_unavailable(tmp_path: Path) -> None:
    transport = FakeTransport(HttpResponse(200, {}, b'{"pas": "de choix"}'))
    with pytest.raises(LLMUnavailableError, match="réponse inattendue"):
        make_client(tmp_path, transport).complete("m", MESSAGES)
    assert _statuses(tmp_path) == {"error": 1}


def test_max_tokens_is_bounded_by_the_model(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="max_tokens"):
        make_client(tmp_path, FakeTransport()).complete("m", MESSAGES, max_tokens=5000)


# --- Secrets (T11) -------------------------------------------------------------------------


def test_key_goes_only_to_the_provider_and_never_to_disk_or_logs(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    transport = FakeTransport(openai_response(), error_response(401, "Invalid API Key"))
    client = make_client(tmp_path, transport)
    with caplog.at_level(logging.DEBUG, logger="tai_llm"):
        client.complete("m", question(1))
        with pytest.raises(LLMUnavailableError) as info:
            client.complete("m", question(2))

    request = transport.requests[0]
    assert request.url == f"{BASE_URL}/chat/completions"
    assert request.headers["authorization"] == f"Bearer {SECRET}"
    assert SECRET.encode() not in request.body
    assert SECRET not in repr(request)
    assert SECRET not in caplog.text
    assert SECRET not in str(info.value)
    for path in tmp_path.rglob("*"):
        if path.is_file():
            assert SECRET.encode() not in path.read_bytes(), path


# --- Sortie structurée (T14) ---------------------------------------------------------------


def test_structured_output_with_a_provider_schema(tmp_path: Path) -> None:
    transport = FakeTransport(openai_response('{"tables": ["effectifs"]}'))
    result = make_client(tmp_path, transport).structured("m", MESSAGES, Plan)

    assert result.value == Plan(tables=["effectifs"])
    response_format = transport.body()["response_format"]
    assert response_format["type"] == "json_schema"
    assert response_format["json_schema"]["name"] == "Plan"
    assert response_format["json_schema"]["schema"] == Plan.model_json_schema()


@pytest.mark.parametrize(
    ("mode", "response_format"), [("json_object", {"type": "json_object"}), ("prompt", None)]
)
def test_structured_output_described_in_the_prompt(
    tmp_path: Path, mode: str, response_format: dict[str, str] | None
) -> None:
    transport = FakeTransport(openai_response('Voici :\n```json\n{"tables": ["ecoles"]}\n```'))
    client = make_client(tmp_path, transport, make_config(structured=mode))
    assert client.structured("m", MESSAGES, Plan).value.tables == ["ecoles"]

    body = transport.body()
    assert body.get("response_format") == response_format
    system = body["messages"][0]
    assert system["role"] == "system"
    assert system["content"].startswith("Tu traduis des questions en SQL.")
    assert '"tables"' in system["content"]
    assert len(body["messages"]) == len(MESSAGES)


def test_invalid_structured_output_is_not_cached(tmp_path: Path) -> None:
    transport = FakeTransport(openai_response("je ne sais pas"), openai_response('{"tables": []}'))
    client = make_client(tmp_path, transport)
    with pytest.raises(LLMOutputError) as info:
        client.structured("m", MESSAGES, Plan)
    assert info.value.completion.text == "je ne sais pas"
    assert client.structured("m", MESSAGES, Plan).value.tables == []
    assert len(transport.requests) == 2


def test_truncated_output_is_reported_as_such(tmp_path: Path) -> None:
    transport = FakeTransport(openai_response('{"tables": ["eff', finish="length"))
    with pytest.raises(LLMOutputError, match="tronquée"):
        make_client(tmp_path, transport).structured("m", MESSAGES, Plan)


def _rejected(message: str, generation: str, code: str = "json_validate_failed") -> HttpResponse:
    error = {"message": message, "code": code, "failed_generation": generation}
    return HttpResponse(400, {}, json.dumps({"error": error}).encode())


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("Failed to validate JSON. Please adjust your prompt.", "non conforme"),
        ("max completion tokens reached before generating a valid document", "tronquée"),
    ],
)
def test_json_rejected_by_the_provider_is_a_model_error(tmp_path: Path, message: str, expected: str) -> None:
    transport = FakeTransport(_rejected(message, '{"tables": ["eff'))
    client = make_client(tmp_path, transport, make_config(price_out=1.0, budget=1.0, provider_budget=1.0))
    with pytest.raises(LLMOutputError, match=expected) as info:
        client.structured("m", MESSAGES, Plan, max_tokens=500)
    assert info.value.completion.text == '{"tables": ["eff'
    assert info.value.completion.tokens_out == 500  # usage inconnu : borne haute
    assert info.value.completion.cost_usd == pytest.approx(500 / 1_000_000)
    assert len(transport.requests) == 1
    assert _statuses(tmp_path) == {"ok": 1}


def test_rejected_json_is_billed_at_the_upper_bound_and_never_cached_nor_logged(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    transport = FakeTransport(_rejected("Failed to validate JSON.", "TEXTE-GENERE"))
    config = make_config(price_in=1.0, price_out=1.0, budget=1.0, provider_budget=1.0)
    client = make_client(tmp_path, transport, config)
    with caplog.at_level(logging.DEBUG, logger="tai_llm"):
        for _ in range(2):
            with pytest.raises(LLMOutputError) as info:
                client.structured("m", MESSAGES, Plan, max_tokens=500)
    assert len(transport.requests) == 2  # rien n'est relu du cache
    assert "TEXTE-GENERE" not in caplog.text + str(info.value)
    size = len(transport.requests[0].body)
    (row,) = UsageLedger(tmp_path / "usage.sqlite3").summary(0.0)
    assert row.cost_usd == pytest.approx(2 * (size + 500) / 1_000_000)  # un token par octet au plus


def test_rejected_json_that_is_valid_once_unwrapped_is_accepted(tmp_path: Path) -> None:
    """Même tolérance que pour les fournisseurs sans schéma : le texte autour du JSON est retiré."""
    transport = FakeTransport(_rejected("Failed to validate JSON.", 'Voici : {"tables": ["ecoles"]}'))
    assert make_client(tmp_path, transport).structured("m", MESSAGES, Plan).value.tables == ["ecoles"]


def test_other_bad_requests_stay_unavailable(tmp_path: Path) -> None:
    transport = FakeTransport(_rejected("Invalid schema", "", code="invalid_request_error"))
    with pytest.raises(LLMUnavailableError, match="HTTP 400"):
        make_client(tmp_path, transport).structured("m", MESSAGES, Plan)
    with pytest.raises(LLMUnavailableError, match="HTTP 400"):
        make_client(tmp_path, FakeTransport(_rejected("x", ""))).complete("m", MESSAGES)


def test_extra_body_is_sent_but_cannot_override_the_request(tmp_path: Path) -> None:
    transport = FakeTransport()
    make_client(tmp_path, transport, make_config(extra_body={"reasoning_effort": "low"})).complete(
        "m", MESSAGES
    )
    assert transport.body()["reasoning_effort"] == "low"
    with pytest.raises(ValueError, match="extra_body"):
        make_config(extra_body={"messages": []})
    with pytest.raises(ValueError, match="service_tier"):  # champ inconnu : refusé d'office
        make_config(extra_body={"service_tier": "flex"})


# --- API Messages d'Anthropic ----------------------------------------------------------------


def test_anthropic_messages_api(tmp_path: Path) -> None:
    payload = (
        b'{"id": "msg_1", "type": "message", "model": "claude-test-1", "stop_reason": "end_turn",'
        b' "content": [{"type": "text", "text": "{\\"tables\\": [\\"effectifs\\"]}"}],'
        b' "usage": {"input_tokens": 30, "output_tokens": 8}}'
    )
    transport = FakeTransport(HttpResponse(200, {}, payload))
    client = make_client(tmp_path, transport, make_config(api="anthropic", structured="prompt"))
    result = client.structured("m", MESSAGES, Plan, seed=3)

    assert result.value.tables == ["effectifs"]
    assert (result.completion.model, result.completion.tokens_in, result.completion.tokens_out) == (
        "claude-test-1",
        30,
        8,
    )
    request = transport.requests[0]
    assert request.url == f"{BASE_URL}/messages"
    assert request.headers["x-api-key"] == SECRET
    assert "authorization" not in request.headers
    assert request.headers["anthropic-version"] == "2023-06-01"
    body = transport.body()
    assert body["system"].startswith("Tu traduis des questions en SQL.")
    assert [turn["role"] for turn in body["messages"]] == ["user"]
    assert "seed" not in body


def test_seed_separates_cache_entries_even_when_the_provider_ignores_it(tmp_path: Path) -> None:
    """Anthropic ne reçoit pas la graine : sans elle dans la clé, N candidates reliraient la même réponse."""
    payload = (
        b'{"id": "msg_1", "type": "message", "model": "claude-test-1", "stop_reason": "end_turn",'
        b' "content": [{"type": "text", "text": "Bonjour"}], "usage": {"input_tokens": 3, "output_tokens": 1}}'
    )
    transport = FakeTransport(HttpResponse(200, {}, payload))
    client = make_client(tmp_path, transport, make_config(api="anthropic", structured="prompt"))
    for seed in (1, 2, 1):
        client.complete("m", MESSAGES, temperature=0.7, seed=seed)
    assert len(transport.requests) == 2
    assert transport.body(0) == transport.body(1)  # même corps, entrées de cache distinctes


def test_anthropic_only_accepts_prompt_structured_output() -> None:
    with pytest.raises(ValueError, match="anthropic"):
        make_config(api="anthropic", structured="json_schema")


# --- Suites de la revue de sécurité ------------------------------------------------------


def test_invisible_character_in_the_key_is_refused_before_sending(tmp_path: Path) -> None:
    transport = FakeTransport()
    client = make_client(tmp_path, transport, env={KEY_ENV: SECRET + "\u200b"})
    with pytest.raises(LLMUnavailableError) as info:
        client.complete("m", MESSAGES)
    assert SECRET not in repr(info.value)
    assert transport.requests == []


def test_failed_sends_still_count_against_quotas_and_budget(tmp_path: Path) -> None:
    config = make_config(price_in=1.0, price_out=1.0, budget=1.0, provider_budget=1.0)
    transport = FakeTransport(TransportError("connexion impossible ou interrompue (TimeoutError)"))
    with pytest.raises(LLMUnavailableError):
        make_client(tmp_path, transport, config).complete("m", MESSAGES, max_tokens=100)
    (row,) = UsageLedger(tmp_path / "usage.sqlite3").summary(0.0)
    assert row.status == "error"
    payload = len(transport.requests[0].body)
    assert row.cost_usd == pytest.approx(3 * (payload + 100) / 1_000_000)


def test_server_errors_before_a_success_are_added_to_the_cost(tmp_path: Path) -> None:
    config = make_config(price_in=1.0, price_out=1.0, budget=1.0, provider_budget=1.0)
    transport = FakeTransport(error_response(503), openai_response(tokens_in=10, tokens_out=10))
    completion = make_client(tmp_path, transport, config).complete("m", MESSAGES, max_tokens=100)
    payload = len(transport.requests[0].body)
    assert completion.cost_usd == pytest.approx((20 + payload + 100) / 1_000_000)


@pytest.mark.parametrize("usage", [{"prompt_tokens": -5_000_000, "completion_tokens": -1}, {}, None])
def test_missing_or_absurd_usage_falls_back_to_the_upper_estimate(
    tmp_path: Path, usage: dict[str, int] | None
) -> None:
    payload = {
        "model": RETURNED_MODEL,
        "choices": [{"message": {"content": "ok"}, "finish_reason": "stop"}],
        "usage": usage,
    }
    import json  # noqa: PLC0415

    transport = FakeTransport(HttpResponse(200, {}, json.dumps(payload).encode()))
    completion = make_client(tmp_path, transport).complete("m", MESSAGES, max_tokens=100)
    assert completion.tokens_in == len(transport.requests[0].body)
    assert completion.tokens_out == 100


def test_negative_usage_cannot_inflate_the_budget(tmp_path: Path) -> None:
    config = make_config(price_in=10.0, price_out=10.0, budget=0.004, provider_budget=0.004)
    transport = FakeTransport(openai_response(tokens_in=-10_000_000, tokens_out=-10_000_000))
    client = make_client(tmp_path, transport, config)
    calls, spent, _ = _until_refused(
        lambda index: client.complete("m", question(index), max_tokens=100).cost_usd
    )
    assert calls < 5
    assert 0 < spent <= 0.004


def test_too_large_response_is_not_retried(tmp_path: Path) -> None:
    transport = FakeTransport(TransportError("réponse de plus de 8388608 octets", retryable=False))
    with pytest.raises(LLMUnavailableError, match="échec après 1 envoi"):
        make_client(tmp_path, transport).complete("m", MESSAGES)
    assert len(transport.requests) == 1


def test_provider_message_is_sanitized(tmp_path: Path) -> None:
    message = "Incorrect API key provided: sk-proj-abcd****wxyz.\n2026-12-04 FAUX JOURNAL org_01hxyz"
    transport = FakeTransport(error_response(401, message))
    with pytest.raises(LLMUnavailableError) as info:
        make_client(tmp_path, transport).complete("m", MESSAGES)
    detail = info.value.detail
    assert "\n" not in detail
    assert "wxyz" not in detail
    assert "org_01" not in detail
    assert "Incorrect API key provided" in detail


def test_provider_quota_is_logged_and_recorded_as_a_refusal(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    transport = FakeTransport(error_response(429, headers={"retry-after": "3600"}))
    with caplog.at_level(logging.WARNING, logger="tai_llm"), pytest.raises(QuotaExceededError):
        make_client(tmp_path, transport).complete("m", MESSAGES)
    assert "refusé par le fournisseur" in caplog.text
    assert _statuses(tmp_path) == {"refused": 1}


def test_only_external_providers_may_use_the_environment_proxy(tmp_path: Path) -> None:
    transport = FakeTransport()
    make_client(tmp_path, transport).complete("m", MESSAGES)
    assert transport.requests[-1].use_proxy is True
    local = make_config()
    local = local.model_copy(
        update={
            "providers": {
                "test": local.providers["test"].model_copy(
                    update={"external": False, "base_url": "http://localhost:11434/v1"}
                )
            }
        }
    )
    make_client(tmp_path, transport, local).complete("m", question(1))
    assert transport.requests[-1].use_proxy is False


def test_invalid_structured_output_is_never_written_to_the_cache(tmp_path: Path) -> None:
    transport = FakeTransport(openai_response('{"tables": "pas une liste"}'))
    with pytest.raises(LLMOutputError):
        make_client(tmp_path, transport).structured("m", MESSAGES, Plan)
    assert not any((tmp_path / "responses").rglob("*.json"))


@pytest.mark.parametrize(("text", "finish"), [("", "stop"), ("   ", "stop"), ("début de répo", "length")])
def test_empty_or_truncated_text_is_not_cached(tmp_path: Path, text: str, finish: str) -> None:
    transport = FakeTransport(openai_response(text, finish=finish))
    client = make_client(tmp_path, transport)
    client.complete("m", MESSAGES)
    client.complete("m", MESSAGES)
    assert len(transport.requests) == 2


class Count(BaseModel):
    n: int


def test_structured_validation_is_strict(tmp_path: Path) -> None:
    transport = FakeTransport(openai_response('{"n": "3"}'))
    with pytest.raises(LLMOutputError):
        make_client(tmp_path, transport).structured("m", MESSAGES, Count)


def test_deeply_nested_response_is_unavailable(tmp_path: Path) -> None:
    transport = FakeTransport(HttpResponse(200, {}, b"[" * 200_000))
    with pytest.raises(LLMUnavailableError, match="réponse inattendue"):
        make_client(tmp_path, transport).complete("m", MESSAGES)


def test_returned_model_name_is_cleaned(tmp_path: Path) -> None:
    raw = b'{"model": "faux\\nJOURNAL", "choices": [{"message": {"content": "ok"}}], "usage": {}}'
    completion = make_client(tmp_path, FakeTransport(HttpResponse(200, {}, raw))).complete("m", MESSAGES)
    assert completion.model == "fauxJOURNAL"


def test_retention_is_applied(tmp_path: Path) -> None:
    import os  # noqa: PLC0415

    clock = FakeClock()
    client = make_client(tmp_path, FakeTransport(), clock=clock)
    client.complete("m", MESSAGES)
    entries = list((tmp_path / "responses").rglob("*.json"))
    assert len(entries) == 1
    old = clock.now - 40 * 86_400
    os.utime(entries[0], (old, old))
    clock.now += 400 * 86_400
    client.purge()
    assert not entries[0].exists()
    assert UsageLedger(tmp_path / "usage.sqlite3").summary(0.0) == []
