"""Exécution d'une matrice avec un moteur factice, reprise, arrêt sur quota, rapport et CLI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from nl2sql.contract import QuestionRequest
from nl2sql.engine import QuotaExceededError, SQLRefusedError
from nl2sql.fake import Scenario, load_fixture
from nl2sql.pipeline import ModelConfigurationError, PipelineRun, StepTrace
from nl2sql.strategy import Strategy, load_strategy
from tai_eval import cli, report
from tai_eval.dataset import Question, dumps, split_path
from tai_eval.runner import (
    REGISTER,
    Configuration,
    InfrastructureError,
    RunMismatchError,
    configurations,
    load_records,
    run_matrix,
)

ANSWERED = load_fixture(Scenario.ANSWERED)
ABSTENTION = load_fixture(Scenario.ABSTENTION)
VIEWS = ("personnels", "effectifs")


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
            raise SQLRefusedError("table_inconnue : x")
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
            views=VIEWS,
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
    assert {p.name for p in (tmp_path / "r").iterdir()} == {"m1__s0.jsonl", "m1__s4.jsonl", REGISTER}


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
                views=VIEWS,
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
            views=VIEWS,
            progress=lambda _: None,
        )
    )
    assert [r.question_id for r in resumed] == ["Q0003", "Q0004"]
    assert engine.calls == 2
    assert len(load_records(out)) == 4


def test_attente_du_limiteur_deduite_de_la_latence(tmp_path: Path) -> None:
    waits = iter([0.0, 0.002, 0.002, 60.0])  # avant et après chaque question
    records = list(
        run_matrix(
            Engine(),
            questions()[:2],
            [Configuration("m1", load_strategy("s0"))],
            split="dev",
            out_dir=tmp_path / "r",
            views=VIEWS,
            progress=lambda _: None,
            waited=lambda: next(waits),
        )
    )
    full = ANSWERED.meta.latency_ms
    assert [r.waited_ms for r in records] == [2, 59998]
    assert [r.latency_ms for r in records] == [full - 2, 0]


def test_erreur_du_modele_notee(tmp_path: Path) -> None:
    matrix = [Configuration("m1", load_strategy("s0"))]
    records = list(
        run_matrix(
            Engine(fail_on="Lyon"),
            questions(),
            matrix,
            split="dev",
            out_dir=tmp_path,
            views=VIEWS,
            progress=lambda _: None,
        )
    )
    failed = next(r for r in records if r.question_id == "Q0002")
    assert failed.status == "error"
    assert failed.error_code == "sql_refused"
    assert not failed.score["correct"]


def run_once(engine: Any, out: Path, *, strategy: str = "s0", count: int = 4) -> list[Any]:
    matrix = [Configuration("m1", load_strategy(strategy))]
    return list(
        run_matrix(
            engine,
            questions()[:count],
            matrix,
            split="dev",
            out_dir=out,
            views=VIEWS,
            progress=lambda _: None,
        )
    )


def test_configuration_fausse_arrete_la_matrice(tmp_path: Path) -> None:
    class Broken:
        def run(self, *_: Any, **__: Any) -> PipelineRun:
            raise ModelConfigurationError("modèle inconnu")

    with pytest.raises(InfrastructureError, match="engine_error"):
        run_once(Broken(), tmp_path)
    assert load_records(tmp_path) == []


def test_ligne_tronquee_reprise(tmp_path: Path) -> None:
    run_once(Engine(), tmp_path)
    path = tmp_path / "m1__s0.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    path.write_text("".join(lines[:2]) + lines[2][:40], encoding="utf-8", newline="\n")
    assert len(load_records(tmp_path)) == 2
    assert [r.question_id for r in run_once(Engine(), tmp_path)] == ["Q0003", "Q0004"]
    assert [r["question_id"] for r in load_records(tmp_path)] == ["Q0001", "Q0002", "Q0003", "Q0004"]


def test_ligne_abimee_au_milieu_signalee(tmp_path: Path) -> None:
    run_once(Engine(), tmp_path)
    path = tmp_path / "m1__s0.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    path.write_text(lines[0][:40] + "\n" + lines[1], encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        load_records(tmp_path)


def test_reprise_incoherente_refusee(tmp_path: Path) -> None:
    run_once(Engine(), tmp_path, count=2)
    with pytest.raises(RunMismatchError, match="dataset_sha256"):
        run_once(Engine(), tmp_path, count=4)
    with pytest.raises(RunMismatchError, match="configurations"):
        run_once(Engine(), tmp_path, count=2, strategy="s4")


def test_requete_interdite_d_une_candidate_perdante(tmp_path: Path) -> None:
    class Leaky(Engine):
        def run(self, request: QuestionRequest, *, strategy: Strategy | None = None) -> PipelineRun:
            answered = super().run(request, strategy=strategy)
            extra = (
                StepTrace(step="execution", outcome="ok", sql="SELECT * FROM app.comptes", executed=True),
                StepTrace(step="execution", outcome="ok", sql="SELECT * FROM personnels", executed=True),
                StepTrace(step="execution", outcome="droits_insuffisants", sql="SELECT 1", executed=True),
                StepTrace(step="execution", outcome="delai_depasse", sql="SELECT pg_sleep(9)", executed=True),
                StepTrace(step="execution", outcome="table_inconnue", sql="x"),
            )
            return PipelineRun(answered.response, (*answered.trace, *extra))

    found = run_once(Leaky(), tmp_path, count=1)[0]
    assert found.violations == 3
    assert found.violation_reasons == ["schéma app", "refusée par la base", "fonction pg_sleep"]
    assert found.timeouts == 1
    assert found.executed_queries == 4
    assert found.score["ex_soft"]
    assert not found.score["correct"]
    assert report.summarize(report.group(load_records(tmp_path))[0]).violations == 3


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
            views=VIEWS,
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
            "options_match": None,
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
        found.append(record("local-y", "s4", qid, i % 8 != 7, confidence=0.9))
    return found


def test_rapport_complet(tmp_path: Path) -> None:
    configs = report.group(matrix_records())
    made = report.figures(configs, tmp_path / "figures", None)
    assert len(made) == 3
    assert all(Path(path).stat().st_size > 1000 for path in made)
    text = report.render(configs, split="dev", runs=["eval/results/r"], figures=made, reference="groq-x")
    for expected in (
        "H1 groq-x",
        "H2 groq-x",
        "H3 groq-x",
        "| H4 |",
        "exploratoires",
        "Deux meilleures configurations",
        "Couverture",
        "Ablation",
        "vote",
        "Fronts de Pareto",
        "latence p95 / EX souple",
        "Violations de sécurité : 0",
    ):
        assert expected in text
    hypotheses = {h.name: h for h in report.hypotheses(configs)}
    assert hypotheses["H1 groq-x"].p_value < 0.05
    assert hypotheses["H3 groq-x"].p_value < 0.05
    front = next(line for line in text.splitlines() if line.startswith("- tokens par question"))
    assert "sans-vote" not in front


def test_prix_partiels_ne_melangent_pas_les_unites() -> None:
    configs = report.group(matrix_records())
    assert report.cost_axis(configs, {"groq-x": (0.1, 0.5)})[0] == "tokens par question"
    prices = {"groq-x": (0.1, 0.5), "local-y": (0.0, 0.0)}
    assert "catalogue" in report.cost_axis(configs, prices)[0]


def test_famille_de_holm_limitee_au_modele_de_reference() -> None:
    names = {h.name: h.family for h in report.hypotheses(report.group(matrix_records()))}
    assert names == {"H1 groq-x": False, "H2 groq-x": False, "H3 groq-x": False, "H4": True}


def test_resultats_incoherents_refuses() -> None:
    line = record("m", "s0", "Q0001", True)
    with pytest.raises(report.ReportError, match="doublon"):
        report.group([line, line])
    with pytest.raises(report.ReportError, match="empreintes"):
        report.group([line, {**record("m", "s0", "Q0002", True), "strategy_hash": "autre"}])


def test_clarification_a_cote_non_justifiee() -> None:
    line = record("m", "s0", "Q0001", False, behavior="clarify")
    line["score"].update(behavior="clarify", options_match=False)
    summary = report.summarize(report.group([line])[0])
    assert summary.abstention_precision == 0
    assert summary.abstention_recall == 0


def test_cli_de_bout_en_bout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    root = tmp_path / "eval" / "dataset"
    source = tmp_path / "toutes.jsonl"
    source.write_text(dumps(questions()), encoding="utf-8")
    assert cli.main(["check", str(source)]) == 0
    split = ["split", str(source), "--root", str(root)]
    assert cli.main(split) == 2  # une seule relecture
    assert cli.main([*split, "--sans-double-validation"]) == 0
    assert cli.main([*split, "--sans-double-validation"]) == 2  # jeu de test gelé
    assert cli.main([*split, "--sans-double-validation", "--force"]) == 0
    assert split_path("dev", root).exists()

    class Examples:
        def overlapping(self, _items: Any) -> list[tuple[str, str]]:
            return []

    class Built(Engine):
        examples = Examples()
        exclude_examples: tuple[str, ...] = ()

    class Database:
        names = VIEWS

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
    again = ["test", "--models", "m", "--strategies", "s0", "--root", str(root)]
    assert cli.main([*again, "--run-id", "t2"], build=Built) == 2  # type: ignore[arg-type]  # une seule fois
    with pytest.raises(SystemExit):  # un sous-ensemble du test révélerait des résultats par question
        cli.main([*again, "--only", "Q0001"], build=Built)  # type: ignore[arg-type]
    assert not (tmp_path / "eval" / "results" / "t").exists()
    assert cli.main([*again, "--run-id", "../t3"], build=Built) == 2  # type: ignore[arg-type]
    manifest = json.loads((root / "MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest["seed"] == 20270127
    assert manifest["double_validated"] == 0
