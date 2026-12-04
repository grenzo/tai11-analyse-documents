"""Stratégies S0 à S6 : fichiers versionnés, étapes du protocole, empreintes, ablations."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from nl2sql.strategy import PRODUCTION_STRATEGY, Strategy, StrategyError, load_strategy

NAMES = [f"s{number}" for number in range(7)]


def test_etapes_cumulatives_conformes_au_protocole() -> None:
    steps = {name: load_strategy(name).steps for name in NAMES}
    assert steps["s0"].model_dump() == {
        "intent": False, "linking": False, "enriched_schema": False, "few_shot": 0,
        "decomposition": False, "self_correction": 0, "candidates": 1,
    }  # fmt: skip
    assert steps["s1"].enriched_schema
    assert steps["s1"].few_shot == 0
    assert steps["s2"].few_shot == 3
    assert not steps["s2"].linking
    assert steps["s3"].linking
    assert steps["s3"].decomposition
    assert steps["s3"].self_correction == 0
    assert steps["s4"].self_correction == 2
    assert steps["s4"].candidates == 1
    assert steps["s5"].candidates == 5
    assert not steps["s5"].intent
    assert steps["s6"].intent
    assert steps["s6"].candidates == 5


def test_empreintes_distinctes_et_stables() -> None:
    hashes = [load_strategy(name).hash for name in NAMES]
    assert len(set(hashes)) == 7
    assert all(len(value) == 16 for value in hashes)
    assert load_strategy("s4").hash == load_strategy("s4").hash
    assert load_strategy("s4").with_model("autre").hash != load_strategy("s4").hash


@pytest.mark.parametrize(
    ("step", "field", "value"),
    [
        ("intent", "intent", False),
        ("linking", "linking", False),
        ("enriched_schema", "enriched_schema", False),
        ("few_shot", "few_shot", 0),
        ("decomposition", "decomposition", False),
        ("self_correction", "self_correction", 0),
        ("vote", "candidates", 1),
    ],
)
def test_ablation_retire_une_seule_etape(step: str, field: str, value: object) -> None:
    full = load_strategy("s6")
    ablated = full.without(step)  # type: ignore[arg-type]
    assert getattr(ablated.steps, field) == value
    assert ablated.name == f"s6-sans-{step}"
    assert ablated.hash != full.hash
    others = {k: v for k, v in ablated.steps.model_dump().items() if k != field}
    assert others == {k: v for k, v in full.steps.model_dump().items() if k != field}


def test_strategie_par_defaut_et_variable_d_environnement(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("NL2SQL_STRATEGY", raising=False)
    assert load_strategy().name == PRODUCTION_STRATEGY
    monkeypatch.setenv("NL2SQL_STRATEGY", "s1")
    assert load_strategy().name == "s1"


@pytest.mark.parametrize("name", ["s7", "s9", "S1", "../s1", "s10", "x"])
def test_strategie_inconnue_refusee(name: str) -> None:
    with pytest.raises(StrategyError, match="inconnue"):
        load_strategy(name)


def test_champs_inconnus_et_bornes_refuses() -> None:
    base = load_strategy("s0").model_dump()
    with pytest.raises(ValidationError):
        Strategy.model_validate({**base, "inconnu": 1})
    with pytest.raises(ValidationError):
        Strategy.model_validate({**base, "steps": {**base["steps"], "self_correction": 3}})
    with pytest.raises(ValidationError):
        Strategy.model_validate({**base, "temperature": -1})
