"""Plugin des fiches DEFI (« Données des écoles françaises d'ingénieurs », CDEFI-CGE-CTI)."""

from __future__ import annotations

from pathlib import Path

from ingestion.extractors import _defi
from ingestion.model import Cell, DocumentMeta
from ingestion.plugins import FirstPage
from ingestion.plugins._common import campaign_in_filename, campaign_in_text, identity_issues, to_cell
from ingestion.schools import identify_school
from ingestion.text import clean, fold

_HEADER = "conference des directeurs"
_FOOTER = "donnees des ecoles francaises d'ingenieurs"


class DEFIPlugin:
    name = "defi"
    version = "defi-1.0.0"

    def detect(self, first: FirstPage) -> bool:
        return _FOOTER in fold(first.text)

    def read_meta(self, first: FirstPage) -> DocumentMeta:
        lines = [clean(line) for line in first.text.splitlines() if clean(line)]
        start = next((i + 1 for i, line in enumerate(lines) if fold(line).startswith(_HEADER)), 0)
        end = next((i for i, line in enumerate(lines) if _FOOTER in fold(line)), len(lines))
        # Le nom d'établissement (parfois sur deux lignes) est suivi de la ville.
        block = lines[start:end]
        etablissement = " ".join(block[:-1]) if len(block) > 1 else " ".join(block)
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
        return [to_cell(r) for r in _defi.extract_pdf(path)]
