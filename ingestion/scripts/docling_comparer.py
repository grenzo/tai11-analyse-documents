"""Compare Docling à l'extracteur du projet sur les pages annotées (F11).

    uv run python ingestion/scripts/docling_comparer.py valeurs.json [--cellules cache.json]

`valeurs.json` vient de `docling_lire.py`. Les deux lectures passent par le comparateur de
`qualite.py`. Écrit `docs/ingestion/docling.md`.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from dataclasses import replace
from pathlib import Path

import qualite
from qualite import LEVEL, SAMPLES, SKIPPED, Score, Value, squash

OUTPUT = qualite.ROOT / "docs/ingestion/docling.md"
FREE = "*"  # rubrique ignorée


def docling_values(raw: list[dict[str, str]], expected: list[Value]) -> list[tuple[Value, str]]:
    """Cellules de tableau, plus les textes libres égaux à une valeur attendue de la page.

    Les autres textes (titres, consignes) sont laissés de côté : les compter comme des erreurs
    pénaliserait Docling pour ce qu'il ne prétend pas trier.
    """
    skipped = {squash(code) for code in SKIPPED}
    wanted: dict[tuple[str, int], set[str]] = defaultdict(set)
    for value in expected:
        wanted[value.fiche, value.page].add(squash(value.text))
    result = []
    for item in raw:
        page = item["fiche"], int(item["page"])
        if page not in wanted or squash(item["code"]) in skipped:
            continue
        if item["kind"] == "texte" and squash(item["text"]) not in wanted[page]:
            continue
        # Même convention que les annotations pour les lignes « Nb. rép. ».
        value = qualite.annotated_value(*page, item["code"], item["row"], item["column"], item["text"])
        labels = " > ".join((value.row, value.column, item["context"]))
        result.append((value, LEVEL.join(squash(part) for part in labels.split(" > "))))
    return result


def without_code(expected: list[Value], found: list[tuple[Value, str]]) -> Score:
    """Même notation, sans exiger que la rubrique soit reconnue."""
    scores, _ = qualite.compare(
        [replace(v, code=FREE) for v in expected], [(replace(v, code=FREE), labels) for v, labels in found]
    )
    total = Score()
    for score in scores.values():
        total.add(score)
    return total


def recall(hits: int, score: Score) -> str:
    return f"{hits / score.expected:.0%}" if score.expected else "—"


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("valeurs", type=Path)
    parser.add_argument("--cellules", type=Path, help="cache de cellules de qualite.py")
    parser.add_argument("--sortie", type=Path, default=OUTPUT)
    args = parser.parse_args()
    data = json.loads(args.valeurs.read_text(encoding="utf-8"))
    expected = [
        value
        for file in SAMPLES.values()
        for value in qualite.read_annotations((qualite.ANNOTATIONS / file).read_text(encoding="utf-8"))
    ]
    pages: dict[str, set[int]] = defaultdict(set)
    for value in expected:
        pages[value.fiche].add(value.page)
    ours = qualite.evaluate(expected, qualite.load_cells(pages, args.cellules), True)
    found = docling_values(data["valeurs"], expected)
    theirs, gaps = qualite.compare(expected, found)
    total = Score()
    for score in theirs.values():
        total.add(score)
    free = without_code(expected, found)
    nb_pages = sum(len(p) for p in pages.values())

    lines = [
        "# Comparaison avec Docling (F11)",
        "",
        "> Généré par `ingestion/scripts/docling_comparer.py` ; ne pas modifier à la main.",
        "",
        f"Mêmes {nb_pages} pages, mêmes {len(expected)} valeurs annotées et même comparateur "
        "que [qualite.md](qualite.md).",
        "Les annotations sont un brouillon rédigé par un assistant IA, non relu : scores indicatifs.",
        "",
        "| Lecture | Valeurs retrouvées | … avec leurs libellés | F1 par champ |",
        "|---|---|---|---|",
        f"| Extracteur du projet | {recall(ours.total.values, ours.total)} "
        f"| {recall(ours.total.fields, ours.total)} | **{ours.total.f1(ours.total.fields):.3f}** |",
        f"| Docling | {recall(total.values, total)} | {recall(total.fields, total)} "
        f"| **{total.f1(total.fields):.3f}** |",
        f"| Docling, sans exiger la rubrique | {recall(free.values, free)} | {recall(free.fields, free)} "
        f"| {free.f1(free.fields):.3f} |",
        "",
        "## Par type de section",
        "",
        "| Section | Valeurs | F1 projet | F1 Docling | Valeurs retrouvées par Docling | Retenu |",
        "|---|---|---|---|---|---|",
    ]
    for name in sorted(s for s, score in ours.scores.items() if score.expected):
        a, b = ours.scores[name], theirs.get(name, Score())
        best = "projet" if a.f1(a.fields) >= b.f1(b.fields) else "Docling"
        lines.append(
            f"| {name} | {a.expected} | {a.f1(a.fields):.3f} | {b.f1(b.fields):.3f} "
            f"| {recall(b.values, b)} | {best} |"
        )
    lines += [
        "",
        "**Conclusion** : l'extracteur du projet est gardé pour toutes les sections. Même sans regarder ni "
        f"libellés ni rubrique, Docling ne retrouve que {recall(free.values, free)} des valeurs.",
        "",
        "## Lire ces chiffres",
        "",
        f"- Docling {data.get('version', '')} : sans OCR, tableaux en mode précis, réglages d'origine ; "
        f"{data['secondes']} s pour {nb_pages} pages sur une machine GitHub sans GPU.",
        "- Il ne connaît pas le formulaire. Ses tableaux sont traduits par des règles simples (texte avant "
        "les nombres = ligne, en-têtes = colonne, dernier code lu = rubrique) ; une traduction plus poussée "
        "ferait sans doute mieux.",
        "- Ses erreurs propres : tableaux non reconnus, dont les valeurs deviennent des textes sans "
        "libellé ; valeurs de colonnes voisines fusionnées (« 9 1 ») ; codes coupés en deux.",
        "- Choix en sa faveur : un texte hors tableau ne compte que s'il est égal à une valeur attendue.",
        "- Choix en faveur du projet : 36 de ces pages ont servi à corriger son extracteur "
        "(les 11 pages de contrôle sont notées à part dans [qualite.md](qualite.md)).",
        "",
    ]
    args.sortie.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("\n".join(lines))
    # Seulement des valeurs annotées, donc relues sans donnée personnelle (F9).
    for value in gaps.missed[:40]:
        print("manquée :", value)
    for value, other in gaps.mislabelled[:60]:
        print("libellés :", value, "| lu sous", (other.code, other.row[:60], other.column[:80]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
