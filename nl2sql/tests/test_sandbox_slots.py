"""Places SQL du bac à sable : jamais plus de connexions que le rôle n'en admet."""

from __future__ import annotations

import threading
import time
from concurrent.futures import ThreadPoolExecutor

import pytest

from nl2sql import sandbox
from nl2sql.sandbox import QueryResult, SandboxError
from nl2sql.validator import validate_sql

QUERY = validate_sql("SELECT ecole FROM effectifs", ["effectifs"])


def test_queries_beyond_the_limit_wait_for_their_turn(monkeypatch: pytest.MonkeyPatch) -> None:
    lock = threading.Lock()
    running = peak = 0

    def slow(*_: object) -> QueryResult:
        nonlocal running, peak
        with lock:
            running += 1
            peak = max(peak, running)
        time.sleep(0.02)
        with lock:
            running -= 1
        return QueryResult(columns=[], rows=[], truncated=False)

    monkeypatch.setattr(sandbox, "_execute", slow)
    with ThreadPoolExecutor(30) as pool:
        results = list(pool.map(sandbox.execute, [QUERY] * 30))
    assert len(results) == 30
    assert peak == sandbox.MAX_CONNECTIONS


def test_a_wait_too_long_is_an_infrastructure_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sandbox, "_slots", threading.BoundedSemaphore(1))
    monkeypatch.setattr(sandbox, "SLOT_WAIT_S", 0.01)
    assert sandbox._slots.acquire(blocking=False)
    with pytest.raises(SandboxError) as refused:
        sandbox.execute(QUERY)
    assert refused.value.code in sandbox.INFRASTRUCTURE_CODES
    sandbox._slots.release()


def test_a_failed_query_gives_its_slot_back(monkeypatch: pytest.MonkeyPatch) -> None:
    slots = threading.BoundedSemaphore(1)
    monkeypatch.setattr(sandbox, "_slots", slots)
    with pytest.raises(SandboxError):
        sandbox.execute(QUERY, url="postgresql://nl2sql_reader:x@127.0.0.1:1/absente")
    assert slots.acquire(blocking=False)
