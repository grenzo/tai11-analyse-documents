"""Configuration de l'API, lue dans l'environnement (préfixe TAI_) ou dans .env."""

from __future__ import annotations

from enum import StrEnum

from pydantic_settings import BaseSettings, SettingsConfigDict


class EngineKind(StrEnum):
    FAKE = "fake"  # réponses enregistrées, sans base ni LLM
    PIPELINE = "pipeline"  # vrai moteur : NL2SQL_DATABASE_URL et clés des fournisseurs requises


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="TAI_", env_file=".env", extra="ignore")

    engine: EngineKind = EngineKind.FAKE
    fake_latency_s: float = 0.0
    cors_origins: list[str] = ["http://localhost:5173"]
