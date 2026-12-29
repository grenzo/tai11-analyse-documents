"""Non-régression *oracle* (F10) : le portage lit exactement les mêmes cellules
que le prototype figé dans `legacy/`. Le rapport complet sur les 44 PDF est
produit par `ingestion/scripts/oracle.py` (docs/ingestion/oracle.md)."""

from __future__ import annotations

import importlib
import json
import sys
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from types import ModuleType

import pytest

from ingestion.plugins.cti import TITLE_METHOD, CTIPlugin
from ingestion.plugins.defi import DEFIPlugin

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.integration


def legacy(name: str) -> ModuleType:
    sys.path.insert(0, str(ROOT / "legacy"))
    try:
        return importlib.import_module(name)
    finally:
        sys.path.remove(str(ROOT / "legacy"))


def _key(values: dict[str, object]) -> str:
    return json.dumps(values, ensure_ascii=False, sort_keys=True)


@pytest.mark.parametrize(
    ("filename", "module", "plugin"),
    [
        ("ENSIM-cti-2025.pdf", "cti_extractor", CTIPlugin()),
        ("ENSIM-defi-2025.pdf", "defi_extractor", DEFIPlugin()),
    ],
)
def test_port_reads_the_same_cells_as_the_prototype(
    corpus: Path, filename: str, module: str, plugin: CTIPlugin | DEFIPlugin
) -> None:
    pdf = corpus / filename
    reference = Counter(_key(asdict(r)) for r in legacy(module).extract_pdf(pdf))
    ported = [c for c in plugin.extract(pdf) if c.methode != TITLE_METHOD]
    port_module = importlib.import_module(f"ingestion.extractors._{plugin.name}")
    # Corrections désactivées, le portage reproduit le prototype à l'identique.
    options = {"ruled_rows" if plugin.name == "cti" else "fixes": False}
    ours = Counter(_key(asdict(r)) for r in port_module.extract_pdf(pdf, **options))
    assert ours == reference
    # Corrections actives (celles du plugin), aucun nombre de la fiche ne disparaît.
    numbers = {(r.source_page, r.section_code, r.value_num) for r in port_module.extract_pdf(pdf, **options)}
    kept = {(c.page, c.code_brut, c.valeur_num) for c in ported}
    assert not {n for n in numbers if n[2] is not None} - kept
