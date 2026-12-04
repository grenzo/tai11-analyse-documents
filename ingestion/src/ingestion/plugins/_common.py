"""Outils partagés par les plugins CTI et DEFI."""

from __future__ import annotations

import re
from typing import Any

from ingestion.model import Cell, Issue, Severity
from ingestion.text import clean

_CAMPAIGN = re.compile(r"\bcampagne\s*:?\s*(20\d{2})\b", re.IGNORECASE)
_YEAR = re.compile(r"(20\d{2})")


def campaign_in_text(text: str) -> int | None:
    match = _CAMPAIGN.search(text)
    return int(match.group(1)) if match else None


def campaign_in_filename(name: str) -> int | None:
    match = _YEAR.search(name)
    return int(match.group(1)) if match else None


def identity_issues(
    *,
    filename: str,
    campagne: int | None,
    campagne_fichier: int | None,
    ecole: str | None,
    etablissement: str,
) -> tuple[Issue, ...]:
    issues: list[Issue] = []
    if campagne is None:
        issues.append(
            Issue("campagne_introuvable", "Campagne absente de la première page", Severity.ERROR, 1)
        )
    elif campagne_fichier is not None and campagne_fichier != campagne:
        issues.append(
            Issue(
                "campagne_nom_fichier",
                f"Le nom du fichier ({filename}) indique {campagne_fichier}, la fiche indique la campagne "
                f"{campagne} : c'est la campagne de la fiche qui est retenue",
                Severity.WARNING,
                1,
            )
        )
    if ecole is None:
        issues.append(
            Issue("ecole_inconnue", f"École non reconnue : « {clean(etablissement)} »", Severity.ERROR, 1)
        )
    return tuple(issues)


def to_cell(record: Any) -> Cell:
    """Convertit un `Record` des cœurs d'extraction portés en `Cell`."""
    return Cell(
        page=record.source_page,
        code_brut=record.section_code,
        valeur_texte=record.value_text,
        valeur_num=record.value_num,
        type_valeur=record.value_type,
        methode=record.extraction_method,
        confiance=record.confidence,
        section_majeure=record.major_section_code,
        titre_section_majeure=record.major_section_title,
        sous_section=record.subsection_title,
        population=getattr(record, "population_context", ""),
        titre_section=record.section_title,
        titre_tableau=record.table_title,
        ligne_groupe=record.row_group,
        ligne=record.row_name,
        colonne_groupe=record.column_group,
        colonne=record.column_name,
        colonne_chemin=record.column_path,
        entetes_json=record.column_headers_json,
        nombres_json=getattr(record, "numbers_json", "[]"),
        contexte_json=record.raw_context or "{}",
    )
