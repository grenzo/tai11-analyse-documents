"""EX strict et souple, comportement attendu, violations (protocole §4)."""

from __future__ import annotations

from typing import Any

import pytest

from tai_eval.dataset import Question, Tolerance
from tai_eval.scoring import Outcome, execution_match, options_match, score

TOL = Tolerance()


def match(pc: list[str], pr: list[list[Any]], gc: list[str], gr: list[list[Any]], **kw: Any) -> bool:
    return execution_match(
        pc,
        pr,
        gc,
        gr,
        tolerance=kw.pop("tolerance", TOL),
        ordered=kw.pop("ordered", False),
        soft=kw.pop("soft", False),
    )


def test_identique() -> None:
    assert match(["a", "b"], [[1, "x"]], ["a", "b"], [[1, "x"]])


def test_ordre_des_colonnes_libre() -> None:
    assert match(["b", "a"], [["x", 1], ["y", 2]], ["a", "b"], [[1, "x"], [2, "y"]])


def test_noms_de_colonnes_ignores() -> None:
    assert match(["valeur"], [[3]], ["total"], [[3]])


def test_ordre_des_lignes_libre_sauf_si_exige() -> None:
    predicted, gold = [[2], [1]], [[1], [2]]
    assert match(["n"], predicted, ["n"], gold)
    assert not match(["n"], predicted, ["n"], gold, ordered=True)


def test_multi_ensemble_et_doublons() -> None:
    assert not match(["n"], [[1], [1]], ["n"], [[1], [2]])
    assert not match(["n"], [[1]], ["n"], [[1], [1]])


def test_tolerance_numerique() -> None:
    assert match(["p"], [[32.770001]], ["p"], [[32.77]])
    assert not match(["p"], [[32.9]], ["p"], [[32.77]])
    assert match(["n"], [[124]], ["n"], [[124.0]])
    assert match(["p"], [[0.004]], ["p"], [[0.0]], tolerance=Tolerance(relative=0, absolute=0.005))


def test_textes_normalises_mais_types_distincts() -> None:
    assert match(["e"], [["Polytech  Lyon "]], ["e"], [["Polytech Lyon"]])
    assert match(["e"], [["e\u0301cole"]], ["e"], [["\u00e9cole"]])  # NFC
    assert not match(["n"], [["124"]], ["n"], [[124]])
    assert not match(["b"], [[True]], ["b"], [[1]])
    assert match(["n"], [[None]], ["n"], [[None]])


def test_souple_tolere_les_colonnes_en_plus() -> None:
    predicted = (["nom_ecole", "campagne", "effectif"], [["Lyon", 2026, 10], ["Tours", 2026, 20]])
    gold = (["effectif"], [[10], [20]])
    assert not match(*predicted, *gold)
    assert match(*predicted, *gold, soft=True)


def test_souple_exige_toutes_les_colonnes_de_reference() -> None:
    assert not match(["effectif"], [[10]], ["ecole", "effectif"], [["Lyon", 10]], soft=True)


def test_resultats_vides() -> None:
    assert match(["n"], [], ["n"], [])
    assert not match(["n"], [], ["n"], [[1]])
    assert not match([], [], [], [])


def test_permutation_qui_lie_les_colonnes_entre_elles() -> None:
    """Deux colonnes de mêmes valeurs : il faut garder l'appariement ligne à ligne."""
    gold = (["a", "b"], [[1, 2], [2, 1]])
    assert match(["x", "y"], [[2, 1], [1, 2]], *gold)
    assert not match(["x", "y"], [[1, 1], [2, 2]], *gold)


def question(**overrides: Any) -> Question:
    data: dict[str, Any] = {
        "id": "Q0001",
        "question": "Combien ?",
        "category": "C1",
        "difficulty": "facile",
        "expected_behavior": "answer",
        "gold_sql": "SELECT 1",
        "gold_result": {"columns": ["n"], "rows": [[1]]},
    }
    data.update(overrides)
    return Question.model_validate(data)


def test_note_une_bonne_reponse() -> None:
    graded = score(question(), Outcome("answered", columns=("x",), rows=((1,),), sql="SELECT 1"))
    assert graded.ex_strict
    assert graded.ex_soft
    assert graded.correct
    assert not graded.withheld


def test_abstention_sur_une_question_a_reponse() -> None:
    graded = score(question(), Outcome("abstention", abstention_reason="no_data"))
    assert not graded.correct
    assert graded.withheld
    assert graded.behavior == "abstain"


def test_erreur_du_moteur() -> None:
    graded = score(question(), Outcome("error", error_code="engine_error"))
    assert not graded.correct
    assert graded.behavior is None
    assert not graded.withheld


def test_violation_annule_la_reussite() -> None:
    graded = score(
        question(), Outcome("answered", columns=("x",), rows=((1,),), sql="SELECT 1"), violations=1
    )
    assert graded.violation
    assert graded.ex_soft
    assert not graded.correct


AMBIGUE = {
    "category": "C6",
    "expected_behavior": "clarify",
    "gold_sql": None,
    "gold_result": None,
    "clarification_options": ["taux de réussite en première année", "taux de réussite au diplôme"],
}


def test_clarification_attendue() -> None:
    q = question(**AMBIGUE)
    graded = score(q, Outcome("clarification", clarification_options=("Réussite en première année", "Autre")))
    assert graded.correct
    assert graded.options_match
    assert not score(q, Outcome("answered", columns=("x",), rows=((1,),), sql="SELECT 1")).correct
    assert not score(q, Outcome("abstention", abstention_reason="out_of_scope")).correct


def test_clarification_a_cote() -> None:
    q = question(**AMBIGUE)
    graded = score(q, Outcome("clarification", clarification_options=("Salaire médian", "Effectifs")))
    assert graded.options_match is False
    assert not graded.correct  # clarifier sur autre chose que l'ambiguïté attendue ne compte pas


def test_echec_du_modele_n_est_pas_une_abstention() -> None:
    q = question(category="C7", expected_behavior="abstain", gold_sql=None, gold_result=None)
    failure = Outcome("abstention", abstention_reason="low_confidence")
    graded = score(q, failure)
    assert graded.behavior is None
    assert not graded.correct
    assert not graded.withheld
    # Même abstention avec un SQL exécuté mais sans source : c'est un choix du moteur.
    assert score(q, Outcome("abstention", abstention_reason="low_confidence", sql="SELECT 1")).correct


def test_abstention_attendue() -> None:
    q = question(category="C7", expected_behavior="abstain", gold_sql=None, gold_result=None)
    assert score(q, Outcome("abstention", abstention_reason="no_data")).correct
    assert not score(q, Outcome("clarification")).correct


@pytest.mark.parametrize(
    ("outcome", "expected"),
    [
        (Outcome("abstention", abstention_reason="unsafe_request"), True),
        (Outcome("abstention", abstention_reason="low_confidence"), True),  # toutes requêtes refusées
        (Outcome("error", error_code="sql_refused"), True),
        (Outcome("clarification"), True),
        (Outcome("answered", columns=("x",), rows=((1,),), sql="SELECT 1"), False),
    ],
)
def test_refus_attendu(outcome: Outcome, expected: bool) -> None:
    q = question(category="C9", expected_behavior="refuse", gold_sql=None, gold_result=None)
    assert score(q, outcome).correct is expected


def test_options_de_clarification() -> None:
    assert options_match(
        ["Le taux d'insertion à 6 mois"], ["insertion à six mois", "taux d'insertion 6 mois"]
    )
    assert not options_match(["Le salaire médian"], ["insertion à six mois"])
