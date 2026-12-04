"""Corrections apportées au cœur d'extraction porté du prototype.

Chaque correction est un écart voulu par rapport à l'oracle (docs/ingestion/oracle.md).
"""

from __future__ import annotations

from itertools import pairwise
from types import SimpleNamespace
from typing import Any

import pytest

from ingestion.extractors._cti import Anchor, horizontal_rule_ys, merge_ruled_rows, ruled_region


def _page(edges: list[dict[str, Any]]) -> Any:
    """Page réduite à ses filets : seul attribut lu par les fonctions testées."""
    return SimpleNamespace(edges=edges)


def _rule(top: float, *cuts: float) -> list[dict[str, Any]]:
    """Filet horizontal découpé cellule par cellule, comme dans les fiches CTI."""
    return [{"orientation": "h", "top": top, "x0": a, "x1": b} for a, b in pairwise(cuts)]


# Page 11 de Marseille CTI 2026 : la rubrique II.1-D6-7-1 est bornée par deux filets
# qui traversent la colonne des codes (x de 15 à 56) ; le filet à y = 66 sépare deux
# lignes de la rubrique et ne commence qu'à x = 56.
PAGE = _page(
    _rule(33.0, 15, 56, 259, 392, 525, 591)
    + _rule(66.0, 56, 259, 392, 525, 591)
    + _rule(111.0, 15, 56, 259, 392, 525, 591)
)
ANCHOR = Anchor("II.1-D6-7-1", top=62.0, bottom=83.0, center=72.3, line_indices=(0, 1))
LINES = [{"x0": 18.0, "top": 62.0}, {"x0": 18.0, "top": 73.0}]


def test_rules_are_rebuilt_from_cell_segments() -> None:
    assert horizontal_rule_ys(PAGE, 18, 38) == [33.0, 111.0]
    assert horizontal_rule_ys(PAGE, 259, 289) == [33.0, 66.0, 111.0]


def test_region_follows_the_rules_rather_than_the_midpoint_between_codes() -> None:
    assert ruled_region(PAGE, LINES, ANCHOR, (44.3, 108.6)) == pytest.approx((33.0, 111.0))
    # Sans filet de part et d'autre du code, la région est gardée.
    assert ruled_region(_page([]), LINES, ANCHOR, (44.3, 108.6)) == (44.3, 108.6)


def test_cell_split_over_two_lines_is_merged_with_its_row_label() -> None:
    """Défaut DT14 de l'audit : « 5 ans » / « (Maximale) » centrés autour du libellé."""
    value_lines = [
        {"y": 44.2, "main": "", "sub": "", "values": ["", "", "5 ans"]},
        {
            "y": 49.4,
            "main": "Durée d'accréditation CTI",
            "sub": "",
            "values": ["5 ans (Restreinte)", "3 ans (Restreinte)", ""],
        },
        {"y": 55.4, "main": "", "sub": "", "values": ["", "", "(Maximale)"]},
        {"y": 77.9, "main": "Dernière rentrée", "sub": "", "values": ["2027", "2025", "2027"]},
    ]
    merged = merge_ruled_rows(PAGE, value_lines, 259.0, (33.0, 111.0))
    assert [(v["main"], v["values"]) for v in merged] == [
        ("Durée d'accréditation CTI", ["5 ans (Restreinte)", "3 ans (Restreinte)", "5 ans (Maximale)"]),
        ("Dernière rentrée", ["2027", "2025", "2027"]),
    ]


def test_band_with_several_labels_is_left_untouched() -> None:
    value_lines = [
        {"y": 40.0, "main": "Hommes", "sub": "", "values": ["10"]},
        {"y": 50.0, "main": "Femmes", "sub": "", "values": ["12"]},
    ]
    assert merge_ruled_rows(PAGE, value_lines, 259.0, (33.0, 111.0)) == value_lines
