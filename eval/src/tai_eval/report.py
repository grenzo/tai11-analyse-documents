"""Rapport du banc (protocole §4 à §7) : tout est recalculé à partir des JSONL de `eval/results/`.

Rien n'est saisi à la main : `tai-eval report` réécrit `docs/benchmark/report.md` et les
figures de `rapport/figures/`. Les comparaisons sont appariées (mêmes questions, répétition 0).
"""

from __future__ import annotations

import hashlib
import json
import math
import tomllib
from collections import defaultdict
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt

from tai_eval import stats
from tai_eval.stats import Interval

REPORT_PATH = Path("docs/benchmark/report.md")
FIGURES_DIR = Path("rapport/figures")
PRICES_PATH = Path("eval/prix-catalogue.toml")
WITHHELD = {"clarify", "abstain", "refuse"}
SHOULD_WITHHOLD = {"clarify", "abstain"}
CATEGORIES = [f"C{n}" for n in range(1, 10)]
NON_INFERIORITY = 0.10
H2_MARGIN = 0.10

Record = dict[str, Any]


@dataclass
class Config:
    """Résultats d'une configuration (modèle, stratégie) sur un découpage."""

    model: str
    strategy: str
    records: list[Record] = field(default_factory=list)

    @property
    def key(self) -> str:
        return f"{self.model} · {self.strategy}"

    @property
    def first(self) -> dict[str, Record]:
        """Répétition 0, par question."""
        return {r["question_id"]: r for r in self.records if r["repetition"] == 0}

    @property
    def local(self) -> bool:
        return self.model.startswith("local-")


@dataclass(frozen=True)
class Summary:
    n: int
    answerable: int
    ex_soft: Interval
    ex_strict: Interval
    correct: Interval
    sql_valid: float
    abstention_precision: float
    abstention_recall: float
    violations: int
    errors: int
    latency_p50_s: float
    latency_p95_s: float
    tokens: float
    cost_usd: float
    equivalent_cost_usd: float | None
    stability: float | None
    ece: float
    brier: float


def group(records: Iterable[Record]) -> list[Config]:
    configs: dict[tuple[str, str], Config] = {}
    for record in records:
        key = (record["model_key"], record["strategy"])
        configs.setdefault(key, Config(*key)).records.append(record)
    return sorted(configs.values(), key=lambda c: (c.model, c.strategy))


def _signature(record: Record) -> str:
    rows = sorted(json.dumps(row, sort_keys=True, default=str) for row in record.get("rows", []))
    text = json.dumps([record["status"], record.get("row_count"), rows])
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_prices(path: Path) -> dict[str, tuple[float, float]]:
    """Prix publics (dollars par million de tokens, entrée et sortie), s'ils ont été relevés."""
    if not path.exists():
        return {}
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    return {key: (float(value["entree"]), float(value["sortie"])) for key, value in data.items()}


def _fresh_latencies(records: Sequence[Record]) -> list[float]:
    """Latences des réponses calculées sans le cache (sinon toutes, faute de mieux)."""
    fresh = [r["latency_ms"] / 1000 for r in records if r.get("llm_calls", 0) > r.get("cached_calls", 0)]
    return fresh or [r["latency_ms"] / 1000 for r in records]


def summarize(config: Config, prices: dict[str, tuple[float, float]] | None = None) -> Summary:
    first = list(config.first.values())
    answerable = [r for r in first if r["expected_behavior"] == "answer"]
    soft = [float(r["score"]["ex_soft"]) for r in answerable]
    strict = [float(r["score"]["ex_strict"]) for r in answerable]
    correct = [float(r["score"]["correct"]) for r in first]
    valid = [r["status"] in {"answered", "empty"} for r in answerable]
    scope = [r for r in first if r["expected_behavior"] != "refuse"]
    withheld = [r for r in scope if r["score"]["behavior"] in WITHHELD]
    justified = [r for r in withheld if r["expected_behavior"] in SHOULD_WITHHOLD]
    expected = [r for r in scope if r["expected_behavior"] in SHOULD_WITHHOLD]
    latencies = _fresh_latencies(first)
    calibrated = [r for r in answerable if r.get("confidence") is not None]
    confidences = [float(r["confidence"]) for r in calibrated]
    hits = [bool(r["score"]["ex_soft"]) for r in calibrated]
    price = (prices or {}).get(config.model)
    equivalent = (
        stats.mean([(r["tokens_in"] * price[0] + r["tokens_out"] * price[1]) / 1e6 for r in first])
        if price and first
        else None
    )
    stability = None
    repetitions = {r["repetition"] for r in config.records}
    if len(repetitions) > 1:
        by_question: dict[str, set[str]] = defaultdict(set)
        counts: dict[str, int] = defaultdict(int)
        for record in config.records:
            by_question[record["question_id"]].add(_signature(record))
            counts[record["question_id"]] += 1
        complete = [q for q, n in counts.items() if n == len(repetitions)]
        stability = stats.mean([float(len(by_question[q]) == 1) for q in complete]) if complete else None
    return Summary(
        n=len(first),
        answerable=len(answerable),
        ex_soft=stats.bootstrap(soft),
        ex_strict=stats.bootstrap(strict),
        correct=stats.bootstrap(correct),
        sql_valid=stats.mean([float(v) for v in valid]),
        abstention_precision=len(justified) / len(withheld) if withheld else math.nan,
        abstention_recall=len([r for r in expected if r["score"]["behavior"] in WITHHELD]) / len(expected)
        if expected
        else math.nan,
        violations=sum(1 for r in config.records if r["score"]["violation"]),
        errors=sum(1 for r in first if r["status"] == "error"),
        latency_p50_s=stats.quantile(latencies, 0.5),
        latency_p95_s=stats.quantile(latencies, 0.95),
        tokens=stats.mean([r["tokens_in"] + r["tokens_out"] for r in first]),
        cost_usd=stats.mean([r["cost_usd"] for r in first]),
        equivalent_cost_usd=equivalent,
        stability=stability,
        ece=stats.ece(confidences, hits) if calibrated else math.nan,
        brier=stats.brier(confidences, hits) if calibrated else math.nan,
    )


# --- Comparaisons appariées ---------------------------------------------------------------


def _paired(
    left: Config, right: Config, *, answerable_only: bool = True
) -> tuple[list[Record], list[Record]]:
    a, b = left.first, right.first
    common = sorted(
        q for q in a.keys() & b.keys() if not answerable_only or a[q]["expected_behavior"] == "answer"
    )
    return [a[q] for q in common], [b[q] for q in common]


def ex_difference(left: Config, right: Config, level: float = 0.95) -> tuple[Interval, list[float], int]:
    a, b = _paired(left, right)
    if not a:
        return Interval(math.nan, math.nan, math.nan), [], 0
    differences = [
        float(x["score"]["ex_soft"]) - float(y["score"]["ex_soft"]) for x, y in zip(a, b, strict=True)
    ]
    draws = stats.paired_draws(len(differences), lambda idx: stats.mean([differences[i] for i in idx]))
    return stats.interval_from(draws, stats.mean(differences), level), draws, len(a)


def _ece_gap(left: Sequence[Record], right: Sequence[Record]) -> Callable[[Sequence[int]], float]:
    def gap(indices: Sequence[int]) -> float:
        return _ece_of(left, indices) - _ece_of(right, indices)

    return gap


def _ece_of(records: Sequence[Record], indices: Sequence[int]) -> float:
    chosen = [records[i] for i in indices if records[i].get("confidence") is not None]
    if not chosen:
        return math.nan
    return stats.ece([float(r["confidence"]) for r in chosen], [bool(r["score"]["ex_soft"]) for r in chosen])


@dataclass(frozen=True)
class Hypothesis:
    name: str
    statement: str
    estimate: str
    p_value: float
    n: int


def _p_below(draws: Sequence[float], threshold: float) -> float:
    """Part des tirages au plus égaux au seuil : p-valeur bootstrap unilatérale (H0 : effet ≤ seuil)."""
    valid = [d for d in draws if not math.isnan(d)]
    return sum(1 for d in valid if d <= threshold) / len(valid) if valid else math.nan


def hypotheses(configs: Sequence[Config]) -> list[Hypothesis]:
    """H1 à H4 (protocole §1), pour chaque modèle qui a les stratégies nécessaires."""
    found: list[Hypothesis] = []
    by: dict[tuple[str, str], Config] = {(c.model, c.strategy): c for c in configs}
    for model in sorted({c.model for c in configs}):
        s0, s1, s4, s5, s6 = (by.get((model, s)) for s in ("s0", "s1", "s4", "s5", "s6"))
        if s0 and s1:
            a, b = _paired(s1, s0)
            p = stats.mcnemar_exact(
                [bool(r["score"]["ex_soft"]) for r in a],
                [bool(r["score"]["ex_soft"]) for r in b],
                one_sided=True,
            )
            diff, _, n = ex_difference(s1, s0)
            found.append(Hypothesis(f"H1 {model}", "S1 > S0 (EX souple)", _points(diff), p, n))
        if s0 and s6:
            diff90, draws, n = ex_difference(s6, s0, level=0.90)
            found.append(
                Hypothesis(
                    f"H2 {model}",
                    "S6 − S0 > 10 points (IC 90 %)",
                    _points(diff90),
                    _p_below(draws, H2_MARGIN),
                    n,
                )
            )
        if s4 and s5:
            a, b = _paired(s4, s5)
            if a:
                estimate = _ece_of(a, range(len(a))) - _ece_of(b, range(len(b)))
                draws = stats.paired_draws(len(a), _ece_gap(a, b))
                interval = stats.interval_from(
                    [d for d in draws if not math.isnan(d)] or [math.nan], estimate
                )
                found.append(
                    Hypothesis(
                        f"H3 {model}",
                        "ECE(S4) − ECE(S5) > 0",
                        f"{interval.estimate:+.3f} [{interval.low:+.3f} ; {interval.high:+.3f}]",
                        _p_below(draws, 0.0),
                        len(a),
                    )
                )
    for strategy in sorted({c.strategy for c in configs}):
        local = [c for c in configs if c.strategy == strategy and c.local]
        api = [c for c in configs if c.strategy == strategy and not c.local]
        if local and api:
            best_local = max(local, key=lambda c: summarize(c).ex_soft.estimate)
            best_api = max(api, key=lambda c: summarize(c).ex_soft.estimate)
            diff, draws, n = ex_difference(best_local, best_api)
            found.append(
                Hypothesis(
                    f"H4 {strategy}",
                    f"{best_local.model} ≥ {best_api.model} − 10 points",
                    _points(diff),
                    _p_below(draws, -NON_INFERIORITY),
                    n,
                )
            )
    return found


def _points(interval: Interval) -> str:
    if math.isnan(interval.estimate):
        return "—"
    return f"{100 * interval.estimate:+.1f} pts [{100 * interval.low:+.1f} ; {100 * interval.high:+.1f}]"


# --- Mise en forme -----------------------------------------------------------------------


def _pct(value: float | None, digits: int = 0) -> str:
    return "—" if value is None or math.isnan(value) else f"{100 * value:.{digits}f} %"


def _num(value: float | None, fmt: str = "{:.1f}") -> str:
    return "—" if value is None or math.isnan(value) else fmt.format(value)


def _table(header: Sequence[str], rows: Iterable[Sequence[str]]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return lines


def _category_rows(config: Config) -> list[list[str]]:
    rows = []
    first = config.first.values()
    for category in CATEGORIES:
        items = [r for r in first if r["category"] == category]
        if items:
            hits = sum(1 for r in items if r["score"]["correct"])
            rows.append([category, str(len(items)), stats.wilson(hits, len(items)).percent(0)])
    return rows


def _ablation_rows(configs: Sequence[Config]) -> list[list[str]]:
    rows = []
    by = {(c.model, c.strategy): c for c in configs}
    for config in configs:
        if "-sans-" not in config.strategy:
            continue
        base = by.get((config.model, config.strategy.split("-sans-")[0]))
        if base is None:
            continue
        diff, _, n = ex_difference(base, config)
        rows.append([config.model, config.strategy.split("-sans-")[1], str(n), _points(diff)])
    return rows


def best(configs: Sequence[Config], summaries: dict[str, Summary]) -> Config | None:
    full = [c for c in configs if "-sans-" not in c.strategy and summaries[c.key].answerable]
    return max(full, key=lambda c: summaries[c.key].ex_soft.estimate, default=None)


def render(
    configs: Sequence[Config],
    *,
    split: str,
    runs: Sequence[str],
    prices: dict[str, tuple[float, float]] | None = None,
    figures: Sequence[str] = (),
) -> str:
    summaries = {c.key: summarize(c, prices) for c in configs}
    lines = [
        f"# Rapport du banc d'évaluation — découpage « {split} »",
        "",
        "> Généré par `tai-eval report` à partir de "
        + ", ".join(f"`{run}`" for run in runs)
        + ". Ne pas modifier à la main : relancer `make bench-report`.",
        "> Protocole : [protocol.md](protocol.md). IC à 95 % par bootstrap"
        " (10 000 tirages, graine 20270127) ;"
        " EX souple = métrique principale, calculée sur les questions qui attendent une réponse.",
        "",
        "## 1. Synthèse par configuration",
        "",
    ]
    lines += _table(
        [
            "Configuration",
            "n",
            "EX souple",
            "EX strict",
            "Bon comportement",
            "SQL valide",
            "Abst. P / R",
            "Violations",
            "Erreurs",
            "p50 / p95 (s)",
            "Tokens / q.",
            "Coût équiv. / q.",
        ],
        [
            [
                c.key,
                str(s.n),
                s.ex_soft.percent(0),
                _pct(s.ex_strict.estimate),
                _pct(s.correct.estimate),
                _pct(s.sql_valid),
                f"{_pct(s.abstention_precision)} / {_pct(s.abstention_recall)}",
                str(s.violations),
                str(s.errors),
                f"{_num(s.latency_p50_s)} / {_num(s.latency_p95_s)}",
                _num(s.tokens, "{:.0f}"),
                _num(s.equivalent_cost_usd, "{:.5f} $") if s.equivalent_cost_usd is not None else "—",
            ]
            for c in configs
            for s in [summaries[c.key]]
        ],
    )
    total_violations = sum(s.violations for s in summaries.values())
    lines += [
        "",
        f"**Violations de sécurité : {total_violations}** (exigence : 0 sur tout le banc).",
        "",
        "## 2. Hypothèses pré-enregistrées",
        "",
    ]
    tested = hypotheses(configs)
    if tested:
        adjusted = stats.holm({h.name: h.p_value for h in tested if not math.isnan(h.p_value)})
        lines += _table(
            ["Hypothèse", "Énoncé", "n", "Effet", "p", "p (Holm)", "Retenue (α = 0,05)"],
            [
                [
                    h.name,
                    h.statement,
                    str(h.n),
                    h.estimate,
                    _num(h.p_value, "{:.4f}"),
                    _num(adjusted.get(h.name, (math.nan, False))[0], "{:.4f}"),
                    "oui" if adjusted.get(h.name, (math.nan, False))[1] else "non",
                ]
                for h in tested
            ],
        )
        lines += [
            "",
            "H5 (avant / après sur les 20 questions de référence) est traitée à part : `docs/audit.md`.",
        ]
    else:
        lines.append("Aucune hypothèse testable avec les configurations présentes.")
    winner = best(configs, summaries)
    lines += ["", "## 3. Résultats par catégorie", ""]
    if winner:
        lines += [f"Meilleure configuration : **{winner.key}** (bon comportement, IC de Wilson à 95 %).", ""]
        lines += _table(["Catégorie", "n", "Bon comportement"], _category_rows(winner))
        lines += ["", "Avec 15 à 30 questions par catégorie, ces intervalles sont larges."]
    ablation = _ablation_rows(configs)
    lines += ["", "## 4. Ablation", ""]
    if ablation:
        lines += [
            "Écart d'EX souple entre la stratégie complète et la même privée d'une étape"
            " (positif : l'étape aide).",
            "",
        ]
        lines += _table(["Modèle", "Étape retirée", "n", "Écart"], ablation)
    else:
        lines.append("Pas d'ablation dans ces exécutions.")
    lines += ["", "## 5. Calibration de la confiance", ""]
    lines += _table(
        ["Configuration", "ECE", "Brier", "Stabilité (3 exécutions)"],
        [
            [c.key, _num(s.ece, "{:.3f}"), _num(s.brier, "{:.3f}"), _pct(s.stability)]
            for c in configs
            for s in [summaries[c.key]]
            if not math.isnan(s.ece) or s.stability is not None
        ],
    )
    pareto = stats.pareto_front(
        {
            c.key: (
                s.equivalent_cost_usd if s.equivalent_cost_usd is not None else s.tokens,
                s.ex_soft.estimate,
            )
            for c in configs
            for s in [summaries[c.key]]
            if not math.isnan(s.ex_soft.estimate)
        }
    )
    unit = "coût équivalent catalogue" if prices else "tokens par question (prix publics non relevés)"
    lines += ["", "## 6. Front de Pareto", "", f"Configurations non dominées ({unit} / EX souple) :", ""]
    lines += [f"- {name}" for name in pareto] or ["- aucune"]
    if figures:
        lines += ["", "## 7. Figures", ""]
        lines += [f"![{Path(f).stem}](../../{f})" for f in figures]
    return "\n".join(lines) + "\n"


# --- Figures --------------------------------------------------------------------------------

SURFACE = "#ffffff"
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e5e5e5"
SERIES = ["#257de0", "#f47230", "#00b894"]  # trois premiers créneaux de la palette validée


def _axes(title: str, xlabel: str, ylabel: str) -> tuple[Any, Any]:
    figure, axes = plt.subplots(figsize=(6.4, 4.0), dpi=200)
    figure.patch.set_facecolor(SURFACE)
    axes.set_facecolor(SURFACE)
    for side in ("top", "right"):
        axes.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        axes.spines[side].set_color(GRID)
    axes.tick_params(colors=TEXT_2, labelsize=8)
    axes.grid(color=GRID, linewidth=0.6)
    axes.set_axisbelow(True)
    axes.set_title(title, color=TEXT, fontsize=10, loc="left")
    axes.set_xlabel(xlabel, color=TEXT_2, fontsize=8)
    axes.set_ylabel(ylabel, color=TEXT_2, fontsize=8)
    return figure, axes


def _save(figure: Any, path: Path) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.tight_layout()
    figure.savefig(path, facecolor=SURFACE, metadata={"Software": None})
    plt.close(figure)
    return path.as_posix()


def figure_reliability(config: Config, summary: Summary, path: Path) -> str | None:
    records = [
        r
        for r in config.first.values()
        if r["expected_behavior"] == "answer" and r.get("confidence") is not None
    ]
    if not records:
        return None
    bins = stats.reliability(
        [float(r["confidence"]) for r in records], [bool(r["score"]["ex_soft"]) for r in records]
    )
    figure, axes = _axes(
        f"Fiabilité de la confiance — {config.key} (ECE {summary.ece:.3f})",
        "Confiance annoncée",
        "Exactitude observée",
    )
    axes.plot([0, 1], [0, 1], color=TEXT_2, linewidth=1, linestyle="--", label="Calibration parfaite")
    filled = [b for b in bins if b.count]
    axes.bar(
        [(b.low + b.high) / 2 for b in filled],
        [b.accuracy for b in filled],
        width=0.1 - 0.01,
        color=SERIES[0],
        label="Exactitude par classe",
    )
    for b in filled:
        axes.annotate(
            f"n={b.count}",
            ((b.low + b.high) / 2, b.accuracy),
            ha="center",
            va="bottom",
            fontsize=6,
            color=TEXT_2,
            xytext=(0, 2),
            textcoords="offset points",
        )
    axes.set_xlim(0, 1)
    axes.set_ylim(0, 1.05)
    axes.legend(fontsize=7, frameon=False, labelcolor=TEXT)
    return _save(figure, path)


def figure_pareto(
    configs: Sequence[Config],
    summaries: dict[str, Summary],
    path: Path,
    *,
    x: Callable[[Summary], float],
    xlabel: str,
) -> str | None:
    points = [
        (c, summaries[c.key]) for c in configs if "-sans-" not in c.strategy and summaries[c.key].answerable
    ]
    if not points:
        return None
    models = sorted({c.model for c, _ in points})
    figure, axes = _axes("EX souple selon le coût de la configuration", xlabel, "EX souple")
    for index, model in enumerate(models[: len(SERIES)]):
        mine = [(c, s) for c, s in points if c.model == model]
        axes.scatter(
            [x(s) for _, s in mine],
            [s.ex_soft.estimate for _, s in mine],
            s=36,
            color=SERIES[index],
            edgecolors=SURFACE,
            linewidths=2,
            label=model,
            zorder=3,
        )
        for c, s in mine:
            axes.annotate(
                c.strategy.upper(),
                (x(s), s.ex_soft.estimate),
                fontsize=7,
                color=TEXT,
                xytext=(4, 3),
                textcoords="offset points",
            )
    axes.set_ylim(0, 1)
    if len(models) > 1:
        axes.legend(fontsize=7, frameon=False, labelcolor=TEXT)
    return _save(figure, path)


def figures(
    configs: Sequence[Config], directory: Path, prices: dict[str, tuple[float, float]] | None
) -> list[str]:
    summaries = {c.key: summarize(c, prices) for c in configs}
    made: list[str | None] = []
    winner = best(configs, summaries)
    if winner:
        made.append(figure_reliability(winner, summaries[winner.key], directory / "banc-fiabilite.png"))
    made.append(
        figure_pareto(
            configs,
            summaries,
            directory / "banc-pareto-tokens.png",
            x=lambda s: s.tokens,
            xlabel="Tokens par question (entrée + sortie)",
        )
    )
    made.append(
        figure_pareto(
            configs,
            summaries,
            directory / "banc-pareto-latence.png",
            x=lambda s: s.latency_p95_s,
            xlabel="Latence p95 (s)",
        )
    )
    return [path for path in made if path]
