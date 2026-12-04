"""Référentiel des écoles et identification d'une école à partir du PDF."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from functools import cache
from importlib import resources

from ingestion.text import fold


@dataclass(frozen=True, slots=True)
class School:
    code: str
    nom: str
    nom_officiel: str
    ville: str
    academie: str
    reseau_polytech: bool
    motifs: tuple[str, ...]


@cache
def load_schools() -> tuple[School, ...]:
    """Écoles connues (`ingestion/data/ecoles.csv`)."""
    text = resources.files("ingestion.data").joinpath("ecoles.csv").read_text(encoding="utf-8")
    return tuple(
        School(
            code=row["code"],
            nom=row["nom"],
            nom_officiel=row["nom_officiel"],
            ville=row["ville"],
            academie=row["academie"],
            reseau_polytech=row["reseau_polytech"] == "true",
            motifs=tuple(fold(m) for m in row["motifs"].split("|")),
        )
        for row in csv.DictReader(text.splitlines())
    )


def identify_school(etablissement: str) -> str | None:
    """Code de l'école dont un motif apparaît dans le nom d'établissement.

    Renvoie None si aucune école ou plusieurs écoles correspondent : on ne
    rattache jamais un document au hasard.
    """
    folded = fold(etablissement)
    matches = {s.code for s in load_schools() if any(m in folded for m in s.motifs)}
    return matches.pop() if len(matches) == 1 else None
