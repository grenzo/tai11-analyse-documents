"""Journal d'usage (SQLite) : base du limiteur, du plafond de dépense et du suivi des coûts.

Chaque appel réserve une ligne `pending` (tokens et coût estimés) dans une
transaction `BEGIN IMMEDIATE` : la vérification des limites et la réservation sont
atomiques, y compris entre plusieurs processus de l'API. La ligne est ensuite
complétée avec l'usage réel. Le journal survit aux redémarrages : les quotas
journaliers aussi. Il ne contient ni prompt, ni réponse, ni clé.

Une ligne `error` garde les tokens et le coût estimés des envois que le fournisseur
a pu traiter (délai dépassé, 5xx, réponse illisible) : ils comptent dans les quotas
et le plafond, comme les lignes `pending` et `ok`.

Mode WAL sans synchronisation à chaque écriture : 20 questions simultanées attendaient sinon le
disque chacune leur tour, jusqu'à 12 s. Un arrêt de l'API ne perd rien ; une coupure de courant
peut faire oublier les tout derniers appels.
"""

from __future__ import annotations

import sqlite3
import time
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

Status = Literal["pending", "ok", "error", "cache", "refused"]

_SCHEMA = """
CREATE TABLE IF NOT EXISTS calls (
    id INTEGER PRIMARY KEY,
    ts REAL NOT NULL,
    provider TEXT NOT NULL,
    model_key TEXT NOT NULL,
    model TEXT,
    status TEXT NOT NULL CHECK (status IN ('pending', 'ok', 'error', 'cache', 'refused')),
    tokens INTEGER NOT NULL DEFAULT 0,
    tokens_in INTEGER NOT NULL DEFAULT 0,
    tokens_out INTEGER NOT NULL DEFAULT 0,
    cost_usd REAL NOT NULL DEFAULT 0,
    latency_ms INTEGER,
    detail TEXT
);
CREATE INDEX IF NOT EXISTS calls_model_ts ON calls (model_key, ts);
CREATE INDEX IF NOT EXISTS calls_provider_ts ON calls (provider, ts);
CREATE TABLE IF NOT EXISTS blocks (
    model_key TEXT PRIMARY KEY,
    until REAL NOT NULL
);
"""


@dataclass(frozen=True)
class Window:
    """Requêtes envoyées (réussies, en cours ou en échec) et tokens consommés depuis un instant."""

    requests: int
    tokens: int
    oldest: float | None


@dataclass(frozen=True)
class UsageRow:
    model_key: str
    status: str
    calls: int
    tokens_in: int
    tokens_out: int
    cost_usd: float


class LedgerTransaction:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def window(self, model_key: str, since: float) -> Window:
        count, tokens, oldest = self._connection.execute(
            "SELECT count(*), coalesce(sum(tokens), 0), min(ts) FROM calls "
            "WHERE model_key = ? AND ts > ? AND status IN ('pending', 'ok', 'error')",
            (model_key, since),
        ).fetchone()
        return Window(int(count), int(tokens), oldest)

    def spend(self, since: float, provider: str | None = None) -> float:
        if provider is None:
            row = self._connection.execute(
                "SELECT coalesce(sum(cost_usd), 0) FROM calls "
                "WHERE ts > ? AND status IN ('pending', 'ok', 'error')",
                (since,),
            ).fetchone()
        else:
            row = self._connection.execute(
                "SELECT coalesce(sum(cost_usd), 0) FROM calls "
                "WHERE ts > ? AND provider = ? AND status IN ('pending', 'ok', 'error')",
                (since, provider),
            ).fetchone()
        return float(row[0])

    def blocked_until(self, model_key: str) -> float | None:
        """Fin du refus annoncé par le fournisseur (`Retry-After`), ou None."""
        row = self._connection.execute(
            "SELECT until FROM blocks WHERE model_key = ?", (model_key,)
        ).fetchone()
        return None if row is None else float(row[0])

    def insert(
        self,
        *,
        ts: float,
        provider: str,
        model_key: str,
        status: Status,
        tokens: int = 0,
        cost_usd: float = 0.0,
        detail: str | None = None,
    ) -> int:
        cursor = self._connection.execute(
            "INSERT INTO calls (ts, provider, model_key, status, tokens, cost_usd, detail) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (ts, provider, model_key, status, tokens, cost_usd, detail),
        )
        assert cursor.lastrowid is not None  # noqa: S101 — garanti par SQLite après un INSERT
        return cursor.lastrowid


def _use_wal(connection: sqlite3.Connection) -> None:
    """Réglage gardé dans le fichier. SQLite n'attend pas (`timeout`) quand deux processus, l'API et la
    purge, font ce changement au même instant : on réessaie, 5 s au plus."""
    for attempt in range(100):
        try:
            connection.execute("PRAGMA journal_mode = WAL")
        except sqlite3.OperationalError:
            if attempt == 99:
                raise
            time.sleep(0.05)
        else:
            return


class UsageLedger:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with self._connect() as connection:
            _use_wal(connection)
            connection.executescript(_SCHEMA)

    @contextmanager
    def _connect(self) -> Generator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path, timeout=10.0, isolation_level=None)
        try:
            connection.execute("PRAGMA synchronous = NORMAL")
            yield connection
        finally:
            connection.close()

    @contextmanager
    def transaction(self) -> Generator[LedgerTransaction]:
        with self._connect() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                yield LedgerTransaction(connection)
            except BaseException:
                connection.execute("ROLLBACK")
                raise
            connection.execute("COMMIT")

    def record(
        self, *, ts: float, provider: str, model_key: str, status: Status, detail: str | None = None
    ) -> int:
        with self.transaction() as tx:
            return tx.insert(ts=ts, provider=provider, model_key=model_key, status=status, detail=detail)

    def finish(
        self,
        row_id: int,
        *,
        status: Status,
        model: str | None = None,
        tokens_in: int = 0,
        tokens_out: int = 0,
        tokens: int | None = None,
        cost_usd: float = 0.0,
        latency_ms: int | None = None,
        detail: str | None = None,
    ) -> None:
        """Complète une réservation ; `tokens` (entrée + sortie par défaut) compte dans les quotas."""
        with self._connect() as connection:
            connection.execute(
                "UPDATE calls SET status = ?, model = ?, tokens_in = ?, tokens_out = ?, tokens = ?, "
                "cost_usd = ?, latency_ms = ?, detail = ? WHERE id = ?",
                (
                    status,
                    model,
                    tokens_in,
                    tokens_out,
                    tokens_in + tokens_out if tokens is None else tokens,
                    cost_usd,
                    latency_ms,
                    detail,
                    row_id,
                ),
            )

    def block(self, model_key: str, until: float) -> None:
        """Retient un 429 du fournisseur, pour tous les processus : inutile de le réinterroger avant.
        L'échéance la plus lointaine l'emporte (réponses simultanées)."""
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO blocks (model_key, until) VALUES (?, ?) "
                "ON CONFLICT (model_key) DO UPDATE SET until = max(until, excluded.until)",
                (model_key, until),
            )

    def purge(self, before: float) -> int:
        """Supprime les lignes antérieures à `before` (conservation bornée, NF9) ; renvoie leur nombre."""
        with self._connect() as connection:
            return connection.execute("DELETE FROM calls WHERE ts < ?", (before,)).rowcount

    def summary(self, since: float) -> list[UsageRow]:
        """Appels, tokens et coût par modèle et par statut depuis `since` (horodatage Unix)."""
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT model_key, status, count(*), sum(tokens_in), sum(tokens_out), sum(cost_usd) "
                "FROM calls WHERE ts > ? GROUP BY model_key, status ORDER BY model_key, status",
                (since,),
            ).fetchall()
        return [UsageRow(m, s, int(c), int(i), int(o), float(cost)) for m, s, c, i, o, cost in rows]
