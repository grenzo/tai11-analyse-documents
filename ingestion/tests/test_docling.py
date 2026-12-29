"""Traduction des tableaux de Docling pour la comparaison (F11), sans Docling."""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import docling_comparer
import docling_lire
import qualite


def _cell(text: str, row: int, column: int, span: int = 1, *, header: bool = False) -> SimpleNamespace:
    return SimpleNamespace(
        text=text,
        start_row_offset_idx=row,
        start_col_offset_idx=column,
        end_col_offset_idx=column + span,
        column_header=header,
        row_header=False,
        row_section=False,
    )


CELLS = [
    _cell("FISE", 0, 1, 2, header=True),
    _cell("H", 1, 1, header=True),
    _cell("F", 1, 2, header=True),
    _cell("Nb.", 2, 0),
    _cell("3", 2, 1),
    _cell("50", 2, 2),
]


def test_table_becomes_labelled_values() -> None:
    values, code = docling_lire.table_values(CELLS, "VIII-D2-4", "VIII-D2-4 - Emploi")
    assert code == "VIII-D2-4"
    assert [(v["row"], v["column"], v["text"]) for v in values] == [
        ("Nb.", "FISE > H", "3"),
        ("Nb.", "FISE > F", "50"),
    ]


def test_code_in_two_cells_and_inner_headers() -> None:
    """MARSEILLE CTI 2026, page 67, telle que Docling 2.159 la découpe."""
    cells = [
        _cell("FISE", 0, 2, 7, header=True),
        _cell("VIII-D6-", 5, 0),
        _cell("4 Diplômés embauchés", 5, 1),
        _cell("H", 5, 3),
        _cell("F", 5, 4),
        _cell("Nb.", 6, 2),
        _cell("3", 6, 3),
        _cell("8", 6, 4),
        _cell("Nb. rép.", 6, 5),
        _cell("9", 6, 6),
        _cell("VIII-D3- 11", 7, 0),
        _cell("Diplômés ayant un emploi", 7, 1),
        _cell("22", 7, 2),
    ]
    values, _ = docling_lire.table_values(cells, "", "")
    cells_read = [v for v in values if v["kind"] == "tableau"]
    assert [(v["code"], v["row"], v["column"], v["text"]) for v in cells_read] == [
        ("VIII-D6-4", "Nb.", "FISE > H", "3"),
        ("VIII-D6-4", "Nb.", "FISE > F", "8"),
        ("VIII-D6-4", "Nb. rép.", "FISE", "9"),
        ("VIII-D3-11", "Diplômés ayant un emploi", "FISE", "22"),
    ]


def test_written_answers_between_numbers_are_not_lost() -> None:
    """ENSIBS DEFI 2025, page 17 : une ligne mêle réponses en toutes lettres et nombres."""
    cells = [
        *(_cell(text, 0, i, header=True) for i, text in enumerate(("École", "Diplôme", "Nombre", "Pays"))),
        *(_cell(text, 1, i) for i, text in enumerate(("ENSA", "Architecte", "4", "France"))),
        _cell("Titre seul sur sa ligne", 2, 0),
    ]
    values, _ = docling_lire.table_values(cells, "VI.5", "")
    assert [(v["row"], v["column"], v["text"], v["kind"]) for v in values] == [
        ("ENSA", "Diplôme", "Architecte", "texte"),
        ("ENSA", "Nombre", "4", "tableau"),
        ("ENSA", "Pays", "France", "texte"),
        ("", "École", "Titre seul sur sa ligne", "texte"),
    ]


def test_comparison_uses_the_same_rules_and_skips_personal_data() -> None:
    def item(**changes: str) -> dict[str, str]:
        base = {"fiche": "X-cti-2026", "page": "4", "code": "VIII-D2-4", "row": "Nb.", "column": "FISE > H"}
        return {**base, "text": "3", "context": "", "kind": "tableau", **changes}

    expected = [qualite.Value("X-cti-2026", 4, "VIII-D2-4", "Nb.", "FISE > H", "3")]
    raw = [item(), item(code="I.10", text="Nom"), item(kind="texte", text="Consigne"), item(page="5")]
    found = docling_comparer.docling_values(raw, expected)
    assert len(found) == 1
    scores, _ = qualite.compare(expected, found)
    assert scores["CTI VIII"].fields == 1
    moved = docling_comparer.docling_values([item(code="VIII-D1-1")], expected)
    assert docling_comparer.without_code(expected, moved).fields == 1
