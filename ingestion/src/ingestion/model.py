"""Types échangés entre les plugins d'extraction et le chargement en base."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum


class ImportRefusedError(ValueError):
    """Fichier refusé ; le message s'adresse à l'utilisateur."""


class Severity(StrEnum):
    INFO = "info"
    WARNING = "avertissement"
    ERROR = "erreur"


@dataclass(frozen=True, slots=True)
class Issue:
    """Anomalie signalée pendant l'extraction (table `raw.extraction_issues`)."""

    code: str
    message: str
    severity: Severity = Severity.WARNING
    page: int | None = None
    section_code: str = ""


@dataclass(frozen=True, slots=True)
class DocumentMeta:
    """Identité d'un document, lue dans le PDF (et non dans le nom du fichier)."""

    source: str
    ecole: str | None
    campagne: int | None
    campagne_nom_fichier: int | None
    etablissement: str
    nb_pages: int
    issues: tuple[Issue, ...] = ()


@dataclass(frozen=True, slots=True)
class Cell:
    """Une valeur lue dans un PDF, avec ses libellés (table `raw.cellules`)."""

    page: int
    code_brut: str
    valeur_texte: str
    valeur_num: float | None
    type_valeur: str
    methode: str
    confiance: float
    section_majeure: str = ""
    titre_section_majeure: str = ""
    sous_section: str = ""
    population: str = ""
    titre_section: str = ""
    titre_tableau: str = ""
    ligne_groupe: str = ""
    ligne: str = ""
    colonne_groupe: str = ""
    colonne: str = ""
    colonne_chemin: str = ""
    entetes_json: str = "[]"
    nombres_json: str = "[]"
    contexte_json: str = "{}"


@dataclass(slots=True)
class Extraction:
    """Résultat complet de l'extraction d'un document."""

    meta: DocumentMeta
    cells: list[Cell] = field(default_factory=list)
    issues: list[Issue] = field(default_factory=list)
