"""Journal d'usage sous charge (NF3) : 20 appels simultanés n'attendent pas le disque un par un."""

from __future__ import annotations

import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from tai_llm.ledger import UsageLedger, _use_wal


def test_simultaneous_calls_are_all_recorded_without_syncing_each_one(tmp_path: Path) -> None:
    ledger = UsageLedger(tmp_path / "usage.sqlite3")

    def call(_: int) -> None:
        with ledger.transaction() as tx:
            row = tx.insert(ts=1.0, provider="local", model_key="m", status="pending", tokens=10)
        ledger.finish(row, status="ok", tokens_in=3, tokens_out=4)

    with ThreadPoolExecutor(20) as pool:
        list(pool.map(call, range(100)))
    with ledger.transaction() as tx:
        assert (tx.window("m", 0.0).requests, tx.window("m", 0.0).tokens) == (100, 700)
    with ledger._connect() as connection:
        assert connection.execute("PRAGMA synchronous").fetchone() == (1,)  # NORMAL
    with sqlite3.connect(ledger.path) as connection:
        assert connection.execute("PRAGMA journal_mode").fetchone() == ("wal",)


class _Contended:
    """Connexion que SQLite refuse `refusals` fois, comme quand un autre processus passe en WAL."""

    def __init__(self, refusals: int) -> None:
        self.refusals = refusals

    def execute(self, _: str) -> None:
        if self.refusals:
            self.refusals -= 1
            raise sqlite3.OperationalError("database is locked")


def test_switching_to_wal_survives_another_process_doing_the_same(monkeypatch: pytest.MonkeyPatch) -> None:
    """L'API et la purge démarrent ensemble sur un volume neuf."""
    monkeypatch.setattr("tai_llm.ledger.time.sleep", lambda _: None)
    contended = _Contended(refusals=3)
    _use_wal(contended)  # type: ignore[arg-type]
    assert contended.refusals == 0
    with pytest.raises(sqlite3.OperationalError):  # verrou jamais rendu : l'erreur reste visible
        _use_wal(_Contended(refusals=1000))  # type: ignore[arg-type]
