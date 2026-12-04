"""Modèles des routes de comptes, de retours et d'administration (hors contrat des questions §8.1)."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

RoleCode = Literal["admin", "editeur", "lecteur"]
# Espaces de tête et de fin retirés, minuscules : une adresse, un seul compte.
Email = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, to_lower=True, min_length=3, max_length=320, pattern=r"^[^@\s]+@[^@\s]+$"
    ),
]
Password = Annotated[str, Field(min_length=1, max_length=256)]


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class LoginRequest(_Model):
    email: Email
    password: Password


class UserOut(_Model):
    id: int
    email: str
    nom: str
    role: RoleCode
    actif: bool


class SessionOut(_Model):
    """Compte connecté et jeton CSRF, à renvoyer dans l'en-tête `X-CSRF-Token` des requêtes qui écrivent."""

    user: UserOut
    csrf_token: str
    expires_at: datetime


class UserCreate(_Model):
    email: Email
    nom: Annotated[str, Field(max_length=120)] = ""
    role: RoleCode
    password: Annotated[str, Field(min_length=12, max_length=256)]


class UserUpdate(_Model):
    nom: Annotated[str, Field(max_length=120)] | None = None
    role: RoleCode | None = None
    actif: bool | None = None
    password: Annotated[str, Field(min_length=12, max_length=256)] | None = None


class FeedbackRequest(_Model):
    note: Literal[-1, 1] = Field(description="1 : réponse utile ; -1 : réponse fausse ou inutile.")
    commentaire: Annotated[str, Field(max_length=1000)] = ""


class FeedbackOut(_Model):
    request_id: UUID
    question: str
    statut: str
    sql: str | None
    commentaire: str
    cree_le: datetime


class StatisticsOut(_Model):
    depuis: datetime
    questions: int
    repondues: int
    vides: int
    clarifications: int
    abstentions: int
    erreurs: int
    taux_succes: float | None = Field(
        description="Réponses (non vides ou vides) sur toutes les questions, erreurs comprises."
    )
    taux_abstention: float | None = Field(description="Abstentions sur les questions qui n'ont pas échoué.")
    cout_usd: float
    latence_p50_ms: int | None
    latence_p95_ms: int | None
    retours_negatifs_a_traiter: int
