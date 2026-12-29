"""Lit les pages annotées avec Docling (F11) et écrit leurs valeurs en JSON.

    python ingestion/scripts/docling_lire.py valeurs.json

À lancer dans un environnement à part, où Docling est installé (`.github/workflows/docling.yml`) : il
pèse plusieurs gigaoctets et ne fait pas partie du projet. Ce script n'importe donc rien du projet.

Docling ne connaît pas le formulaire. Ses tableaux sont traduits au plus simple : la première
colonne et les en-têtes de ligne nomment la ligne, les en-têtes de colonne nomment la colonne, et
la rubrique est le dernier code (« VIII-D2-4 ») rencontré dans l'ordre de lecture.
"""

from __future__ import annotations

import json
import re
import sys
import time
from importlib.metadata import version
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SHOWN = {("DIJON-defi-2025", 5), ("SACLAY-defi-2025", 20), ("ANGERS-cti-2025", 29), ("ANNECY-CHAMBERY-cti-2026", 17), ("MARSEILLE-cti-2026", 67), ("NANTES-cti-2026", 51), ("LYON-defi-2024", 44)}
CODE = re.compile(r"\b([IVX]+(?:[.\-][A-Za-z0-9]+)+)\b")


def annotated_pages() -> list[tuple[str, int]]:
    pages = set()
    for file in sorted((ROOT / "ingestion/tests/annotations").glob("*.txt")):
        for line in file.read_text(encoding="utf-8").splitlines():
            if line.startswith("@ "):
                _, fiche, page = line.split()
                pages.add((fiche, int(page)))
    return sorted(pages)


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def table_values(cells: list[Any], code: str, title: str) -> tuple[list[dict[str, str]], str]:
    """Valeurs d'un tableau Docling, et dernier code de rubrique rencontré."""
    headers: dict[int, list[str]] = {}
    rows: dict[int, list[Any]] = {}
    for cell in cells:
        text = clean(cell.text)
        if cell.column_header:
            for column in range(cell.start_col_offset_idx, cell.end_col_offset_idx):
                if text and text not in headers.setdefault(column, []):
                    headers[column].append(text)
        else:
            rows.setdefault(cell.start_row_offset_idx, []).append(cell)
    for header in (text for path in headers.values() for text in path):
        if match := CODE.search(header):
            code = match[1]
    values, group = [], ""
    for index in sorted(rows):
        labels, answers = [], []
        for cell in sorted(rows[index], key=lambda c: c.start_col_offset_idx):
            text = clean(cell.text)
            if not text:
                continue
            if match := CODE.match(text):
                code = match[1]
            if cell.row_section:
                group = text
                continue
            (labels if cell.row_header or cell.start_col_offset_idx == 0 else answers).append((cell, text))
        row = " > ".join(filter(None, (group, *(text for _, text in labels))))
        values += [
            {
                "code": code,
                "row": row,
                "column": " > ".join(headers.get(cell.start_col_offset_idx, [])) or "Valeur",
                "text": text,
                "context": title,
                "kind": "tableau",
            }
            for cell, text in answers
        ]
    return values, code


def main() -> int:
    from docling.datamodel.base_models import InputFormat  # noqa: PLC0415
    from docling.datamodel.pipeline_options import PdfPipelineOptions, TableFormerMode  # noqa: PLC0415
    from docling.document_converter import DocumentConverter, PdfFormatOption  # noqa: PLC0415

    options = PdfPipelineOptions(do_ocr=False, do_table_structure=True)  # les PDF contiennent leur texte
    options.table_structure_options.mode = TableFormerMode.ACCURATE
    converter = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)})
    result: list[dict[str, Any]] = []
    start = time.monotonic()
    for fiche, page in sorted(SHOWN):
        pdf = ROOT / "documents_brut" / f"{fiche}.pdf"
        document = converter.convert(pdf, page_range=(page, page)).document
        code, title, tables = "", "", 0
        values: list[dict[str, str]] = []
        for item, _ in document.iterate_items():
            if hasattr(item, "data") and hasattr(item.data, "table_cells"):
                tables += 1
                if (fiche, page) in SHOWN:
                    for c in item.data.table_cells:
                        flags = "".join("CRS"[i] for i, f in enumerate((c.column_header, c.row_header, c.row_section)) if f)
                        print(f"  CELL t{tables} r{c.start_row_offset_idx} c{c.start_col_offset_idx}-{c.end_col_offset_idx} {flags} {c.text[:60]!r}")
                found, code = table_values(item.data.table_cells, code, title)
                values += found
            elif text := clean(getattr(item, "text", "")):
                if (fiche, page) in SHOWN:
                    print(f"  TEXT {item.label} {text[:70]!r}")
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
    output = {"version": version("docling"), "secondes": round(seconds), "valeurs": result}
    Path(sys.argv[1]).write_text(json.dumps(output, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
