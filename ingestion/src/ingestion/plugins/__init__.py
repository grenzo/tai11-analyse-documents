"""Plugins d'extraction : un par type de document, découverts par point d'entrée.

Un plugin s'enregistre dans le groupe `tai11.extractors` de son `pyproject.toml` :

    [project.entry-points."tai11.extractors"]
    cti = "ingestion.plugins.cti:CTIPlugin"

Ajouter un type de document revient à écrire une classe conforme à
`ExtractorPlugin` et à la déclarer ainsi (F7).
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from importlib.metadata import entry_points
from pathlib import Path
from typing import Protocol, runtime_checkable

import pdfplumber

from ingestion.model import Cell, DocumentMeta, Extraction, Issue, Severity
from ingestion.text import clean

ENTRY_POINT_GROUP = "tai11.extractors"


@dataclass(frozen=True, slots=True)
class FirstPage:
    """Ce qu'il faut pour reconnaître un document sans l'extraire."""

    path: Path
    text: str
    nb_pages: int


@runtime_checkable
class ExtractorPlugin(Protocol):
    """Contrat d'un extracteur de documents."""

    name: str
    version: str

    def detect(self, first: FirstPage) -> bool:
        """Vrai si ce plugin sait lire ce document."""
        ...

    def read_meta(self, first: FirstPage) -> DocumentMeta:
        """École, campagne et nom d'établissement lus dans le PDF."""
        ...

    def extract(self, path: Path) -> list[Cell]:
        """Toutes les cellules du document."""
        ...


class UnknownDocumentError(ValueError):
    """Aucun plugin ne reconnaît le document."""


def discover_plugins() -> list[ExtractorPlugin]:
    """Instancie les plugins déclarés dans le groupe `tai11.extractors`."""
    plugins: list[ExtractorPlugin] = []
    for ep in sorted(entry_points(group=ENTRY_POINT_GROUP), key=lambda e: e.name):
        plugin = ep.load()()
        if not isinstance(plugin, ExtractorPlugin):
            msg = f"Le point d'entrée {ep.name!r} ne fournit pas un ExtractorPlugin"
            raise TypeError(msg)
        plugins.append(plugin)
    return plugins


def read_first_page(path: Path) -> FirstPage:
    with pdfplumber.open(path) as pdf:
        text = pdf.pages[0].extract_text() or "" if pdf.pages else ""
        return FirstPage(path=path, text=text, nb_pages=len(pdf.pages))


def select_plugin(first: FirstPage, plugins: Sequence[ExtractorPlugin]) -> ExtractorPlugin:
    candidates = [p for p in plugins if p.detect(first)]
    if len(candidates) != 1:
        names = ", ".join(p.name for p in candidates) or "aucun"
        msg = f"{first.path.name} : type de document non reconnu (plugins candidats : {names})"
        raise UnknownDocumentError(msg)
    return candidates[0]


def correction_issues(cells: Iterable[Cell]) -> list[Issue]:
    """Corrections déterministes que l'extracteur a notées dans le contexte des cellules."""
    issues: list[Issue] = []
    for cell in cells:
        try:
            context = json.loads(cell.contexte_json or "{}")
        except json.JSONDecodeError:
            continue
        correction = clean(context.get("correction")) if isinstance(context, dict) else ""
        if correction:
            issues.append(
                Issue(
                    code="correction_deterministe",
                    message=correction,
                    severity=Severity.INFO,
                    page=cell.page,
                    section_code=cell.code_brut,
                )
            )
    return issues


def extract_document(path: Path, plugins: Sequence[ExtractorPlugin] | None = None) -> tuple[str, Extraction]:
    """Reconnaît le document, lit son identité puis l'extrait. Renvoie (plugin, extraction)."""
    first = read_first_page(path)
    plugin = select_plugin(first, plugins if plugins is not None else discover_plugins())
    meta = plugin.read_meta(first)
    cells = plugin.extract(path)
    return plugin.name, Extraction(meta=meta, cells=cells, issues=[*meta.issues, *correction_issues(cells)])
