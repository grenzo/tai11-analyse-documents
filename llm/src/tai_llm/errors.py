"""Erreurs du client LLM. `code` est stable : l'API le traduit en problem+json."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tai_llm.results import Completion


class LLMError(Exception):
    """Échec d'un appel.

    `code` peut être montré à l'usager. `detail` est destiné aux journaux du serveur et
    à l'auto-correction : il ne contient ni clé, ni prompt, ni réponse, et le message du
    fournisseur qu'il peut citer est expurgé (voir `adapters.provider_message`).
    """

    code = "llm_error"

    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


class LLMUnavailableError(LLMError):
    """Fournisseur injoignable, clé absente ou refusée, réponse illisible."""

    code = "llm_unavailable"


class QuotaExceededError(LLMError):
    """Refus explicite : limite de débit, quota journalier ou plafond de dépense (F22, NF5).

    `limit` nomme la limite atteinte (`requests_per_day`, `budget_fournisseur`…) ;
    `retry_after_s` estime quand réessayer, quand c'est possible.
    """

    code = "quota_exceeded"

    def __init__(self, detail: str, *, limit: str, retry_after_s: float | None = None) -> None:
        super().__init__(detail)
        self.limit = limit
        self.retry_after_s = retry_after_s


class LLMOutputError(LLMError):
    """Sortie non conforme au schéma demandé (T14). La réponse reste disponible pour une relance."""

    code = "llm_output_invalid"

    def __init__(self, detail: str, completion: Completion) -> None:
        super().__init__(detail)
        self.completion = completion
