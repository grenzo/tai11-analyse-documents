"""Interface du moteur, commune au moteur réel (phase 4) et au moteur simulé."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

from nl2sql.contract import QuestionRequest, QuestionResponse

if TYPE_CHECKING:
    from nl2sql.fewshot import Example
    from nl2sql.filters import Filters
    from nl2sql.replay import Replay


DATABASE_MESSAGE = "La base de données ne répond pas ; réessayez plus tard."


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


class DatabaseUnavailableError(EngineError):
    code = "database_unavailable"
    http_status = 503
    title = "Base de données indisponible"


class SQLRefusedError(EngineError):
    code = "sql_refused"
    http_status = 422
    title = "Requête refusée"


@dataclass(frozen=True)
class CheckedSQL:
    """Requête d'exemple vérifiée : texte normalisé, sans commentaire, et nombre de lignes rendues."""

    sql: str
    row_count: int


class Engine(Protocol):
    """Répond à une question ; lève EngineError quand aucune réponse n'est possible."""

    def ask(self, request: QuestionRequest) -> QuestionResponse: ...

    def replay(self, sql: str, question: str, filters: Filters) -> Replay:
        """Rejoue la requête d'une réponse épinglée (F35), sans appel au LLM."""
        ...

    def check(self, sql: str) -> CheckedSQL:
        """Valide et exécute le SQL d'un exemple proposé ; lève `SQLRefusedError` s'il ne passe pas."""
        ...

    def refreshed(self, added: Sequence[Example], *, reload_catalog: bool) -> Engine:
        """Le même moteur, avec les exemples ajoutés par l'administration et, après un import, un
        catalogue (écoles, campagnes) relu."""
        ...
