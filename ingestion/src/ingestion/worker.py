"""Worker d'import : traite les demandes de l'interface une par une (F1 à F5, T9 ; ADR 0009).

    tai-ingest-worker            # boucle, une demande à la fois
    tai-ingest-worker --une-fois # traite ce qui attend, puis s'arrête
    tai-ingest-worker --reextraire # relit les PDF conservés dont l'extracteur a changé, puis s'arrête

- Il se connecte avec `INGEST_DATABASE_URL` (rôle `ingest_rw`) et refuse un rôle plus puissant.
- L'API dépose le PDF dans `TAI_DEPOSIT_DIR/<sha256>.pdf` puis ajoute une ligne à
  `depot.demandes` ; le worker vérifie l'empreinte, extrait, enregistre, et range le PDF dans
  `TAI_STORAGE_DIR/<sha256>.pdf`, d'où l'API le sert (F28).
- L'extraction d'un PDF non fiable se fait dans un processus jetable (`isolated.py`), tué au bout de
  `TAI_IMPORT_TIMEOUT_S` (300 s).
- Un échec, quel qu'il soit, est noté sur la demande ; seule une panne de la base arrête le worker.
- Une demande interrompue (worker arrêté) est reprise au démarrage, `MAX_ATTEMPTS` fois au plus :
  un PDF qui fait tomber le worker ne le bloque pas pour toujours.
"""

from __future__ import annotations

import argparse
import contextlib
import logging
import os
import re
import shutil
import sys
import tempfile
import time
from collections.abc import Callable, Generator, Sequence
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import Connection, Engine, text

from ingestion.db import make_engine
from ingestion.facts import load_document_facts, sync_catalogue
from ingestion.isolated import extract_isolated
from ingestion.model import ImportRefusedError
from ingestion.pipeline import (
    ActivationError,
    Extracted,
    IngestResult,
    Outcome,
    activate_document,
    ingest_file,
    reextract_paths,
    sha256_file,
    stale_documents,
    sync_reference_data,
)
from ingestion.plugins import ExtractorPlugin, discover_plugins

log = logging.getLogger(__name__)

URL_ENV = "INGEST_DATABASE_URL"
DEPOSIT_ENV = "TAI_DEPOSIT_DIR"
STORAGE_ENV = "TAI_STORAGE_DIR"
TIMEOUT_ENV = "TAI_IMPORT_TIMEOUT_S"
DEFAULT_TIMEOUT_S = 300.0
MAX_ATTEMPTS = 2
POLL_S = 2.0
SWEEP_S = 3600.0  # ménage du dossier de dépôt ; âge minimal d'un fichier oublié
LOCK_KEY = 0x7A11_D390  # un seul worker à la fois sur une base
# Même règle que l'API (`tai_api.documents`), revérifiée ici : le nom devient un chemin.
SAFE_NAME = re.compile(r"^[\w][\w .,()'’&+-]*\.pdf$", re.IGNORECASE)
MAX_NAME_BYTES = 200  # un nom de fichier Linux a 255 octets au plus, et « é » en prend deux
ABANDONED_MESSAGE = "import interrompu plusieurs fois"
UNEXPECTED_MESSAGE = "erreur inattendue : voir le journal du worker"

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


def valid_name(name: str) -> bool:
    return SAFE_NAME.match(name) is not None and len(name.encode()) <= MAX_NAME_BYTES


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


def _lock_queue(conn: Connection) -> None:
    """Même verrou que l'API : aucun fichier n'est déposé ni supprimé pendant qu'on regarde la file."""
    conn.execute(text("SELECT pg_advisory_xact_lock(hashtextextended('depot.demandes', 0))"))


def _unlink(path: Path) -> None:
    try:
        path.unlink(missing_ok=True)
    except OSError as error:
        # Dossier non inscriptible par le worker : à régler, sans perdre l'import pour autant.
        log.error("fichier déposé non supprimé (%s) : %s", type(error).__name__, path.name)


def _discard(engine: Engine, request: Request, settings: Settings) -> None:
    """Supprime le fichier déposé, sauf si une autre demande attend le même contenu."""
    if request.type != "import" or not re.fullmatch(r"[0-9a-f]{64}", request.sha256 or ""):
        return
    with engine.begin() as conn:
        _lock_queue(conn)
        waiting = conn.execute(
            text(
                "SELECT count(*) FROM depot.demandes "
                "WHERE sha256 = :sha AND statut IN ('en_attente', 'en_cours')"
            ),
            {"sha": request.sha256},
        ).scalar_one()
        if not waiting:
            _unlink(settings.deposit_dir / f"{request.sha256}.pdf")


def recover(engine: Engine, settings: Settings) -> None:
    """Demandes laissées « en cours » par un worker arrêté : remises en attente, ou abandonnées."""
    with engine.begin() as conn:
        abandoned = conn.execute(
            text(
                "UPDATE depot.demandes SET statut = 'echec', detail = :detail, fini_le = now() "
                "WHERE statut = 'en_cours' AND tentatives >= :max "
                "RETURNING id, type, sha256, nom_fichier, document_id"
            ),
            {"max": MAX_ATTEMPTS, "detail": ABANDONED_MESSAGE},
        ).all()
        conn.execute(text("UPDATE depot.demandes SET statut = 'en_attente' WHERE statut = 'en_cours'"))
        for row in abandoned:
            conn.execute(
                text(
                    "UPDATE raw.documents SET statut = 'erreur', statut_detail = :detail "
                    "WHERE sha256 = :sha AND statut = 'en_cours'"
                ),
                {"sha": row.sha256, "detail": ABANDONED_MESSAGE},
            )
    for row in abandoned:
        _discard(engine, Request(*row), settings)


def sweep(engine: Engine, settings: Settings, *, min_age_s: float = SWEEP_S) -> None:
    """Supprime les fichiers oubliés : réception interrompue, dépôt sans demande ouverte."""
    if not settings.deposit_dir.is_dir():
        return
    with engine.begin() as conn:
        _lock_queue(conn)
        wanted = set(
            conn.execute(
                text("SELECT sha256 FROM depot.demandes WHERE statut IN ('en_attente', 'en_cours')")
            ).scalars()
        )
        limit = time.time() - min_age_s
        for path in settings.deposit_dir.iterdir():
            forgotten = path.suffix == ".part" or (path.suffix == ".pdf" and path.stem not in wanted)
            with contextlib.suppress(FileNotFoundError):
                if forgotten and path.stat().st_mtime <= limit:
                    log.info("fichier oublié supprimé : %s", path.name)
                    _unlink(path)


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
    engine: Engine, request: Request, *, outcome: str | None, detail: str, document_id: int | None = None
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
    if not valid_name(name) or not re.fullmatch(r"[0-9a-f]{64}", digest):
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


def process(
    engine: Engine, request: Request, settings: Settings, *, extractor: Extractor | None = None
) -> None:
    """Traite une demande prise et note son issue."""

    def isolated(path: Path, _: Sequence[ExtractorPlugin]) -> Extracted:
        return extract_isolated(path, timeout_s=settings.timeout_s)

    try:
        if request.type == "activation":
            if request.document_id is None:
                raise ImportRefusedError("document non précisé")
            activate_document(engine, request.document_id, facts=load_document_facts)
            result = IngestResult(Path(), Outcome.EXTRACTED, request.document_id)
        else:
            result = _import(engine, request, settings, extractor or isolated)
    except (ImportRefusedError, ActivationError) as refusal:
        finish(engine, request, outcome=None, detail=str(refusal))
    except Exception:
        # Disque plein, droits, requête refusée… Si c'est la base qui ne répond plus, `finish` échoue
        # à son tour et arrête le worker : la demande sera reprise au redémarrage.
        log.exception("demande %s en échec", request.id)
        finish(engine, request, outcome=None, detail=UNEXPECTED_MESSAGE)
    else:
        failed = result.outcome is Outcome.ERROR
        finish(
            engine,
            request,
            outcome=None if failed else result.outcome.value,
            detail=result.message,
            document_id=result.document_id,
        )
    _discard(engine, request, settings)


def drain(engine: Engine, settings: Settings, *, extractor: Extractor | None = None) -> int:
    """Traite toutes les demandes en attente ; renvoie leur nombre."""
    done = 0
    while (request := claim(engine)) is not None:
        log.info("demande %s : %s %s", request.id, request.type, request.nom_fichier or request.document_id)
        process(engine, request, settings, extractor=extractor)
        done += 1
    return done


@contextlib.contextmanager
def single_worker(engine: Engine) -> Generator[Callable[[], None]]:
    """Un seul worker par base : sinon, un démarrage remettrait en attente le travail d'un autre.

    Rend une fonction qui vérifie que le verrou est toujours tenu (connexion coupée, base redémarrée).
    """
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
        if not conn.execute(text("SELECT pg_try_advisory_lock(:key)"), {"key": LOCK_KEY}).scalar_one():
            msg = "un autre worker d'import tourne déjà sur cette base"
            raise RuntimeError(msg)

        def check() -> None:
            held = conn.execute(
                text(
                    "SELECT count(*) FROM pg_locks WHERE locktype = 'advisory' AND granted "
                    "AND pid = pg_backend_pid()"
                )
            ).scalar_one()
            if not held:
                msg = "verrou du worker perdu : arrêt"
                raise RuntimeError(msg)

        try:
            yield check
        finally:
            with contextlib.suppress(Exception):
                conn.execute(text("SELECT pg_advisory_unlock(:key)"), {"key": LOCK_KEY})


def prepare(engine: Engine, settings: Settings) -> None:
    with engine.begin() as conn:
        check_role(conn)
        sync_reference_data(conn)
        sync_catalogue(conn)
    recover(engine, settings)
    sweep(engine, settings)


def reextract_stored(
    engine: Engine,
    settings: Settings,
    *,
    check_lock: Callable[[], None] = lambda: None,
    extractor: Extractor | None = None,
) -> int:
    """Relit les PDF conservés dont l'extracteur a changé ; renvoie le nombre de fiches restées anciennes."""

    def isolated(path: Path, plugins: Sequence[ExtractorPlugin]) -> Extracted:
        check_lock()  # verrou perdu : la fiche échoue, rien n'est écrit
        if extractor is not None:
            return extractor(path, plugins)
        return extract_isolated(path, timeout_s=settings.timeout_s)

    def report(result: IngestResult) -> None:
        log.info("%s : %s %s", result.path.name, result.outcome.value, result.message)

    results = reextract_paths(
        engine,
        sorted(settings.storage_dir.glob("*.pdf")),
        facts=load_document_facts,
        on_result=report,
        extractor=isolated,
    )
    log.info("%s fiches relues", sum(r.outcome is not Outcome.ERROR for r in results))
    # En échec, ou PDF conservé absent ou abîmé : à dire, sinon la base passerait pour à jour.
    stale = stale_documents(engine)
    for document_id, name in stale.values():
        log.warning("document %s (%s) : toujours lu par une autre version de l'extracteur", document_id, name)
    return len(stale)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tai-ingest-worker", description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--une-fois", action="store_true", help="traiter ce qui attend, puis s'arrêter")
    parser.add_argument(
        "--reextraire",
        action="store_true",
        help="relire les PDF conservés dont l'extracteur a changé, puis s'arrêter (worker habituel arrêté)",
    )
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
    with single_worker(engine) as check_lock:
        prepare(engine, settings)
        if args.reextraire:
            return 1 if reextract_stored(engine, settings, check_lock=check_lock) else 0
        swept = time.monotonic()
        log.info("worker d'import prêt")
        while True:
            check_lock()
            drain(engine, settings)
            if args.une_fois:
                return 0
            if time.monotonic() - swept > SWEEP_S:
                sweep(engine, settings)
                swept = time.monotonic()
            time.sleep(POLL_S)


if __name__ == "__main__":
    sys.exit(main())
