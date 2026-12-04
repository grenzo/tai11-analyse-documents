"""Exemples few-shot : magasin livré, sélection par proximité, exclusions du banc."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from vues_analytics import ANALYTICS_VIEWS

from nl2sql.fewshot import ExampleError, ExampleStore, normalize
from nl2sql.validator import validate_sql

ROOT = Path(__file__).resolve().parents[2]
STORE = ExampleStore.load()


def test_exemples_livres_valides_et_identifiants_uniques() -> None:
    assert len(STORE.examples) >= 20
    assert len({example.id for example in STORE.examples}) == len(STORE.examples)
    for example in STORE.examples:
        validate_sql(example.sql, ANALYTICS_VIEWS)


def test_aucun_recouvrement_avec_les_questions_de_reference() -> None:
    baseline = json.loads((ROOT / "docs" / "audit" / "baseline_questions.json").read_text(encoding="utf-8"))
    reference = {normalize(question["question"]) for question in baseline["questions"]}
    assert not reference & {normalize(example.question) for example in STORE.examples}


def test_selection_par_proximite_deterministe() -> None:
    question = "Quel est le salaire brut médian des diplômés en informatique de Polytech Nice en 2026 ?"
    chosen = STORE.select(question, 3)
    assert len(chosen) == 3
    assert {"E02", "E16"} <= {example.id for example in chosen}
    assert STORE.select(question, 3) == chosen
    assert STORE.select(question, 0) == []


def test_question_posee_et_exclusions_ecartees() -> None:
    first, second = STORE.examples[0], STORE.examples[1]
    chosen = STORE.select(first.question.upper(), 30, exclude=[second.question])
    assert first not in chosen
    assert second not in chosen
    assert len(chosen) == len(STORE.examples) - 2


def test_exemples_supplementaires_par_variable(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    extra = tmp_path / "exemples.jsonl"
    extra.write_text(
        '{"id": "X1", "question": "Question en plus ?", "sql": "SELECT 1"}\n\n', encoding="utf-8"
    )
    monkeypatch.setenv("NL2SQL_EXAMPLES", str(extra))
    store = ExampleStore.load()
    assert store.examples[-1].id == "X1"
    assert len(store.examples) == len(STORE.examples) + 1


def test_fichier_invalide_refuse(tmp_path: Path) -> None:
    broken = tmp_path / "casse.jsonl"
    broken.write_text('{"id": "X1", "question": "?"}\n', encoding="utf-8")
    with pytest.raises(ExampleError, match="ligne 1"):
        ExampleStore.load(broken)


def test_normalisation_sans_accents_ni_casse() -> None:
    assert normalize("  Écoles   d'INGÉNIEURS ") == "ecoles d'ingenieurs"
