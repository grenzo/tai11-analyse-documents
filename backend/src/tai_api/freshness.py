"""Moteur à jour après un import : le vrai moteur lit écoles et campagnes au démarrage.

Un import ou une activation change ces valeurs. Chaque processus compare donc, au plus toutes les
`INTERVAL_S` secondes et à l'occasion d'une question, la version des données à celle de son moteur,
et demande au besoin un moteur au catalogue relu. Une seule requête s'en charge ; les autres gardent
l'ancien moteur en attendant. En cas d'échec, l'ancien moteur continue de répondre.
"""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable

from sqlalchemy import Engine
from sqlalchemy.exc import SQLAlchemyError

from nl2sql.engine import Engine as QuestionEngine
from tai_api import documents

logger = logging.getLogger(__name__)
INTERVAL_S = 10.0


class EngineRefresher:
    def __init__(self, db: Engine | None, *, monotonic: Callable[[], float] = time.monotonic) -> None:
        self._db = db
        self._monotonic = monotonic
        self._lock = threading.Lock()
        self._checked: float | None = None
        # Lue au démarrage, avant tout import ultérieur : None si la base ne répond pas encore.
        self._version = self._read()

    def _read(self) -> str | None:
        if self._db is None:
            return None
        try:
            with self._db.begin() as conn:
                return documents.version(conn)
        except SQLAlchemyError:
            logger.warning("version des données illisible : catalogue du moteur inchangé")
            return None

    def current(self, engine: QuestionEngine) -> QuestionEngine:
        """Le moteur reçu, ou le même avec un catalogue relu si les données ont changé."""
        if self._db is None or not self._lock.acquire(blocking=False):
            return engine
        try:
            now = self._monotonic()
            if self._checked is not None and now - self._checked < INTERVAL_S:
                return engine
            self._checked = now
            version = self._read()
            if version is None or version == self._version:
                return engine
            try:
                refreshed = engine.refreshed()
            except Exception:
                logger.exception("catalogue du moteur non relu ; nouvel essai dans %d s", INTERVAL_S)
                return engine
            self._version = version
            logger.info("catalogue du moteur relu après un import")
            return refreshed
        finally:
            self._lock.release()
