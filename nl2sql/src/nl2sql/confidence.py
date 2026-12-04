"""Score de confiance (F20, F25) : PROVISOIRE, non calibré.

Les poids ci-dessous sont des choix a priori, en attendant la calibration sur le jeu de
dev (phase 5 : régression isotonique ou Platt, mesurée par l'ECE). Les signaux, eux, sont
définitifs et figurent tels quels dans la réponse.

- accord des candidates (vote, S5 et S6) : 0,35 ; sans vote, valeur neutre 0,6 ;
- couverture du schema linking (S3 et suivantes) : 0,25 ; non mesurée, valeur neutre 0,6 ;
- auto-corrections : 0,20 (aucune 1 ; une 0,6 ; deux 0,3) ;
- résultat non vide : 0,20 (vide 0,4) ;
- chaque hypothèse retire 10 % du score (au plus trois).
"""

from __future__ import annotations

from nl2sql.contract import Confidence, ConfidenceLevel, ConfidenceSignals

NEUTRAL = 0.6
HIGH = 0.8  # sans vote ni linking mesuré (S0 à S2), le score plafonne à 0,76 : jamais « élevée »
MEDIUM = 0.5
_CORRECTION = {0: 1.0, 1: 0.6}
PROVISIONAL_NOTE = "Score provisoire : sa calibration sur le jeu de développement est à venir."


def level_of(score: float) -> ConfidenceLevel:
    if score >= HIGH:
        return ConfidenceLevel.ELEVEE
    return ConfidenceLevel.MOYENNE if score >= MEDIUM else ConfidenceLevel.FAIBLE


def _reasons(signals: ConfidenceSignals, linking_measured: bool, assumptions: int) -> list[str]:
    reasons = []
    total, agreeing = signals.candidates_total, signals.candidates_agreeing
    if total > 1:
        reasons.append(f"{agreeing} requêtes candidates sur {total} donnent le même résultat.")
    else:
        reasons.append("Une seule requête générée : pas de vote entre candidates.")
    if linking_measured:
        if signals.linking_coverage >= 1:
            reasons.append("Toutes les notions de la question ont été rattachées au schéma.")
        else:
            share = round(signals.linking_coverage * 100)
            reasons.append(f"{share} % des notions de la question ont été rattachées au schéma.")
    corrections = signals.self_corrections
    if corrections == 0:
        reasons.append("Aucune auto-correction n'a été nécessaire.")
    else:
        reasons.append(f"La requête a dû être corrigée {corrections} fois avant de s'exécuter.")
    if signals.empty_result:
        reasons.append("La requête ne renvoie aucune ligne.")
    if assumptions:
        reasons.append(f"Hypothèses faites pour lever des imprécisions de la question : {assumptions}.")
    reasons.append(PROVISIONAL_NOTE)
    return reasons


def assess(signals: ConfidenceSignals, *, linking_measured: bool, assumptions: int) -> Confidence:
    total = signals.candidates_total
    agreement = signals.candidates_agreeing / total if total > 1 else NEUTRAL
    coverage = signals.linking_coverage if linking_measured else NEUTRAL
    correction = _CORRECTION.get(signals.self_corrections, 0.3)
    emptiness = 0.4 if signals.empty_result else 1.0
    score = 0.35 * agreement + 0.25 * coverage + 0.2 * correction + 0.2 * emptiness
    score *= 1 - 0.1 * min(assumptions, 3)
    score = round(min(max(score, 0.0), 1.0), 2)
    return Confidence(
        score=score,
        level=level_of(score),
        signals=signals,
        reasons=_reasons(signals, linking_measured, assumptions),
    )
