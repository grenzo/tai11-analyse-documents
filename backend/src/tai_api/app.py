"""Application FastAPI : routes v1 et traduction des erreurs en problem+json."""

from __future__ import annotations

import logging
import threading
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import anyio.to_thread
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from nl2sql.contract import CONTRACT_VERSION
from nl2sql.engine import Engine, EngineError
from nl2sql.fake import FakeEngine
from nl2sql.pipeline import PipelineEngine
from tai_api import __version__
from tai_api.accounts import check_connection_role
from tai_api.auth import CSRF_HEADER
from tai_api.db import make_engine
from tai_api.errors import ApiError, problem_response
from tai_api.freshness import EngineRefresher
from tai_api.routes import admin, auth, dashboards, documents, examples, questions
from tai_api.settings import EngineKind, Settings

logger = logging.getLogger(__name__)
THREADS = 80


def build_engine(settings: Settings) -> Engine:
    match settings.engine:
        case EngineKind.FAKE:
            return FakeEngine(latency_s=settings.fake_latency_s)
        case EngineKind.PIPELINE:
            return PipelineEngine.from_env()


@asynccontextmanager
async def _threads(_: FastAPI) -> AsyncIterator[None]:
    """Des fils pour tout le monde : questions et widgets en occupent 36 à eux seuls, 40 par défaut."""
    anyio.to_thread.current_default_thread_limiter().total_tokens = THREADS
    yield


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or Settings()
    app = FastAPI(
        title="TAI 11 — Analyse de documents complexes assistée par IA",
        version=__version__,
        lifespan=_threads,
        summary="Questions en français sur les fiches CTI et DEFI, réponses vérifiables.",
    )
    app.state.settings = config
    if config.engine is EngineKind.PIPELINE and not config.accounts:
        logger.warning(
            "Vrai moteur sans comptes (TAI_ALLOW_ANONYMOUS_PIPELINE) : ni limite de débit ni journal ; "
            "réservé à un poste de développement."
        )
    # Questions simultanées dans ce processus : borne les fils et les appels au LLM ; au-delà, 503
    # `busy` plutôt qu'une file. Les connexions de nl2sql_reader sont bornées par le bac à sable.
    app.state.engine_slots = threading.BoundedSemaphore(config.engine_concurrency)
    # Les widgets rejoués ont leurs propres places : un tableau de bord ne bloque pas les questions.
    app.state.replay_slots = dashboards.ReplaySlots(config.replay_concurrency)
    url = config.database_url
    app.state.db = make_engine(url.get_secret_value()) if url else None
    if app.state.db is not None:
        with app.state.db.connect() as conn:
            check_connection_role(conn)
    # Version des données d'abord, moteur ensuite : un import survenu entre les deux sera revu.
    app.state.refresher = EngineRefresher(app.state.db)
    app.state.engine = build_engine(config)
    app.state.refresher.current(app.state)  # exemples de l'administration, avant la première question
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors_origins,
        allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
        allow_headers=["Content-Type", CSRF_HEADER],
    )

    @app.exception_handler(EngineError)
    async def engine_error_handler(_: Request, exc: EngineError) -> JSONResponse:
        return problem_response(exc.http_status, exc.code, exc.title, exc.detail)

    @app.exception_handler(ApiError)
    async def api_error_handler(_: Request, exc: ApiError) -> JSONResponse:
        return problem_response(exc.status, exc.code, exc.title, exc.detail, exc.headers)

    @app.get("/api/health", tags=["supervision"])
    def health() -> dict[str, str]:
        """Sonde de vie (F51) ; `accounts` vaut `on` avec comptes, `off` en mode démonstration."""
        return {
            "status": "ok",
            "version": __version__,
            "contract": CONTRACT_VERSION,
            "accounts": "on" if config.accounts else "off",
        }

    app.include_router(questions.router)
    app.include_router(auth.router)
    app.include_router(dashboards.router)
    app.include_router(documents.router)
    app.include_router(admin.router)
    app.include_router(examples.router)
    return app
