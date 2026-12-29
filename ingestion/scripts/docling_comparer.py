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


def total(scores: dict[str, Score]) -> Score:
    result = Score()
    for score in scores.values():
        result.add(score)
    return result


def row(name: str, score: Score) -> str:
    return (
        f"| {name} | {recall(score.values, score)} | {recall(score.fields, score)} "
        f"| {score.f1(score.fields):.3f} |"
    )


def by_section(ours: dict[str, Score], theirs: dict[str, Score]) -> tuple[list[str], list[str]]:
    """Lignes du tableau par section, et sections où Docling fait mieux."""
    lines, better = [], []
    for name in sorted(s for s, score in ours.items() if score.expected):
        a, b = ours[name], theirs.get(name, Score())
        if b.f1(b.fields) > a.f1(a.fields):
            better.append(name)
        lines.append(
            f"| {name} | {a.expected} | {a.f1(a.fields):.3f} | {b.f1(b.fields):.3f} "
            f"| {recall(b.values, b)} | {'Docling' if name in better else 'projet'} |"
        )
    return lines, better


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("valeurs", type=Path)
    parser.add_argument("--cellules", type=Path, help="cache de cellules de qualite.py")
    parser.add_argument("--sortie", type=Path, default=OUTPUT)
    args = parser.parse_args()
    data = json.loads(args.valeurs.read_text(encoding="utf-8"))
    samples = {
        name: qualite.read_annotations((qualite.ANNOTATIONS / file).read_text(encoding="utf-8"))
        for name, file in SAMPLES.items()
    }
    expected = [value for values in samples.values() for value in values]
    control = samples["Contrôle"]
    pages: dict[str, set[int]] = defaultdict(set)
    for value in expected:
        pages[value.fiche].add(value.page)
    cells = qualite.load_cells(pages, args.cellules)
    ours = qualite.evaluate(expected, cells, True)
    found = docling_values(data["valeurs"], expected)
    theirs, _ = qualite.compare(expected, found)
    control_theirs, _ = qualite.compare(control, docling_values(data["valeurs"], control))
    free = without_code(expected, found)
    nb_pages = sum(len(p) for p in pages.values())
    nb_control = len({(v.fiche, v.page) for v in control})
    abandoned = {(fiche, page) for fiche, page in data["abandons"]}
    lost = sum((v.fiche, v.page) in abandoned for v in expected)
    sections, better = by_section(ours.scores, theirs)
    choice = f"sauf {', '.join(better)}, où Docling fait mieux" if better else "pour toutes les sections"

    lines = [
        "# Comparaison avec Docling (F11)",
        "",
        "> Généré par `ingestion/scripts/docling_comparer.py` ; ne pas modifier à la main.",
        "",
        f"Mêmes {nb_pages} pages, mêmes {len(expected)} valeurs annotées et même comparateur "
        "que [qualite.md](qualite.md).",
        "Les annotations sont un brouillon rédigé par un assistant IA, non relu : scores indicatifs.",
        "",
        f"**Conclusion** : l'extracteur du projet est gardé, {choice}. Le score de Docling est un "
        "**minimum** : il mesure aussi notre traduction de ses tableaux, qui est simple.",
        "",
        "| Lecture | Valeurs retrouvées | … avec leurs libellés | F1 par champ |",
        "|---|---|---|---|",
        row("Extracteur du projet", ours.total),
        row("Docling, traduit", total(theirs)),
        row("Docling, traduit, sans exiger la rubrique", free),
        row(f"Projet, {nb_control} pages de contrôle", qualite.evaluate(control, cells, True).total),
        row(f"Docling, {nb_control} pages de contrôle", total(control_theirs)),
        "",
        f"Les {nb_control} pages de contrôle n'ont pas servi à corriger l'extracteur du projet, "
        f"contrairement aux {nb_pages - nb_control} autres : c'est la comparaison la plus équitable.",
        "",
        "## Par type de section",
        "",
        "| Section | Valeurs | F1 projet | F1 Docling | Valeurs retrouvées par Docling | Retenu |",
        "|---|---|---|---|---|---|",
        *sections,
        "",
        "## Lire ces chiffres",
        "",
        f"- Docling {data['version']} : sans OCR, tableaux en mode précis, réglages d'origine ; "
        f"{data['secondes']} s pour {nb_pages} pages sur une machine GitHub sans GPU.",
        f"- Dans ces réglages, il abandonne la structure des grands tableaux (limite de 1 024 étapes) : "
        f"{len(abandoned)} pages, qui portent {lost} valeurs. Il fusionne aussi des colonnes voisines "
        "(« 9 1 ») et coupe des codes en deux.",
        "- Il ne connaît pas le formulaire. Notre traduction suit des règles simples : texte avant les "
        "nombres = ligne, en-têtes = colonne, dernier code lu = rubrique. Au milieu d'un tableau, elle ne "
        "reconnaît comme en-têtes que « H, F, Total » : une partie des erreurs de libellés vient de là.",
        "- En faveur de Docling : un texte isolé ne compte que s'il est égal à une valeur attendue.",
        f"- En faveur du projet : {ours.derived} valeurs calculées, et non lues, sont mises à part.",
        "",
    ]
    args.sortie.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    # Rien d'autre à l'écran : le journal est public, et un texte lu peut citer une personne (F9).
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
