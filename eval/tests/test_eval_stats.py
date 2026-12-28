"""Statistiques du banc, vérifiées sur des valeurs connues (protocole §5)."""

from __future__ import annotations

import math

import pytest

from tai_eval import stats


def test_wilson_valeurs_de_reference() -> None:
    interval = stats.wilson(15, 20)
    assert interval.estimate == 0.75
    assert interval.low == pytest.approx(0.5313, abs=1e-4)
    assert interval.high == pytest.approx(0.8881, abs=1e-4)
    assert stats.wilson(0, 10).low == 0.0
    assert stats.wilson(10, 10).high == 1.0
    assert math.isnan(stats.wilson(0, 0).estimate)


def test_bootstrap_reproductible_et_encadrant() -> None:
    values = [1.0] * 70 + [0.0] * 30
    first = stats.bootstrap(values, resamples=2000)
    assert first == stats.bootstrap(values, resamples=2000)
    assert first.estimate == 0.7
    assert 0.59 < first.low < 0.7 < first.high < 0.8


def test_bootstrap_apparie() -> None:
    left = [1.0] * 50
    right = [1.0] * 40 + [0.0] * 10
    interval = stats.paired_bootstrap(left, right, resamples=2000)
    assert interval.estimate == pytest.approx(0.2)
    assert interval.low > 0.05
    with pytest.raises(ValueError, match="appariée"):
        stats.paired_bootstrap([1.0], [1.0, 0.0])


def test_mcnemar_exact() -> None:
    # 8 discordants en faveur de gauche, 1 en faveur de droite
    left = [True] * 8 + [False] + [True] * 10
    right = [False] * 8 + [True] + [True] * 10
    assert stats.mcnemar_exact(left, right) == pytest.approx(2 * 10 / 512)
    assert stats.mcnemar_exact(left, right, one_sided=True) == pytest.approx(10 / 512)
    assert stats.mcnemar_exact([True], [True]) == 1.0


def test_holm() -> None:
    adjusted = stats.holm({"H1": 0.01, "H2": 0.04, "H3": 0.03, "H4": 0.5})
    assert adjusted["H1"] == (pytest.approx(0.04), True)
    assert adjusted["H3"][0] == pytest.approx(0.09)
    assert adjusted["H2"][0] == pytest.approx(0.09)  # monotone
    assert adjusted["H4"] == (pytest.approx(0.5), False)


def test_ece_et_brier() -> None:
    confidences = [0.9] * 10 + [0.2] * 10
    correct = [True] * 9 + [False] + [False] * 8 + [True] * 2
    assert stats.ece(confidences, correct) == pytest.approx(0.0)
    assert stats.ece([1.0, 1.0], [False, False]) == pytest.approx(1.0)
    assert stats.brier([1.0, 0.0], [True, False]) == 0.0
    bins = stats.reliability([1.0, 0.05], [True, False])
    assert bins[-1].count == 1
    assert bins[0].count == 1


def test_couverture() -> None:
    points = stats.risk_coverage([0.9, 0.5, 0.1], [True, True, False])
    assert [(p.coverage, round(p.accuracy, 2)) for p in points] == [(1.0, 0.67), (2 / 3, 1.0), (1 / 3, 1.0)]


def test_pareto() -> None:
    front = stats.pareto_front({"a": (1.0, 0.5), "b": (2.0, 0.8), "c": (2.5, 0.7), "d": (1.0, 0.4)})
    assert front == ["a", "b"]


def test_quantile_et_intervalle() -> None:
    assert stats.quantile([1, 2, 3, 4], 0.5) == 2.5
    assert math.isnan(stats.quantile([], 0.5))
    interval = stats.interval_from([0.0, 1.0, 2.0, 3.0, 4.0], 2.0)
    assert interval.low == pytest.approx(0.1)
    assert interval.high == pytest.approx(3.9)
    assert "%" in interval.percent()
