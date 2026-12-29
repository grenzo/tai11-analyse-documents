"""Interface en ligne de commande de l'ingestion (`make ingest`, F1).

tai-ingest documents_brut/            importe tous les PDF du dossier
tai-ingest a.pdf b.pdf --sans-faits   importe sans charger core.fait_valeur
tai-ingest --reextraire documents_brut/  relit les fiches importées par une version plus ancienne
tai-ingest --migrer-seulement         applique les migrations et s'arrête
"""

from __future__ import annotations

import argparse
import logging
import os
import re
import sys
from collections import Counter
from collections.abc import Sequence
from importlib import resources
from pathlib import Path

from alembic import command
from alembic.config import Config

from ingestion.db import ROLE_PASSWORDS, configure_role, database_url, make_engine
from ingestion.facts import load_document_facts, reload_all_facts, sync_catalogue
from ingestion.pipeline import IngestResult, Outcome, ingest_paths, reextract_paths, stale_documents


def alembic_config(url: str | None = None) -> Config:
    script_location = resources.files("ingestion").joinpath("migrations")
    config = Config()
    config.set_main_option("script_location", str(script_location))
    config.attributes["url"] = database_url(url)
    return config


def migrate(url: str | None = None) -> None:
    command.upgrade(alembic_config(url), "head")
    # Mots de passe des rôles du moteur (F17) et de l'API (ADR 0007) : jamais dans les migrations.
    passwords = {role: os.environ.get(variable) for role, variable in ROLE_PASSWORDS.items()}
    if any(passwords.values()):
        with make_engine(url).begin() as conn:
            for role, password in passwords.items():
                if password:
                    configure_role(conn, role, password)


def collect_pdfs(inputs: Sequence[str]) -> list[Path]:
    paths: list[Path] = []
    for item in inputs:
        path = Path(item)
        if path.is_dir():
            paths.extend(sorted(p for p in path.iterdir() if p.suffix.lower() == ".pdf"))
        elif path.suffix.lower() == ".pdf" and path.is_file():
            paths.append(path)
        else:
            msg = f"{item} : ni un PDF ni un dossier"
            raise SystemExit(msg)
    return paths


def is_deposited(path: Path, storage: Path | None) -> bool:
    """PDF non fiable (T9) : dossier de dépôt ou de conservation, ou nommé par son empreinte."""
    folders = [storage, os.environ.get("TAI_STORAGE_DIR"), os.environ.get("TAI_DEPOSIT_DIR")]
    real = path.resolve()
    return bool(re.fullmatch(r"[0-9a-f]{64}\.pdf", real.name, re.IGNORECASE)) or any(
        real.is_relative_to(Path(folder).resolve()) for folder in folders if folder
    )


def _print(result: IngestResult) -> None:
    detail = f" — {result.message}" if result.message else ""
    counts = f"{result.nb_cellules} cellules, {result.nb_faits} faits, {result.duree_s:.1f} s"
    shown = counts if result.outcome in {Outcome.EXTRACTED, Outcome.PENDING_DECISION} else ""
    print(f"{result.outcome.value:13} {result.path.name:32} {shown}{detail}", flush=True)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="tai-ingest", description="Importe des fiches CTI/DEFI dans PostgreSQL."
    )
    parser.add_argument("entrees", nargs="*", help="PDF ou dossiers de PDF")
    parser.add_argument("--database-url", help="URL PostgreSQL (défaut : DATABASE_URL)")
    parser.add_argument(
        "--stockage",
        type=Path,
        default=os.environ.get("TAI_STORAGE_DIR") or None,
        help="dossier où copier les PDF importés (<sha256>.pdf) ; défaut : TAI_STORAGE_DIR",
    )
    parser.add_argument("--sans-faits", action="store_true", help="ne pas charger core.fait_valeur")
    parser.add_argument(
        "--migrer-seulement", action="store_true", help="appliquer les migrations puis s'arrêter"
    )
    parser.add_argument(
        "--processus",
        type=int,
        default=min(4, os.cpu_count() or 1),
        help="nombre d'extractions menées en parallèle (défaut : min(4, nombre de cœurs))",
    )
    parser.add_argument(
        "--recharger-faits",
        action="store_true",
        help="recharger core.fait_valeur pour tous les documents actifs (après une mise à jour du catalogue)",
    )
    parser.add_argument(
        "--reextraire",
        action="store_true",
        help="relire les fiches déjà importées par une version plus ancienne de l'extracteur "
        "(PDF déposés par l'interface : tai-ingest-worker --reextraire)",
    )
    args = parser.parse_args(argv)
    if args.reextraire and (args.sans_faits or args.recharger_faits):
        parser.error("--reextraire recharge déjà les faits : utilisez cette option seule")
    if args.reextraire and any(is_deposited(p, args.stockage) for p in collect_pdfs(args.entrees)):
        parser.error("PDF déposés par l'interface : utilisez tai-ingest-worker --reextraire, qui les isole")
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s : %(message)s")

    migrate(args.database_url)
    if args.migrer_seulement:
        return 0
    if args.recharger_faits:
        with make_engine(args.database_url).begin() as conn:
            print(f"{reload_all_facts(conn)} faits rechargés")
        return 0
    if not args.entrees:
        parser.error("indiquez au moins un PDF ou un dossier")
    engine = make_engine(args.database_url)
    if args.reextraire:
        with engine.begin() as conn:
            sync_catalogue(conn)
        results = reextract_paths(
            engine,
            collect_pdfs(args.entrees),
            facts=load_document_facts,
            on_result=_print,
            workers=args.processus,
        )
        if stale := stale_documents(engine):
            names = ", ".join(name for _, name in stale.values())
            print(f"Encore lues par une autre version de l'extracteur ({len(stale)}) : {names}")
        return _summary(results)
    facts = None
    if not args.sans_faits:
        with engine.begin() as conn:
            sync_catalogue(conn)
        facts = load_document_facts
    results = ingest_paths(
        engine,
        collect_pdfs(args.entrees),
        facts=facts,
        storage_dir=args.stockage,
        on_result=_print,
        workers=args.processus,
    )
    return _summary(results)


def _summary(results: Sequence[IngestResult]) -> int:
    summary = Counter(r.outcome.value for r in results)
    print("Bilan : " + ", ".join(f"{k} {v}" for k, v in sorted(summary.items())))
    return 1 if summary.get(Outcome.ERROR.value) else 0


if __name__ == "__main__":
    sys.exit(main())
