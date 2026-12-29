"""Lit les pages annotées avec Docling (F11) et écrit leurs valeurs en JSON.

    python ingestion/scripts/docling_lire.py valeurs.json

À lancer dans un environnement à part, où Docling est installé (`.github/workflows/docling.yml`) : il
pèse plusieurs gigaoctets et ne fait pas partie du projet. Ce script n'importe donc rien du projet.

Docling ne connaît pas le formulaire. Ses tableaux sont traduits par des règles simples : les textes
qui précèdent des nombres nomment la ligne, les en-têtes nomment la colonne (sous-en-têtes « H, F,
Total » compris), et la rubrique est le dernier code (« VIII-D2-4 ») rencontré dans l'ordre de lecture.
"""

from __future__ import annotations

import json
import logging
import re
import sys
import time
from importlib.metadata import version
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CODE = re.compile(r"\b([IVX]+(?:[.\-][A-Za-z0-9]+)+)\b")
NUMBER = re.compile(r"[<>≥+\-]?\s?\d[\d\s.,]*\s?[%€]?|/")
SUBHEADERS = frozenset({"H", "F", "Total", "Hommes", "Femmes"})


def annotated_pages() -> list[tuple[str, int]]:
    pages = set()
    for file in sorted((ROOT / "ingestion/tests/annotations").glob("*.txt")):
        for line in file.read_text(encoding="utf-8").splitlines():
            if line.startswith("@ "):
                _, fiche, page = line.split()
                pages.add((fiche, int(page)))
    return sorted(pages)


def clean(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return re.sub(r"\b([IVX]+[.\-](?:[A-Za-z0-9]+[.\-])*) (?=\d)", r"\1", text)  # « VIII-D3- 11 »


def has_number(text: str) -> bool:
    return NUMBER.fullmatch(text) is not None


def split_code(cells: list[Any]) -> tuple[str, list[tuple[Any, str]]]:
    """Code de rubrique en tête de ligne, parfois coupé en deux cases, et le reste de la ligne."""
    texts = [(cell, clean(cell.text)) for cell in cells if clean(cell.text)]
    for size in (2, 1):
        joined = clean(" ".join(text for _, text in texts[:size]))
        match = CODE.match(joined)
        if match and len(texts) >= size and (size == 1 or not CODE.fullmatch(texts[0][1])):
            head = [(cell, clean(joined[match.end() :])) for cell, _ in texts[size - 1 : size]]
            return match[1], [(cell, text) for cell, text in head if text] + texts[size:]
    return "", texts


def read_headers(cells: list[Any], code: str) -> tuple[dict[int, list[str]], str]:
    """En-têtes de chaque colonne, du plus haut au plus bas, et code cité dans l'un d'eux."""
    headers: dict[int, list[str]] = {}
    for cell in sorted(cells, key=lambda c: (c.start_row_offset_idx, c.start_col_offset_idx)):
        text = clean(cell.text)
        if not cell.column_header or not text:
            continue
        for column in range(cell.start_col_offset_idx, cell.end_col_offset_idx):
            if text not in headers.setdefault(column, []):
                headers[column].append(text)
        if match := CODE.search(text):
            code = match[1]
    return headers, code


def table_values(cells: list[Any], code: str, title: str) -> tuple[list[dict[str, str]], str]:
    """Valeurs d'un tableau Docling, et dernier code de rubrique rencontré."""
    headers, code = read_headers(cells, code)
    rows: dict[int, list[Any]] = {}
    for cell in sorted(cells, key=lambda c: c.start_col_offset_idx):
        if not cell.column_header:
            rows.setdefault(cell.start_row_offset_idx, []).append(cell)
    values, group, description = [], "", ""
    below: dict[int, str] = {}  # sous-en-têtes (H, F, Total) lus au milieu du tableau
    for index in sorted(rows):
        found, texts = split_code(rows[index])
        if found:
            code, below, description = found, {}, ""
        sections = [text for cell, text in texts if cell.row_section]
        if sections:
            group = sections[0]
            continue
        subheaders = [(cell, text) for cell, text in texts if text in SUBHEADERS]
        if len(subheaders) > 1:
            below = {
                column: text
                for cell, text in subheaders
                for column in range(cell.start_col_offset_idx, cell.end_col_offset_idx)
            }
            description = " ".join(text for _, text in texts if text not in SUBHEADERS)
            continue
        numeric = any(has_number(text) for _, text in texts)
        first = texts[0][1] if texts else ""
        labels: list[str] = []
        for position, (cell, text) in enumerate(texts):
            column = cell.start_col_offset_idx
            path = [*headers.get(column, []), *([below[column]] if column in below else [])]
            value = {"code": code, "column": " > ".join(path) or "Valeur", "text": text}
            if cell.row_header or (not has_number(text) if numeric else position == 0 and len(texts) > 1):
                # Un libellé placé après des valeurs (« Nb. rép. ») remplace le précédent.
                follows = position > 0 and has_number(texts[position - 1][1])
                labels = [text] if follows else [*labels, text]
                if position:  # réponse en toutes lettres, peut-être : au comparateur de trancher
                    context = " > ".join(filter(None, (title, group, description, first)))
                    values.append({**value, "row": first, "context": context, "kind": "texte"})
                continue
            # Une réponse en toutes lettres (sous un en-tête) ne nomme pas la ligne des nombres suivants.
            row = labels[-1] if labels else ""
            if len(labels) > 1 and any(
                text == row and c.start_col_offset_idx in headers for c, text in texts
            ):
                row = row if below or row.startswith("Nb") else first
            context = " > ".join(filter(None, (title, group, description, *labels)))
            # Seul sur sa ligne et sans nombre : sans doute un titre.
            kind = "tableau" if numeric or len(texts) > 1 else "texte"
            values.append({**value, "row": row, "context": context, "kind": kind})
    return values, code


class Abandoned(logging.Handler):
    """Compte les tableaux dont Docling abandonne la structure (il le dit seulement dans son journal)."""

    count = 0

    def emit(self, record: logging.LogRecord) -> None:
        self.count += "decode limit" in record.getMessage()


def main() -> int:
    from docling.datamodel.base_models import InputFormat  # noqa: PLC0415
    from docling.datamodel.pipeline_options import PdfPipelineOptions, TableFormerMode  # noqa: PLC0415
    from docling.document_converter import DocumentConverter, PdfFormatOption  # noqa: PLC0415

    options = PdfPipelineOptions(do_ocr=False, do_table_structure=True)  # les PDF contiennent leur texte
    options.table_structure_options.mode = TableFormerMode.ACCURATE
    converter = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)})
    result: list[dict[str, Any]] = []
    watcher = Abandoned()
    logging.getLogger().addHandler(watcher)
    abandoned: list[tuple[str, int]] = []
    start = time.monotonic()
    for fiche, page in annotated_pages():
        pdf = ROOT / "documents_brut" / f"{fiche}.pdf"
        before = watcher.count
        document = converter.convert(pdf, page_range=(page, page)).document
        if watcher.count > before:
            abandoned.append((fiche, page))
        code, title, tables = "", "", 0
        values: list[dict[str, str]] = []
        for item, _ in document.iterate_items():
            if hasattr(item, "data") and hasattr(item.data, "table_cells"):
                tables += 1
                found, code = table_values(item.data.table_cells, code, title)
                values += found
            elif text := clean(getattr(item, "text", "")):
                if match := CODE.search(text):
                    code, title = match[1], text
                fragment = {"code": code, "row": "", "column": "Valeur", "context": title, "kind": "texte"}
                # « Libellé : valeur » est aussi proposé coupé en deux.
                label, _, answer = text.rpartition(" : ")
                values.append({**fragment, "text": text})
                if label:
                    values.append({**fragment, "row": label, "text": answer})
        result += [{"fiche": fiche, "page": page, **value} for value in values]
        print(f"{fiche} p. {page} : {tables} tableaux, {len(values)} textes ou cellules", flush=True)
    seconds = time.monotonic() - start
    output = {
        "version": version("docling"),
        "secondes": round(seconds),
        "abandons": abandoned,
        "valeurs": result,
    }
    Path(sys.argv[1]).write_text(json.dumps(output, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
