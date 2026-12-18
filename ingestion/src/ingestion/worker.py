"""Worker d'import : traite les demandes de l'interface une par une (F1 à F5, T9 ; ADR 0009).

    tai-ingest-worker            # boucle, une demande à la fois
    tai-ingest-worker --une-fois # traite ce qui attend, puis s'arrête

- Il se connecte avec `INGEST_DATABASE_URL` (rôle `ingest_rw`) et refuse un rôle plus puissant.
- L'API dépose le PDF dans `TAI_DEPOSIT_DIR/<sha256>.pdf` puis ajoute une ligne à
  `depot.demandes` ; le worker vérifie l'empreinte, extrait, enregistre, et range le PDF dans
  `TAI_STORAGE_DIR/<sha256>.pdf`, d'où l'API le sert (F28).
- L'extraction d'un PDF non fiable se fait dans un **processus à part**, tué au bout de
  `TAI_IMPORT_TIMEOUT_S` (300 s) et limité à `MAX_PAGES` pages. La mémoire et le réseau sont
  bornés par le conteneur, en production.
- Une demande interrompue (worker arrêté) est reprise au démarrage, `MAX_ATTEMPTS` fois au plus :
  un PDF qui fait tomber le worker ne le bloque pas pour toujours.
"""

from __future__ import annotations

import argparse
import logging
import multiprocessing
import os
import re
import shutil
import sys
import tempfile
import time
from collections.abc import Callable, Generator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from multiprocessing.connection import Connection as Pipe
from pathlib import Path

from sqlalchemy import Connection, Engine, text

from ingestion.db import make_engine
from ingestion.facts import load_document_facts, sync_catalogue
from ingestion.pipeline import (
    ActivationError,
    Extracted,
    ImportRefusedError,
    IngestResult,
    Outcome,
    activate_document,
    extract_timed,
    ingest_file,
    sha256_file,
    sync_reference_data,
)
from ingestion.plugins import ExtractorPlugin, discover_plugins, read_first_page

log = logging.getLogger(__name__)

URL_ENV = "INGEST_DATABASE_URL"
DEPOSIT_ENV = "TAI_DEPOSIT_DIR"
STORAGE_ENV = "TAI_STORAGE_DIR"
TIMEOUT_ENV = "TAI_IMPORT_TIMEOUT_S"
DEFAULT_TIMEOUT_S = 300.0
MAX_PAGES = 200
MAX_ATTEMPTS = 2
POLL_S = 2.0
LOCK_KEY = 0x7A11_D390  # un seul worker à la fois sur une base
# Même règle que l'API (`tai_api.documents`), revérifiée ici : le nom devient un chemin.
SAFE_NAME = re.compile(r"^[\w][\w .,()'’&+-]{0,150}\.pdf$", re.IGNORECASE)

Extractor = Callable[[Path, Sequence[ExtractorPlugin]], Extracted]


@dataclass(frozen=True)
class Request:
    id: int
    type: str
    sha256: str | None
    nom_fichier: str | None
    document_id: int | None


@dataclass(frozen=True)
class Settings:
    deposit_dir: Path
    storage_dir: Path
    timeout_s: float = DEFAULT_TIMEOUT_S

    @classmethod
    def from_env(cls) -> Settings:
        missing = [name for name in (DEPOSIT_ENV, STORAGE_ENV) if not os.environ.get(name)]
        if missing:
            msg = f"variables requises non définies : {', '.join(missing)}"
            raise RuntimeError(msg)
        return cls(
            deposit_dir=Path(os.environ[DEPOSIT_ENV]),
            storage_dir=Path(os.environ[STORAGE_ENV]),
            timeout_s=float(os.environ.get(TIMEOUT_ENV) or DEFAULT_TIMEOUT_S),
        )


# --- Extraction isolée -------------------------------------------------------------------


def _child(path: Path, plugins: Sequence[ExtractorPlugin], pipe: Pipe) -> None:
    try:
        pages = read_first_page(path).nb_pages
        if pages > MAX_PAGES:
            raise ImportRefusedError(f"{pages} pages : le maximum est de {MAX_PAGES}")
        pipe.send(extract_timed(path, plugins))
    except BaseException as exc:
        # Le texte seul : une exception de pdfminer ne se transmet pas toujours d'un processus à l'autre.
        pipe.send(f"{exc}" if isinstance(exc, ImportRefusedError) else f"{type(exc).__name__} : {exc}")


def extract_isolated(path: Path, plugins: Sequence[ExtractorPlugin], *, timeout_s: float) -> Extracted:
    """Extrait dans un processus à part, tué au bout du délai."""
    context = multiprocessing.get_context("spawn")
    receiver, sender = context.Pipe(duplex=False)
    process = context.Process(target=_child, args=(path, plugins, sender), daemon=True)
    process.start()
    sender.close()  # le receveur voit la fin du canal si le processus meurt sans répondre
    try:
        if not receiver.poll(timeout_s):
            raise ImportRefusedError(f"extraction interrompue après {timeout_s:.0f} s")
        answer = receiver.recv()
    except EOFError:
        raise ImportRefusedError("l'extraction s'est arrêtée (mémoire insuffisante ou PDF abîmé)") from None
    finally:
        receiver.close()
        process.join(timeout=5)
        if process.is_alive():
            process.kill()
            process.join()
    if isinstance(answer, str):
        raise ImportRefusedError(answer)
    extracted: Extracted = answer
    return extracted


# --- File d'attente ----------------------------------------------------------------------


def check_role(conn: Connection) -> None:
    """Refuse de traiter des PDF déposés avec un rôle plus puissant qu'`ingest_rw` (T9)."""
    powerful = conn.execute(
        text(
            "SELECT r.rolsuper OR r.rolbypassrls OR r.rolcreaterole OR "
            "has_schema_privilege(current_user, 'app', 'USAGE') OR "
            "has_schema_privilege(current_user, 'raw', 'CREATE') "
            "FROM pg_roles r WHERE r.rolname = current_user"
        )
    ).scalar_one()
    if powerful:
        msg = f"{URL_ENV} doit utiliser le rôle ingest_rw : le rôle courant a trop de droits"
        raise RuntimeError(msg)


def recover(conn: Connection) -> None:
    """Demandes laissées « en cours » par un worker arrêté : remises en attente, ou abandonnées."""
    conn.execute(
        text(
            "UPDATE depot.demandes SET "
            "statut = CASE WHEN tentatives >= :max THEN 'echec' ELSE 'en_attente' END, "
            "detail = CASE WHEN tentatives >= :max THEN 'import interrompu plusieurs fois' ELSE detail END, "
            "fini_le = CASE WHEN tentatives >= :max THEN now() END "
            "WHERE statut = 'en_cours'"
        ),
        {"max": MAX_ATTEMPTS},
    )


def claim(engine: Engine) -> Request | None:
    """Prend la plus ancienne demande en attente."""
    with engine.begin() as conn:
        row = conn.execute(
            text(
                "UPDATE depot.demandes SET statut = 'en_cours', tentatives = tentatives + 1 "
                "WHERE id = (SELECT id FROM depot.demandes WHERE statut = 'en_attente' "
                "ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED) "
                "RETURNING id, type, sha256, nom_fichier, document_id"
            )
        ).first()
    return Request(*row) if row else None


def finish(
    engine: Engine, request: Request, *, outcome: str | None, detail: str, document_id: int | None
) -> None:
    with engine.begin() as conn:
        conn.execute(
            text(
                "UPDATE depot.demandes SET statut = :statut, resultat = :resultat, detail = :detail, "
                "document_id = COALESCE(:document, document_id), fini_le = now() WHERE id = :id"
            ),
            {
                "statut": "echec" if outcome is None else "terminee",
                "resultat": outcome,
                "detail": detail[:2000],
                "document": document_id,
                "id": request.id,
            },
        )


# --- Traitement --------------------------------------------------------------------------


def _import(engine: Engine, request: Request, settings: Settings, extractor: Extractor) -> IngestResult:
    name, digest = request.nom_fichier or "", request.sha256 or ""
    if not SAFE_NAME.match(name) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ImportRefusedError("nom de fichier ou empreinte non valide")
    deposited = settings.deposit_dir / f"{digest}.pdf"
    if not deposited.is_file():
        raise ImportRefusedError("le fichier déposé est introuvable : importez-le à nouveau")
    if sha256_file(deposited) != digest:
        raise ImportRefusedError("le fichier déposé est abîmé : importez-le à nouveau")
    # Le nom d'origine compte : les plugins y lisent une campagne, et il identifie le document.
    with tempfile.TemporaryDirectory(prefix="tai-import-") as folder:
        path = Path(folder) / name
        shutil.copyfile(deposited, path)
        return ingest_file(
            engine,
            path,
            plugins=discover_plugins(),
            facts=load_document_facts,
            storage_dir=settings.storage_dir,
            extractor=extractor,
        )


def _discard(engine: Engine, request: Request, settings: Settings) -> None:
    """Supprime le fichier déposé, sauf si une autre demande attend le même contenu."""
    if request.type != "import" or not request.sha256:
        return
    with engine.begin() as conn:
        waiting = conn.execute(
            text(
                "SELECT count(*) FROM depot.demandes "
                "WHERE sha256 = :sha AND statut IN ('en_attente', 'en_cours')"
            ),
            {"sha": request.sha256},
        ).scalar_one()
    if not waiting:
        (settings.deposit_dir / f"{request.sha256}.pdf").unlink(missing_ok=True)


def process(
    engine: Engine, request: Request, settings: Settings, *, extractor: Extractor | None = None
) -> None:
    """Traite une demande prise et note son issue ; seule une panne de la base remonte."""

    def isolated(path: Path, plugins: Sequence[ExtractorPlugin]) -> Extracted:
        return extract_isolated(path, plugins, timeout_s=settings.timeout_s)

    try:
        if request.type == "activation":
            if request.document_id is None:
                raise ImportRefusedError("document non précisé")
            activate_document(engine, request.document_id, facts=load_document_facts)
            finish(engine, request, outcome="extrait", detail="", document_id=request.document_id)
        else:
            result = _import(engine, request, settings, extractor or isolated)
            failed = result.outcome is Outcome.ERROR
            finish(
                engine,
                request,
                outcome=None if failed else result.outcome.value,
                detail=result.message,
                document_id=result.document_id,
            )
    except (ImportRefusedError, ActivationError) as refusal:
        finish(engine, request, outcome=None, detail=str(refusal), document_id=None)
    _discard(engine, request, settings)


def drain(engine: Engine, settings: Settings, *, extractor: Extractor | None = None) -> int:
    """Traite toutes les demandes en attente ; renvoie leur nombre."""
    done = 0
    while (request := claim(engine)) is not None:
        log.info("demande %s : %s %s", request.id, request.type, request.nom_fichier or request.document_id)
        process(engine, request, settings, extractor=extractor)
        done += 1
    return done


@contextmanager
def single_worker(engine: Engine) -> Generator[None]:
    """Un seul worker par base : sinon, un redémarrage remettrait en attente le travail d'un autre."""
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
        if not conn.execute(text("SELECT pg_try_advisory_lock(:key)"), {"key": LOCK_KEY}).scalar_one():
            msg = "un autre worker d'import tourne déjà sur cette base"
            raise RuntimeError(msg)
        try:
            yield
        finally:
            conn.execute(text("SELECT pg_advisory_unlock(:key)"), {"key": LOCK_KEY})


def prepare(engine: Engine) -> None:
    with engine.begin() as conn:
        check_role(conn)
        sync_reference_data(conn)
        sync_catalogue(conn)
        recover(conn)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tai-ingest-worker", description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--une-fois", action="store_true", help="traiter ce qui attend, puis s'arrêter")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s : %(message)s")
    url = os.environ.get(URL_ENV)
    if not url:
        print(f"{URL_ENV} n'est pas définie (rôle ingest_rw).", file=sys.stderr)
        return 2
    try:
        settings = Settings.from_env()
    except (RuntimeError, ValueError) as error:
        print(f"Configuration : {error}.", file=sys.stderr)
        return 2
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    engine = make_engine(url)
    with single_worker(engine):
        prepare(engine)
        log.info("worker d'import prêt")
        while True:
            drain(engine, settings)
            if args.une_fois:
                return 0
            time.sleep(POLL_S)


if __name__ == "__main__":
    sys.exit(main())
