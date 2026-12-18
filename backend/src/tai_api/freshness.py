"""Moteur à jour : catalogue relu après un import, exemples ajoutés par l'administration.

Le vrai moteur lit écoles, campagnes et exemples au démarrage. Un import, une activation ou la
curation des exemples (F44) changent ces valeurs. Chaque processus compare donc, au plus toutes les
`INTERVAL_S` secondes et à l'occasion d'une question, leur version à celle de son moteur, et demande au
besoin un moteur à jour. Une seule requête s'en charge ; les autres gardent l'ancien en attendant. En
cas d'échec, l'ancien moteur continue de répondre.
"""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass

from sqlalchemy import Engine
from sqlalchemy.exc import SQLAlchemyError
from starlette.datastructures import State

from nl2sql.engine import Engine as QuestionEngine
from nl2sql.fewshot import Example
from tai_api import documents, examples

logger = logging.getLogger(__name__)
INTERVAL_S = 10.0


@dataclass(frozen=True)
class _State:
    data: str
    examples: str
    added: list[Example]


class EngineRefresher:
    def __init__(self, db: Engine | None, *, monotonic: Callable[[], float] = time.monotonic) -> None:
        self._db = db
        self._monotonic = monotonic
        self._lock = threading.Lock()
        self._checked: float | None = None
        # Données lues juste avant le catalogue du moteur ; les exemples de la base n'y sont pas encore :
        # le premier appel à `current`, au démarrage, les charge.
        state = self._read()
        self._data = state.data if state else None
        self._examples: str | None = None

    def _read(self) -> _State | None:
        if self._db is None:
            return None
        try:
            with self._db.begin() as conn:
                return _State(documents.version(conn), examples.version(conn), examples.for_engine(conn))
        except SQLAlchemyError:
            logger.warning("version des données illisible : moteur inchangé")
            return None

    def current(self, app: State) -> QuestionEngine:
        """Le moteur de l'application (`app.engine`), remplacé si les données ou les exemples ont changé.

        Il est lu et remplacé sous le verrou : sinon, une requête lente pourrait remettre en place un
        moteur à l'ancien catalogue, que plus rien ne signalerait comme périmé.
        """
        if self._db is not None and self._lock.acquire(blocking=False):
            try:
                if self._checked is None or self._monotonic() - self._checked >= INTERVAL_S:
                    self._refresh(app)
                    self._checked = self._monotonic()
            finally:
                self._lock.release()
        engine: QuestionEngine = app.engine
        return engine

    def _refresh(self, app: State) -> None:
        state = self._read()
        if state is None or (state.data, state.examples) == (self._data, self._examples):
            return
        try:
            app.engine = app.engine.refreshed(state.added, reload_catalog=state.data != self._data)
        except Exception:
            logger.exception("moteur non mis à jour ; nouvel essai dans %d s", INTERVAL_S)
            return
        self._data, self._examples = state.data, state.examples
        logger.info("moteur mis à jour : %d exemples ajoutés", len(state.added))
