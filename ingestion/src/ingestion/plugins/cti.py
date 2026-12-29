"""Plugin des fiches CTI (« Données certifiées », générées par la CTI)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pdfplumber

from ingestion.extractors import _cti
from ingestion.extractors._pages import read_pages
from ingestion.model import Cell, DocumentMeta
from ingestion.plugins import FirstPage
from ingestion.plugins._common import campaign_in_filename, campaign_in_text, identity_issues, to_cell
from ingestion.schools import identify_school
from ingestion.text import clean, fold

_ETABLISSEMENT = re.compile(r"Par la direction de\s*:\s*(.*?)\s*Académie\s*:", re.IGNORECASE | re.DOTALL)
_TITLE_ANCHOR = re.compile(r"^II\.1-D(\d+)-(1)?$")
_PAGE_FOOTER = re.compile(r"\bpage \d+/\d+\b", re.IGNORECASE)
_VALUE_COLUMN_X0 = 250.0
TITLE_METHOD = "pdfplumber_intitule_formation"


def _row_bounds(page: pdfplumber.page.Page, top: float, bottom: float) -> tuple[float, float]:
    """Bordures horizontales qui encadrent une ligne de tableau."""
    ys = sorted({round(float(e["top"]), 1) for e in page.horizontal_edges if e["x1"] - e["x0"] > 100})
    above = [y for y in ys if y <= top + 1]
    below = [y for y in ys if y >= bottom - 1]
    return (above[-1] if above else top - 30, below[0] if below else float(page.height) - 40)


def _is_title_anchor(word: dict[str, Any], words: list[dict[str, Any]]) -> re.Match[str] | None:
    """Code « II.1-Dn-1 », y compris coupé en « II.1-Dn- » + « 1 » sur la ligne suivante (n ≥ 10)."""
    match = _TITLE_ANCHOR.match(str(word["text"]))
    if match is None or match.group(2) is not None:
        return match
    continuation = any(
        w["text"] == "1"
        and abs(float(w["x0"]) - float(word["x0"])) < 10
        and 0 < float(w["top"]) - float(word["top"]) < 16
        for w in words
    )
    return match if continuation else None


def formation_title_cells(path: Path) -> list[Cell]:
    """Intitulé exact de chaque diplôme (rubrique II.1-Dn-1), relu dans le PDF.

    Le cœur d'extraction découpe cet intitulé, écrit dans une cellule fusionnée
    sur plusieurs lignes, en fragments répartis entre colonnes. On relit ici tout
    le texte de la ligne du tableau, bornée par ses bordures, et on garde la
    dernière occurrence de « Ingénieur … » : c'est l'intitulé complet (le texte
    qui précède reprend le titre de la sous-section).
    """
    cells: list[Cell] = []
    seen: set[str] = set()
    with pdfplumber.open(path) as pdf:
        for page_no, page in read_pages(pdf):
            words = page.extract_words()
            for word in words:
                match = _is_title_anchor(word, words)
                if not match or match.group(1) in seen:
                    continue
                seen.add(match.group(1))
                y0, y1 = _row_bounds(page, float(word["top"]), float(word["bottom"]))
                zone = [
                    w for w in words if y0 <= w["top"] and w["bottom"] <= y1 and w["x0"] > _VALUE_COLUMN_X0
                ]
                zone.sort(key=lambda w: (round(float(w["top"])), float(w["x0"])))
                text = _PAGE_FOOTER.sub("", " ".join(str(w["text"]) for w in zone))
                start = text.rfind("Ingénieur ")
                title = clean(text[start:] if start >= 0 else text)
                cells.append(
                    Cell(
                        page=page_no,
                        code_brut=f"II.1-D{match.group(1)}-1",
                        valeur_texte=title,
                        valeur_num=None,
                        type_valeur="text",
                        methode=TITLE_METHOD,
                        confiance=0.9 if start >= 0 else 0.5,
                        section_majeure="II",
                        titre_section="Intitulé exact du diplôme d'ingénieur",
                        colonne="Intitulé reconstitué",
                        colonne_chemin="Intitulé reconstitué",
                    )
                )
    return cells


class CTIPlugin:
    name = "cti"
    version = "cti-1.2.0"

    def detect(self, first: FirstPage) -> bool:
        text = fold(first.text)
        return "par la direction de" in text and "a la demande de la cti" in text

    def read_meta(self, first: FirstPage) -> DocumentMeta:
        match = _ETABLISSEMENT.search(first.text)
        etablissement = clean(match.group(1)) if match else ""
        ecole = identify_school(etablissement)
        campagne = campaign_in_text(first.text)
        campagne_fichier = campaign_in_filename(first.path.name)
        return DocumentMeta(
            source=self.name,
            ecole=ecole,
            campagne=campagne,
            campagne_nom_fichier=campagne_fichier,
            etablissement=etablissement,
            nb_pages=first.nb_pages,
            issues=identity_issues(
                filename=first.path.name,
                campagne=campagne,
                campagne_fichier=campagne_fichier,
                ecole=ecole,
                etablissement=etablissement,
            ),
        )

    def extract(self, path: Path) -> list[Cell]:
        return [*(to_cell(r) for r in _cti.extract_pdf(path)), *formation_title_cells(path)]
