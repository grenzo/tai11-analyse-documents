"""Format du jeu de questions, découpage stratifié et références (protocole §2)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from tai_eval.dataset import DatasetError, Question, dumps, load, parse_lines, split_path
from tai_eval.gold import GoldError, with_gold
from tai_eval.split import stratified_sample, stratified_split, write_split


def raw(number: int, category: str = "C1", difficulty: str = "facile", **extra: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "id": f"Q{number:04d}",
        "question": f"Question numéro {number} ?",
        "category": category,
        "difficulty": difficulty,
        "expected_behavior": {"C6": "clarify", "C7": "abstain", "C9": "refuse"}.get(category, "answer"),
    }
    if data["expected_behavior"] == "answer":
        data["gold_sql"] = f"SELECT {number}"
    if category == "C6":
        data["clarification_options"] = ["a", "b"]
    data.update(extra)
    return data


def corpus(size: int) -> list[Question]:
    categories = [f"C{n}" for n in range(1, 10)]
    return [
        Question.model_validate(raw(i, categories[i % 9], ["facile", "moyenne", "difficile"][i % 3]))
        for i in range(1, size + 1)
    ]


def test_aller_retour_jsonl(tmp_path: Path) -> None:
    questions = corpus(12)
    path = tmp_path / "q.jsonl"
    path.write_text(dumps(questions), encoding="utf-8")
    assert load(path) == questions


@pytest.mark.parametrize(
    ("data", "message"),
    [
        (raw(1, "C6", expected_behavior="answer"), "attend"),
        (raw(1, "C1", gold_sql=None), "gold_sql"),
        (raw(1, "C6", clarification_options=None), "interprétations"),
        (raw(1, id="X1"), "pattern"),
        (raw(1, inconnu=True), "Extra"),
    ],
)
def test_incoherences_refusees(data: dict[str, Any], message: str) -> None:
    with pytest.raises(DatasetError, match=message):
        parse_lines([json.dumps(data)])


def test_doublons_refuses() -> None:
    lines = [json.dumps(raw(1)), json.dumps(raw(2, question="Question numéro 1 ?"))]
    with pytest.raises(DatasetError, match="double"):
        parse_lines(lines)


def test_decoupage_stratifie_et_reproductible() -> None:
    questions = corpus(200)
    dev, test = stratified_split(questions)
    assert (dev, test) == stratified_split(questions)
    assert len(dev) + len(test) == 200
    assert {q.id for q in dev}.isdisjoint({q.id for q in test})
    assert 0.55 < len(dev) / 200 < 0.65
    for category in {q.category for q in questions}:
        total = sum(1 for q in questions if q.category == category)
        in_dev = sum(1 for q in dev if q.category == category)
        assert abs(in_dev - 0.6 * total) <= 2
    assert stratified_split(questions, seed=1) != (dev, test)


def test_petite_strate_coupee_des_deux_cotes() -> None:
    questions = [Question.model_validate(raw(i)) for i in (1, 2)]
    dev, test = stratified_split(questions)
    assert len(dev) == 1
    assert len(test) == 1


def test_echantillon_stratifie() -> None:
    questions = corpus(90)
    sample = stratified_sample(questions, 60)
    assert len(sample) == 60
    assert sample == stratified_sample(questions, 60)
    assert {q.category for q in sample} == {q.category for q in questions}
    assert stratified_sample(questions, 500) == questions


def test_ecriture_du_decoupage(tmp_path: Path) -> None:
    manifest = write_split(corpus(40), root=tmp_path)
    assert split_path("dev", tmp_path).exists()
    assert split_path("test", tmp_path).exists()
    recorded = json.loads((tmp_path / "MANIFEST.json").read_text(encoding="utf-8"))
    assert recorded["sha256"] == manifest["sha256"]
    assert recorded["seed"] == 20270127
    with pytest.raises(DatasetError):
        split_path("autre", tmp_path)


def test_resultats_de_reference() -> None:
    questions = [
        Question.model_validate(raw(1)),
        Question.model_validate(raw(2, "C7")),
        Question.model_validate(raw(3)),
    ]

    def run(sql: str) -> tuple[list[str], list[list[Any]]]:
        return (["n"], [] if sql.endswith("3") else [[1]])

    completed, warnings = with_gold(questions, run)
    assert completed[0].gold_result is not None
    assert completed[0].gold_result.rows == [[1]]
    assert completed[1].gold_result is None
    assert warnings == ["Q0003 : résultat de référence vide"]

    def broken(_sql: str) -> tuple[list[str], list[list[Any]]]:
        raise RuntimeError("colonne inconnue")

    with pytest.raises(GoldError, match="Q0001"):
        with_gold(questions, broken)
