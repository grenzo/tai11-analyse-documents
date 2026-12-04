"""Brouillon du catalogue d'indicateurs à partir des cellules importées dans `raw`.

Usage (après `tai-ingest --sans-faits documents_brut`) :

    uv run python ingestion/scripts/draft_catalogue.py > brouillon.csv

Le brouillon propose, pour chaque code normalisé : le libellé le plus fréquent,
la section, un thème, une unité et un type devinés. Il doit être relu à la main
avant de remplacer `ingestion/src/ingestion/data/indicateurs.csv` : c'est ce
fichier relu, et non ce brouillon, qui fait foi.
"""

from __future__ import annotations

import csv
import re
import sys
from collections import Counter, defaultdict

from sqlalchemy import select

from ingestion.db import cellules, documents, make_engine
from ingestion.normalize import normalize_code
from ingestion.plugins.cti import TITLE_METHOD
from ingestion.text import clean, fold

THEMES = {
    "cti": {
        "I": "Identité, effectifs et personnels",
        "II": "Formations et diplômés",
        "III": "Recherche",
        "IV": "Recrutement et réussite",
        "V": "Ouverture sociale",
        "VI": "Innovation et entrepreneuriat",
        "VII": "International",
        "VIII": "Insertion professionnelle",
        "IX": "Vie étudiante",
        "X": "Qualité",
    },
    "defi": {
        "META": "Métadonnées",
        "I": "Effectifs",
        "II": "Recherche et innovation",
        "III": "Recrutement",
        "IV": "Formation",
        "V": "Relations entreprises",
        "VI": "International",
        "VII": "Insertion professionnelle",
        "VIII": "Vie étudiante",
        "IX": "Développement durable",
        "X": "Budget",
        "XI": "Origine des primo-entrants",
        "OBSERVATIONS": "Observations",
    },
}
PERSONAL = {("cti", "I.10"), ("cti", "I.11"), ("cti", "I.12"), ("defi", "META.CERTIFICATION")}
TYPES = {"number": "nombre", "number_with_text": "nombre", "text": "texte", "url": "texte", "email": "texte"}
TYPES |= {"boolean_or_category": "booleen", "date": "date"}


UNIT_RULES: tuple[tuple[tuple[str, ...], str], ...] = (
    (("pourcentage", "taux", "(en %)"), "%"),
    (("salaire", "montant", "euros", "(en €)", "budget", "frais de personnel", "dotation"), "€"),
    (("en semaines",), "semaines"),
    (("en mois", "duree moyenne de la mobilite"), "mois"),
    (("duree moyenne pour obtenir",), "ans"),
    (("heures",), "heures"),
    (("nombre",), "nombre"),
)


def unit_of(label: str) -> str:
    folded = fold(label)
    for words, unit in UNIT_RULES:
        if any(re.search(r"\b" + re.escape(w), folded) for w in words):
            return unit
    return ""


def section_of(code: str) -> str:
    return re.split(r"[.\-]", code)[0]


def main() -> int:
    engine = make_engine()
    titles: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    types: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    query = (
        select(
            documents.c.source,
            cellules.c.code_brut,
            cellules.c.titre_section,
            cellules.c.type_valeur,
            cellules.c.methode,
        )
        .join(documents, documents.c.id == cellules.c.document_id)
        .where(documents.c.statut != "doublon")
    )
    with engine.connect() as conn:
        for source, code_brut, titre, type_valeur, methode in conn.execute(query):
            key = (source, normalize_code(code_brut))
            if methode != TITLE_METHOD:
                titles[key][clean(titre)] += 1
            if type_valeur != "blank":
                types[key][TYPES.get(type_valeur, "texte")] += 1
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "source",
            "code",
            "libelle",
            "section",
            "theme",
            "unite",
            "type_valeur",
            "definition",
            "par_formation",
            "personnel",
        ]
    )
    for source, code in sorted(titles, key=lambda k: (k[0], k[1])):
        label = titles[(source, code)].most_common(1)[0][0] or code
        found = types[(source, code)]
        kind = (
            "mixte"
            if len(found) > 1 and found.most_common(2)[1][1] > 0.2 * found.total()
            else (found.most_common(1)[0][0] if found else "texte")
        )
        section = section_of(code)
        writer.writerow(
            [
                source,
                code,
                label,
                section,
                THEMES[source].get(section, ""),
                unit_of(label),
                kind,
                "",
                str("D*" in code).lower(),
                str((source, code) in PERSONAL).lower(),
            ]
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
