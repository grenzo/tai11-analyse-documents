"""Chargement des faits : `raw.cellules` d'un document actif → `core.fait_valeur`.

Appelé par le pipeline dans la transaction qui active le document ; peut aussi
être rejoué seul (`reload_all_facts`) après une modification du catalogue ou des
règles de `normalize.py`.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal
from functools import cache
from importlib import resources
from typing import Any

from sqlalchemy import Connection, delete, insert, select
from sqlalchemy.dialects.postgresql import insert as pg_insert

from ingestion.db import (
    cellules,
    correspondance_code,
    dim_formation,
    dim_indicateur,
    documents,
    extraction_issues,
    fait_valeur,
    formation_indice,
)
from ingestion.model import Issue, Severity
from ingestion.normalize import (
    coordinates,
    diploma_index,
    formation_key,
    has_sex_axis,
    normalize_code,
    specialty,
    split_path,
)
from ingestion.plugins.cti import TITLE_METHOD

# Titres de sous-section répétés par diplôme : leurs « valeurs » sont des
# fragments d'intitulé, déjà reconstitués par le plugin CTI (II.1-Dn-1).
HEADING_CODES = frozenset({"II.1.D*", "II.2.D*", "VII.D*", "VIII.D*"})
# Rubrique dont seule la version reconstituée par le plugin est fiable.
TITLE_CODE = "II.1-D*-1"
# Colonnes ajoutées par l'extracteur DEFI pour tracer sa lecture d'une période : pas des données.
TRACE_COLUMNS = frozenset(
    {
        "Statut d'analyse de la période",
        "Confiance d'analyse de la période",
        "Note d'analyse de la période",
    }
)
LOADER_ISSUE_CODES = ("indicateur_inconnu", "formation_inconnue")


@dataclass(frozen=True, slots=True)
class IndicatorRow:
    source: str
    code: str
    libelle: str
    section: str
    theme: str
    unite: str
    type_valeur: str
    definition: str
    par_formation: bool
    personnel: bool


@cache
def catalogue() -> tuple[IndicatorRow, ...]:
    """Catalogue des indicateurs (`ingestion/data/indicateurs.csv`)."""
    text = resources.files("ingestion.data").joinpath("indicateurs.csv").read_text(encoding="utf-8")
    return tuple(
        IndicatorRow(
            source=row["source"],
            code=row["code"],
            libelle=row["libelle"],
            section=row["section"],
            theme=row["theme"],
            unite=row["unite"],
            type_valeur=row["type_valeur"],
            definition=row["definition"],
            par_formation=row["par_formation"] == "true",
            personnel=row["personnel"] == "true",
        )
        for row in csv.DictReader(text.splitlines())
    )


@cache
def correspondences() -> tuple[tuple[str, int, str, str], ...]:
    """(source, campagne, code brut normalisé, code de l'indicateur) : `correspondances.csv`."""
    text = resources.files("ingestion.data").joinpath("correspondances.csv").read_text(encoding="utf-8")
    return tuple(
        (row["source"], int(row["campagne"]), row["code_brut"], row["indicateur"])
        for row in csv.DictReader(text.splitlines())
    )


def sync_catalogue(conn: Connection) -> None:
    """Met à jour `core.dim_indicateur` et `core.correspondance_code` depuis les fichiers du paquet."""
    rows = [_asdict(r) for r in catalogue()]
    stmt = pg_insert(dim_indicateur).values(rows)
    updatable = [c for c in rows[0] if c not in {"source", "code"}]
    conn.execute(
        stmt.on_conflict_do_update(
            index_elements=[dim_indicateur.c.source, dim_indicateur.c.code],
            set_={c: stmt.excluded[c] for c in updatable},
        )
    )
    ids = {(r.source, r.code): r.id for r in conn.execute(select(dim_indicateur))}
    mapping = [
        {"source": s, "campagne": c, "code_brut_normalise": raw, "indicateur_id": ids[(s, target)]}
        for s, c, raw, target in correspondences()
    ]
    if mapping:
        stmt2 = pg_insert(correspondance_code).values(mapping)
        conn.execute(
            stmt2.on_conflict_do_update(
                index_elements=[
                    correspondance_code.c.source,
                    correspondance_code.c.campagne,
                    correspondance_code.c.code_brut_normalise,
                ],
                set_={"indicateur_id": stmt2.excluded.indicateur_id},
            )
        )


def _asdict(row: IndicatorRow) -> dict[str, Any]:
    return {name: getattr(row, name) for name in IndicatorRow.__slots__}


def _register_formations(
    conn: Connection, document_id: int, ecole: str, cells: Iterable[Any]
) -> dict[str, int]:
    """Crée les formations citées par les intitulés reconstitués ; renvoie indice → formation."""
    by_index: dict[str, int] = {}
    for cell in cells:
        if cell.methode != TITLE_METHOD:
            continue
        index = diploma_index(cell.code_brut)
        key = formation_key(cell.valeur_texte)
        if index is None or not key:
            continue
        stmt = pg_insert(dim_formation).values(
            ecole=ecole, intitule=specialty(cell.valeur_texte), intitule_normalise=key
        )
        formation_id = conn.execute(
            stmt.on_conflict_do_update(
                index_elements=[dim_formation.c.ecole, dim_formation.c.intitule_normalise],
                set_={"intitule": stmt.excluded.intitule},
            ).returning(dim_formation.c.id)
        ).scalar_one()
        by_index[index] = int(formation_id)
    if by_index:
        links = pg_insert(formation_indice).values(
            [{"document_id": document_id, "indice": i, "formation_id": f} for i, f in by_index.items()]
        )
        conn.execute(
            links.on_conflict_do_update(
                index_elements=[formation_indice.c.document_id, formation_indice.c.indice],
                set_={"formation_id": links.excluded.formation_id},
            )
        )
    return by_index


def is_loadable(cell: Any) -> bool:
    """Vrai si la cellule porte une donnée de la fiche : ni case vide, ni titre, ni trace de lecture."""
    text = str(cell.valeur_texte).strip()
    if cell.type_valeur == "blank" or not text or text.endswith(":"):  # « 1ère année (L3) : » sans réponse
        return False
    code = normalize_code(cell.code_brut)
    if code in HEADING_CODES or cell.colonne in TRACE_COLUMNS:
        return False
    return code != TITLE_CODE or cell.methode == TITLE_METHOD


def load_document_facts(conn: Connection, document_id: int) -> int:
    """(Re)charge les faits d'un document actif. Renvoie le nombre de faits."""
    doc = conn.execute(select(documents).where(documents.c.id == document_id)).one()
    conn.execute(delete(fait_valeur).where(fait_valeur.c.document_id == document_id))
    conn.execute(
        delete(extraction_issues).where(
            extraction_issues.c.document_id == document_id,
            extraction_issues.c.code.in_(LOADER_ISSUE_CODES),
        )
    )
    if not doc.actif:
        return 0
    cells = conn.execute(
        select(cellules).where(cellules.c.document_id == document_id).order_by(cellules.c.rang)
    ).all()
    formations = _register_formations(conn, document_id, doc.ecole, cells)
    indicators = {
        r.code: r.id
        for r in conn.execute(select(dim_indicateur).where(dim_indicateur.c.source == doc.source))
    }
    renumbered = {
        r.code_brut_normalise: r.indicateur_id
        for r in conn.execute(
            select(correspondance_code).where(
                correspondance_code.c.source == doc.source, correspondance_code.c.campagne == doc.campagne
            )
        )
    }

    # Axes ventilés par sexe, par rubrique brute du document.
    row_labels: dict[str, set[str]] = defaultdict(set)
    col_labels: dict[str, set[str]] = defaultdict(set)
    for cell in cells:
        row_labels[cell.code_brut].update([cell.ligne_groupe, cell.ligne])
        parts = split_path(cell.colonne_chemin)
        if parts:
            col_labels[cell.code_brut].add(parts[-1])

    rows: list[dict[str, Any]] = []
    unknown_codes: dict[str, int] = {}
    unknown_formations: dict[str, int] = {}
    for cell in cells:
        code = normalize_code(cell.code_brut)
        if not is_loadable(cell):
            continue
        indicator_id = renumbered.get(code) or indicators.get(code)
        if indicator_id is None:
            unknown_codes.setdefault(code, cell.page)
            continue
        index = diploma_index(cell.code_brut)
        formation_id = formations.get(index) if index else None
        if index and formation_id is None:
            unknown_formations.setdefault(index, cell.page)
        coords = coordinates(
            [p for p in (cell.ligne_groupe, cell.ligne) if p],
            split_path(cell.colonne_chemin),
            rows_by_sex=has_sex_axis(row_labels[cell.code_brut]),
            columns_by_sex=has_sex_axis(col_labels[cell.code_brut]),
        )
        rows.append(
            {
                "cellule_id": cell.id,
                "document_id": document_id,
                "ecole": doc.ecole,
                "campagne": doc.campagne,
                "source": doc.source,
                "indicateur_id": indicator_id,
                "formation_id": formation_id,
                "voie": coords.voie,
                "sexe": coords.sexe,
                "ligne": coords.ligne,
                "colonne": coords.colonne,
                "valeur_num": None if cell.valeur_num is None else Decimal(cell.valeur_num),
                "valeur_texte": cell.valeur_texte,
                "page": cell.page,
            }
        )
    if rows:
        conn.execute(insert(fait_valeur), rows)
    issues = [
        Issue("indicateur_inconnu", f"Rubrique {code} absente du catalogue : valeurs non chargées", page=page)
        for code, page in sorted(unknown_codes.items())
    ] + [
        Issue("formation_inconnue", f"Intitulé du diplôme {index} introuvable", Severity.WARNING, page)
        for index, page in sorted(unknown_formations.items())
    ]
    if issues:
        conn.execute(
            insert(extraction_issues),
            [
                {
                    "document_id": document_id,
                    "page": i.page,
                    "section_code": "",
                    "code": i.code,
                    "gravite": str(i.severity),
                    "message": i.message,
                }
                for i in issues
            ],
        )
    return len(rows)


def reload_all_facts(conn: Connection) -> int:
    """Recharge les faits de tous les documents actifs (après une mise à jour du catalogue)."""
    sync_catalogue(conn)
    ids = conn.execute(select(documents.c.id).where(documents.c.actif).order_by(documents.c.id)).scalars()
    return sum(load_document_facts(conn, doc_id) for doc_id in list(ids))
