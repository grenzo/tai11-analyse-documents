"""Score de confiance provisoire : niveaux, signaux neutres, raisons lisibles."""

from __future__ import annotations

from nl2sql.confidence import PROVISIONAL_NOTE, assess, level_of
from nl2sql.contract import ConfidenceLevel, ConfidenceSignals


def signals(
    total: int = 1, agreeing: int = 1, corrections: int = 0, coverage: float = 1.0, empty: bool = False
):  # type: ignore[no-untyped-def]
    return ConfidenceSignals(
        candidates_total=total,
        candidates_agreeing=agreeing,
        self_corrections=corrections,
        linking_coverage=coverage,
        empty_result=empty,
    )


def test_niveaux() -> None:
    assert level_of(0.8) is ConfidenceLevel.ELEVEE
    assert level_of(0.79) is ConfidenceLevel.MOYENNE
    assert level_of(0.5) is ConfidenceLevel.MOYENNE
    assert level_of(0.49) is ConfidenceLevel.FAIBLE


def test_unanimite_et_couverture_complete_donnent_une_confiance_elevee() -> None:
    confidence = assess(signals(5, 5), linking_measured=True, assumptions=0)
    assert confidence.score == 1.0
    assert confidence.level is ConfidenceLevel.ELEVEE
    assert confidence.reasons[:3] == [
        "5 requêtes candidates sur 5 donnent le même résultat.",
        "Toutes les notions de la question ont été rattachées au schéma.",
        "Aucune auto-correction n'a été nécessaire.",
    ]
    assert confidence.reasons[-1] == PROVISIONAL_NOTE


def test_sans_vote_ni_linking_les_signaux_sont_neutres() -> None:
    confidence = assess(signals(), linking_measured=False, assumptions=0)
    assert confidence.score == 0.76  # 0,35 × 0,6 + 0,25 × 0,6 + 0,2 + 0,2
    assert "Une seule requête générée : pas de vote entre candidates." in confidence.reasons
    assert not any("notions" in reason for reason in confidence.reasons)


def test_signaux_defavorables() -> None:
    confidence = assess(
        signals(5, 2, corrections=2, coverage=0.5, empty=True), linking_measured=True, assumptions=4
    )
    assert confidence.level is ConfidenceLevel.FAIBLE
    assert "50 % des notions de la question ont été rattachées au schéma." in confidence.reasons
    assert "La requête a dû être corrigée 2 fois avant de s'exécuter." in confidence.reasons
    assert "La requête ne renvoie aucune ligne." in confidence.reasons
    assert any("Hypothèses" in reason for reason in confidence.reasons)
    assert assess(signals(corrections=1), linking_measured=False, assumptions=0).score == 0.68
