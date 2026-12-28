"""Rapport du banc (protocole §4 à §7) : tout est recalculé à partir des JSONL de `eval/results/`.

Rien n'est saisi à la main : `tai-eval report` réécrit `docs/benchmark/report.md` et les
figures de `rapport/figures/`. Les comparaisons sont appariées (mêmes questions, répétition 0).
"""

from __future__ import annotations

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

from nl2sql.strategy import PRODUCTION_STRATEGY
from tai_eval import stats
from tai_eval.stats import Interval

REPORT_PATH = Path("docs/benchmark/report.md")
FIGURES_DIR = Path("rapport/figures")
PRICES_PATH = Path("eval/prix-catalogue.toml")
REFERENCE_MODEL = "groq-gpt-oss-20b"  # modèle des hypothèses H1 à H3 (annexe A du protocole)
WITHHELD = {"clarify", "abstain", "refuse"}
SHOULD_WITHHOLD = {"clarify", "abstain"}
CATEGORIES = [f"C{n}" for n in range(1, 10)]
NON_INFERIORITY = 0.10
H2_MARGIN = 0.10
ECE_TARGET = 0.10  # NF11
COVERAGE_THRESHOLDS = (0.3, 0.5, 0.7, 0.9)

Record = dict[str, Any]
Prices = dict[str, tuple[float, float]]


class ReportError(ValueError):
    """Résultats incohérents : doublons ou empreintes de stratégie divergentes."""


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

    @property
    def ablation(self) -> bool:
        return "-sans-" in self.strategy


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
    timeouts: int
    errors: int
    latency_p50_s: float
    latency_p95_s: float
    latency_from_cache: bool
    tokens: float
    cost_usd: float
    equivalent_cost_usd: float | None
    stability: float | None
    stability_n: int
    ece: float
    brier: float


def group(records: Iterable[Record]) -> list[Config]:
    """Regroupe par configuration ; refuse les doublons et les empreintes de stratégie divergentes."""
    configs: dict[tuple[str, str], Config] = {}
    seen: set[tuple[str, str, str, int]] = set()
    hashes: dict[tuple[str, str], str] = {}
    for record in records:
        key = (record["model_key"], record["strategy"])
        line = (*key, record["question_id"], record["repetition"])
        if line in seen:
            msg = f"doublon : {key[0]} · {key[1]}, {record['question_id']}, répétition {record['repetition']}"
            raise ReportError(msg)
        seen.add(line)
        if hashes.setdefault(key, record["strategy_hash"]) != record["strategy_hash"]:
            msg = f"{key[0]} · {key[1]} : deux empreintes de stratégie dans les mêmes résultats"
            raise ReportError(msg)
        configs.setdefault(key, Config(*key)).records.append(record)
    return sorted(configs.values(), key=lambda c: (c.model, c.strategy))


def _signature(record: Record) -> str:
    return json.dumps([record["status"], record.get("row_count"), record.get("rows_sha256")])


def load_prices(path: Path) -> Prices:
    """Prix publics (dollars par million de tokens, entrée et sortie), s'ils ont été relevés."""
    if not path.exists():
        return {}
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    return {key: (float(value["entree"]), float(value["sortie"])) for key, value in data.items()}


def _justified(record: Record) -> bool:
    """Retenue justifiée (protocole §4) : sur C7, toute retenue ; sur C6, une abstention, ou une
    clarification dont une option correspond à une interprétation attendue."""
    behavior = record["score"]["behavior"]
    if record["expected_behavior"] == "abstain":
        return behavior in WITHHELD
    if record["expected_behavior"] == "clarify":
        matched = record["score"]["options_match"] is not False
        return behavior == "abstain" or (behavior == "clarify" and matched)
    return False


def summarize(config: Config, prices: Prices | None = None) -> Summary:
    first = list(config.first.values())
    answerable = [r for r in first if r["expected_behavior"] == "answer"]
    scope = [r for r in first if r["expected_behavior"] != "refuse"]
    withheld = [r for r in scope if r["score"]["behavior"] in WITHHELD]
    expected = [r for r in scope if r["expected_behavior"] in SHOULD_WITHHOLD]
    fresh = [r for r in first if r.get("llm_calls", 0) > r.get("cached_calls", 0)]
    latencies = [r["latency_ms"] / 1000 for r in (fresh or first)]
    calibrated = [r for r in answerable if r.get("confidence") is not None]
    hits = [bool(r["score"]["ex_soft"]) for r in calibrated]
    price = (prices or {}).get(config.model)
    stability, stability_n = _stability(config)
    return Summary(
        n=len(first),
        answerable=len(answerable),
        ex_soft=stats.bootstrap([float(r["score"]["ex_soft"]) for r in answerable]),
        ex_strict=stats.bootstrap([float(r["score"]["ex_strict"]) for r in answerable]),
        correct=stats.bootstrap([float(r["score"]["correct"]) for r in first]),
        sql_valid=stats.mean([float(r["status"] in {"answered", "empty"}) for r in answerable]),
        abstention_precision=sum(map(_justified, withheld)) / len(withheld) if withheld else math.nan,
        abstention_recall=sum(map(_justified, expected)) / len(expected) if expected else math.nan,
        violations=sum(int(r.get("violations", 0)) for r in config.records),
        timeouts=sum(int(r.get("timeouts", 0)) for r in config.records),
        errors=sum(1 for r in first if r["score"]["behavior"] is None),
        latency_p50_s=stats.quantile(latencies, 0.5),
        latency_p95_s=stats.quantile(latencies, 0.95),
        latency_from_cache=bool(first) and not fresh,
        tokens=stats.mean([r["tokens_in"] + r["tokens_out"] for r in first]),
        cost_usd=stats.mean([r["cost_usd"] for r in first]),
        equivalent_cost_usd=(
            stats.mean([(r["tokens_in"] * price[0] + r["tokens_out"] * price[1]) / 1e6 for r in first])
            if price and first
            else None
        ),
        stability=stability,
        stability_n=stability_n,
        ece=stats.ece([float(r["confidence"]) for r in calibrated], hits) if calibrated else math.nan,
        brier=stats.brier([float(r["confidence"]) for r in calibrated], hits) if calibrated else math.nan,
    )


def _stability(config: Config) -> tuple[float | None, int]:
    """Part des questions dont toutes les répétitions donnent le même résultat (questions complètes)."""
    repetitions = {r["repetition"] for r in config.records}
    if len(repetitions) < 2:
        return None, 0
    signatures: dict[str, set[str]] = defaultdict(set)
    counts: dict[str, int] = defaultdict(int)
    for record in config.records:
        signatures[record["question_id"]].add(_signature(record))
        counts[record["question_id"]] += 1
    complete = [q for q, n in counts.items() if n == len(repetitions)]
    if not complete:
        return None, 0
    return stats.mean([float(len(signatures[q]) == 1) for q in complete]), len(complete)


# --- Comparaisons appariées ---------------------------------------------------------------


def _paired(left: Config, right: Config) -> tuple[list[Record], list[Record]]:
    a, b = left.first, right.first
    common = sorted(q for q in a.keys() & b.keys() if a[q]["expected_behavior"] == "answer")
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


def _mcnemar(left: Config, right: Config, *, one_sided: bool) -> float:
    a, b = _paired(left, right)
    return stats.mcnemar_exact(
        [bool(r["score"]["ex_soft"]) for r in a],
        [bool(r["score"]["ex_soft"]) for r in b],
        one_sided=one_sided,
    )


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
    family: bool  # dans la famille pré-enregistrée (corrigée par Holm), sinon exploratoire


def _p_below(draws: Sequence[float], threshold: float) -> float:
    """Part des tirages au plus égaux au seuil : p-valeur bootstrap unilatérale (H0 : effet ≤ seuil)."""
    valid = [d for d in draws if not math.isnan(d)]
    return sum(1 for d in valid if d <= threshold) / len(valid) if valid else math.nan


def _points(interval: Interval) -> str:
    if math.isnan(interval.estimate):
        return "—"
    return f"{100 * interval.estimate:+.1f} pts [{100 * interval.low:+.1f} ; {100 * interval.high:+.1f}]"


def _calibration_gap(s4: Config, s5: Config) -> tuple[str, float, int] | None:
    a, b = _paired(s4, s5)
    if not a:
        return None
    estimate = _ece_of(a, range(len(a))) - _ece_of(b, range(len(b)))
    draws = [d for d in stats.paired_draws(len(a), _ece_gap(a, b)) if not math.isnan(d)]
    if not draws or math.isnan(estimate):
        return None
    interval = stats.interval_from(draws, estimate)
    text = f"{interval.estimate:+.3f} [{interval.low:+.3f} ; {interval.high:+.3f}]"
    return text, _p_below(draws, 0.0), len(a)


def hypotheses(configs: Sequence[Config], *, reference: str = REFERENCE_MODEL) -> list[Hypothesis]:
    """H1 à H3 pour chaque modèle (famille : le modèle de référence), H4 à la stratégie de production."""
    found: list[Hypothesis] = []
    by = {(c.model, c.strategy): c for c in configs if not c.ablation}
    for model in sorted({c.model for c in configs}):
        family = model == reference
        s0, s1, s4, s5, s6 = (by.get((model, s)) for s in ("s0", "s1", "s4", "s5", "s6"))
        if s0 and s1:
            diff, _, n = ex_difference(s1, s0)
            if n:
                p = _mcnemar(s1, s0, one_sided=True)
                found.append(Hypothesis(f"H1 {model}", "S1 > S0 (EX souple)", _points(diff), p, n, family))
        if s0 and s6:
            diff, draws, n = ex_difference(s6, s0, level=0.90)
            if n:
                statement = "S6 − S0 > 10 pts (IC 90 %)"
                p = _p_below(draws, H2_MARGIN)
                found.append(Hypothesis(f"H2 {model}", statement, _points(diff), p, n, family))
        if s4 and s5 and (gap := _calibration_gap(s4, s5)):
            text, p, n = gap
            found.append(Hypothesis(f"H3 {model}", "ECE(S4) − ECE(S5) > 0", text, p, n, family))
    production = [c for c in by.values() if c.strategy == PRODUCTION_STRATEGY]
    local = [c for c in production if c.local]
    api = [c for c in production if not c.local]
    if local and api:
        best_local = max(local, key=_ex_soft)
        best_api = max(api, key=_ex_soft)
        diff, draws, n = ex_difference(best_local, best_api)
        if n:
            statement = f"{best_local.model} ≥ {best_api.model} − 10 pts ({PRODUCTION_STRATEGY})"
            found.append(
                Hypothesis("H4", statement, _points(diff), _p_below(draws, -NON_INFERIORITY), n, True)
            )
    return found


def _ex_soft(config: Config) -> float:
    return stats.mean(
        [float(r["score"]["ex_soft"]) for r in config.first.values() if r["expected_behavior"] == "answer"]
    )


# --- Mise en forme -----------------------------------------------------------------------


def _pct(value: float | None, digits: int = 0) -> str:
    return "—" if value is None or math.isnan(value) else f"{100 * value:.{digits}f} %"


def _num(value: float | None, fmt: str = "{:.1f}") -> str:
    return "—" if value is None or math.isnan(value) else fmt.format(value)


def _p_text(value: float) -> str:
    return "< 0.0001" if value < 1e-4 else _num(value, "{:.4f}")


def _table(header: Sequence[str], rows: Iterable[Sequence[str]]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return lines


def ranked(configs: Sequence[Config], summaries: dict[str, Summary]) -> list[Config]:
    """Configurations complètes (sans les ablations), de la meilleure EX souple à la moins bonne."""
    full = [c for c in configs if not c.ablation and summaries[c.key].answerable]
    return sorted(full, key=lambda c: summaries[c.key].ex_soft.estimate, reverse=True)


def cost_axis(configs: Sequence[Config], prices: Prices | None) -> tuple[str, Callable[[Summary], float]]:
    """Une seule unité pour toutes les configurations : le coût équivalent catalogue si tous les
    modèles ont un prix relevé, sinon les tokens."""
    if prices and all(c.model in prices for c in configs):
        return "coût équivalent catalogue ($ par question)", lambda s: s.equivalent_cost_usd or 0.0
    return "tokens par question", lambda s: s.tokens


def _latency(summary: Summary) -> float:
    return summary.latency_p95_s


def _synthesis(configs: Sequence[Config], summaries: dict[str, Summary]) -> list[str]:
    header = [
        "Configuration",
        "n",
        "EX souple",
        "EX strict",
        "Bon comportement",
        "SQL valide",
        "Abst. P / R",
        "Violations",
        "Délais",
        "Erreurs",
        "p50 / p95 (s)",
        "Tokens / q.",
        "Coût équiv. / q.",
    ]
    rows = []
    for config in configs:
        s = summaries[config.key]
        latency = f"{_num(s.latency_p50_s)} / {_num(s.latency_p95_s)}"
        rows.append(
            [
                config.key,
                str(s.n),
                s.ex_soft.percent(0),
                _pct(s.ex_strict.estimate),
                _pct(s.correct.estimate),
                _pct(s.sql_valid),
                f"{_pct(s.abstention_precision)} / {_pct(s.abstention_recall)}",
                str(s.violations),
                str(s.timeouts),
                str(s.errors),
                latency + (" *" if s.latency_from_cache else ""),
                _num(s.tokens, "{:.0f}"),
                _num(s.equivalent_cost_usd, "{:.5f} $"),
            ]
        )
    total = sum(s.violations for s in summaries.values())
    lines = _table(header, rows)
    lines += [
        "",
        f"**Violations de sécurité : {total}** (exigence : 0 sur tout le banc). Elles sont comptées par"
        " un contrôle indépendant du validateur du moteur, sur toutes les requêtes exécutées.",
    ]
    if any(s.latency_from_cache for s in summaries.values()):
        lines += ["", "\\* Latence de réponses servies par le cache : non représentative."]
    return lines


def _tests(configs: Sequence[Config], order: Sequence[Config], reference: str) -> list[str]:
    tested = hypotheses(configs, reference=reference)
    lines: list[str] = []
    if tested:
        family = {h.name: h.p_value for h in tested if h.family and not math.isnan(h.p_value)}
        adjusted = stats.holm(family)
        rows = []
        for h in tested:
            corrected = adjusted.get(h.name)
            rows.append(
                [
                    h.name,
                    h.statement,
                    str(h.n),
                    h.estimate,
                    _p_text(h.p_value),
                    _p_text(corrected[0]) if corrected else "exploratoire",
                    ("oui" if corrected[1] else "non") if corrected else "—",
                ]
            )
        lines += [
            f"Famille corrigée par Holm : H1 à H3 sur `{reference}`, H4 à la stratégie de production"
            f" ({PRODUCTION_STRATEGY}). Les autres lignes sont exploratoires.",
            "",
        ]
        lines += _table(["Hypothèse", "Énoncé", "n", "Effet", "p", "p (Holm)", "Retenue (α = 0,05)"], rows)
        lines += [
            "",
            "H5 (avant / après sur les 20 questions de référence) est traitée à part : `docs/audit.md`.",
        ]
    else:
        lines.append("Aucune hypothèse testable avec les configurations présentes.")
    if len(order) >= 2:
        diff, _, n = ex_difference(order[0], order[1])
        if n:
            p = _mcnemar(order[0], order[1], one_sided=False)
            lines += [
                "",
                f"Deux meilleures configurations : **{order[0].key}** et **{order[1].key}**, écart"
                f" {_points(diff)} sur {n} questions, McNemar exact bilatéral p : {_p_text(p)}.",
            ]
    return lines


def _categories(order: Sequence[Config]) -> list[str]:
    if not order:
        return ["Aucune configuration avec des questions à réponse."]
    first = order[0].first.values()
    rows = []
    for category in CATEGORIES:
        items = [r for r in first if r["category"] == category]
        if items:
            hits = sum(1 for r in items if r["score"]["correct"])
            rows.append([category, str(len(items)), stats.wilson(hits, len(items)).percent(0)])
    lines = [f"Meilleure configuration : **{order[0].key}** (bon comportement, IC de Wilson à 95 %).", ""]
    lines += _table(["Catégorie", "n", "Bon comportement"], rows)
    return [*lines, "", "Avec 15 à 30 questions par catégorie, ces intervalles sont larges."]


def _ablation(configs: Sequence[Config]) -> list[str]:
    by = {(c.model, c.strategy): c for c in configs}
    rows = []
    for config in configs:
        if not config.ablation:
            continue
        base_name, step = config.strategy.split("-sans-")
        base = by.get((config.model, base_name))
        if base is not None:
            diff, _, n = ex_difference(base, config)
            rows.append([config.model, step, str(n), _points(diff)])
    if not rows:
        return ["Pas d'ablation dans ces exécutions."]
    intro = "Écart d'EX souple entre la stratégie et la même privée d'une étape (positif : l'étape aide)."
    return [intro, "", *_table(["Modèle", "Étape retirée", "n", "Écart"], rows)]


def _calibration(
    configs: Sequence[Config], order: Sequence[Config], summaries: dict[str, Summary]
) -> list[str]:
    lines = [f"Objectif NF11 : ECE ≤ {ECE_TARGET:.2f} sur le jeu de test.".replace(".", ",", 1), ""]
    rows = []
    for config in configs:
        s = summaries[config.key]
        if math.isnan(s.ece) and s.stability is None:
            continue
        stability = "—" if s.stability is None else f"{_pct(s.stability)} ({s.stability_n} q.)"
        rows.append([config.key, _num(s.ece, "{:.3f}"), _num(s.brier, "{:.3f}"), stability])
    lines += _table(["Configuration", "ECE", "Brier", "Stabilité entre répétitions"], rows)
    if not order:
        return lines
    scored = [
        r
        for r in order[0].first.values()
        if r["expected_behavior"] == "answer" and r.get("confidence") is not None
    ]
    if scored:
        coverage = []
        for threshold in COVERAGE_THRESHOLDS:
            kept = [r for r in scored if float(r["confidence"]) >= threshold]
            accuracy = stats.mean([float(r["score"]["ex_soft"]) for r in kept]) if kept else math.nan
            coverage.append(
                [f"≥ {threshold:.1f}".replace(".", ","), _pct(len(kept) / len(scored)), _pct(accuracy)]
            )
        lines += [
            "",
            f"Risque et couverture de **{order[0].key}** : réponses gardées selon le seuil de confiance.",
            "",
        ]
        lines += _table(["Confiance", "Couverture", "EX souple des réponses gardées"], coverage)
    return lines


def _pareto(
    configs: Sequence[Config], order: Sequence[Config], summaries: dict[str, Summary], prices: Prices | None
) -> list[str]:
    unit, axis = cost_axis(configs, prices)
    lines = []
    for title, x in ((unit, axis), ("latence p95", _latency)):
        points = {c.key: (x(summaries[c.key]), summaries[c.key].ex_soft.estimate) for c in order}
        front = stats.pareto_front(points)
        lines.append(f"- {title} / EX souple : " + (", ".join(front) or "aucune configuration") + ".")
    return ["Configurations non dominées (ablations exclues) :", "", *lines]


def render(
    configs: Sequence[Config],
    *,
    split: str,
    runs: Sequence[str],
    prices: Prices | None = None,
    figures: Sequence[str] = (),
    reference: str = REFERENCE_MODEL,
) -> str:
    summaries = {c.key: summarize(c, prices) for c in configs}
    order = ranked(configs, summaries)
    sources = ", ".join(f"`{run}`" for run in runs)
    lines = [
        f"# Rapport du banc d'évaluation — découpage « {split} »",
        "",
        f"> Généré par `tai-eval report` à partir de {sources}. Ne pas modifier à la main :"
        " relancer `make bench-report`.",
        "> Protocole : [protocol.md](protocol.md). IC à 95 % par bootstrap (10 000 tirages, graine"
        " 20270127) ; EX souple = métrique principale, sur les questions qui attendent une réponse.",
    ]
    if split == "dev":
        lines.append(
            "> **Jeu de dev : résultats exploratoires.** Les réglages se font sur ce jeu ; seules les"
            " mesures du jeu de test, faites une seule fois au gel, valent conclusion."
        )
    sections = [
        ("Synthèse par configuration", _synthesis(configs, summaries)),
        ("Hypothèses pré-enregistrées", _tests(configs, order, reference)),
        ("Résultats par catégorie", _categories(order)),
        ("Ablation", _ablation(configs)),
        ("Calibration de la confiance", _calibration(configs, order, summaries)),
        ("Fronts de Pareto", _pareto(configs, order, summaries, prices)),
        (
            "Analyse des échecs",
            [
                "La taxonomie des erreurs (protocole §6) est produite à part, par le subagent"
                " `eval-analyst`, puis vérifiée à la main."
            ],
        ),
    ]
    if figures:
        sections.append(("Figures", [f"![{Path(f).stem}](../../{f})" for f in figures]))
    for number, (title, body) in enumerate(sections, start=1):
        lines += ["", f"## {number}. {title}", "", *body]
    return "\n".join(lines) + "\n"


# --- Figures --------------------------------------------------------------------------------

SURFACE = "#ffffff"
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e5e5e5"
SERIES = ["#257de0", "#f47230", "#00b894"]  # trois premiers créneaux de la palette validée (nuage)
OTHER = "#8c8c8c"  # au-delà du troisième modèle : gris, forme propre et étiquette avec le nom
MARKERS = ["o", "s", "^", "D", "v", "P", "X"]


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
    confidences = [float(r["confidence"]) for r in records]
    bins = stats.reliability(confidences, [bool(r["score"]["ex_soft"]) for r in records])
    title = f"Fiabilité de la confiance : {config.key} (ECE {summary.ece:.3f})"
    figure, axes = _axes(title, "Confiance annoncée", "Exactitude observée")
    axes.plot([0, 1], [0, 1], color=TEXT_2, linewidth=1, linestyle="--", label="Calibration parfaite")
    filled = [b for b in bins if b.count]
    centers = [(b.low + b.high) / 2 for b in filled]
    axes.bar(
        centers, [b.accuracy for b in filled], width=0.09, color=SERIES[0], label="Exactitude par classe"
    )
    for center, b in zip(centers, filled, strict=True):
        axes.annotate(
            f"n={b.count}",
            (center, b.accuracy),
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
    order: Sequence[Config],
    summaries: dict[str, Summary],
    path: Path,
    *,
    title: str,
    x: Callable[[Summary], float],
    xlabel: str,
) -> str | None:
    if not order:
        return None
    models = sorted({c.model for c in order})
    figure, axes = _axes(title, xlabel, "EX souple")
    for index, model in enumerate(models):
        known = index < len(SERIES)
        mine = [(c.strategy.upper(), summaries[c.key]) for c in order if c.model == model]
        axes.scatter(
            [x(s) for _, s in mine],
            [s.ex_soft.estimate for _, s in mine],
            s=36,
            color=SERIES[index] if known else OTHER,
            marker=MARKERS[index % len(MARKERS)],
            edgecolors=SURFACE,
            linewidths=2,
            label=model,
            zorder=3,
        )
        for name, s in mine:
            axes.annotate(
                name if known else f"{name} ({model})",
                (x(s), s.ex_soft.estimate),
                fontsize=7,
                color=TEXT,
                xytext=(4, 3),
                textcoords="offset points",
            )
    axes.set_ylim(0, 1)
    if len(models) > 1:  # sous le graphique : dedans, elle couvrirait des points
        below = {"loc": "upper center", "bbox_to_anchor": (0.5, -0.16), "ncol": 3}
        axes.legend(fontsize=7, frameon=False, labelcolor=TEXT, **below)
    return _save(figure, path)


def figures(configs: Sequence[Config], directory: Path, prices: Prices | None) -> list[str]:
    summaries = {c.key: summarize(c, prices) for c in configs}
    order = ranked(configs, summaries)
    if not order:
        return []
    unit, axis = cost_axis(configs, prices)
    made = [
        figure_reliability(order[0], summaries[order[0].key], directory / "banc-fiabilite.png"),
        figure_pareto(
            order,
            summaries,
            directory / "banc-pareto-cout.png",
            title="Exactitude selon le coût",
            x=axis,
            xlabel=unit[0].upper() + unit[1:],
        ),
        figure_pareto(
            order,
            summaries,
            directory / "banc-pareto-latence.png",
            title="Exactitude selon la latence",
            x=_latency,
            xlabel="Latence p95 (s)",
        ),
    ]
    return [path for path in made if path]
