"""Rapport de non-régression *oracle* (F10) sur tout le corpus.

Compare, document par document, les cellules lues par le prototype figé
(`legacy/cti_extractor.py`, `legacy/defi_extractor.py`) à celles des plugins
d'ingestion, et écrit `docs/ingestion/oracle.md`.

    uv run python ingestion/scripts/oracle.py [documents_brut] [docs/ingestion/oracle.md]

Deux mesures distinctes :

- **fidélité du portage** : corrections désactivées (`ruled_rows=False`, `fixes=False`), une cellule
  est « identique » si tous ses champs (page, code, libellés, valeur, type, méthode,
  confiance, contexte) coïncident avec le prototype ;
- **effet des corrections** : cellules qui changent quand on les active, listées
  une par une avec la correction qui les explique (`EXPLANATIONS`).

Les cellules ajoutées par les plugins (intitulés de formation reconstitués) sont
comptées à part. Les fiches sont traitées en parallèle (`ORACLE_PROCESSUS`, 3 par défaut).
"""

from __future__ import annotations

import importlib
import json
import os
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path
from types import ModuleType
from typing import Any

from ingestion.facts import catalogue
from ingestion.plugins import discover_plugins, read_first_page, select_plugin
from ingestion.plugins.cti import formation_title_cells

ROOT = Path(__file__).resolve().parents[2]
TARGET = 0.995
EXPLANATIONS = (
    "**DT14** (audit §3.3), fiches CTI : une cellule écrite sur plusieurs lignes et centrée "
    "verticalement (« 5 ans » / « (Maximale) ») était coupée : le haut tombait dans la rubrique "
    "précédente, le bas formait une ligne sans libellé, et une fin de texte pouvait glisser dans la "
    "rubrique suivante. Les valeurs des rubriques à colonnes de voies sont désormais lues entre les "
    "filets du formulaire (`ruled_region`, `merge_ruled_rows` dans `extractors/_cti.py`) : les "
    "fragments sont réunis dans la cellule de leur libellé. L'intitulé du diplôme (II.1-Dn-1), "
    "reconstitué à part par le plugin, n'est pas concerné.",
    "**En-têtes de voies** (qualité mesurée, `docs/ingestion/qualite.md`), fiches CTI, rubriques II.1 : "
    "l'en-tête d'un diplôme s'appliquait aussi au diplôme suivant, dont l'intitulé anglais était découpé "
    "entre les colonnes ; celui d'une formation à voie unique n'était pas vu, et des valeurs étaient "
    "perdues ; celui d'un diplôme coupé par un saut de page n'était pas repris.",
    "**Textes longs**, fiches CTI, rubriques I.5, I.7, I.11, II.1-Dn-5, III.7, IX.5 : un nombre ou une date "
    "en fin de ligne passait pour le début de la valeur, qui était tronquée.",
    "**Doctorants**, fiches DEFI, rubrique I.2 : leurs effectifs et le total général étaient rangés dans "
    "« Autres diplômes nationaux ».",
    "**Lignes de texte des tableaux**, fiches DEFI, rubriques V.4 et VI.5 surtout : une ligne sans nombre "
    "(commentaire, partenaire sans effectif) était ignorée dans un tableau de nombres ; l'en-tête "
    "« Semaines de stages obligatoires » manquait ; en VII.8, l'année était prise pour une valeur.",
)


@dataclass(frozen=True)
class Comparison:
    pdf: str
    source: str
    n_ref: int
    same: int
    extra: int
    removed: tuple[str, ...]
    added: tuple[str, ...]
    titles: int
    seconds: float


def legacy_module(name: str) -> ModuleType:
    sys.path.insert(0, str(ROOT / "legacy"))
    try:
        return importlib.import_module(name)
    finally:
        sys.path.remove(str(ROOT / "legacy"))


def _keys(records: list[Any]) -> Counter[str]:
    return Counter(json.dumps(asdict(r), sort_keys=True, ensure_ascii=False) for r in records)


def compare(pdf: Path) -> Comparison:
    plugin = select_plugin(read_first_page(pdf), discover_plugins())
    port = importlib.import_module(f"ingestion.extractors._{plugin.name}")
    start = time.monotonic()
    ref = _keys(legacy_module(f"{plugin.name}_extractor").extract_pdf(pdf))
    if plugin.name == "cti":
        faithful = _keys(port.extract_pdf(pdf, ruled_rows=False))
        corrected = _keys(port.extract_pdf(pdf))
    else:
        faithful = _keys(port.extract_pdf(pdf, fixes=False))
        corrected = _keys(port.extract_pdf(pdf))
    return Comparison(
        pdf=pdf.name,
        source=plugin.name,
        n_ref=sum(ref.values()),
        same=sum((ref & faithful).values()),
        extra=sum((faithful - ref).values()),
        removed=tuple(sorted((faithful - corrected).elements())),
        added=tuple(sorted((corrected - faithful).elements())),
        titles=len(formation_title_cells(pdf)) if plugin.name == "cti" else 0,
        seconds=time.monotonic() - start,
    )


# Le rapport est public : les données personnelles (F9) n'y figurent pas.
PERSONAL = frozenset(row.code for row in catalogue() if row.personnel)


def _cell(sign: str, record: str) -> str:
    r = json.loads(record)
    if r["section_code"] in PERSONAL:
        r["value_text"] = "(donnée personnelle masquée)"
    fields = [r["section_code"], r["row_name"], r["column_name"], r["value_text"] or "(vide)"]
    return f"| {sign} | {r['source_page']} | " + " | ".join(f.replace("|", r"\|") for f in fields) + " |"


def _visible_changes(comparison: Comparison) -> list[str]:
    before = Counter(_cell("", r) for r in comparison.removed if json.loads(r)["value_text"])
    after = Counter(_cell("", r) for r in comparison.added if json.loads(r)["value_text"])
    return [
        *(row.replace("|  |", "| − |", 1) for row in (before - after).elements()),
        *(row.replace("|  |", "| + |", 1) for row in (after - before).elements()),
    ]


def report(results: list[Comparison]) -> tuple[str, float]:
    total_ref = sum(c.n_ref for c in results)
    total_same = sum(c.same for c in results)
    rate = total_same / total_ref
    verdict = "atteint" if rate >= TARGET else "NON ATTEINT"
    rows = [
        f"| {c.pdf} | {c.source.upper()} | {c.n_ref} | {c.same} | {c.same / c.n_ref:.2%} | {c.extra} "
        f"| {len(c.removed)} / {len(c.added)} | {c.titles} | {c.seconds:.0f} s |"
        for c in results
    ]
    visible = {c.pdf: _visible_changes(c) for c in results}
    details = [
        f"\n### {c.pdf}\n\n| | Page | Rubrique | Ligne | Colonne | Valeur |\n|---|---|---|---|---|---|\n"
        + "\n".join(visible[c.pdf])
        + "\n"
        for c in results
        if visible[c.pdf]
    ]
    text = (
        "# Non-régression *oracle* de l'extraction (F10)\n\n"
        "> Généré par `uv run python ingestion/scripts/oracle.py` : ne pas modifier à la main.\n\n"
        "## Fidélité du portage\n\n"
        f"- Cellules du prototype : **{total_ref}** ; identiques dans le portage, corrections "
        f"désactivées : **{total_same}** (**{rate:.3%}**, objectif ≥ {TARGET:.1%} : {verdict}).\n"
        "- Une cellule est identique si tous ses champs coïncident (page, code, libellés, valeur, type, "
        "méthode, confiance, contexte).\n"
        f"- Corrections actives : **{sum(len(c.removed) for c in results)}** cellules du portage fidèle "
        f"remplacées par **{sum(len(c.added) for c in results)}** cellules corrigées (détail ci-dessous).\n"
        f"- Cellules ajoutées par les plugins (intitulés de formation reconstitués, rubrique II.1-Dn-1) : "
        f"**{sum(c.titles for c in results)}**. Elles s'ajoutent aux fragments du prototype, qui restent "
        "dans `raw.cellules` ; seule la version reconstituée alimente `core.fait_valeur`.\n\n"
        "| Fichier | Source | Cellules prototype | Identiques | Taux | En plus (portage) "
        "| Corrigées (− / +) | Intitulés ajoutés | Durée |\n"
        "|---|---|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n"
        "\n## Effet des corrections\n\n"
        + "".join(f"- {e}\n" for e in EXPLANATIONS)
        + "\nCellules du portage fidèle retirées (−) et cellules corrigées (+), fiche par fiche. Ne sont pas "
        "listées les cellules vides ni celles dont seul le contexte technique (région lue) change :\n"
        + ("".join(details) if details else "\nAucune.\n")
    )
    return text, rate


def main(argv: list[str]) -> int:
    corpus = Path(argv[1]) if len(argv) > 1 else ROOT / "documents_brut"
    output = Path(argv[2]) if len(argv) > 2 else ROOT / "docs/ingestion/oracle.md"
    workers = int(os.environ.get("ORACLE_PROCESSUS", "3"))
    results = []
    # Un processus neuf par fiche : pdfplumber garde en mémoire les pages déjà lues.
    with ProcessPoolExecutor(workers, max_tasks_per_child=1) as pool:
        for c in pool.map(compare, sorted(corpus.glob("*.pdf"))):
            fixed = f"{len(c.removed)}/{len(c.added)}"
            print(f"{c.pdf} : {c.same}/{c.n_ref} identiques, corrigées {fixed}", flush=True)
            results.append(c)
    text, rate = report(results)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8", newline="\n")
    return 0 if rate >= TARGET else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
