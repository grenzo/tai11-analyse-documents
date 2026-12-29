"""Corrections apportées au cœur d'extraction porté du prototype.

Chaque correction est un écart voulu par rapport à l'oracle (docs/ingestion/oracle.md).
"""

from __future__ import annotations

from itertools import pairwise
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from ingestion.extractors._cti import (
    Anchor,
    HeaderContext,
    HeaderSpan,
    VoieContexts,
    banded_rows,
    diploma_of,
    has_row_rules,
    horizontal_rule_ys,
    is_voie_label,
    language_test_x0,
    merge_ruled_rows,
    ruled_region,
    scalar_value_split_x,
    single_voie_context,
)
from ingestion.extractors._defi import SectionRegion, is_group_row, is_spanning_header, parse_scalar_content
from ingestion.facts import is_loadable
from ingestion.model import Cell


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


def _voies(y_start: float, *names: str) -> HeaderContext:
    spans = tuple(HeaderSpan(250.0 + 100 * i, 350.0 + 100 * i, (n,)) for i, n in enumerate(names))
    return HeaderContext(y_start, 800.0, spans)


def _anchor(code: str, y: float) -> Anchor:
    return Anchor(code, top=y - 5, bottom=y + 5, center=y, line_indices=(0,))


def test_voie_header_only_serves_the_rows_below_it_in_its_own_diploma() -> None:
    header = _voies(100.0, "Formation initiale sous statut d'étudiant")
    voies = VoieContexts({"D3": header}, {})
    assert voies.for_anchor(_anchor("II.1-D3-7-1", 140.0)) is header
    assert voies.for_anchor(_anchor("II.1-D3-2", 60.0)) is None
    # Diplôme suivant, en bas de la même page : son intitulé anglais n'a pas de colonnes.
    assert voies.for_anchor(_anchor("II.1-D4-2", 700.0)) is None


def test_voie_header_is_carried_over_a_page_break() -> None:
    header = _voies(700.0, "Formation continue")
    voies = VoieContexts({"D3": header}, {})
    voies.next_page()
    carried = voies.for_anchor(_anchor("II.1-D3-11", 40.0))
    assert carried is not None
    assert carried.spans == header.spans
    assert voies.for_anchor(_anchor("II.1-D4-2", 200.0)) is None


def test_date_at_the_end_of_a_long_text_is_not_taken_for_the_value() -> None:
    def word(text: str, x0: float, top: float) -> dict[str, Any]:
        return {"text": text, "x0": x0, "x1": x0 + 6 * len(text), "top": top, "bottom": top + 9}

    words = [word("L'école", 258.9, 10), word("2004", 500, 10), word("Paris-Sud", 258.9, 25)]
    assert scalar_value_split_x(words) == 498.0
    assert scalar_value_split_x(words, aligned=True) == 250.0


def test_doctoral_students_row_opens_a_new_group() -> None:
    table = SimpleNamespace(
        rows=[
            SimpleNamespace(cells=[(0, 0, 100, 10), None, None]),
            SimpleNamespace(cells=[(0, 10, 30, 20), (30, 10, 60, 20), (60, 10, 100, 20)]),
        ]
    )
    assert is_group_row(table, 0, "Doctorants")
    assert not is_group_row(table, 0, "Texte quelconque")
    assert not is_group_row(table, 1, "Total")  # ligne de données dont les cases sont vides


@pytest.mark.parametrize(
    ("text", "column", "expected"),
    [("2025", "Valeur", True), ("", "Valeur", False),
     ("parsed_year_range", "Statut d'analyse de la période", False)],
)  # fmt: skip
def test_only_values_of_the_form_are_loaded(text: str, column: str, expected: bool) -> None:
    cell = Cell(
        page=1, code_brut="V.1", valeur_texte=text, valeur_num=None, type_valeur="text", methode="test",
        confiance=1.0, colonne=column,
    )  # fmt: skip
    assert is_loadable(cell) is expected


def _word(text: str, x0: float, top: float) -> dict[str, Any]:
    return {"text": text, "x0": x0, "x1": x0 + 5 * len(text), "top": top, "bottom": top + 9}


def test_sentence_over_several_lines_stays_in_one_cell() -> None:
    """Page 11 de Montpellier CTI 2026 : « Niveau requis » sur deux lignes, valeur sur trois."""
    page = _page(_rule(30.0, 110, 146, 265) + _rule(110.0, 110, 146, 265))
    words = [
        _word("Nom", 111, 8), _word("test(s)", 111, 18), _word("TOIEC", 150, 13),
        _word("Le", 150, 40), _word("niveau", 165, 40), _word("requis", 150, 55), _word("est", 185, 55),
        _word("B2", 150, 70), _word("Niveau", 111, 48), _word("requis", 111, 59),
    ]  # fmt: skip
    split = language_test_x0(words, 146.0)
    assert split == 109.0
    rows = banded_rows(page, words, [HeaderSpan(146.0, 265.0, ("Voie",))], split, (0.0, 110.0))
    assert [(r["sub"], r["values"]) for r in rows] == [
        ("Nom test(s)", ["TOIEC"]),
        ("Niveau requis", ["Le niveau requis est B2"]),
    ]


def test_only_a_header_above_several_columns_is_spanning() -> None:
    stages = [
        ["", "Semaines de stages obligatoires", ""],
        ["", "En entreprise", "En laboratoire"],
        ["L3", "4", "4"],
    ]
    assert is_spanning_header(stages, first_data=2)
    # Le titre du bloc sert déjà de groupe ; un en-tête d'une seule colonne n'ajoute rien.
    assert not is_spanning_header([["", "Cycle préparatoire", ""], *stages[1:]], first_data=2)
    assert not is_spanning_header([["", "Valeurs"], ["CARNOT", "ARTS"]], first_data=1)


def test_every_voie_label_is_recognised() -> None:
    assert all(
        map(is_voie_label, ["Formation initiale sous statut d’apprenti", "Formation continue", "FISEA"])
    )
    assert not is_voie_label("FISE")
    assert diploma_of("II.1-D10-7-1") == "D10"
    assert not diploma_of("VIII-D1-4")


def test_form_without_rules_is_not_read_as_a_single_row() -> None:
    assert has_row_rules(PAGE, 259.0, (33.0, 111.0))
    assert not has_row_rules(_page([]), 259.0, (33.0, 111.0))


class _TextPage(SimpleNamespace):
    """Page réduite à ses mots, filtrés par zone comme le fait pdfplumber."""

    def crop(self, box: tuple[float, float, float, float], **_: Any) -> _TextPage:
        x0, y0, x1, y1 = box
        inside = [w for w in self.words if x0 <= w["x0"] and w["x1"] <= x1 and y0 <= w["top"] <= y1]
        return _TextPage(words=inside, width=self.width, height=self.height)

    within_bbox = crop

    def extract_words(self, **_: Any) -> list[dict[str, Any]]:
        return list(self.words)


def test_single_voie_is_found_without_a_table() -> None:
    """ESIROI CTI 2026, page 8 : l'unique case « Voie » n'est pas un tableau pour pdfplumber."""
    label = ["Formation", "initiale", "sous", "statut", "d'étudiant"]
    words = [_word(text, 380 + 32.0 * i, 96) for i, text in enumerate(label)]
    page = _TextPage(words=words, width=595.0, height=842.0)
    context = single_voie_context(page, _anchor("II.1-D3-6", 100.0), 112.0)
    assert context is not None
    assert context.spans[0].headers == ("Formation initiale sous statut d'étudiant",)
    page.words = [_word("Oui", 380, 96)]
    assert single_voie_context(page, _anchor("II.1-D3-6", 100.0), 112.0) is None


def test_unanswered_year_does_not_leak_into_the_next_one() -> None:
    lines = ["1ère année du cycle (L3) :", "2ème année du cycle (M1) :", "5", "3ème année du cycle (M2) :"]
    page = _TextPage(
        words=[_word(t, 210, 10.0 + 15 * i) for i, t in enumerate(lines)], width=842.0, height=595.0
    )
    section = SectionRegion("VII.8", "Montant mensuel", 0.0, 100.0)
    records = parse_scalar_content(Path("x.pdf"), 1, page, ("VII", ""), "", section, [], False, False, True)
    assert [(r.row_name, r.value_text) for r in records] == [("2ème année du cycle (M1)", "5")]
