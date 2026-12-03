"""Rapport de non-régression *oracle* (F10) sur tout le corpus.

Compare, document par document, les cellules lues par le prototype figé
(`legacy/cti_extractor.py`, `legacy/defi_extractor.py`) à celles des plugins
d'ingestion, et écrit `docs/ingestion/oracle.md`.

    uv run python ingestion/scripts/oracle.py [documents_brut] [docs/ingestion/oracle.md]

Une cellule est « identique » si tous ses champs (page, code, libellés, valeur,
type, méthode, confiance, contexte) coïncident. Les cellules ajoutées par les
plugins (intitulés de formation reconstitués) sont comptées à part.
"""

from __future__ import annotations

import importlib
import json
import sys
import time
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from types import ModuleType

from ingestion.plugins import discover_plugins, read_first_page, select_plugin
from ingestion.plugins.cti import TITLE_METHOD

ROOT = Path(__file__).resolve().parents[2]
TARGET = 0.995


def legacy_module(name: str) -> ModuleType:
    sys.path.insert(0, str(ROOT / "legacy"))
    try:
        return importlib.import_module(name)
    finally:
        sys.path.remove(str(ROOT / "legacy"))


def main(argv: list[str]) -> int:
    corpus = Path(argv[1]) if len(argv) > 1 else ROOT / "documents_brut"
    output = Path(argv[2]) if len(argv) > 2 else ROOT / "docs/ingestion/oracle.md"
    legacy = {"cti": legacy_module("cti_extractor"), "defi": legacy_module("defi_extractor")}
    ported = {
        "cti": importlib.import_module("ingestion.extractors._cti"),
        "defi": importlib.import_module("ingestion.extractors._defi"),
    }
    plugins = discover_plugins()
    lines = []
    total_ref = total_same = total_added = 0
    for pdf in sorted(corpus.glob("*.pdf")):
        plugin = select_plugin(read_first_page(pdf), plugins)
        start = time.monotonic()
        ref = Counter(
            json.dumps(asdict(r), sort_keys=True, ensure_ascii=False)
            for r in legacy[plugin.name].extract_pdf(pdf)
        )
        ours = Counter(
            json.dumps(asdict(r), sort_keys=True, ensure_ascii=False)
            for r in ported[plugin.name].extract_pdf(pdf)
        )
        added = sum(1 for c in plugin.extract(pdf) if c.methode == TITLE_METHOD)
        same = sum((ref & ours).values())
        n_ref = sum(ref.values())
        total_ref += n_ref
        total_same += same
        total_added += added
        lines.append(
            f"| {pdf.name} | {plugin.name.upper()} | {n_ref} | {same} | {same / n_ref:.2%} | "
            f"{sum((ours - ref).values())} | {added} | {time.monotonic() - start:.0f} s |"
        )
        print(lines[-1], flush=True)
    rate = total_same / total_ref
    verdict = "atteint" if rate >= TARGET else "NON ATTEINT"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "# Non-régression *oracle* de l'extraction (F10)\n\n"
        "> Généré par `uv run python ingestion/scripts/oracle.py` : ne pas modifier à la main.\n\n"
        f"- Cellules du prototype : **{total_ref}** ; identiques dans le portage : **{total_same}** "
        f"(**{rate:.3%}**, objectif ≥ {TARGET:.1%} : {verdict}).\n"
        f"- Cellules ajoutées par les plugins (intitulés de formation reconstitués, rubrique II.1-Dn-1) : "
        f"**{total_added}**. Elles s'ajoutent aux fragments du prototype, qui restent dans `raw.cellules` ; "
        "seule la version reconstituée alimente `core.fait_valeur`.\n"
        "- Une cellule est identique si tous ses champs coïncident (page, code, libellés, valeur, type, "
        "méthode, confiance, contexte).\n\n"
        "| Fichier | Source | Cellules prototype | Identiques | Taux | En plus (portage) "
        "| Intitulés ajoutés | Durée |\n"
        "|---|---|---|---|---|---|---|---|\n" + "\n".join(lines) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return 0 if rate >= TARGET else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
