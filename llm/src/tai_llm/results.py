"""Messages envoyés et réponses reçues."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict


class Message(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    role: Literal["system", "user", "assistant"]
    content: str


@dataclass(frozen=True)
class Completion:
    """Réponse d'un modèle et ce qu'elle a coûté.

    `model` est l'identifiant exact renvoyé par le fournisseur, pas celui demandé
    (F21) : `openai/gpt-oss-20b` peut désigner plusieurs versions successives.
    Une réponse servie par le cache a `cached=True` et `cost_usd=0` ; ses tokens
    sont ceux de l'appel d'origine.
    """

    model_key: str
    provider: str
    model: str
    system_fingerprint: str | None
    text: str
    finish_reason: str | None
    tokens_in: int
    tokens_out: int
    cost_usd: float
    latency_ms: int
    cached: bool


@dataclass(frozen=True)
class Structured[T: BaseModel]:
    """Sortie validée par un schéma Pydantic (T14), avec la réponse brute."""

    value: T
    completion: Completion
