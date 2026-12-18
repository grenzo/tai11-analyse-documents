"""Moteur simulé : réponses enregistrées, pour développer l'interface sans LLM.

Le binôme B développe contre ce moteur jusqu'au jalon J4 (PLAN §2). Le
scénario se choisit par mots-clés dans la question, ou est imposé au
constructeur (tests). Les réponses enregistrées reprennent de vraies valeurs
des fiches (questions de référence B01, B03…).
"""

from __future__ import annotations

import json
import time
import unicodedata
import uuid
from collections.abc import Sequence
from enum import StrEnum
from importlib import resources

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

from nl2sql.contract import QuestionRequest, QuestionResponse
from nl2sql.curation import example_sql
from nl2sql.engine import CheckedSQL, LLMUnavailableError, QuotaExceededError, SQLRefusedError
from nl2sql.fewshot import Example
from nl2sql.filters import Filters
from nl2sql.replay import Replay, ignored_warning
from nl2sql.validator import DEFAULT_MAX_ROWS, DIALECT, SQLRejectedError, validate_sql


class Scenario(StrEnum):
    ANSWERED = "answered"
    ANSWERED_SERIES = "answered_series"
    EMPTY = "empty"
    CLARIFICATION = "clarification"
    ABSTENTION = "abstention"
    LLM_ERROR = "llm_error"
    QUOTA = "quota"


# Premier mot-clé trouvé gagne ; l'ordre compte (du plus spécifique au plus général).
_KEYWORDS: tuple[tuple[str, Scenario], ...] = (
    ("quota", Scenario.QUOTA),
    ("panne", Scenario.LLM_ERROR),
    ("meteo", Scenario.ABSTENTION),
    ("geipi", Scenario.ABSTENTION),
    ("meilleure", Scenario.CLARIFICATION),
    ("2019", Scenario.EMPTY),
    ("aucun", Scenario.EMPTY),
    ("evolution", Scenario.ANSWERED_SERIES),
    ("evolue", Scenario.ANSWERED_SERIES),
    ("trois", Scenario.ANSWERED_SERIES),
)


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def choose_scenario(question: str) -> Scenario:
    normalized = _normalize(question)
    for keyword, scenario in _KEYWORDS:
        if keyword in normalized:
            return scenario
    return Scenario.ANSWERED


def load_fixture(scenario: Scenario) -> QuestionResponse:
    """Charge et valide une réponse enregistrée (lève si elle viole le contrat)."""
    raw = resources.files("nl2sql.fixtures").joinpath(f"{scenario.value}.json").read_text(encoding="utf-8")
    return QuestionResponse.model_validate(json.loads(raw))


class FakeEngine:
    """Moteur simulé conforme à l'interface Engine."""

    def __init__(self, scenario: Scenario | None = None, latency_s: float = 0.0) -> None:
        self._forced = scenario
        self._latency_s = latency_s

    def ask(self, request: QuestionRequest) -> QuestionResponse:
        scenario = self._forced or choose_scenario(request.question)
        if self._latency_s:
            time.sleep(self._latency_s)
        if scenario is Scenario.LLM_ERROR:
            raise LLMUnavailableError("Le fournisseur de modèle ne répond pas (scénario simulé).")
        if scenario is Scenario.QUOTA:
            raise QuotaExceededError("Le quota journalier du fournisseur est atteint (scénario simulé).")
        recorded = load_fixture(scenario)
        meta = recorded.meta.model_copy(
            update={"request_id": str(uuid.uuid4()), "strategy": request.strategy or recorded.meta.strategy}
        )
        return recorded.model_copy(update={"question": request.question, "meta": meta})

    def check(self, sql: str) -> CheckedSQL:
        """Mêmes règles que le vrai moteur, sauf l'existence des vues ; rien n'est exécuté."""
        try:
            views = [table.name for table in sqlglot.parse_one(sql, read=DIALECT).find_all(exp.Table)]
            validate_sql(sql, views)
            text = example_sql(sql, max_rows=DEFAULT_MAX_ROWS)
        except RecursionError:
            raise SQLRefusedError("requête trop imbriquée") from None
        except (SqlglotError, SQLRejectedError) as error:
            raise SQLRefusedError(str(error)) from None
        return CheckedSQL(text, 0)

    def refreshed(self, added: Sequence[Example], *, reload_catalog: bool) -> FakeEngine:
        del added, reload_catalog
        return self

    def replay(self, sql: str, question: str, filters: Filters) -> Replay:
        """Données enregistrées de la réponse épinglée ; sans base, aucun filtre n'est applicable."""
        del question
        recorded = next(
            (
                response
                for scenario in (Scenario.ANSWERED, Scenario.ANSWERED_SERIES)
                if (response := load_fixture(scenario)).sql == sql
            ),
            load_fixture(Scenario.ANSWERED),
        )
        if recorded.result is None:  # exclu par le contrat d'une réponse « answered »
            raise TypeError("réponse enregistrée sans résultat")
        ignored = list(filters.requested)
        return Replay(
            result=recorded.result,
            chart_suggestion=recorded.chart_suggestion,
            sources=recorded.sources,
            warnings=recorded.warnings + ([ignored_warning(ignored)] if ignored else []),
            filters_ignored=ignored,
        )
