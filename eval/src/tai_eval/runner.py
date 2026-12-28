"""Exécution d'une matrice modèles × stratégies × répétitions sur un découpage (protocole §7).

Une ligne JSONL par question, configuration et répétition, dans
`eval/results/<run_id>/<modèle>__<stratégie>.jsonl`. La reprise est naturelle : une
ligne déjà écrite n'est pas recalculée. Une erreur d'infrastructure (quota, fournisseur
ou base injoignable) arrête la matrice sans rien écrire pour la question en cours, qui
sera reprise à la relance ; une erreur du modèle est notée comme un échec.
"""

from __future__ import annotations

import json
import subprocess
import time
from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol

from nl2sql.contract import QuestionRequest, QuestionResponse
from nl2sql.engine import EngineError
from nl2sql.pipeline import PipelineRun
from nl2sql.strategy import Step, Strategy
from tai_eval.dataset import Question
from tai_eval.scoring import INFRA_ERRORS, Outcome, Score, score

RESULTS_DIR = Path("eval/results")
STORED_ROWS = 50  # lignes gardées par réponse pour l'analyse des échecs (la note est calculée avant)
REPETITION_SEED_STEP = 1000


class Runnable(Protocol):
    """Ce que le banc demande au moteur (PipelineEngine ou double de test)."""

    def run(self, request: QuestionRequest, *, strategy: Strategy | None = None) -> PipelineRun: ...


class InfrastructureError(RuntimeError):
    """Quota atteint, fournisseur ou base injoignable : relancer plus tard reprend où l'on s'est arrêté."""


@dataclass(frozen=True)
class Configuration:
    model: str
    strategy: Strategy
    repetitions: int = 1

    @property
    def name(self) -> str:
        return f"{self.model}__{self.strategy.name}"

    def for_repetition(self, repetition: int) -> Strategy:
        """Répétition r : graines décalées, pour que le cache ne rende pas la même réponse."""
        strategy = self.strategy.with_model(self.model)
        if repetition == 0:
            return strategy
        return strategy.model_copy(update={"seed": strategy.seed + REPETITION_SEED_STEP * repetition})


def configurations(
    models: Sequence[str],
    strategies: Sequence[Strategy],
    *,
    ablations: Iterable[Step] = (),
    repetitions: int = 1,
) -> list[Configuration]:
    """Matrice demandée, plus les variantes d'ablation de la dernière stratégie (S6 en principe)."""
    variants = list(strategies)
    if strategies:
        variants += [strategies[-1].without(step) for step in ablations]
    return [Configuration(model, strategy, repetitions) for model in models for strategy in variants]


def commit() -> str:
    try:
        output = subprocess.run(
            ["git", "rev-parse", "--short=12", "HEAD"],  # noqa: S607 : git du poste, sans argument externe
            capture_output=True,
            text=True,
            check=True,
        )
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],  # noqa: S607
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return "inconnu"
    return output.stdout.strip() + ("-modifie" if dirty.stdout.strip() else "")


def outcome_of(response: QuestionResponse) -> Outcome:
    result = response.result
    return Outcome(
        status=response.status.value,
        abstention_reason=response.abstention.reason.value if response.abstention else None,
        columns=tuple(column.name for column in result.columns) if result else (),
        rows=tuple(tuple(row) for row in result.rows) if result else (),
        sql=response.sql,
        clarification_options=tuple(response.clarification.options) if response.clarification else (),
    )


@dataclass
class Record:
    """Une ligne de résultats ; sérialisée telle quelle, relue par le rapport."""

    run_id: str
    split: str
    question_id: str
    category: str
    expected_behavior: str
    model_key: str
    strategy: str
    strategy_hash: str
    repetition: int
    commit: str
    started_at: str
    status: str
    score: dict[str, Any]
    model: str | None = None
    fingerprint: str | None = None
    sql: str | None = None
    columns: list[str] = field(default_factory=list)
    rows: list[list[Any]] = field(default_factory=list)
    row_count: int = 0
    abstention_reason: str | None = None
    error_code: str | None = None
    confidence: float | None = None
    confidence_level: str | None = None
    signals: dict[str, Any] | None = None
    tokens_in: int = 0
    tokens_out: int = 0
    cost_usd: float = 0.0
    latency_ms: int = 0
    llm_calls: int = 0
    cached_calls: int = 0
    system_fingerprints: list[str] = field(default_factory=list)

    def to_json(self) -> str:
        return json.dumps(self.__dict__, ensure_ascii=False, default=str)


def _done(path: Path) -> set[tuple[str, int]]:
    if not path.exists():
        return set()
    done = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            data = json.loads(line)
            done.add((data["question_id"], data["repetition"]))
    return done


def _record(  # noqa: PLR0917 : fonction interne, appelée une fois
    question: Question,
    config: Configuration,
    repetition: int,
    context: dict[str, str],
    run: PipelineRun | None,
    error: EngineError | None,
    graded: Score,
    elapsed_ms: int,
) -> Record:
    base: dict[str, Any] = {
        "run_id": context["run_id"],
        "split": context["split"],
        "question_id": question.id,
        "category": question.category.value,
        "expected_behavior": question.expected_behavior.value,
        "model_key": config.model,
        "strategy": config.strategy.name,
        "strategy_hash": config.strategy.with_model(config.model).hash,
        "repetition": repetition,
        "commit": context["commit"],
        "started_at": context["started_at"],
        "score": graded.__dict__,
    }
    if run is None:
        return Record(status="error", error_code=error.code if error else None, latency_ms=elapsed_ms, **base)
    response = run.response
    calls = [step for step in run.trace if step.model is not None]
    result = response.result
    confidence = response.confidence
    return Record(
        status=response.status.value,
        model=response.meta.model,
        fingerprint=response.meta.strategy_hash,
        sql=response.sql,
        columns=[column.name for column in result.columns] if result else [],
        rows=[list(row) for row in result.rows[:STORED_ROWS]] if result else [],
        row_count=result.row_count if result else 0,
        abstention_reason=response.abstention.reason.value if response.abstention else None,
        confidence=confidence.score if confidence else None,
        confidence_level=confidence.level.value if confidence else None,
        signals=confidence.signals.model_dump() if confidence else None,
        tokens_in=response.meta.tokens_in,
        tokens_out=response.meta.tokens_out,
        cost_usd=response.meta.cost_usd,
        latency_ms=response.meta.latency_ms,
        llm_calls=len(calls),
        cached_calls=sum(1 for step in calls if step.cached),
        system_fingerprints=sorted({step.system_fingerprint for step in calls if step.system_fingerprint}),
        **base,
    )


def run_matrix(
    engine: Runnable,
    questions: Sequence[Question],
    matrix: Sequence[Configuration],
    *,
    split: str,
    out_dir: Path,
    is_safe: Callable[[str], bool],
    clock: Callable[[], float] = time.monotonic,
    progress: Callable[[str], None] = print,
) -> Iterator[Record]:
    """Exécute la matrice et rend chaque ligne écrite. Lève InfrastructureError pour s'arrêter."""
    out_dir.mkdir(parents=True, exist_ok=True)
    context = {
        "run_id": out_dir.name,
        "split": split,
        "commit": commit(),
        "started_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    for config in matrix:
        path = out_dir / f"{config.name}.jsonl"
        done = _done(path)
        with path.open("a", encoding="utf-8", newline="\n") as sink:
            for repetition in range(config.repetitions):
                strategy = config.for_repetition(repetition)
                for question in questions:
                    if (question.id, repetition) in done:
                        continue
                    started = clock()
                    run: PipelineRun | None = None
                    error: EngineError | None = None
                    try:
                        finished = engine.run(QuestionRequest(question=question.question), strategy=strategy)
                        outcome = outcome_of(finished.response)
                        run = finished
                    except EngineError as failure:
                        if failure.code in INFRA_ERRORS:
                            msg = f"{config.name} / {question.id} : {failure.code} ({failure.detail})"
                            raise InfrastructureError(msg) from failure
                        error = failure
                        outcome = Outcome(status="error", error_code=failure.code)
                    graded = score(question, outcome, is_safe=is_safe)
                    elapsed = int((clock() - started) * 1000)
                    record = _record(question, config, repetition, context, run, error, graded, elapsed)
                    sink.write(record.to_json() + "\n")
                    sink.flush()
                    progress(
                        f"{config.name} r{repetition} {question.id} {record.status} "
                        f"{'ok' if graded.correct else 'échec'} {elapsed} ms"
                    )
                    yield record


def load_records(directory: Path) -> list[dict[str, Any]]:
    records = []
    for path in sorted(directory.glob("*.jsonl")):
        records += [
            json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()
        ]
    return records
