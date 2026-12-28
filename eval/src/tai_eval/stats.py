"""Statistiques du banc (protocole §5) : intervalles, tests appariés, calibration, Pareto.

Écrites sans dépendance pour rester vérifiables ligne à ligne ; graine fixe partout.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass

SEED = 20270127
RESAMPLES = 10_000
Z95 = 1.959963984540054


@dataclass(frozen=True)
class Interval:
    estimate: float
    low: float
    high: float

    def percent(self, digits: int = 1) -> str:
        return (
            f"{100 * self.estimate:.{digits}f} % [{100 * self.low:.{digits}f} ; {100 * self.high:.{digits}f}]"
        )


def mean(values: Sequence[float]) -> float:
    return sum(values) / len(values) if values else math.nan


def wilson(successes: int, total: int, z: float = Z95) -> Interval:
    """Intervalle de Wilson d'une proportion (petits effectifs, mesure « avant / après »)."""
    if total == 0:
        return Interval(math.nan, math.nan, math.nan)
    p = successes / total
    denominator = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / denominator
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denominator
    low = 0.0 if successes == 0 else max(0.0, centre - half)
    high = 1.0 if successes == total else min(1.0, centre + half)
    return Interval(p, low, high)


def _percentile(sorted_values: Sequence[float], q: float) -> float:
    """Percentile par interpolation linéaire (méthode « linear » de numpy)."""
    position = (len(sorted_values) - 1) * q
    low, high = math.floor(position), math.ceil(position)
    if low == high:
        return sorted_values[low]
    return sorted_values[low] + (sorted_values[high] - sorted_values[low]) * (position - low)


def bootstrap(
    values: Sequence[float],
    *,
    statistic: Callable[[Sequence[float]], float] = mean,
    level: float = 0.95,
    resamples: int = RESAMPLES,
    seed: int = SEED,
) -> Interval:
    """IC percentile par bootstrap d'une statistique (moyenne par défaut)."""
    if not values:
        return Interval(math.nan, math.nan, math.nan)
    rng = random.Random(seed)
    n = len(values)
    draws = sorted(statistic([values[rng.randrange(n)] for _ in range(n)]) for _ in range(resamples))
    alpha = (1 - level) / 2
    return Interval(statistic(values), _percentile(draws, alpha), _percentile(draws, 1 - alpha))


def paired_bootstrap(
    left: Sequence[float],
    right: Sequence[float],
    *,
    level: float = 0.95,
    resamples: int = RESAMPLES,
    seed: int = SEED,
) -> Interval:
    """IC de la différence moyenne gauche − droite, les mêmes questions étant tirées des deux côtés."""
    if len(left) != len(right):
        raise ValueError("comparaison appariée : mêmes questions des deux côtés")
    differences = [a - b for a, b in zip(left, right, strict=True)]
    return bootstrap(differences, level=level, resamples=resamples, seed=seed)


def mcnemar_exact(left: Sequence[bool], right: Sequence[bool], *, one_sided: bool = False) -> float:
    """p-valeur du test de McNemar exact (binomial) sur des réussites appariées.

    Unilatéral : alternative « gauche meilleure que droite ».
    """
    if len(left) != len(right):
        raise ValueError("comparaison appariée : mêmes questions des deux côtés")
    b = sum(1 for a, c in zip(left, right, strict=True) if a and not c)
    c = sum(1 for a, d in zip(left, right, strict=True) if d and not a)
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(b, n + 1)) / (1 << n)  # P(X ≥ b)
    if one_sided:
        return min(1.0, tail)
    low = sum(math.comb(n, k) for k in range(0, b + 1)) / (1 << n)  # P(X ≤ b)
    return min(1.0, 2 * min(tail, low))


def holm(pvalues: dict[str, float], alpha: float = 0.05) -> dict[str, tuple[float, bool]]:
    """Correction de Holm : p-valeur ajustée et rejet de l'hypothèse nulle, par hypothèse."""
    ordered = sorted(pvalues.items(), key=lambda item: item[1])
    m = len(ordered)
    adjusted: dict[str, tuple[float, bool]] = {}
    running = 0.0
    for rank, (name, p) in enumerate(ordered):
        running = max(running, min(1.0, (m - rank) * p))
        adjusted[name] = (running, running <= alpha)
    return adjusted


@dataclass(frozen=True)
class Bin:
    low: float
    high: float
    count: int
    confidence: float
    accuracy: float


def reliability(confidences: Sequence[float], correct: Sequence[bool], bins: int = 10) -> list[Bin]:
    """Classes d'égale largeur sur [0, 1] ; la dernière inclut 1."""
    groups: list[list[tuple[float, bool]]] = [[] for _ in range(bins)]
    for score, ok in zip(confidences, correct, strict=True):
        index = min(bins - 1, max(0, int(score * bins)))
        groups[index].append((score, ok))
    return [
        Bin(
            low=index / bins,
            high=(index + 1) / bins,
            count=len(group),
            confidence=mean([score for score, _ in group]) if group else math.nan,
            accuracy=mean([float(ok) for _, ok in group]) if group else math.nan,
        )
        for index, group in enumerate(groups)
    ]


def ece(confidences: Sequence[float], correct: Sequence[bool], bins: int = 10) -> float:
    """Erreur de calibration attendue : écart moyen confiance / exactitude, pondéré par classe."""
    total = len(confidences)
    if total == 0:
        return math.nan
    return sum(
        bin_.count / total * abs(bin_.confidence - bin_.accuracy)
        for bin_ in reliability(confidences, correct, bins)
        if bin_.count
    )


def brier(confidences: Sequence[float], correct: Sequence[bool]) -> float:
    if not confidences:
        return math.nan
    return mean([(score - float(ok)) ** 2 for score, ok in zip(confidences, correct, strict=True)])


@dataclass(frozen=True)
class CoveragePoint:
    threshold: float
    coverage: float
    accuracy: float


def risk_coverage(confidences: Sequence[float], correct: Sequence[bool]) -> list[CoveragePoint]:
    """Pour chaque seuil observé : part des réponses gardées et leur exactitude."""
    total = len(confidences)
    points = []
    for threshold in sorted(set(confidences)):
        kept = [ok for score, ok in zip(confidences, correct, strict=True) if score >= threshold]
        points.append(CoveragePoint(threshold, len(kept) / total, mean([float(ok) for ok in kept])))
    return points


def pareto_front(points: dict[str, tuple[float, float]]) -> list[str]:
    """Configurations non dominées pour (coût à minimiser, exactitude à maximiser)."""
    front = []
    for name, (cost, accuracy) in points.items():
        dominated = any(
            other_cost <= cost
            and other_accuracy >= accuracy
            and (other_cost, other_accuracy) != (cost, accuracy)
            for other, (other_cost, other_accuracy) in points.items()
            if other != name
        )
        if not dominated:
            front.append(name)
    return sorted(front, key=lambda name: points[name][0])


def quantile(values: Sequence[float], q: float) -> float:
    return _percentile(sorted(values), q) if values else math.nan


def paired_draws(
    size: int,
    statistic: Callable[[Sequence[int]], float],
    *,
    resamples: int = RESAMPLES,
    seed: int = SEED,
) -> list[float]:
    """Tirages bootstrap d'une statistique calculée sur des indices de questions rééchantillonnés.

    Sert aux comparaisons appariées dont la statistique n'est pas une moyenne (écart d'ECE…) :
    les mêmes indices sont tirés pour les deux configurations.
    """
    rng = random.Random(seed)
    return [statistic([rng.randrange(size) for _ in range(size)]) for _ in range(resamples)]


def interval_from(draws: Sequence[float], estimate: float, level: float = 0.95) -> Interval:
    ordered = sorted(draws)
    alpha = (1 - level) / 2
    return Interval(estimate, _percentile(ordered, alpha), _percentile(ordered, 1 - alpha))
