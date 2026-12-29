"""Chargement idempotent des documents dans PostgreSQL (F2, F3, F4, F5).

Pour chaque PDF :

1. empreinte sha256 : un contenu déjà extrait n'est jamais retraité ; une autre
   copie du même contenu est enregistrée comme « doublon » ;
2. extraction par le plugin qui reconnaît le document (hors transaction) ;
3. dans une seule transaction : cellules et anomalies dans `raw`, identité du
   document, activation si aucun document actif ne couvre déjà le même triplet
   (école, source, campagne), puis chargement des faits dans `core` ;
4. en cas d'échec : statut « erreur » et détail conservé ; le document sera
   retenté au prochain passage, les autres ne sont pas affectés.

Après une correction de l'extracteur, `reextract_paths` relit les documents déjà
importés avec une version plus ancienne, sans changer leur statut.
"""

from __future__ import annotations

import hashlib
import json
import logging
import shutil
import tempfile
import time
from collections.abc import Callable, Iterable, Sequence
from concurrent.futures import Future, ProcessPoolExecutor, ThreadPoolExecutor
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from pathlib import Path
from typing import Any

from sqlalchemy import Connection, Engine, delete, func, insert, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert

from ingestion.db import cellules, dim_campagne, dim_ecole, documents, extraction_issues, fait_valeur
from ingestion.model import Cell, Extraction, ImportRefusedError, Issue, Severity
from ingestion.plugins import (
    ExtractorPlugin,
    UnknownDocumentError,
    discover_plugins,
    extract_document,
    read_first_page,
    select_plugin,
)
from ingestion.schools import load_schools

log = logging.getLogger(__name__)

# Statuts définitifs : le contenu a été traité, on ne le retraite pas.
FINAL_STATUSES = frozenset({"extrait", "a_decider", "doublon"})


class Outcome(StrEnum):
    EXTRACTED = "extrait"
    PENDING_DECISION = "a_decider"
    DUPLICATE = "doublon"
    ALREADY_DONE = "deja_importe"
    ERROR = "erreur"


@dataclass(frozen=True, slots=True)
class IngestResult:
    path: Path
    outcome: Outcome
    document_id: int | None = None
    nb_cellules: int = 0
    nb_faits: int = 0
    duree_s: float = 0.0
    message: str = ""


FactLoader = Callable[[Connection, int], int]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sync_reference_data(conn: Connection) -> None:
    """Met à jour les écoles connues à partir de `ingestion/data/ecoles.csv`."""
    rows = [
        {
            "code": s.code,
            "nom": s.nom,
            "nom_officiel": s.nom_officiel,
            "ville": s.ville,
            "academie": s.academie,
            "reseau_polytech": s.reseau_polytech,
        }
        for s in load_schools()
    ]
    stmt = pg_insert(dim_ecole).values(rows)
    conn.execute(
        stmt.on_conflict_do_update(
            index_elements=[dim_ecole.c.code],
            set_={
                c: stmt.excluded[c] for c in ("nom", "nom_officiel", "ville", "academie", "reseau_polytech")
            },
        )
    )


def _json(value: str, default: Any) -> Any:
    try:
        return json.loads(value) if value else default
    except json.JSONDecodeError:
        return {"brut": value}


def _decimal(value: float | None) -> Decimal | None:
    return None if value is None else Decimal(repr(value))


def cell_rows(document_id: int, cells: Sequence[Cell]) -> list[dict[str, Any]]:
    return [
        {
            "document_id": document_id,
            "rang": rang,
            "page": c.page,
            "code_brut": c.code_brut,
            "section_majeure": c.section_majeure,
            "titre_section_majeure": c.titre_section_majeure,
            "sous_section": c.sous_section,
            "population": c.population,
            "titre_section": c.titre_section,
            "titre_tableau": c.titre_tableau,
            "ligne_groupe": c.ligne_groupe,
            "ligne": c.ligne,
            "colonne_groupe": c.colonne_groupe,
            "colonne": c.colonne,
            "colonne_chemin": c.colonne_chemin,
            "entetes": _json(c.entetes_json, []),
            "nombres": _json(c.nombres_json, []),
            "contexte": _json(c.contexte_json, {}),
            "valeur_texte": c.valeur_texte,
            "valeur_num": _decimal(c.valeur_num),
            "type_valeur": c.type_valeur,
            "methode": c.methode,
            "confiance": c.confiance,
        }
        for rang, c in enumerate(cells, start=1)
    ]


def add_issues(conn: Connection, document_id: int, issues: Iterable[Issue]) -> None:
    rows = [
        {
            "document_id": document_id,
            "page": i.page,
            "section_code": i.section_code,
            "code": i.code,
            "gravite": str(i.severity),
            "message": i.message,
        }
        for i in issues
    ]
    if rows:
        conn.execute(insert(extraction_issues), rows)


def _register(engine: Engine, path: Path, digest: str) -> tuple[int | None, IngestResult | None]:
    """Crée ou reprend la ligne du document. Renvoie (id à extraire, résultat si rien à faire)."""
    with engine.begin() as conn:
        same_file = conn.execute(
            select(documents.c.id, documents.c.statut).where(
                documents.c.sha256 == digest, documents.c.nom_fichier == path.name
            )
        ).first()
        original = conn.execute(
            select(documents.c.id, documents.c.nom_fichier, documents.c.statut).where(
                documents.c.sha256 == digest, documents.c.statut != "doublon"
            )
        ).first()
        # La copie d'un document en erreur n'est pas un doublon : elle relance son extraction.
        failed = original is not None and original.statut == "erreur"
        if same_file is not None and same_file.statut in FINAL_STATUSES and not failed:
            return None, IngestResult(path, Outcome.ALREADY_DONE, same_file.id, message="déjà importé")
        if original is not None and original.nom_fichier != path.name and not failed:
            message = f"contenu identique à {original.nom_fichier} (document {original.id})"
            doc_id = conn.execute(
                insert(documents)
                .values(
                    sha256=digest,
                    nom_fichier=path.name,
                    source=conn.execute(
                        select(documents.c.source).where(documents.c.id == original.id)
                    ).scalar_one(),
                    statut="doublon",
                    statut_detail=message,
                    doublon_de=original.id,
                )
                .returning(documents.c.id)
            ).scalar_one()
            return None, IngestResult(path, Outcome.DUPLICATE, doc_id, message=message)
        if original is not None:
            # Même contenu, resté « en_attente », « en_cours » ou « erreur » : on le reprend.
            conn.execute(delete(cellules).where(cellules.c.document_id == original.id))
            conn.execute(delete(extraction_issues).where(extraction_issues.c.document_id == original.id))
            conn.execute(
                update(documents)
                .where(documents.c.id == original.id)
                # Nom du nouveau dépôt, sauf s'il est déjà celui d'une copie enregistrée.
                .values(
                    statut="en_cours",
                    statut_detail="",
                    nom_fichier=path.name if same_file is None else original.nom_fichier,
                )
            )
            return int(original.id), None
        doc_id = conn.execute(
            insert(documents)
            .values(sha256=digest, nom_fichier=path.name, source="inconnue", statut="en_cours")
            .returning(documents.c.id)
        ).scalar_one()
        return int(doc_id), None


def _store(
    engine: Engine,
    document_id: int,
    *,
    plugin_version: str,
    extraction: Extraction,
    duree_s: float,
    facts: FactLoader | None,
) -> tuple[Outcome, int, str]:
    meta = extraction.meta
    with engine.begin() as conn:
        conn.execute(insert(cellules), cell_rows(document_id, extraction.cells))
        add_issues(conn, document_id, extraction.issues)
        identified = meta.ecole is not None and meta.campagne is not None
        competitor = None
        if identified:
            competitor = conn.execute(
                select(documents.c.id, documents.c.nom_fichier)
                .where(
                    documents.c.actif,
                    documents.c.ecole == meta.ecole,
                    documents.c.source == meta.source,
                    documents.c.campagne == meta.campagne,
                    documents.c.id != document_id,
                )
                .with_for_update()
            ).first()
        if not identified:
            outcome, detail = (
                Outcome.PENDING_DECISION,
                "école ou campagne non reconnue : document à rattacher",
            )
        elif competitor is not None:
            outcome = Outcome.PENDING_DECISION
            detail = (
                f"{meta.ecole} {meta.source.upper()} {meta.campagne} déjà couvert par "
                f"{competitor.nom_fichier} (document {competitor.id}) : à départager, aucune valeur chargée"
            )
            add_issues(conn, document_id, [Issue("document_concurrent", detail, Severity.WARNING)])
        else:
            outcome, detail = Outcome.EXTRACTED, ""
        actif = outcome is Outcome.EXTRACTED
        if meta.campagne is not None:
            conn.execute(
                pg_insert(dim_campagne)
                .values(annee=meta.campagne, libelle=f"Campagne {meta.campagne}")
                .on_conflict_do_nothing()
            )
        conn.execute(
            update(documents)
            .where(documents.c.id == document_id)
            .values(
                source=meta.source,
                ecole=meta.ecole,
                campagne=meta.campagne,
                campagne_nom_fichier=meta.campagne_nom_fichier,
                etablissement=meta.etablissement,
                nb_pages=meta.nb_pages,
                statut=str(outcome),
                statut_detail=detail,
                actif=actif,
                version_extracteur=plugin_version,
                nb_cellules=len(extraction.cells),
                duree_extraction_s=round(duree_s, 3),
                extrait_le=func.now(),
            )
        )
        # Une copie enregistrée avant la fin de cette extraction (import parallèle)
        # porte encore la source « inconnue ».
        conn.execute(
            update(documents).where(documents.c.doublon_de == document_id).values(source=meta.source)
        )
        nb_faits = facts(conn, document_id) if actif and facts is not None else 0
    return outcome, nb_faits, detail


Extracted = tuple[str, Extraction, float]


def extract_timed(path: Path, plugins: Sequence[ExtractorPlugin]) -> Extracted:
    """Extraction seule (sans base) : exécutable dans un autre processus."""
    start = time.monotonic()
    plugin_name, extraction = extract_document(path, plugins)
    return plugin_name, extraction, time.monotonic() - start


def keep_pdf(path: Path, digest: str, storage_dir: Path | None) -> None:
    """Range le PDF sous son empreinte, pour que l'API puisse l'ouvrir à la page citée (F6, F28)."""
    if storage_dir is None:
        return
    target = storage_dir / f"{digest}.pdf"
    if target.exists():
        return
    try:
        storage_dir.mkdir(parents=True, exist_ok=True)
        partial = storage_dir / f"{digest}.part"
        shutil.copyfile(path, partial)
        partial.replace(target)  # jamais de PDF à moitié copié sous son nom définitif
    except OSError:
        # Disque plein, droits : les valeurs sont en base, le PDF se rangera au prochain import.
        log.exception("PDF non conservé : %s", path.name)


class ActivationError(ValueError):
    """Document impossible à activer ; le message s'adresse à l'utilisateur."""


def activate_document(engine: Engine, document_id: int, *, facts: FactLoader) -> int:
    """Retient un document « à départager » : il devient actif, son concurrent redevient à départager (F4).

    Tout se fait dans une transaction : à aucun moment les deux documents, ni aucun des deux, ne
    sont comptés. Renvoie le nombre de faits chargés.
    """
    with engine.begin() as conn:
        target = conn.execute(
            select(documents).where(documents.c.id == document_id).with_for_update()
        ).first()
        if target is None:
            raise ActivationError("document introuvable")
        if target.statut != "a_decider":
            raise ActivationError("ce document n'attend pas de décision")
        if target.ecole is None or target.campagne is None:
            raise ActivationError("école ou campagne non reconnue : ce document ne peut pas être activé")
        competitor = conn.execute(
            select(documents.c.id)
            .where(
                documents.c.actif,
                documents.c.ecole == target.ecole,
                documents.c.source == target.source,
                documents.c.campagne == target.campagne,
            )
            .with_for_update()
        ).scalar_one_or_none()
        if competitor is not None:
            conn.execute(
                update(documents)
                .where(documents.c.id == competitor)
                .values(
                    actif=False,
                    statut="a_decider",
                    statut_detail=f"remplacé par {target.nom_fichier} (document {document_id})",
                )
            )
            facts(conn, competitor)  # document inactif : retire ses faits
            detail = f"écarté au profit de {target.nom_fichier} (document {document_id})"
            add_issues(conn, competitor, [Issue("document_concurrent", detail, Severity.WARNING)])
        conn.execute(
            delete(extraction_issues).where(
                extraction_issues.c.document_id == document_id,
                extraction_issues.c.code == "document_concurrent",
            )
        )
        conn.execute(
            update(documents)
            .where(documents.c.id == document_id)
            .values(actif=True, statut="extrait", statut_detail="")
        )
        return facts(conn, document_id)


def _complete(
    engine: Engine,
    path: Path,
    digest: str,
    document_id: int,
    *,
    run: Callable[[], Extracted],
    plugins: Sequence[ExtractorPlugin],
    facts: FactLoader | None,
    storage_dir: Path | None,
) -> IngestResult:
    """Récupère l'extraction (`run`) puis l'enregistre ; un échec devient un résultat « erreur »."""
    start = time.monotonic()
    try:
        plugin_name, extraction, duree = run()
        version = next(p.version for p in plugins if p.name == plugin_name)
        outcome, nb_faits, detail = _store(
            engine, document_id, plugin_version=version, extraction=extraction, duree_s=duree, facts=facts
        )
    except Exception as exc:
        log.exception("Échec de l'import de %s", path.name)
        # Lu par tous les comptes (F5) : ni SQL, ni chemin, ni valeur ; le détail est dans le journal.
        known = isinstance(exc, ImportRefusedError | UnknownDocumentError)
        message = str(exc) if known else f"extraction impossible ({type(exc).__name__})"
        with engine.begin() as conn:
            conn.execute(
                update(documents)
                .where(documents.c.id == document_id)
                .values(statut="erreur", statut_detail=message[:2000], actif=False)
            )
            add_issues(conn, document_id, [Issue("echec_import", message[:2000], Severity.ERROR)])
        return IngestResult(
            path, Outcome.ERROR, document_id, duree_s=time.monotonic() - start, message=message
        )
    keep_pdf(path, digest, storage_dir)
    return IngestResult(
        path,
        outcome,
        document_id,
        nb_cellules=len(extraction.cells),
        nb_faits=nb_faits,
        duree_s=round(duree, 2),
        message=detail,
    )


def ingest_file(
    engine: Engine,
    path: Path,
    *,
    plugins: Sequence[ExtractorPlugin],
    facts: FactLoader | None = None,
    storage_dir: Path | None = None,
    extractor: Callable[[Path, Sequence[ExtractorPlugin]], Extracted] = extract_timed,
) -> IngestResult:
    """Importe un PDF. Ne lève pas d'exception : un échec devient un résultat « erreur »."""
    digest = sha256_file(path)
    document_id, done = _register(engine, path, digest)
    if done is not None or document_id is None:
        # Déjà importé, peut-être avant que les PDF soient conservés : rien à refaire, sauf le ranger.
        keep_pdf(path, digest, storage_dir)
        return done or IngestResult(path, Outcome.ERROR, message="enregistrement impossible")
    return _complete(
        engine,
        path,
        digest,
        document_id,
        run=lambda: extractor(path, plugins),
        plugins=plugins,
        facts=facts,
        storage_dir=storage_dir,
    )


def ordered_for_import(paths: Iterable[Path], plugins: Sequence[ExtractorPlugin]) -> list[Path]:
    """Ordre d'import déterministe : les fichiers dont le nom est cohérent avec la
    campagne lue dans la fiche passent en premier, pour qu'ils deviennent le
    document actif en cas de concurrence (cas des deux fiches Dijon 2026)."""

    def key(path: Path) -> tuple[bool, str]:
        try:
            first = read_first_page(path)
            meta = select_plugin(first, plugins).read_meta(first)
        except Exception:
            return (True, path.name)
        mismatch = meta.campagne_nom_fichier is not None and meta.campagne_nom_fichier != meta.campagne
        return (mismatch, path.name)

    return sorted(paths, key=key)


def ingest_paths(
    engine: Engine,
    paths: Iterable[Path],
    *,
    plugins: Sequence[ExtractorPlugin] | None = None,
    facts: FactLoader | None = None,
    storage_dir: Path | None = None,
    on_result: Callable[[IngestResult], None] | None = None,
    workers: int = 1,
) -> list[IngestResult]:
    """Importe plusieurs PDF, chacun dans ses propres transactions.

    Avec `workers > 1`, les extractions (le plus long) tournent dans des processus
    séparés ; l'enregistrement en base reste séquentiel et suit l'ordre de
    `ordered_for_import`, si bien que le résultat est le même qu'en série.
    """
    active_plugins = list(plugins) if plugins is not None else discover_plugins()
    with engine.begin() as conn:
        sync_reference_data(conn)
    ordered = ordered_for_import(paths, active_plugins)
    results: list[IngestResult] = []

    def emit(result: IngestResult) -> None:
        results.append(result)
        if on_result is not None:
            on_result(result)

    if workers <= 1:
        for path in ordered:
            emit(ingest_file(engine, path, plugins=active_plugins, facts=facts, storage_dir=storage_dir))
        return results

    with ProcessPoolExecutor(max_workers=workers) as pool:
        queue: list[tuple[Path, str, int | None, IngestResult | Future[Extracted]]] = []
        for path in ordered:
            digest = sha256_file(path)
            document_id, done = _register(engine, path, digest)
            if done is not None or document_id is None:
                keep_pdf(path, digest, storage_dir)
                queue.append(
                    (
                        path,
                        digest,
                        None,
                        done or IngestResult(path, Outcome.ERROR, message="enregistrement impossible"),
                    )
                )
            else:
                queue.append((path, digest, document_id, pool.submit(extract_timed, path, active_plugins)))
        for path, digest, document_id, item in queue:
            if isinstance(item, IngestResult) or document_id is None:
                emit(item if isinstance(item, IngestResult) else IngestResult(path, Outcome.ERROR))
                continue
            emit(
                _complete(
                    engine,
                    path,
                    digest,
                    document_id,
                    run=item.result,
                    plugins=active_plugins,
                    facts=facts,
                    storage_dir=storage_dir,
                )
            )
    return results


def extract_named(
    path: Path,
    name: str,
    plugins: Sequence[ExtractorPlugin],
    extractor: Callable[[Path, Sequence[ExtractorPlugin]], Extracted] = extract_timed,
) -> Extracted:
    """Extraction sous le nom d'origine : un PDF conservé s'appelle `<sha256>.pdf`, or le nom est contrôlé."""
    if path.name == name:
        return extractor(path, plugins)
    with tempfile.TemporaryDirectory(prefix="tai-relecture-") as folder:
        copy = Path(folder) / Path(name).name
        shutil.copyfile(path, copy)
        return extractor(copy, plugins)


class IdentityChangedError(ValueError):
    """La nouvelle lecture ne donne plus la même fiche ; le message s'adresse à l'administrateur."""


def _replace_extraction(
    engine: Engine,
    document_id: int,
    *,
    plugin_version: str,
    extraction: Extraction,
    duree_s: float,
    facts: FactLoader,
) -> tuple[Outcome, int]:
    """Remplace cellules, anomalies et faits d'un document en une transaction, statut inchangé."""
    meta = extraction.meta
    with engine.begin() as conn:
        doc = conn.execute(select(documents).where(documents.c.id == document_id).with_for_update()).one()
        if (doc.source, doc.ecole, doc.campagne) != (meta.source, meta.ecole, meta.campagne):
            raise IdentityChangedError(
                f"lue comme {meta.ecole} {meta.source} {meta.campagne}, enregistrée comme "
                f"{doc.ecole} {doc.source} {doc.campagne} : anciennes valeurs conservées"
            )
        conn.execute(delete(fait_valeur).where(fait_valeur.c.document_id == document_id))
        conn.execute(delete(cellules).where(cellules.c.document_id == document_id))
        conn.execute(
            delete(extraction_issues).where(
                extraction_issues.c.document_id == document_id,
                extraction_issues.c.code != "document_concurrent",
            )
        )
        conn.execute(insert(cellules), cell_rows(document_id, extraction.cells))
        add_issues(conn, document_id, extraction.issues)
        conn.execute(
            update(documents)
            .where(documents.c.id == document_id)
            .values(
                version_extracteur=plugin_version,
                nb_cellules=len(extraction.cells),
                duree_extraction_s=round(duree_s, 3),
                extrait_le=func.now(),
            )
        )
        return Outcome(doc.statut), facts(conn, document_id)


def reextract_paths(
    engine: Engine,
    paths: Iterable[Path],
    *,
    facts: FactLoader,
    plugins: Sequence[ExtractorPlugin] | None = None,
    on_result: Callable[[IngestResult], None] | None = None,
    workers: int = 1,
    extractor: Callable[[Path, Sequence[ExtractorPlugin]], Extracted] | None = None,
) -> list[IngestResult]:
    """Relit les documents déjà importés par une autre version de l'extracteur.

    Un échec laisse les anciennes valeurs en place. Un PDF jamais importé, ou déjà lu par la
    version actuelle, est laissé tel quel. `extractor` remplace l'extraction en processus parallèles :
    le worker y passe la sienne, isolée, et lit une fiche à la fois.
    """
    active_plugins = list(plugins) if plugins is not None else discover_plugins()
    versions = {p.name: p.version for p in active_plugins}
    results: list[IngestResult] = []
    seen: set[int] = set()

    def emit(result: IngestResult) -> None:
        results.append(result)
        if on_result is not None:
            on_result(result)

    executor = (
        ProcessPoolExecutor(max_workers=max(1, workers)) if extractor is None else ThreadPoolExecutor(1)
    )
    with executor as pool:
        queue: list[tuple[Path, int, Future[Extracted]]] = []
        for path in paths:
            with engine.connect() as conn:
                doc = conn.execute(
                    select(documents).where(
                        documents.c.sha256 == sha256_file(path),
                        documents.c.statut.in_([Outcome.EXTRACTED, Outcome.PENDING_DECISION]),
                    )
                ).first()
            if doc is None:
                emit(IngestResult(path, Outcome.ALREADY_DONE, message="jamais importé : rien à relire"))
            elif doc.id in seen or doc.version_extracteur == versions.get(doc.source):
                emit(IngestResult(path, Outcome.ALREADY_DONE, doc.id, message="déjà à jour"))
            else:
                seen.add(doc.id)
                queue.append(
                    (
                        path,
                        doc.id,
                        pool.submit(
                            extract_named, path, doc.nom_fichier, active_plugins, extractor or extract_timed
                        ),
                    )
                )
        for path, document_id, future in queue:
            try:
                name, extraction, duree = future.result()
                outcome, nb_faits = _replace_extraction(
                    engine,
                    document_id,
                    plugin_version=versions[name],
                    extraction=extraction,
                    duree_s=duree,
                    facts=facts,
                )
            except Exception as exc:
                log.exception("Échec de la réextraction de %s", path.name)
                detail = (
                    str(exc)
                    if isinstance(exc, IdentityChangedError | ImportRefusedError)
                    else type(exc).__name__
                )
                emit(
                    IngestResult(
                        path, Outcome.ERROR, document_id, message=f"réextraction impossible ({detail})"
                    )
                )
                continue
            emit(
                IngestResult(
                    path,
                    outcome,
                    document_id,
                    nb_cellules=len(extraction.cells),
                    nb_faits=nb_faits,
                    duree_s=duree,
                )
            )
    return results
