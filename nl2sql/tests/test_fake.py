"""Moteur simulé : chaque scénario produit une réponse conforme ou l'erreur attendue."""

from __future__ import annotations

import pytest

from nl2sql.contract import QuestionRequest, ResponseStatus
from nl2sql.engine import EngineError, LLMUnavailableError, QuotaExceededError
from nl2sql.fake import FakeEngine, Scenario, choose_scenario, load_fixture

RECORDED = [s for s in Scenario if s not in (Scenario.LLM_ERROR, Scenario.QUOTA)]


@pytest.mark.parametrize("scenario", RECORDED)
def test_every_fixture_respects_the_contract(scenario: Scenario) -> None:
    response = load_fixture(scenario)
    assert response.meta.contract_version == "1.0.0"


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        ("Combien d'enseignants-chercheurs à Marseille ?", Scenario.ANSWERED),
        ("Comment a ÉVOLUÉ l'effectif de Nice ?", Scenario.ANSWERED_SERIES),
        ("Quelles sont les trois plus grandes écoles ?", Scenario.ANSWERED_SERIES),
        ("Effectifs de Nice en 2019", Scenario.EMPTY),
        ("Quelle est la meilleure école ?", Scenario.CLARIFICATION),
        ("Quelle météo à Marseille ?", Scenario.ABSTENTION),
        ("Simule une panne", Scenario.LLM_ERROR),
        ("Simule un quota atteint", Scenario.QUOTA),
    ],
)
def test_keywords_select_the_scenario(question: str, expected: Scenario) -> None:
    assert choose_scenario(question) is expected


def test_answer_echoes_the_question_and_gets_a_fresh_request_id() -> None:
    engine = FakeEngine()
    first = engine.ask(QuestionRequest(question="Effectif de Marseille ?"))
    second = engine.ask(QuestionRequest(question="Effectif de Marseille ?"))
    assert first.question == "Effectif de Marseille ?"
    assert first.status is ResponseStatus.ANSWERED
    assert first.meta.request_id != second.meta.request_id


def test_requested_strategy_is_reported_in_meta() -> None:
    response = FakeEngine().ask(QuestionRequest(question="Effectif ?", strategy="s2"))
    assert response.meta.strategy == "s2"


def test_forced_scenario_overrides_keywords() -> None:
    response = FakeEngine(Scenario.ABSTENTION).ask(QuestionRequest(question="Effectif de Marseille ?"))
    assert response.status is ResponseStatus.ABSTENTION
    assert response.abstention is not None


@pytest.mark.parametrize(
    ("scenario", "error", "status"),
    [(Scenario.LLM_ERROR, LLMUnavailableError, 503), (Scenario.QUOTA, QuotaExceededError, 429)],
)
def test_error_scenarios_raise_engine_errors(
    scenario: Scenario, error: type[EngineError], status: int
) -> None:
    with pytest.raises(error) as caught:
        FakeEngine(scenario).ask(QuestionRequest(question="peu importe"))
    assert caught.value.http_status == status
    assert caught.value.detail
