"""Qualité de l'extraction (F10, NF13) : précision, rappel et F1 sur les pages annotées.

    uv run python ingestion/scripts/qualite.py [--cellules cache.json]

Compare les annotations (`ingestion/tests/annotations/`) aux valeurs que le chargement
garde (`facts.py` : ni case vide, ni titre de sous-section, ni fragment d'intitulé), et
écrit `docs/ingestion/qualite.md`. Trois échantillons : `pages.txt` et `pages-2.txt`, qui ont
servi à corriger l'extracteur, et `controle.txt`, tiré ensuite dans d'autres fiches. Chacun est noté avec les
corrections et sans elles (lecture du prototype). Deux niveaux :

- **champ** : même page, même rubrique, même valeur, et libellés de ligne et de colonne concordants ;
- **valeur** : même page, même rubrique, même valeur, quels que soient les libellés.

`--cellules` garde les cellules extraites d'un passage à l'autre (l'extraction prend 20 à 60 s
par fiche, deux à la fois) ; supprimer ce fichier après une modification de l'extracteur.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from pathlib import Path

from ingestion.extractors import _cti, _defi
from ingestion.facts import catalogue, is_loadable
from ingestion.model import Cell
from ingestion.plugins._common import to_cell
from ingestion.plugins.cti import formation_title_cells
from ingestion.text import fold

ROOT = Path(__file__).resolve().parents[2]
ANNOTATIONS = ROOT / "ingestion/tests/annotations"
SAMPLES = {"Contrôle": "controle.txt", "Mise au point 1": "pages.txt", "Mise au point 2": "pages-2.txt"}
WORKERS = 2  # au-delà, la mémoire manque sur un poste de 16 Go
OUTPUT = ROOT / "docs/ingestion/qualite.md"
TARGET = 0.98
SKIPPED = frozenset(row.code for row in catalogue() if row.personnel)  # données personnelles (F9)
HEADER_METHOD = "pdfplumber_header_values"  # en-têtes de colonnes répétés comme valeurs
ANNEX = "Annexe"
# Valeurs que l'extracteur déduit de la fiche au lieu de les lire : totaux de répondants (H + F),
# années de début et de fin d'une chaire. Comptées à part, elles ne figurent pas sur la page.
DERIVED_METHOD = "derived"
DERIVED_COLUMNS = frozenset({"Année de début de la chaire", "Année de fin de la chaire"})
SEXES = frozenset({"h", "f", "hommes", "femmes", "total"})


@dataclass(frozen=True)
class Value:
    """Valeur annotée ou extraite, ramenée à une forme comparable."""

    fiche: str
    page: int
    code: str
    row: str
    column: str
    text: str

    @property
    def section(self) -> str:
        """Type de section : source et chapitre (« CTI VIII »)."""
        source = "DEFI" if "-defi-" in self.fiche else "CTI"
        chapter = ANNEX.lower() if self.code.startswith(ANNEX) else re.split(r"[.-]", self.code)[0]
        return f"{source} {chapter}"


def squash(text: str) -> str:
    """Lettres et chiffres seulement : césures, accents et ponctuation ne comptent pas."""
    return re.sub(r"[^a-z0-9<>≥+%]", "", fold(text))


def same_text(a: str, b: str) -> bool:
    return re.sub(r"\s+", "", fold(a)).replace("’", "'") == re.sub(r"\s+", "", fold(b)).replace("’", "'")


def read_annotations(text: str) -> list[Value]:
    values: list[Value] = []
    fiche, page, code, columns = "", 0, "", [""]
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip() or line.startswith("#"):
            continue
        if line.startswith("@ "):
            _, fiche, raw_page = line.split()
            page = int(raw_page)
        elif line.startswith("["):
            code, _, header = line[1:].partition("]")
            columns = [part.strip() for part in header.split(" ; ")]
        elif "::" in line:
            row, _, raw = line.partition("::")
            cells = [part.strip() for part in raw.split(";")]
            if len(cells) > len(columns):
                raise ValueError(f"ligne {number} : {len(cells)} valeurs pour {len(columns)} colonnes")
            for column, cell in zip(columns, cells, strict=False):
                if cell:
                    values.append(_annotated(fiche, page, code, row, column, cell))
        else:
            parts = [part.strip() for part in line.split(" | ")]
            if len(parts) != 4:
                parts = [part.strip() for part in line.split("|", 3)]
            values.append(_annotated(fiche, page, *parts))
    return values


def _annotated(fiche: str, page: int, code: str, row: str, column: str, text: str) -> Value:  # noqa: PLR0917
    row = row.strip()
    if row.endswith("Nb. rép."):  # colonne « Nb. rép. » à côté de « Nb. » : même ligne, autre groupe
        row = row.removesuffix("Nb. rép.").rstrip(", ") or "Nb."
        voie, _, sexe = column.rpartition(" > ")
        column = f"{voie} > Nombre de réponses > {sexe}"
    return Value(fiche, page, code, row, column, text)


def kept(fiche: str, cells: Iterable[Cell]) -> list[tuple[Value, str]]:
    """Valeurs que le chargement garderait, avec tous leurs libellés réunis."""
    result = []
    for cell in cells:
        if not is_loadable(cell) or cell.code_brut in SKIPPED or cell.methode == HEADER_METHOD:
            continue
        labels = " > ".join(
            (cell.ligne_groupe, cell.ligne, cell.colonne_chemin, cell.titre_tableau, cell.titre_section,
             cell.sous_section, cell.population)
        )  # fmt: skip
        raw = cell.code_brut
        value = Value(fiche, cell.page, raw, cell.ligne, cell.colonne_chemin, cell.valeur_texte)
        result.append((value, squash(labels)))
    return result


def labels_agree(expected: Value, found: Value, context: str) -> bool:
    """Chaque niveau annoté se retrouve dans les libellés, et la colonne finale est la bonne."""
    parts = [p for p in (*expected.row.split(" > "), *expected.column.split(" > ")) if p]
    if any(squash(p) not in context for p in parts if squash(p)):
        return False
    # Une case fusionnée sur H/F/Total porte la colonne « Total » du bloc ; une colonne unique, « Valeur ».
    leaf = squash(expected.column.split(" > ")[-1])
    levels = [squash(p) for p in found.column.split(" > ")]
    if leaf in SEXES and leaf != levels[-1]:
        return False
    if leaf and levels != ["valeur"] and not any(leaf in level for level in levels):
        return False
    # « Nombre » et « Nombre de réponses » se côtoient : l'un ne vaut pas l'autre.
    answers = ("repon" in squash(expected.column)) == ("repon" in squash(found.column))
    row, found_row = squash(expected.row.split(" > ")[-1]), squash(found.row)
    return answers and (not row or not found_row or row in found_row or found_row in row)


@dataclass
class Score:
    expected: int = 0
    found: int = 0
    fields: int = 0
    values: int = 0

    def add(self, other: Score) -> None:
        self.expected += other.expected
        self.found += other.found
        self.fields += other.fields
        self.values += other.values

    def f1(self, hits: int, not_graded: int = 0) -> float:
        total = self.expected + self.found + not_graded
        return 2 * hits / total if total else 1.0

    def row(self, name: str) -> str:
        precision = self.fields / self.found if self.found else 0.0
        recall = self.fields / self.expected if self.expected else 0.0
        return (
            f"| {name} | {self.expected} | {self.found} | {precision:.1%} | {recall:.1%} "
            f"| **{self.f1(self.fields):.3f}** | {self.f1(self.values):.3f} |"
        )


@dataclass
class Gaps:
    """Écarts à relire : valeurs manquées, valeurs en trop, libellés différents."""

    missed: list[Value]
    extra: list[Value]
    mislabelled: list[tuple[Value, Value]]


def compare(expected: list[Value], found: list[tuple[Value, str]]) -> tuple[dict[str, Score], Gaps]:
    def bucket(value: Value, annexes: set[tuple[str, int]]) -> tuple[str, int, str]:
        annex = (value.fiche, value.page) in annexes
        return value.fiche, value.page, ANNEX if annex else squash(value.code)

    annexes = {(v.fiche, v.page) for v in expected if v.code.startswith(ANNEX)}
    pool: dict[tuple[str, int, str], list[tuple[Value, str]]] = defaultdict(list)
    for item in found:
        pool[bucket(item[0], annexes)].append(item)
    scores: dict[str, Score] = defaultdict(Score)
    gaps = Gaps([], [], [])
    pending = []
    for value in expected:
        scores[value.section].expected += 1
        items = pool[bucket(value, annexes)]
        hit = next(
            (i for i in items if same_text(i[0].text, value.text) and labels_agree(value, i[0], i[1])), None
        )
        if hit is None:
            pending.append(value)
            continue
        items.remove(hit)
        scores[value.section].found += 1
        scores[value.section].fields += 1
        scores[value.section].values += 1
    for value in pending:
        items = pool[bucket(value, annexes)]
        hit = next((i for i in items if same_text(i[0].text, value.text)), None)
        if hit is None:
            gaps.missed.append(value)
            continue
        items.remove(hit)
        scores[value.section].found += 1
        scores[value.section].values += 1
        gaps.mislabelled.append((value, hit[0]))
    annotated = {(v.fiche, v.page) for v in expected}
    for key, items in pool.items():
        for value, _ in items:
            if (value.fiche, value.page) in annotated:
                section = f"DEFI {ANNEX.lower()}" if key[2] == ANNEX else value.section
                scores[section].found += 1
                gaps.extra.append(value)
    return scores, gaps


def is_derived(cell: Cell) -> bool:
    return (
        DERIVED_METHOD in cell.methode or "h_plus_f" in cell.contexte_json or cell.colonne in DERIVED_COLUMNS
    )


def extract(fiche: str, corrected: bool) -> list[Cell]:
    pdf = ROOT / "documents_brut" / f"{fiche}.pdf"
    if "-defi-" in fiche:
        return [to_cell(r) for r in _defi.extract_pdf(pdf, fixes=corrected)]
    return [*(to_cell(r) for r in _cti.extract_pdf(pdf, ruled_rows=corrected)), *formation_title_cells(pdf)]


def cache_key(fiche: str, corrected: bool) -> str:
    return fiche if corrected else f"{fiche} (prototype)"


def load_cells(pages: dict[str, set[int]], cache: Path | None) -> dict[str, list[Cell]]:
    """Cellules des pages annotées, par fiche, avec les corrections et sans elles."""
    stored = json.loads(cache.read_text(encoding="utf-8")) if cache and cache.exists() else {}
    jobs = [(f, c) for f in pages for c in (True, False) if cache_key(f, c) not in stored]
    with ProcessPoolExecutor(WORKERS, max_tasks_per_child=1) as pool:
        running = {pool.submit(extract, *job): job for job in jobs}
        for done in as_completed(running):
            fiche, corrected = running[done]
            key = cache_key(fiche, corrected)
            stored[key] = [asdict(cell) for cell in done.result() if cell.page in pages[fiche]]
            print(f"{key} : {len(stored[key])} cellules", flush=True)
            if cache:
                cache.write_text(json.dumps(stored, ensure_ascii=False), encoding="utf-8", newline="\n")
    keys = [cache_key(f, c) for f in pages for c in (True, False)]
    return {key: [Cell(**cell) for cell in stored[key]] for key in keys}


@dataclass
class Result:
    scores: dict[str, Score]
    gaps: Gaps
    pages: int
    fiches: int
    derived: int

    @property
    def total(self) -> Score:
        total = Score()
        for score in self.scores.values():
            total.add(score)
        return total


def evaluate(expected: list[Value], cells: dict[str, list[Cell]], corrected: bool) -> Result:
    fiches = {v.fiche for v in expected}
    found, derived = [], 0
    for fiche in sorted(fiches):
        items = cells[cache_key(fiche, corrected)]
        found += kept(fiche, [c for c in items if not is_derived(c)])
        derived += len(kept(fiche, [c for c in items if is_derived(c)]))
    scores, gaps = compare(expected, found)
    return Result(scores, gaps, len({(v.fiche, v.page) for v in expected}), len(fiches), derived)


def _where(value: Value) -> str:
    labels = " / ".join(p for p in (value.row, value.column) if p) or "—"
    return f"{value.fiche} p. {value.page} | {value.code} | {labels}".replace("\n", " ")


def _cut(text: str, size: int = 90) -> str:
    text = " ".join(text.split()).replace("|", r"\|")
    return text if len(text) <= size else text[: size - 1] + "…"


def section(name: str, result: Result) -> list[str]:
    gaps, scores = result.gaps, result.scores
    return [
        f"## {name}",
        "",
        "| Section | Annotées | Extraites | Précision | Rappel | F1 champ | F1 valeur |",
        "|---|---|---|---|---|---|---|",
        *(scores[key].row(key) for key in sorted(scores)),
        result.total.row("**Total**"),
        "",
        f"### {name} : valeurs manquées ({len(gaps.missed)})",
        "",
        "| Page | Rubrique | Libellés | Valeur attendue |",
        "|---|---|---|---|",
        *(f"| {_where(v)} | {_cut(v.text)} |" for v in gaps.missed),
        "",
        f"### {name} : valeurs en trop ({len(gaps.extra)})",
        "",
        "| Page | Rubrique | Libellés | Valeur extraite |",
        "|---|---|---|---|",
        *(f"| {_where(v)} | {_cut(v.text)} |" for v in gaps.extra),
        "",
        f"### {name} : valeur juste, libellés différents ({len(gaps.mislabelled)})",
        "",
        "| Page | Rubrique | Libellés attendus | Valeur | Libellés extraits |",
        "|---|---|---|---|---|",
        *(
            f"| {_where(want)} | {_cut(want.text)} | {_cut(f'{got.row} / {got.column}')} |"
            for want, got in gaps.mislabelled
        ),
        "",
    ]


def report(results: dict[str, tuple[Result, Result]]) -> tuple[str, float]:
    """Rapport et F1 par champ de l'échantillon de contrôle ; chaque paire : corrigé, prototype."""
    control = results["Contrôle"][0].total
    f1 = control.f1(control.fields)
    verdict = "atteint" if f1 >= TARGET else "non atteint"
    rows = []
    for name, (now, before) in results.items():
        a, b = now.total, before.total
        rows.append(
            f"| {name} | {now.pages} | {now.fiches} | {a.expected} | {b.f1(b.fields):.3f} "
            f"| **{a.f1(a.fields):.3f}** | {a.f1(a.values):.3f} | {now.derived} "
            f"| {a.f1(a.fields, now.derived):.3f} |"
        )
    lines = [
        "# Qualité de l'extraction (F10, NF13)",
        "",
        "> Généré par `uv run python ingestion/scripts/qualite.py` : ne pas modifier à la main.",
        "",
        "> **Scores indicatifs.** Les annotations sont un brouillon rédigé par un assistant IA qui a lu "
        "l'image des pages sans voir la sortie de l'extracteur. Personne ne les a encore relues.",
        "",
        f"**F1 par champ sur l'échantillon de contrôle : {f1:.3f}** (objectif NF13 ≥ {TARGET} : {verdict}).",
        "",
        "| Échantillon | Pages | Fiches | Valeurs annotées | F1 champ, prototype | F1 champ, actuel "
        "| F1 valeur, actuel | Valeurs calculées | F1 champ si elles comptent comme des erreurs |",
        "|---|---|---|---|---|---|---|---|---|",
        *rows,
        "",
        "- **Contrôle** ([annotations](../../ingestion/tests/annotations/controle.txt)) : pages tirées au "
        "sort après les corrections, dans d'autres fiches. C'est le score à retenir.",
        "- **Mise au point** ([1](../../ingestion/tests/annotations/pages.txt), "
        "[2](../../ingestion/tests/annotations/pages-2.txt)) : ces pages ont servi à trouver les défauts "
        "corrigés, leur score est donc optimiste. L'échantillon 2 était d'abord un contrôle : il donnait "
        "0,886 après la première série de corrections, et a révélé la seconde.",
        "- *F1 champ* : page, rubrique, valeur et libellés de ligne et de colonne concordent. *F1 valeur* : "
        "page, rubrique et valeur seulement.",
        "- *Prototype* : même fiche lue sans aucune des corrections listées dans [oracle.md](oracle.md).",
        "- Sont comparées les valeurs que le chargement garde : ni case vide, ni titre de sous-section.",
        "- *Valeurs calculées* : totaux de répondants H + F et années d'une chaire, déduits par "
        "l'extracteur et absents de la page. Elles ne sont pas notées ; la dernière colonne donne le score "
        "si on les compte comme des erreurs.",
        "",
        "**Limites.** Ces scores ne prouvent pas une lecture sans erreur :",
        "",
        "- l'échantillon de contrôle est petit et plutôt facile : surtout des tableaux de nombres, que le "
        "prototype lisait déjà bien (voir sa colonne). Les sections absentes du tableau « Contrôle » n'y "
        "sont pas vérifiées ;",
        "- le tirage ne retient que les pages d'au moins 25 nombres : les pages surtout textuelles, où "
        "l'extraction est la plus fragile, sont peu représentées ;",
        "- le comparateur a été ajusté sur le premier échantillon (cases fusionnées, colonne unique).",
        "",
    ]
    for name, (now, _) in results.items():
        lines += section(name, now)
    return "\n".join(lines).rstrip() + "\n", f1


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--cellules", type=Path, help="fichier JSON où garder les cellules extraites")
    parser.add_argument("--sortie", type=Path, default=OUTPUT)
    args = parser.parse_args()
    samples = {
        name: read_annotations((ANNOTATIONS / file).read_text(encoding="utf-8"))
        for name, file in SAMPLES.items()
    }
    pages: dict[str, set[int]] = defaultdict(set)
    for expected in samples.values():
        for value in expected:
            pages[value.fiche].add(value.page)
    cells = load_cells(pages, args.cellules)
    results = {
        name: (evaluate(expected, cells, True), evaluate(expected, cells, False))
        for name, expected in samples.items()
    }
    text, f1 = report(results)
    args.sortie.write_text(text, encoding="utf-8", newline="\n")
    print(f"F1 par champ {f1:.3f} (contrôle) : {args.sortie}")
    return 0 if f1 >= TARGET else 1


if __name__ == "__main__":
    sys.exit(main())
