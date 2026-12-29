"""Comparateur de la qualité d'extraction (F10) : `ingestion/scripts/qualite.py`."""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from ingestion.model import Cell

ROOT = Path(__file__).resolve().parents[1]


def _load() -> Any:
    spec = importlib.util.spec_from_file_location("qualite", ROOT / "scripts/qualite.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["qualite"] = module
    spec.loader.exec_module(module)
    return module


qualite = _load()
TEXT = """# commentaire
@ X-cti-2026 4
[IV.1] Bac ; Total
Hommes :: 10 ; 12
Femmes :: ; 3
VIII-D1-4 | Nb. rép. | FISE > H | 5
"""


def _cell(code: str, row: str, column: str, text: str, **extra: Any) -> Cell:
    base = Cell(
        page=4,
        code_brut=code,
        valeur_texte=text,
        valeur_num=None,
        type_valeur="number",
        methode="test",
        confiance=1.0,
        ligne=row,
        colonne=column.rpartition(" > ")[2],
        colonne_chemin=column,
    )
    return replace(base, **extra)


def _score(cells: list[Cell]) -> Any:
    found = qualite.kept("X-cti-2026", cells)
    return qualite.compare(qualite.read_annotations(TEXT), found)


def test_annotations_read_grids_and_single_values() -> None:
    values = [(v.code, v.row, v.column, v.text) for v in qualite.read_annotations(TEXT)]
    assert values == [
        ("IV.1", "Hommes", "Bac", "10"),
        ("IV.1", "Hommes", "Total", "12"),
        ("IV.1", "Femmes", "Total", "3"),
        ("VIII-D1-4", "Nb.", "FISE > Nombre de réponses > H", "5"),
    ]


def test_too_many_values_in_a_row_is_an_error() -> None:
    with pytest.raises(ValueError, match="ligne 3"):
        qualite.read_annotations("@ X-cti-2026 1\n[IV.1] Bac\nHommes :: 1 ; 2\n")


def test_each_kind_of_gap_is_counted_once() -> None:
    scores, gaps = _score(
        [
            _cell("IV.1", "Hommes", "Bac", "10"),
            _cell("IV.1", "Femmes", "Total", "12"),  # bonne valeur, mauvaise ligne
            _cell("IV.1", "Femmes", "Autre", "99"),  # en trop ; « 3 » et « 5 » manquent
            _cell("IV.1", "Femmes", "Autre", "", type_valeur="blank"),  # case vide, non chargée
        ]
    )
    assert [v.text for v in gaps.extra] == ["99"]
    assert [v.text for v in gaps.missed] == ["3", "5"]
    assert [want.text for want, _ in gaps.mislabelled] == ["12"]
    score = scores["CTI IV"]
    assert (score.expected, score.found, score.fields, score.values) == (3, 3, 1, 2)
    assert score.f1(score.fields) == pytest.approx(1 / 3)


@pytest.mark.parametrize(
    ("want", "got", "expected"),
    [
        (("Nb.", "FISE > H"), ("Nb.", "FISE > H"), True),
        (("Nb.", "FISE > H"), ("Nb.", "FISE > F"), False),
        (("", "FISE > Nombre"), ("", "FISA + FISEA > Nombre"), False),
        (("TB", "Total"), ("3ème année post-bac", "Total"), False),
        (("TB", "Total"), ("B", "Total"), False),
        (("Hommes", "Total"), ("", "Total"), False),  # ligne extraite sans nom
        (("Hommes", "Total (tout)"), ("Hommes", "Valeur"), False),  # colonne extraite sans nom
    ],
)
def test_swapped_labels_are_not_accepted(want: tuple[str, str], got: tuple[str, str], expected: bool) -> None:
    value = qualite.Value("X-cti-2026", 4, "VIII-D1-4", *want, "5")
    # Le titre du tableau cite tous les libellés : il ne doit pas suffire à valider la ligne ou la colonne.
    cell = _cell("VIII-D1-4", *got, "5", titre_tableau="FISE > Nb. > Hommes > TB > B > H > F > Total (tout)")
    ((found, context),) = qualite.kept("X-cti-2026", [cell])
    assert qualite.labels_agree(value, found, context, one_row=False, one_column=False) is expected


def test_table_group_names_a_row_without_label() -> None:
    value = qualite.Value("X-defi-2026", 4, "I.2", "Doctorants", "Total", "5")
    ((found, context),) = qualite.kept(
        "X-defi-2026", [_cell("I.2", "", "Total", "5", ligne_groupe="Doctorants")]
    )
    assert qualite.labels_agree(value, found, context, one_row=False, one_column=False)


def test_computed_values_are_set_apart() -> None:
    assert qualite.is_derived(
        _cell("VIII-D1-4", "Nb.", "Total", "9", methode="pdfplumber_count_derived_total")
    )
    assert not qualite.is_derived(_cell("VIII-D1-4", "Nb.", "Total", "9"))
