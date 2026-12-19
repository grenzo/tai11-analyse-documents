"""Configuration de l'API, lue dans l'environnement (préfixe TAI_) ou dans .env."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class EngineKind(StrEnum):
    FAKE = "fake"  # réponses enregistrées, sans base ni LLM
    PIPELINE = "pipeline"  # vrai moteur : NL2SQL_DATABASE_URL et clés des fournisseurs requises


class Settings(BaseSettings):
    """Réglages de l'API.

    Sans `database_url`, l'API tourne en **mode démonstration** : pas de comptes, pas de
    journal, questions anonymes. Ce mode n'est admis qu'avec le moteur simulé, sauf
    `allow_anonymous_pipeline` (poste de développement) : le vrai moteur coûte des appels
    au LLM et doit être derrière des comptes et une limite de débit (NF8, T7).
    """

    # hide_input_in_errors : une erreur de validation ne recopie pas l'URL (et son mot de passe).
    model_config = SettingsConfigDict(
        env_prefix="TAI_", env_file=".env", extra="ignore", hide_input_in_errors=True
    )

    engine: EngineKind = EngineKind.FAKE
    fake_latency_s: float = 0.0
    cors_origins: list[str] = ["http://localhost:5173"]

    # --- Comptes, sessions, journal (ADR 0007) -----------------------------------------
    database_url: SecretStr | None = None  # rôle app_rw
    pseudonym_secret: SecretStr | None = None  # clé HMAC des pseudonymes du journal (F42)
    cookie_secure: bool = True  # False seulement en développement, en HTTP
    session_hours: int = Field(default=12, ge=1, le=72)
    questions_per_hour: int = Field(default=30, ge=1)  # NF8
    questions_in_flight: int = Field(default=2, ge=1)  # questions simultanées par utilisateur
    engine_concurrency: int = Field(
        default=20, ge=1, le=40
    )  # questions simultanées par processus (NF3) ; leurs requêtes SQL ont leurs propres places
    replay_concurrency: int = Field(default=2, ge=1)  # widgets rejoués à la fois par processus
    login_attempts: int = Field(default=10, ge=1)  # NF8 : échecs par adresse et par fenêtre
    login_attempts_per_ip: int = Field(default=50, ge=1)  # plus large : campus derrière un NAT
    login_window_minutes: int = Field(default=15, ge=1, le=1440)  # la purge garde un jour de tentatives
    retention_days: int = Field(default=365, ge=1)  # NF9 : 12 mois
    allow_anonymous_pipeline: bool = False

    # --- Documents (ADR 0009) : dossiers partagés avec le worker d'import ----------------
    deposit_dir: Path | None = None  # PDF déposés, en attente du worker ; absent : import désactivé
    storage_dir: Path | None = None  # PDF importés, `<sha256>.pdf` ; l'API ne fait que les lire
    max_upload_mb: int = Field(default=20, ge=1, le=100)  # T9

    @field_validator("database_url", "pseudonym_secret", "deposit_dir", "storage_dir", mode="before")
    @classmethod
    def _blank_is_unset(cls, value: object) -> object:
        # `TAI_DATABASE_URL=` (vide, comme dans un modèle de .env) vaut « non définie ».
        return None if isinstance(value, str) and not value.strip() else value

    @property
    def accounts(self) -> bool:
        return self.database_url is not None

    @model_validator(mode="after")
    def _coherent(self) -> Settings:
        if self.accounts:
            secret = self.pseudonym_secret.get_secret_value() if self.pseudonym_secret else ""
            if len(secret) < 32:
                msg = "TAI_PSEUDONYM_SECRET (32 caractères au moins) est requise avec TAI_DATABASE_URL"
                raise ValueError(msg)
        elif self.engine is EngineKind.PIPELINE and not self.allow_anonymous_pipeline:
            msg = (
                "le vrai moteur exige des comptes (TAI_DATABASE_URL) ; "
                "TAI_ALLOW_ANONYMOUS_PIPELINE=true seulement sur un poste de développement"
            )
            raise ValueError(msg)
        return self
