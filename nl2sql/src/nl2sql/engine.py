"""Interface du moteur, commune au moteur réel (phase 4) et au moteur simulé."""

from __future__ import annotations

from typing import Protocol

from nl2sql.contract import QuestionRequest, QuestionResponse


class EngineError(Exception):
    """Échec qui empêche toute réponse ; l'API le traduit en problem+json."""

    code = "engine_error"
    http_status = 500
    title = "Erreur du moteur"

    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


class LLMUnavailableError(EngineError):
    code = "llm_unavailable"
    http_status = 503
    title = "Modèle de langage indisponible"


class QuotaExceededError(EngineError):
    code = "quota_exceeded"
    http_status = 429
    title = "Quota atteint"


class Engine(Protocol):
    """Répond à une question ; lève EngineError quand aucune réponse n'est possible."""

    def ask(self, request: QuestionRequest) -> QuestionResponse: ...
