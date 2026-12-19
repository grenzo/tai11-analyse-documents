"""Journal d'usage sous charge (NF3) : 20 appels simultanés n'attendent pas le disque un par un."""

from __future__ import annotations

import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tai_llm.ledger import UsageLedger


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
