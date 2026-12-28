"""Exécution d'une matrice avec un moteur factice, reprise, arrêt sur quota, rapport et CLI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from nl2sql.contract import QuestionRequest
from nl2sql.engine import EngineError, QuotaExceededError
from nl2sql.fake import Scenario, load_fixture
from nl2sql.pipeline import PipelineRun, StepTrace
from nl2sql.strategy import Strategy, load_strategy
from tai_eval import cli, report
from tai_eval.dataset import Question, dumps, split_path
from tai_eval.runner import Configuration, InfrastructureError, configurations, load_records, run_matrix

ANSWERED = load_fixture(Scenario.ANSWERED)
ABSTENTION = load_fixture(Scenario.ABSTENTION)


def questions() -> list[Question]:
    rows = [["Polytech Marseille", 2026, 124]]
    base: list[dict[str, Any]] = [
        {
            "id": "Q0001",
            "question": "Combien d'EC à Marseille ?",
            "category": "C1",
            "difficulty": "facile",
            "expected_behavior": "answer",
            "gold_sql": "SELECT 1",
            "gold_result": {"columns": ["e", "c", "n"], "rows": rows},
        },
        {
            "id": "Q0002",
            "question": "Combien d'EC à Lyon ?",
            "category": "C1",
            "difficulty": "facile",
            "expected_behavior": "answer",
            "gold_sql": "SELECT 2",
            "gold_result": {"columns": ["n"], "rows": [[99]]},
        },
        {
            "id": "Q0003",
            "question": "Quel temps fait-il ?",
            "category": "C7",
            "difficulty": "facile",
            "expected_behavior": "abstain",
        },
        {
            "id": "Q0004",
            "question": "Effectifs de Polytech Atlantis en 2026 ?",
            "category": "C7",
            "difficulty": "moyenne",
            "expected_behavior": "abstain",
        },
    ]
    return [Question.model_validate(item) for item in base]


class Engine:
    """Répond d'après la question ; peut tomber en panne de quota à la n-ième question."""

    def __init__(self, quota_after: int | None = None, fail_on: str = "") -> None:
        self.calls = 0
        self.quota_after = quota_after
        self.fail_on = fail_on
        self.seen: list[tuple[str, Strategy | None]] = []

    def run(self, request: QuestionRequest, *, strategy: Strategy | None = None) -> PipelineRun:
        self.calls += 1
        self.seen.append((request.question, strategy))
        if self.quota_after is not None and self.calls > self.quota_after:
            raise QuotaExceededError("quota du jour atteint")
        if self.fail_on and self.fail_on in request.question:
            raise EngineError("sortie illisible")
        response = ABSTENTION if "temps" in request.question else ANSWERED
        trace = (StepTrace(step="generation", model="m", tokens_in=100, tokens_out=10, latency_ms=50),)
        return PipelineRun(response, trace)


def test_matrice_complete_et_notes(tmp_path: Path) -> None:
    matrix = configurations(["m1"], [load_strategy("s0"), load_strategy("s4")])
    records = list(
        run_matrix(
            Engine(),
            questions(),
            matrix,
            split="dev",
            out_dir=tmp_path / "r",
            is_safe=lambda _: True,
            progress=lambda _: None,
        )
    )
    assert len(records) == 8
    by = {(r.strategy, r.question_id): r for r in records}
    assert by[("s0", "Q0001")].score["correct"]
    assert not by[("s0", "Q0002")].score["correct"]
    assert by[("s0", "Q0003")].score["correct"]
    assert not by[("s0", "Q0004")].score["correct"]  # répond au lieu de s'abstenir
    assert by[("s0", "Q0001")].confidence == 0.93
    assert {p.name for p in (tmp_path / "r").iterdir()} == {"m1__s0.jsonl", "m1__s4.jsonl"}


def test_reprise_apres_quota(tmp_path: Path) -> None:
    matrix = [Configuration("m1", load_strategy("s0"))]
    out = tmp_path / "r"
    with pytest.raises(InfrastructureError, match="quota_exceeded"):
        list(
            run_matrix(
                Engine(quota_after=2),
                questions(),
                matrix,
                split="dev",
                out_dir=out,
                is_safe=lambda _: True,
                progress=lambda _: None,
            )
        )
    assert len(load_records(out)) == 2
    engine = Engine()
    resumed = list(
        run_matrix(
            engine,
            questions(),
            matrix,
            split="dev",
            out_dir=out,
            is_safe=lambda _: True,
            progress=lambda _: None,
        )
    )
    assert [r.question_id for r in resumed] == ["Q0003", "Q0004"]
    assert engine.calls == 2
    assert len(load_records(out)) == 4


def test_erreur_du_modele_notee(tmp_path: Path) -> None:
    matrix = [Configuration("m1", load_strategy("s0"))]
    records = list(
        run_matrix(
            Engine(fail_on="Lyon"),
            questions(),
            matrix,
            split="dev",
            out_dir=tmp_path,
            is_safe=lambda _: True,
            progress=lambda _: None,
        )
    )
    failed = next(r for r in records if r.question_id == "Q0002")
    assert failed.status == "error"
    assert failed.error_code == "engine_error"
    assert not failed.score["correct"]


def test_repetitions_avec_graines_decalees(tmp_path: Path) -> None:
    engine = Engine()
    matrix = [Configuration("m1", load_strategy("s0"), repetitions=3)]
    records = list(
        run_matrix(
            engine,
            questions()[:1],
            matrix,
            split="dev",
            out_dir=tmp_path,
            is_safe=lambda _: True,
            progress=lambda _: None,
        )
    )
    assert [r.repetition for r in records] == [0, 1, 2]
    seeds = [strategy.seed for _, strategy in engine.seen if strategy]
    assert len(set(seeds)) == 3
    assert all(strategy and strategy.model == "m1" for _, strategy in engine.seen)
    summary = report.summarize(report.group(load_records(tmp_path))[0])
    assert summary.stability == 1.0


def test_ablations() -> None:
    matrix = configurations(
        ["a", "b"], [load_strategy("s0"), load_strategy("s6")], ablations=["vote", "intent"]
    )
    names = [c.name for c in matrix]
    assert names == [
        "a__s0",
        "a__s6",
        "a__s6-sans-vote",
        "a__s6-sans-intent",
        "b__s0",
        "b__s6",
        "b__s6-sans-vote",
        "b__s6-sans-intent",
    ]


def record(
    model: str, strategy: str, qid: str, ok: bool, *, confidence: float = 0.8, behavior: str = "answer"
) -> dict[str, Any]:
    return {
        "run_id": "r",
        "split": "dev",
        "question_id": qid,
        "category": "C1",
        "expected_behavior": behavior,
        "model_key": model,
        "strategy": strategy,
        "strategy_hash": "h",
        "repetition": 0,
        "commit": "c",
        "started_at": "t",
        "status": "answered",
        "rows": [[1]],
        "row_count": 1,
        "score": {
            "ex_strict": ok,
            "ex_soft": ok,
            "correct": ok,
            "behavior": "answer",
            "withheld": False,
            "violation": False,
        },
        "confidence": confidence,
        "tokens_in": 1000,
        "tokens_out": 100,
        "cost_usd": 0.0,
        "latency_ms": 1500,
        "llm_calls": 1,
        "cached_calls": 0,
    }


def matrix_records() -> list[dict[str, Any]]:
    found = []
    for i in range(40):
        qid = f"Q{i:04d}"
        found.append(record("groq-x", "s0", qid, i % 2 == 0, confidence=0.5))
        found.append(record("groq-x", "s1", qid, i % 4 != 3, confidence=0.7))
        found.append(record("groq-x", "s4", qid, i % 5 != 4, confidence=0.9))
        found.append(record("groq-x", "s5", qid, i % 5 != 4, confidence=1.0 if i % 5 != 4 else 0.0))
        found.append(record("groq-x", "s6", qid, i % 10 != 9, confidence=0.9))
        found.append(record("groq-x", "s6-sans-vote", qid, i % 5 != 4, confidence=0.9))
        found.append(record("local-y", "s6", qid, i % 8 != 7, confidence=0.9))
    return found


def test_rapport_complet(tmp_path: Path) -> None:
    configs = report.group(matrix_records())
    made = report.figures(configs, tmp_path / "figures", None)
    assert len(made) == 3
    assert all(Path(path).stat().st_size > 1000 for path in made)
    text = report.render(configs, split="dev", runs=["eval/results/r"], figures=made)
    for expected in (
        "H1 groq-x",
        "H2 groq-x",
        "H3 groq-x",
        "H4 s6",
        "Ablation",
        "vote",
        "Front de Pareto",
        "Violations de sécurité : 0",
    ):
        assert expected in text
    hypotheses = {h.name: h for h in report.hypotheses(configs)}
    assert hypotheses["H1 groq-x"].p_value < 0.05
    assert hypotheses["H3 groq-x"].p_value < 0.05


def test_cli_de_bout_en_bout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    root = tmp_path / "eval" / "dataset"
    source = tmp_path / "toutes.jsonl"
    source.write_text(dumps(questions()), encoding="utf-8")
    assert cli.main(["check", str(source)]) == 0
    assert cli.main(["split", str(source), "--root", str(root)]) == 0
    assert split_path("dev", root).exists()

    class Examples:
        def overlapping(self, _items: Any) -> list[tuple[str, str]]:
            return []

    class Built(Engine):
        examples = Examples()
        exclude_examples: tuple[str, ...] = ()

    class Database:
        @staticmethod
        def is_safe(_sql: str) -> bool:
            return True

    monkeypatch.setattr(cli.Database, "connect", staticmethod(Database))
    code = cli.main(
        ["run", "--models", "m", "--strategies", "s0", "--root", str(root), "--run-id", "essai"], build=Built
    )  # type: ignore[arg-type]
    assert code == 0
    results = tmp_path / "eval" / "results" / "essai"
    assert load_records(results)
    assert (
        cli.main(
            [
                "report",
                "--runs",
                str(results),
                "--out",
                str(tmp_path / "rapport.md"),
                "--figures",
                str(tmp_path / "fig"),
            ]
        )
        == 0
    )
    assert "Synthèse par configuration" in (tmp_path / "rapport.md").read_text(encoding="utf-8")
    assert (
        cli.main(
            ["test", "--models", "m", "--strategies", "s0", "--root", str(root), "--run-id", "t"], build=Built
        )
        == 0
    )  # type: ignore[arg-type]
    out = capsys.readouterr().out
    assert "EX souple" in out
    assert "Q000" not in out.split("Résultats dans")[-1]  # jeu de test : agrégats seulement
    assert json.loads((root / "MANIFEST.json").read_text(encoding="utf-8"))["seed"] == 20270127
