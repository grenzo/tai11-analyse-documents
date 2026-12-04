"""Règles déterministes : code normalisé, formation, voie et sexe tirés des libellés.

Ces règles transforment une cellule brute (`raw.cellules`) en coordonnées de fait
(`core.fait_valeur`). Elles sont volontairement simples et testées une à une
(`test_normalize.py`) ; ce qu'elles ne reconnaissent pas reste dans les libellés
résiduels `ligne` et `colonne`, sans perte.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from ingestion.text import clean, fold

_DIPLOMA_INDEX = re.compile(r"([.\-])D(\d+)(?=$|[.\-])")
PATH_SEPARATOR = " > "

# Codes produits par le cœur d'extraction quand une rubrique est mal découpée :
# ils désignent en réalité la rubrique de droite.
CODE_ALIASES = {
    "II.1-D*-Exigence": "II.1-D*-8.a",
    "II.1-D*-anglais": "II.1-D*-8.a",
}


def normalize_code(code: str) -> str:
    """Retire l'indice de diplôme propre à l'école : `II.1-D6-7-1` → `II.1-D*-7-1`."""
    normalized = _DIPLOMA_INDEX.sub(r"\1D*", clean(code))
    return CODE_ALIASES.get(normalized, normalized)


def diploma_index(code: str) -> str | None:
    """Indice de diplôme d'un code brut (`II.1-D6-7-1` → `D6`), ou None."""
    match = _DIPLOMA_INDEX.search(clean(code))
    return f"D{match.group(2)}" if match else None


# --- Voie et sexe --------------------------------------------------------------

_VOIES: tuple[tuple[str, str], ...] = (
    # (forme repliée exacte d'un segment de libellé, code de voie) ; l'ordre compte.
    ("fisa + fisea", "FISA+FISEA"),
    ("fise", "FISE"),
    ("fisa", "FISA"),
    ("fisea", "FISEA"),
    ("fc", "FC"),
    ("formation initiale sous statut d'etudiant", "FISE"),
    ("formation initiale sous statut d'apprenti", "FISA"),
    ("formation continue", "FC"),
    ("statut etudiant (fise)", "FISE"),
    ("statut apprenti (fisa)", "FISA"),
)
VOIE_CODES = frozenset(code for _, code in _VOIES)

_SEXES = {"h": "H", "homme": "H", "hommes": "H", "f": "F", "femme": "F", "femmes": "F"}
_TOTAL = "total"
_GENERIC = {"", "valeur", "nb.", "nb"}


def voie_of(label: str) -> str | None:
    folded = fold(label)
    return next((code for form, code in _VOIES if folded == form), None)


def sexe_of(label: str, *, total_means_sex: bool) -> str | None:
    folded = fold(label)
    if folded in _SEXES:
        return _SEXES[folded]
    if folded == _TOTAL and total_means_sex:
        return "T"
    return None


def has_sex_axis(labels: Iterable[str]) -> bool:
    """Vrai si un axe du tableau ventile par sexe (au moins « Hommes » ou « Femmes »)."""
    return any(fold(label) in _SEXES for label in labels)


@dataclass(frozen=True, slots=True)
class Coordinates:
    voie: str | None
    sexe: str | None
    ligne: str
    colonne: str


def split_path(path: str) -> list[str]:
    return [clean(part) for part in path.split(PATH_SEPARATOR) if clean(part)]


def coordinates(
    row_parts: Sequence[str],
    column_parts: Sequence[str],
    *,
    rows_by_sex: bool,
    columns_by_sex: bool,
) -> Coordinates:
    """Sépare voie et sexe des libellés de ligne et de colonne d'une cellule.

    `rows_by_sex` / `columns_by_sex` indiquent si l'axe correspondant du tableau
    ventile par sexe : c'est seulement alors que « Total » veut dire « tous sexes ».
    En cas de plusieurs mentions, la plus spécifique (la dernière) l'emporte.
    """
    voie: str | None = None
    sexe: str | None = None
    residual_rows: list[str] = []
    residual_cols: list[str] = []
    for parts, by_sex, residual in (
        (row_parts, rows_by_sex, residual_rows),
        (column_parts, columns_by_sex, residual_cols),
    ):
        for part in parts:
            found_voie = voie_of(part)
            if found_voie is not None:
                voie = found_voie
                continue
            found_sexe = sexe_of(part, total_means_sex=by_sex)
            if found_sexe is not None:
                sexe = found_sexe
                continue
            if fold(part) not in _GENERIC:
                residual.append(part)
    return Coordinates(
        voie=voie,
        sexe=sexe,
        ligne=PATH_SEPARATOR.join(residual_rows),
        colonne=PATH_SEPARATOR.join(residual_cols),
    )


# --- Formations ----------------------------------------------------------------

_SPECIALITE = re.compile(r"sp[ée]cialit[ée]\s*:?\s*(.+)$", re.IGNORECASE)
_SPECIALISE = re.compile(r"sp[ée]cialis[ée]e?\s+en\s+([^,]+)", re.IGNORECASE)
_FORMER_NAME = re.compile(r"\((?:ancien|anciennement)[^)]*\)?", re.IGNORECASE)
_BROKEN_HYPHEN = re.compile(r"(\w)- (\w)")


def specialty(title: str) -> str:
    """Spécialité d'un intitulé de diplôme (« …, spécialité génie civil » → « génie civil »).

    Sans mention de spécialité, renvoie l'intitulé complet nettoyé.
    """
    text = _BROKEN_HYPHEN.sub(r"\1-\2", clean(title))
    match = _SPECIALITE.search(text) or _SPECIALISE.search(text)
    result = match.group(1) if match else text
    result = clean(_FORMER_NAME.sub("", result)).rstrip(" ,.;")
    return result[:1].upper() + result[1:] if result else result


def formation_key(title: str) -> str:
    """Clé de rapprochement d'une formation d'une campagne à l'autre."""
    return re.sub(r"[^a-z0-9]+", " ", fold(specialty(title))).strip()
