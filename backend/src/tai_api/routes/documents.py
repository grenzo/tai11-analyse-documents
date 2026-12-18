"""Documents : import par l'interface, état, anomalies, activation et PDF source (F1 à F6, F28, UC1, UC4).

Tout compte lit l'état des documents et ouvre les PDF cités ; seul l'éditeur importe et départage
(T9). L'extraction est faite par le worker d'import, jamais par l'API (ADR 0009).
"""

from __future__ import annotations

import asyncio
import threading
from pathlib import Path
from typing import Annotated
from urllib.parse import quote

from fastapi import APIRouter, Depends, Query, Request, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from sqlalchemy import Engine

from tai_api import documents
from tai_api.auth import Editor, Reader, get_db, get_settings
from tai_api.documents import Document
from tai_api.errors import ApiError, not_found, problems
from tai_api.schemas import DocumentOut, DocumentsOut, ImportOut, ImportRequestOut, IssueOut, RowId
from tai_api.settings import Settings

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])
ERRORS = (401, 403, 404)
Db = Annotated[Engine, Depends(get_db)]
Config = Annotated[Settings, Depends(get_settings)]
# Réceptions à la fois dans ce processus, et durée de chacune : bornent l'espace disque et les fichiers
# ouverts par des envois lents ou abandonnés (T4). L'interface envoie ses fichiers l'un après l'autre.
MAX_RECEPTIONS = 4
RECEPTION_S = 120.0
receptions = threading.BoundedSemaphore(MAX_RECEPTIONS)


def _document_out(document: Document) -> DocumentOut:
    return DocumentOut(
        id=document.id,
        nom_fichier=document.nom_fichier,
        source=document.source,
        ecole=document.ecole,
        campagne=document.campagne,
        statut=document.statut,  # type: ignore[arg-type]
        detail=document.detail,
        actif=document.actif,
        doublon_de=document.doublon_de,
        nb_pages=document.nb_pages,
        nb_valeurs=document.nb_valeurs,
        nb_anomalies=document.nb_anomalies,
        duree_s=document.duree_s,
        importe_le=document.importe_le,
    )


def _request_out(request: documents.Request) -> ImportRequestOut:
    return ImportRequestOut(
        id=request.id,
        type=request.type,  # type: ignore[arg-type]
        nom_fichier=request.nom_fichier,
        document_id=request.document_id,
        statut=request.statut,  # type: ignore[arg-type]
        resultat=request.resultat,
        detail=request.detail,
        cree_le=request.cree_le,
    )


def _queue_full() -> ApiError:
    return ApiError(
        503,
        "busy",
        "File d'attente pleine",
        f"Au plus {documents.MAX_PENDING} imports en attente : réessayez quand ils auront avancé.",
        headers={"Retry-After": "60"},
    )


def _too_large(settings: Settings) -> ApiError:
    return ApiError(
        413,
        "file_too_large",
        "Fichier trop volumineux",
        f"La taille maximale d'un PDF est de {settings.max_upload_mb} Mo.",
    )


def _deposit_dir(settings: Settings) -> Path:
    if settings.deposit_dir is None:
        raise ApiError(
            503,
            "import_unavailable",
            "Import indisponible",
            "L'import par l'interface n'est pas configuré sur ce serveur.",
        )
    return settings.deposit_dir


@router.get("", responses=problems(*ERRORS))
def list_documents(_: Reader, db: Db, limit: Annotated[int, Query(ge=1, le=1000)] = 200) -> DocumentsOut:
    """Documents importés, les plus récents d'abord, et demandes en attente, en cours ou en échec depuis
    moins d'un jour (F5)."""
    with db.begin() as conn:
        return DocumentsOut(
            documents=[_document_out(document) for document in documents.list_documents(conn, limit)],
            demandes=[_request_out(request) for request in documents.open_requests(conn)],
        )


@router.post(
    "",
    status_code=status.HTTP_202_ACCEPTED,
    responses=problems(*ERRORS, 408, 413, 415, 422, 503),
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {"application/pdf": {"schema": {"type": "string", "format": "binary"}}},
        }
    },
)
async def import_document(
    request: Request,
    session: Editor,
    db: Db,
    settings: Config,
    nom: Annotated[str, Query(min_length=1, max_length=300, description="Nom du fichier, en .pdf.")],
) -> ImportOut:
    """Dépose un PDF (corps brut, un fichier par requête) et demande son import (F1).

    Répond sans attendre l'extraction : suivre l'état par `GET /api/v1/documents`. Un fichier déjà
    importé sous ce nom n'est pas retraité (F2) : `deja_importe` donne alors son document.
    """
    folder = _deposit_dir(settings)
    if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/pdf":
        raise ApiError(
            415, "unsupported_media_type", "Format refusé", "Seuls les fichiers PDF sont acceptés."
        )
    name = documents.safe_name(nom)
    if name is None:
        raise ApiError(422, "invalid_name", "Nom de fichier refusé", "Le nom du fichier doit finir par .pdf.")
    maximum = settings.max_upload_mb * 1024 * 1024
    declared = request.headers.get("content-length", "")
    if declared.isdigit() and int(declared) > maximum:
        raise _too_large(settings)
    if not receptions.acquire(blocking=False):
        raise ApiError(
            503,
            "busy",
            "Service occupé",
            "Trop d'envois de fichiers en cours : réessayez dans un instant.",
            headers={"Retry-After": "5"},
        )
    try:
        await run_in_threadpool(_check_queue, db)  # avant de recevoir 20 Mo pour rien
        with documents.Deposit(folder, maximum) as deposit:
            async with asyncio.timeout(RECEPTION_S):
                async for chunk in request.stream():
                    await run_in_threadpool(deposit.write, chunk)
            digest = await run_in_threadpool(deposit.finish)
            return await run_in_threadpool(
                _queue, db, deposit, digest, name, account=session.user.id, storage=settings.storage_dir
            )
    except TimeoutError:
        raise ApiError(
            408, "upload_timeout", "Envoi trop lent", f"L'envoi a dépassé {RECEPTION_S:.0f} s."
        ) from None
    except documents.TooLargeError:
        raise _too_large(settings) from None
    except documents.NotAPdfError:
        raise ApiError(415, "not_a_pdf", "Format refusé", "Ce fichier n'est pas un PDF.") from None
    except documents.QueueFullError:
        raise _queue_full() from None
    finally:
        receptions.release()


def _check_queue(db: Engine) -> None:
    with db.begin() as conn:
        documents.check_queue(conn)


def _queue(
    db: Engine, deposit: documents.Deposit, digest: str, name: str, *, account: int, storage: Path | None
) -> ImportOut:
    with db.begin() as conn:
        known = documents.already_imported(conn, digest, name)
        # Importé avant que les PDF soient conservés : le worker rangera celui-ci, sans rien réextraire.
        if known is not None and (storage is None or documents.stored_pdf(storage, digest)):
            return ImportOut(demande=None, deja_importe=_document_out(known))
        queued = documents.request_import(conn, digest, name, account=account)
        # Avant la validation : le worker ne voit la demande qu'une fois le fichier en place.
        deposit.keep(digest)
    return ImportOut(demande=_request_out(queued), deja_importe=None)


@router.get("/requests/{request_id}", responses=problems(*ERRORS))
def get_request(request_id: RowId, _: Reader, db: Db) -> ImportRequestOut:
    """Déroulement d'une demande d'import ou d'activation."""
    with db.begin() as conn:
        found = documents.find_request(conn, request_id)
    if found is None:
        raise not_found("Demande")
    return _request_out(found)


@router.get("/{document_id}", responses=problems(*ERRORS))
def get_document(document_id: RowId, _: Reader, db: Db) -> DocumentOut:
    """État d'un document (F5)."""
    with db.begin() as conn:
        document = documents.find_document(conn, document_id)
    if document is None:
        raise not_found("Document")
    return _document_out(document)


@router.get("/{document_id}/issues", responses=problems(*ERRORS))
def document_issues(
    document_id: RowId, _: Reader, db: Db, limit: Annotated[int, Query(ge=1, le=1000)] = 200
) -> list[IssueOut]:
    """Anomalies signalées à l'extraction ou au chargement, les plus graves d'abord (F5)."""
    with db.begin() as conn:
        if documents.find_document(conn, document_id) is None:
            raise not_found("Document")
        issues = documents.list_issues(conn, document_id, limit)
    return [
        IssueOut(
            page=issue.page,
            section_code=issue.section_code,
            code=issue.code,
            gravite=issue.gravite,  # type: ignore[arg-type]
            message=issue.message,
        )
        for issue in issues
    ]


@router.post(
    "/{document_id}/activation", status_code=status.HTTP_202_ACCEPTED, responses=problems(*ERRORS, 409, 503)
)
def activate_document(document_id: RowId, session: Editor, db: Db) -> ImportRequestOut:
    """Retient ce document quand deux fiches couvrent la même école, source et campagne (F4).

    L'autre document redevient « à départager » ; ses valeurs ne comptent plus.
    """
    with db.begin() as conn:
        document = documents.find_document(conn, document_id)
        if document is None:
            raise not_found("Document")
        if document.statut != "a_decider" or document.ecole is None or document.campagne is None:
            raise ApiError(
                409,
                "not_pending",
                "Activation impossible",
                "Ce document n'attend pas de décision, ou son école et sa campagne n'ont pas été reconnues.",
            )
        try:
            return _request_out(documents.request_activation(conn, document_id, account=session.user.id))
        except documents.QueueFullError:
            raise _queue_full() from None


@router.get(
    "/{document_id}/pdf",
    response_class=FileResponse,
    responses={
        200: {"content": {"application/pdf": {}}, "description": "Le PDF d'origine"},
        **problems(*ERRORS),
    },
)
def document_pdf(document_id: RowId, _: Reader, db: Db, settings: Config) -> FileResponse:
    """PDF d'origine, à ouvrir à la page citée avec `#page=12` (F6, F28)."""
    with db.begin() as conn:
        found = documents.digest_of(conn, document_id)
    if found is None:
        raise not_found("Document")
    digest, name = found
    path = documents.stored_pdf(settings.storage_dir, digest) if settings.storage_dir else None
    if path is None:
        raise ApiError(404, "pdf_unavailable", "PDF absent", "Le PDF de ce document n'est pas conservé ici.")
    return FileResponse(
        path,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"inline; filename*=UTF-8''{quote(name)}",
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, max-age=3600",
        },
    )
