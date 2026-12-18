"""Documents : dépôt des PDF, demandes au worker d'import, état des documents (F1 à F6, T9 ; ADR 0009).

L'API n'ouvre jamais un PDF : elle vérifie la taille, l'en-tête et l'empreinte, dépose le fichier et
ajoute une demande à `depot.demandes`. Le worker (`tai-ingest-worker`, rôle `ingest_rw`) l'extrait.
L'état des documents se lit dans les vues `depot.documents` et `depot.anomalies`.
"""

from __future__ import annotations

import hashlib
import os
import re
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import IO, Any

from sqlalchemy import Connection, text

MAX_PENDING = 100  # demandes en attente : borne l'espace disque pris par les dépôts (100 x 20 Mo)
MAX_NAME_BYTES = 200  # un nom de fichier Linux a 255 octets au plus, et « é » en prend deux
HEADER = b"%PDF-"
HEADER_WINDOW = 1024  # la norme admet des octets avant l'en-tête, dans le premier kilo-octet
FINAL_STATUSES = ("extrait", "a_decider", "doublon")
_UNSAFE = re.compile(r"[^\w .,()'’&+-]+")


class TooLargeError(ValueError):
    pass


class NotAPdfError(ValueError):
    pass


class QueueFullError(RuntimeError):
    pass


@dataclass(frozen=True)
class Document:
    id: int
    nom_fichier: str
    source: str
    ecole: str | None
    campagne: int | None
    statut: str
    detail: str
    actif: bool
    doublon_de: int | None
    nb_pages: int
    nb_valeurs: int
    nb_anomalies: int
    duree_s: float | None
    importe_le: datetime


@dataclass(frozen=True)
class Request:
    """Demande au worker : import d'un fichier, ou activation d'un document à départager."""

    id: int
    type: str
    nom_fichier: str | None
    document_id: int | None
    statut: str
    resultat: str | None
    detail: str
    cree_le: datetime


@dataclass(frozen=True)
class Issue:
    page: int | None
    section_code: str
    code: str
    gravite: str
    message: str


# --- Fichiers ----------------------------------------------------------------------------


def safe_name(raw: str) -> str | None:
    """Nom de fichier sans chemin ni caractère spécial, en `.pdf` ; None s'il n'en reste rien.

    Le nom d'origine compte (les extracteurs y lisent une campagne, l'utilisateur le reconnaît), mais
    il devient un chemin dans le worker : liste blanche de caractères, revérifiée là-bas.
    """
    name = re.split(r"[\\/]", raw)[-1]
    stem, dot, extension = name.rpartition(".")
    if not dot or extension.lower() != "pdf":
        return None
    stem = " ".join(_UNSAFE.sub("_", stem).split()).lstrip(" .,()'’&+-")
    stem = stem.encode()[: MAX_NAME_BYTES - len(".pdf")].decode(errors="ignore").rstrip()
    return f"{stem}.pdf" if stem else None


class Deposit:
    """Fichier en cours de réception : écrit par morceaux, mesuré et haché au passage.

    À utiliser dans un `with` : le fichier temporaire disparaît si la réception échoue.
    """

    def __init__(self, folder: Path, max_bytes: int) -> None:
        folder.mkdir(parents=True, exist_ok=True)
        self._folder = folder
        self._max_bytes = max_bytes
        self._digest = hashlib.sha256()
        self._head = b""
        self.size = 0
        descriptor, name = tempfile.mkstemp(prefix="reception-", suffix=".part", dir=folder)
        self._path = Path(name)
        self._file: IO[bytes] = os.fdopen(descriptor, "wb")

    def __enter__(self) -> Deposit:
        return self

    def __exit__(self, *_: object) -> None:
        self._file.close()
        self._path.unlink(missing_ok=True)

    def write(self, chunk: bytes) -> None:
        self.size += len(chunk)
        if self.size > self._max_bytes:
            raise TooLargeError
        if len(self._head) < HEADER_WINDOW:
            self._head += chunk[: HEADER_WINDOW - len(self._head)]
            if len(self._head) == HEADER_WINDOW and HEADER not in self._head:
                raise NotAPdfError  # inutile de recevoir la suite
        self._digest.update(chunk)
        self._file.write(chunk)

    def finish(self) -> str:
        """Ferme le fichier ; renvoie son empreinte."""
        if HEADER not in self._head:
            raise NotAPdfError
        self._file.close()
        return self._digest.hexdigest()

    def keep(self, digest: str) -> None:
        """Place le fichier reçu là où le worker le cherche (remplacement atomique)."""
        # Lisible par le worker, qui tourne sous un autre compte dans son conteneur.
        self._path.chmod(0o644)
        self._path.replace(self._folder / f"{digest}.pdf")


def stored_pdf(folder: Path, digest: str) -> Path | None:
    """PDF rangé par l'ingestion sous son empreinte, ou None s'il n'a pas été conservé."""
    path = folder / f"{digest}.pdf"
    return path if re.fullmatch(r"[0-9a-f]{64}", digest) and path.is_file() else None


# --- Demandes ----------------------------------------------------------------------------

_REQUEST = "id, type, nom_fichier, document_id, statut, resultat, detail, cree_le"
_WAITING = "statut IN ('en_attente', 'en_cours')"


def _lock_queue(conn: Connection) -> None:
    conn.execute(text("SELECT pg_advisory_xact_lock(hashtextextended('depot.demandes', 0))"))


def check_queue(conn: Connection) -> None:
    """Lève `QueueFullError` si la file est pleine."""
    waiting = conn.execute(text(f"SELECT count(*) FROM depot.demandes WHERE {_WAITING}")).scalar_one()  # noqa: S608 — constantes
    if waiting >= MAX_PENDING:
        raise QueueFullError


def _insert(conn: Connection, columns: str, values: str, parameters: dict[str, Any]) -> Request:
    check_queue(conn)
    query = f"INSERT INTO depot.demandes ({columns}) VALUES ({values}) RETURNING {_REQUEST}"  # noqa: S608 — constantes
    return Request(*conn.execute(text(query), parameters).one())


def request_import(conn: Connection, digest: str, name: str, *, account: int) -> Request:
    """Demande l'import d'un fichier déposé ; une demande identique déjà en attente est reprise."""
    _lock_queue(conn)
    parameters: dict[str, Any] = {"sha": digest, "nom": name}
    query = f"SELECT {_REQUEST} FROM depot.demandes WHERE sha256 = :sha AND nom_fichier = :nom AND {_WAITING}"  # noqa: S608 — constantes
    same = conn.execute(text(query), parameters).first()
    if same is not None:
        return Request(*same)
    parameters["compte"] = account
    return _insert(conn, "type, sha256, nom_fichier, compte_id", "'import', :sha, :nom, :compte", parameters)


def request_activation(conn: Connection, document_id: int, *, account: int) -> Request:
    _lock_queue(conn)
    parameters = {"id": document_id, "compte": account}
    query = (
        f"SELECT {_REQUEST} FROM depot.demandes "  # noqa: S608 — constantes
        f"WHERE type = 'activation' AND document_id = :id AND {_WAITING}"
    )
    same = conn.execute(text(query), {"id": document_id}).first()
    if same is not None:
        return Request(*same)
    return _insert(conn, "type, document_id, compte_id", "'activation', :id, :compte", parameters)


def open_requests(conn: Connection) -> list[Request]:
    """Demandes en attente ou en cours, et échecs de la dernière journée, les plus anciennes d'abord."""
    query = (
        f"SELECT {_REQUEST} FROM depot.demandes WHERE {_WAITING} "  # noqa: S608 — constantes
        "OR (statut = 'echec' AND fini_le > now() - interval '1 day') ORDER BY id LIMIT 200"
    )
    return [Request(*row) for row in conn.execute(text(query))]


def find_request(conn: Connection, request_id: int) -> Request | None:
    query = f"SELECT {_REQUEST} FROM depot.demandes WHERE id = :id"  # noqa: S608 — constantes
    row = conn.execute(text(query), {"id": request_id}).first()
    return Request(*row) if row else None


# --- Documents ---------------------------------------------------------------------------

_DOCUMENT = (
    "id, nom_fichier, source, ecole, campagne, statut, statut_detail, actif, doublon_de, nb_pages, "
    "nb_valeurs, nb_anomalies, duree_extraction_s, importe_le"
)


def list_documents(conn: Connection, limit: int) -> list[Document]:
    query = f"SELECT {_DOCUMENT} FROM depot.documents ORDER BY importe_le DESC, id DESC LIMIT :limit"  # noqa: S608 — constantes
    return [Document(*row) for row in conn.execute(text(query), {"limit": limit})]


def find_document(conn: Connection, document_id: int) -> Document | None:
    query = f"SELECT {_DOCUMENT} FROM depot.documents WHERE id = :id"  # noqa: S608 — constantes
    row = conn.execute(text(query), {"id": document_id}).first()
    return Document(*row) if row else None


def already_imported(conn: Connection, digest: str, name: str) -> Document | None:
    """Document déjà traité pour ce fichier : le réimporter ne changerait rien (F2).

    Sauf la copie d'un document en erreur, qui en relance l'extraction.
    """
    query = (
        f"SELECT {_DOCUMENT} FROM depot.documents AS d "  # noqa: S608 — constantes
        "WHERE sha256 = :sha AND nom_fichier = :nom AND statut = ANY(:final) AND NOT EXISTS "
        "(SELECT 1 FROM depot.documents AS original WHERE original.id = d.doublon_de "
        "AND original.statut = 'erreur')"
    )
    row = conn.execute(text(query), {"sha": digest, "nom": name, "final": list(FINAL_STATUSES)}).first()
    return Document(*row) if row else None


def digest_of(conn: Connection, document_id: int) -> tuple[str, str] | None:
    """Empreinte et nom du fichier d'un document."""
    row = conn.execute(
        text("SELECT sha256, nom_fichier FROM depot.documents WHERE id = :id"), {"id": document_id}
    ).first()
    return (row[0], row[1]) if row else None


def list_issues(conn: Connection, document_id: int, limit: int) -> list[Issue]:
    """Anomalies d'un document, les plus graves d'abord (F5)."""
    rows = conn.execute(
        text(
            "SELECT page, section_code, code, gravite, message FROM depot.anomalies WHERE document_id = :id "
            "ORDER BY array_position(ARRAY['erreur', 'avertissement', 'info'], gravite), page, id "
            "LIMIT :limit"
        ),
        {"id": document_id, "limit": limit},
    )
    return [Issue(*row) for row in rows]


def version(conn: Connection) -> str:
    """Change quand les données visibles du moteur changent (import, activation)."""
    row = conn.execute(
        text(
            "SELECT max(extrait_le), count(*) FILTER (WHERE actif), "
            "(SELECT max(fini_le) FROM depot.demandes) FROM depot.documents"
        )
    ).one()
    return "|".join(str(value) for value in row)
