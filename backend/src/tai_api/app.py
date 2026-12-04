"""Application FastAPI : routes v1 et traduction des erreurs du moteur."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from nl2sql.contract import CONTRACT_VERSION, Problem, QuestionRequest, QuestionResponse
from nl2sql.engine import Engine, EngineError
from nl2sql.fake import FakeEngine
from nl2sql.pipeline import PipelineEngine
from tai_api import __version__
from tai_api.settings import EngineKind, Settings

PROBLEM_RESPONSES: dict[int | str, dict[str, object]] = {
    status: {"model": Problem, "content": {"application/problem+json": {}}, "description": description}
    for status, description in (
        (400, "Stratégie demandée non livrée (seulement si le moteur accepte celle de l'appelant)"),
        (429, "Quota du fournisseur ou limite de débit atteint"),
        (500, "Erreur interne du moteur"),
        (503, "Modèle de langage ou base de données indisponible"),
    )
}


def build_engine(settings: Settings) -> Engine:
    match settings.engine:
        case EngineKind.FAKE:
            return FakeEngine(latency_s=settings.fake_latency_s)
        case EngineKind.PIPELINE:
            return PipelineEngine.from_env()


def get_engine(request: Request) -> Engine:
    """Dépendance FastAPI : le moteur construit au démarrage de l'application."""
    engine: Engine = request.app.state.engine
    return engine


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or Settings()
    app = FastAPI(
        title="TAI 11 — Analyse de documents complexes assistée par IA",
        version=__version__,
        summary="Questions en français sur les fiches CTI et DEFI, réponses vérifiables.",
    )
    app.state.engine = build_engine(config)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors_origins,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "Authorization"],
    )

    @app.exception_handler(EngineError)
    async def engine_error_handler(_: Request, exc: EngineError) -> JSONResponse:
        problem = Problem(title=exc.title, status=exc.http_status, detail=exc.detail, code=exc.code)
        return JSONResponse(
            problem.model_dump(), status_code=exc.http_status, media_type="application/problem+json"
        )

    @app.get("/api/health", tags=["supervision"])
    def health() -> dict[str, str]:
        """Sonde de vie pour les healthchecks (F51)."""
        return {"status": "ok", "version": __version__, "contract": CONTRACT_VERSION}

    @app.post("/api/v1/questions", tags=["questions"], responses=PROBLEM_RESPONSES)
    def ask(body: QuestionRequest, engine: Annotated[Engine, Depends(get_engine)]) -> QuestionResponse:
        """Pose une question en français et renvoie la réponse complète (F19, F23 à F30)."""
        return engine.ask(body)

    return app
