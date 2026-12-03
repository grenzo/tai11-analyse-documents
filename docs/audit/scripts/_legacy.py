"""Accès au prototype rangé dans legacy/ (ADR 0001).

Le prototype lit ses artefacts (base SQLite, schéma sémantique, index
d'embeddings) dans le répertoire courant et importe ses modules à plat :
on se place donc dans legacy/ avant de l'importer, et les scripts d'audit
désignent leurs propres fichiers par des chemins absolus depuis ROOT.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LEGACY = ROOT / "legacy"


def enter_legacy() -> None:
    """Rend les modules du prototype importables et se place dans legacy/."""
    os.chdir(LEGACY)
    if str(LEGACY) not in sys.path:
        sys.path.insert(0, str(LEGACY))
