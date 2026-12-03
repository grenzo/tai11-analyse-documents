"""Petites fonctions de normalisation de texte partagées par l'ingestion."""

from __future__ import annotations

import re
import unicodedata

_SPACES = re.compile(r"\s+")


def clean(value: object) -> str:
    """Texte sur une ligne, espaces réduits, sans espaces de début ni de fin."""
    if value is None:
        return ""
    return _SPACES.sub(" ", str(value).replace("\u00a0", " ")).strip()


def fold(value: object) -> str:
    """Forme de comparaison : minuscules, sans accents, espaces réduits."""
    decomposed = unicodedata.normalize("NFKD", clean(value))
    return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()
