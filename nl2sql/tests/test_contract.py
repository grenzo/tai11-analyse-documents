"""Invariants du contrat de réponse v1 (F19) : une réponse incohérente est refusée."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from nl2sql.contract import (
    ConfidenceSignals,
    QuestionRequest,
    QuestionResponse,
    ResponseStatus,
    Result,
)
from nl2sql.fake import Scenario, load_fixture


def _answered() -> dict[str, Any]:
    return load_fixture(Scenario.ANSWERED).model_dump(mode="json")


def test_fixture_round_trip_is_lossless() -> None:
    response = load_fixture(Scenario.ANSWERED)
    assert QuestionResponse.model_validate_json(response.model_dump_json()) == response


def test_unknown_field_is_rejected() -> None:
    data = _answered() | {"unexpected": True}
    with pytest.raises(ValidationError, match="unexpected"):
        QuestionResponse.model_validate(data)


def test_answered_without_sources_is_rejected() -> None:
    data = _answered() | {"sources": []}
    with pytest.raises(ValidationError, match="source"):
        QuestionResponse.model_validate(data)


def test_answered_without_result_is_rejected() -> None:
    data = _answered() | {"result": None}
    with pytest.raises(ValidationError, match="sql, result et confidence"):
        QuestionResponse.model_validate(data)


def test_empty_status_requires_zero_rows() -> None:
    data = _answered() | {"status": ResponseStatus.EMPTY.value}
    with pytest.raises(ValidationError, match="empty"):
        QuestionResponse.model_validate(data)


def test_clarification_cannot_carry_a_result() -> None:
    data = load_fixture(Scenario.CLARIFICATION).model_dump(mode="json")
    data["result"] = _answered()["result"]
    with pytest.raises(ValidationError, match="pas de résultat"):
        QuestionResponse.model_validate(data)


def test_abstention_requires_its_reason() -> None:
    data = load_fixture(Scenario.ABSTENTION).model_dump(mode="json") | {"abstention": None}
    with pytest.raises(ValidationError, match="abstention"):
        QuestionResponse.model_validate(data)


def test_clarification_needs_two_to_four_options() -> None:
    data = load_fixture(Scenario.CLARIFICATION).model_dump(mode="json")
    data["clarification"]["options"] = ["une seule"]
    with pytest.raises(ValidationError, match="at least 2"):
        QuestionResponse.model_validate(data)


def test_rows_must_match_columns() -> None:
    with pytest.raises(ValidationError, match="autant de valeurs"):
        Result(columns=[], rows=[[1]], row_count=1, truncated=False)


def test_row_count_must_match_rows() -> None:
    with pytest.raises(ValidationError, match="row_count"):
        Result(columns=[], rows=[], row_count=3, truncated=False)


def test_agreeing_candidates_cannot_exceed_total() -> None:
    with pytest.raises(ValidationError, match="dépasser"):
        ConfidenceSignals(
            candidates_total=3,
            candidates_agreeing=4,
            self_corrections=0,
            linking_coverage=1.0,
            empty_result=False,
        )


@pytest.mark.parametrize("question", ["", "x" * 1001])
def test_question_length_is_bounded(question: str) -> None:
    with pytest.raises(ValidationError):
        QuestionRequest(question=question)


@pytest.mark.parametrize("strategy", ["s7x", "S1", "prod", "s10"])
def test_strategy_name_is_constrained(strategy: str) -> None:
    with pytest.raises(ValidationError):
        QuestionRequest(question="Combien ?", strategy=strategy)
