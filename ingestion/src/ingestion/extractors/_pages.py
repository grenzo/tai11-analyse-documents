"""Parcours des pages d'un PDF sans garder en mémoire celles déjà lues."""

from __future__ import annotations

from collections.abc import Iterator

import pdfplumber


def read_pages(pdf: pdfplumber.pdf.PDF) -> Iterator[tuple[int, pdfplumber.page.Page]]:
    """Pages numérotées à partir de 1, refermées une fois lues.

    pdfplumber garde les objets de chaque page ouverte : une fiche de 80 pages occupait
    375 Mo, contre 47 Mo en refermant les pages.
    """
    for number, page in enumerate(pdf.pages, start=1):
        try:
            yield number, page
        finally:
            page.close()
