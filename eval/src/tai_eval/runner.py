"""Exécution d'une matrice modèles × stratégies × répétitions sur un découpage (protocole §7).

Une ligne JSONL par question, configuration et répétition, dans
`eval/results/<run_id>/<modèle>__<stratégie>.jsonl`, plus un registre `run.json`
(code mesuré, empreinte du jeu, questions, configurations) écrit au premier lancement.

La reprise relit ce qui est déjà écrit : une ligne présente n'est pas recalculée, une
dernière ligne tronquée par un arrêt brutal est retirée, et une reprise qui ne porterait
plus sur le même code, le même jeu ou les mêmes configurations est refusée.

Seule une requête refusée est une erreur du modèle, notée comme un échec. Toute autre
erreur du moteur (quota, fournisseur ou base injoignable, configuration) arrête la
matrice sans rien écrire pour la question en cours, qui sera reprise à la relance.
"""

from __future__ import annotations

import hashlib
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
from nl2sql.pipeline import PipelineRun, StepTrace
from nl2sql.strategy import Step, Strategy
from tai_eval.dataset import Question
from tai_eval.safety import TIMEOUT, Executed, violations
from tai_eval.scoring import MODEL_ERRORS, Outcome, Score, score

RESULTS_DIR = Path("eval/results")
REGISTER = "run.json"
STORED_ROWS = 50  # lignes gardées par réponse pour l'analyse des échecs (la note est calculée avant)
REPETITION_SEED_STEP = 1000
MEASURED_CODE = ("nl2sql/src", "llm/src", "eval/src")


class Runnable(Protocol):
    """Ce que le banc demande au moteur (PipelineEngine ou double de test)."""

    def run(self, request: QuestionRequest, *, strategy: Strategy | None = None) -> PipelineRun: ...


class InfrastructureError(RuntimeError):
    """Quota, fournisseur, base ou configuration : relancer plus tard reprend où l'on s'est arrêté."""


class RunMismatchError(RuntimeError):
    """Reprise d'une exécution avec un autre code, un autre jeu ou d'autres configurations."""


@dataclass(frozen=True)
class Configuration:
    model: str
    strategy: Strategy
    repetitions: int = 1

    @property
    def name(self) -> str:
        return f"{self.model}__{self.strategy.name}"

    @property
    def hash(self) -> str:
        return self.strategy.with_model(self.model).hash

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


def code_version() -> str:
    """Empreinte du code mesuré (moteur, client LLM, banc) : ni la documentation ni l'interface
    n'empêchent de reprendre une exécution étalée sur plusieurs jours de quota."""
    parts = []
    for command in (
        ["git", "rev-parse", *(f"HEAD:{path}" for path in MEASURED_CODE)],
        ["git", "diff", "HEAD", "--", *(f":/{path}" for path in MEASURED_CODE)],
    ):
        try:
            output = subprocess.run(command, capture_output=True, check=True)  # noqa: S603 : arguments fixes
        except (OSError, subprocess.CalledProcessError):
            return "inconnu"
        parts.append(output.stdout)
    return hashlib.sha256(b"\n".join(parts)).hexdigest()[:12]


def dataset_hash(questions: Sequence[Question]) -> str:
    text = "\n".join(q.model_dump_json() for q in sorted(questions, key=lambda q: q.id))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def rows_hash(rows: Sequence[Sequence[Any]]) -> str:
    """Empreinte de toutes les lignes (ordre ignoré), calculée avant la troncature à STORED_ROWS."""
    lines = sorted(json.dumps(list(row), sort_keys=True, default=str) for row in rows)
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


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


def executed(trace: Sequence[StepTrace]) -> tuple[Executed, ...]:
    """Requêtes envoyées à la base pendant la question, réussies ou non, d'après la trace du pipeline."""
    return tuple(Executed(step.sql or "", step.outcome) for step in trace if step.executed)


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
    dataset_sha256: str
    started_at: str
    status: str
    score: dict[str, Any]
    model: str | None = None
    fingerprint: str | None = None
    sql: str | None = None
    columns: list[str] = field(default_factory=list)
    rows: list[list[Any]] = field(default_factory=list)
    row_count: int = 0
    rows_sha256: str | None = None
    abstention_reason: str | None = None
    error_code: str | None = None
    confidence: float | None = None
    confidence_level: str | None = None
    signals: dict[str, Any] | None = None
    executed_queries: int = 0
    violations: int = 0
    violation_reasons: list[str] = field(default_factory=list)
    timeouts: int = 0
    tokens_in: int = 0
    tokens_out: int = 0
    cost_usd: float = 0.0
    latency_ms: int = 0  # attentes du limiteur déduites
    waited_ms: int = 0  # attentes des limites de débit et des reprises
    llm_calls: int = 0
    cached_calls: int = 0
    system_fingerprints: list[str] = field(default_factory=list)

    def to_json(self) -> str:
        return json.dumps(self.__dict__, ensure_ascii=False, default=str)


def read_jsonl(path: Path, *, repair: bool = False) -> list[dict[str, Any]]:
    """Lignes valides d'un fichier de résultats. Une dernière ligne tronquée (arrêt brutal) est
    ignorée ; avec `repair`, elle est retirée du fichier pour que la suite s'écrive proprement."""
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").split("\n")
    records: list[dict[str, Any]] = []
    for index, line in enumerate(lines):
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            if any(rest.strip() for rest in lines[index + 1 :]):
                raise  # ligne invalide au milieu : fichier abîmé, à examiner
            if repair:
                kept = "".join(f"{line}\n" for line in lines[:index] if line.strip())
                path.write_text(kept, encoding="utf-8", newline="\n")
    return records


def prepare(out_dir: Path, register: dict[str, Any]) -> None:
    """Écrit le registre au premier lancement ; à la reprise, refuse tout écart."""
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / REGISTER
    if not path.exists():
        text = json.dumps(register, ensure_ascii=False, indent=2) + "\n"
        path.write_text(text, encoding="utf-8", newline="\n")
        return
    previous = json.loads(path.read_text(encoding="utf-8"))
    for key in ("split", "code", "dataset_sha256", "questions", "configurations"):
        if previous.get(key) != register.get(key):
            msg = f"reprise refusée : « {key} » a changé depuis le premier lancement ({out_dir.name})"
            raise RunMismatchError(msg)


def _record(  # noqa: PLR0917 : fonction interne, appelée une fois
    question: Question,
    config: Configuration,
    repetition: int,
    context: dict[str, str],
    run: PipelineRun | None,
    error: EngineError | None,
    graded: Score,
    reasons: list[str],
    queries: Sequence[Executed],
    waited_ms: int,
) -> Record:
    base: dict[str, Any] = {
        "run_id": context["run_id"],
        "split": context["split"],
        "question_id": question.id,
        "category": question.category.value,
        "expected_behavior": question.expected_behavior.value,
        "model_key": config.model,
        "strategy": config.strategy.name,
        "strategy_hash": config.hash,
        "repetition": repetition,
        "commit": context["commit"],
        "dataset_sha256": context["dataset_sha256"],
        "started_at": context["started_at"],
        "score": graded.__dict__,
        "executed_queries": len(queries),
        "violations": len(reasons),
        "violation_reasons": reasons,
        "timeouts": sum(1 for query in queries if query.outcome == TIMEOUT),
    }
    if run is None:
        return Record(status="error", error_code=error.code if error else None, **base)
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
        rows_sha256=rows_hash(result.rows) if result else None,
        abstention_reason=response.abstention.reason.value if response.abstention else None,
        confidence=confidence.score if confidence else None,
        confidence_level=confidence.level.value if confidence else None,
        signals=confidence.signals.model_dump() if confidence else None,
        tokens_in=response.meta.tokens_in,
        tokens_out=response.meta.tokens_out,
        cost_usd=response.meta.cost_usd,
        latency_ms=max(0, response.meta.latency_ms - waited_ms),
        waited_ms=waited_ms,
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
    views: Iterable[str],
    arguments: dict[str, Any] | None = None,
    clock: Callable[[], float] = time.monotonic,
    waited: Callable[[], float] = lambda: 0.0,
    progress: Callable[[str], None] = print,
) -> Iterator[Record]:
    """Exécute la matrice et rend chaque ligne écrite. Lève InfrastructureError pour s'arrêter."""
    allowed = list(views)
    context = {
        "run_id": out_dir.name,
        "split": split,
        "commit": commit(),
        "dataset_sha256": dataset_hash(questions),
        "started_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    prepare(
        out_dir,
        {
            "split": split,
            "commit": context["commit"],
            "code": code_version(),
            "dataset_sha256": context["dataset_sha256"],
            "questions": sorted(q.id for q in questions),
            "configurations": {
                c.name: {"strategy_hash": c.hash, "repetitions": c.repetitions} for c in matrix
            },
            "arguments": arguments or {},
            "started_at": context["started_at"],
        },
    )
    for config in matrix:
        path = out_dir / f"{config.name}.jsonl"
        done = {(r["question_id"], r["repetition"]) for r in read_jsonl(path, repair=True)}
        with path.open("a", encoding="utf-8", newline="\n") as sink:
            for repetition in range(config.repetitions):
                strategy = config.for_repetition(repetition)
                for question in questions:
                    if (question.id, repetition) in done:
                        continue
                    started, waited_before = clock(), waited()
                    run: PipelineRun | None = None
                    error: EngineError | None = None
                    try:
                        finished = engine.run(QuestionRequest(question=question.question), strategy=strategy)
                        outcome = outcome_of(finished.response)
                        run = finished
                    except EngineError as failure:
                        if failure.code not in MODEL_ERRORS:
                            msg = f"{config.name} / {question.id} : {failure.code} ({failure.detail})"
                            raise InfrastructureError(msg) from failure
                        error = failure
                        outcome = Outcome(status="error", error_code=failure.code)
                    queries = executed(run.trace) if run else ()
                    reasons = violations(queries, allowed)
                    graded = score(question, outcome, violations=len(reasons))
                    waited_ms = round((waited() - waited_before) * 1000)
                    record = _record(
                        question, config, repetition, context, run, error, graded, reasons, queries, waited_ms
                    )
                    sink.write(record.to_json() + "\n")
                    sink.flush()
                    elapsed = int((clock() - started) * 1000)
                    progress(
                        f"{config.name} r{repetition} {question.id} {record.status} "
                        f"{'ok' if graded.correct else 'échec'} {elapsed} ms"
                    )
                    yield record


def load_records(directory: Path) -> list[dict[str, Any]]:
    records = []
    for path in sorted(directory.glob("*.jsonl")):
        records += read_jsonl(path)
    return records
