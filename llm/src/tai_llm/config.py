"""Configuration des fournisseurs et des modèles (F21) : un fichier TOML, sans aucun secret.

Le fichier nomme la variable d'environnement qui porte chaque clé, jamais la clé.
Le fichier par défaut, `models.toml`, est livré avec le paquet ; la variable
`TAI_LLM_CONFIG` désigne un autre fichier.
"""

from __future__ import annotations

import ipaddress
import os
import re
import tomllib
from collections.abc import Mapping
from enum import StrEnum
from importlib import resources
from pathlib import Path
from typing import Annotated, Any
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

CONFIG_ENV = "TAI_LLM_CONFIG"
MAX_WAIT_ENV = "TAI_LLM_MAX_WAIT_S"  # remplace max_wait_s : le banc patiente plus qu'un usager
_ENV_NAME = re.compile(r"^[A-Z][A-Z0-9_]*$")
# Seuls champs admis dans `extra_body` : échantillonnage et raisonnement. Une liste noire laisserait
# passer un champ inconnu qui change ce qui est envoyé, facturé ou conservé chez le fournisseur.
_EXTRA_BODY = frozenset(
    {
        "reasoning_effort", "reasoning_format", "include_reasoning", "chat_template_kwargs",
        "top_p", "top_k", "min_p", "frequency_penalty", "presence_penalty", "repeat_penalty",
    }
)  # fmt: skip
_SAME_HOST = frozenset({"localhost", "host.docker.internal"})


class ConfigError(ValueError):
    """Configuration invalide ou modèle inconnu."""


class Api(StrEnum):
    OPENAI = "openai"  # « Chat Completions » : Groq, Mistral, Google, OpenAI, OpenRouter, Ollama, llama.cpp
    ANTHROPIC = "anthropic"  # API Messages


class StructuredMode(StrEnum):
    JSON_SCHEMA = "json_schema"  # schéma transmis au fournisseur (`response_format`)
    JSON_OBJECT = "json_object"  # JSON imposé, schéma décrit dans le prompt
    PROMPT = "prompt"  # schéma décrit dans le prompt seulement


def _same_host(host: str) -> bool:
    """Bouclage, hôte du conteneur ou nom de service Compose (sans point) : le trafic reste sur la machine."""
    if host in _SAME_HOST or ("." not in host and ":" not in host):
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _private_network(host: str) -> bool:
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return False
    return address.is_private and not address.is_unspecified


def check_base_url(url: str, *, external: bool, has_key: bool) -> str:
    """Valide l'URL d'un fournisseur et la renvoie telle qu'elle sera utilisée.

    https est obligatoire, sauf pour un serveur local (`external = false`) joint sur la
    même machine ou sur un réseau privé ; une clé ne circule jamais en clair hors de la machine.
    """
    if any(ord(char) < 0x21 or ord(char) == 0x7F for char in url):
        raise ConfigError("URL de fournisseur invalide : espace ou caractère de contrôle")
    parts = urlsplit(url)
    host = parts.hostname
    if parts.scheme not in {"http", "https"} or not host:
        raise ConfigError("URL de fournisseur invalide : http(s)://hôte/chemin attendu")
    if parts.username or parts.password or parts.query or parts.fragment:
        raise ConfigError(
            f"URL de {host} : ni identifiants, ni paramètres, ni fragment "
            "(la clé passe par une variable d'environnement)"
        )
    if parts.scheme == "http":
        if external:
            raise ConfigError(f"fournisseur externe en clair refusé : {host} doit être en https")
        if not (_same_host(host) or _private_network(host)):
            raise ConfigError(f"http réservé au serveur local ou au réseau privé : {host} doit être en https")
        if has_key and not _same_host(host):
            raise ConfigError(f"clé en clair sur le réseau refusée : {host} doit être en https")
    return url.rstrip("/")


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


NonNegative = Annotated[float, Field(ge=0)]
PositiveInt = Annotated[int, Field(gt=0)]


class ProviderConfig(_Strict):
    api: Api = Api.OPENAI
    base_url: str
    base_url_env: str | None = None  # remplace base_url si la variable est définie (hôte du conteneur…)
    api_key_env: str | None = None  # None : pas de clé (modèle local)
    external: bool = True  # False : les données restent sur le serveur ou le réseau privé
    daily_budget_usd: NonNegative = 0.0  # plafond sur 24 h glissantes (NF5)
    timeout_s: Annotated[float, Field(gt=0, le=600)] = 60.0
    max_retries: Annotated[int, Field(ge=0, le=5)] = 2

    @field_validator("base_url_env", "api_key_env")
    @classmethod
    def _env_name(cls, value: str | None) -> str | None:
        if value is not None and not _ENV_NAME.match(value):
            msg = f"nom de variable d'environnement invalide : {value!r}"
            raise ValueError(msg)
        return value

    @model_validator(mode="after")
    def _url(self) -> ProviderConfig:
        self.resolved_base_url({})
        return self

    def resolved_base_url(self, env: Mapping[str, str]) -> str:
        url = (env.get(self.base_url_env, "") if self.base_url_env else "") or self.base_url
        return check_base_url(url, external=self.external, has_key=self.api_key_env is not None)


class ModelConfig(_Strict):
    provider: str
    model: Annotated[str, Field(min_length=1)]  # identifiant demandé au fournisseur
    # Prix réellement payés, en dollars par million de tokens, obligatoires : une offre
    # gratuite écrit 0. Sans prix, un modèle payant passerait sous un plafond à 0 $.
    price_in_per_mtok: NonNegative
    price_out_per_mtok: NonNegative
    requests_per_minute: PositiveInt | None = None
    tokens_per_minute: PositiveInt | None = None
    requests_per_day: PositiveInt | None = None
    tokens_per_day: PositiveInt | None = None
    structured_output: StructuredMode = StructuredMode.PROMPT
    strict_schema: bool = False  # mode strict du fournisseur : exige un schéma sans champ facultatif
    max_output_tokens: PositiveInt = 4096
    extra_body: dict[str, Any] = Field(default_factory=dict)  # paramètres propres au fournisseur

    @field_validator("extra_body")
    @classmethod
    def _extra(cls, value: dict[str, Any]) -> dict[str, Any]:
        if refused := sorted(value.keys() - _EXTRA_BODY):
            allowed = ", ".join(sorted(_EXTRA_BODY))
            msg = f"extra_body ne peut pas fixer {', '.join(refused)} ; admis : {allowed}"
            raise ValueError(msg)
        return value


class LLMConfig(_Strict):
    daily_budget_usd: NonNegative = 0.0  # plafond global sur 24 h glissantes (NF5 : 0 $ par défaut)
    max_wait_s: Annotated[float, Field(ge=0, le=300)] = 30.0  # attente maximale imposée par le limiteur
    cache_retention_days: PositiveInt = 30  # les prompts contiennent les questions des usagers (NF9)
    usage_retention_days: PositiveInt = 365  # journal d'usage : 12 mois (NF9)
    providers: dict[str, ProviderConfig]
    models: dict[str, ModelConfig]

    @model_validator(mode="after")
    def _references(self) -> LLMConfig:
        for key, model in self.models.items():
            provider = self.providers.get(model.provider)
            if provider is None:
                msg = f"modèle {key} : fournisseur inconnu {model.provider!r}"
                raise ValueError(msg)
            if provider.api is Api.ANTHROPIC and model.structured_output is not StructuredMode.PROMPT:
                msg = f"modèle {key} : l'API anthropic n'accepte ici que structured_output = 'prompt'"
                raise ValueError(msg)
        return self

    def resolve(self, key: str) -> tuple[ModelConfig, ProviderConfig]:
        model = self.models.get(key)
        if model is None:
            known = ", ".join(sorted(self.models)) or "aucun"
            msg = f"modèle inconnu {key!r} ; modèles configurés : {known}"
            raise ConfigError(msg)
        return model, self.providers[model.provider]


def load_config(path: Path | None = None, env: Mapping[str, str] | None = None) -> LLMConfig:
    """Charge `path`, sinon le fichier désigné par TAI_LLM_CONFIG, sinon `models.toml` du paquet."""
    env = os.environ if env is None else env
    if path is None and env.get(CONFIG_ENV):
        path = Path(env[CONFIG_ENV])
    source = "models.toml du paquet" if path is None else str(path)
    try:
        if path is None:
            text = resources.files("tai_llm").joinpath("models.toml").read_text(encoding="utf-8")
        else:
            text = path.read_text(encoding="utf-8")
        values = tomllib.loads(text)
        if env.get(MAX_WAIT_ENV):
            values["max_wait_s"] = env[MAX_WAIT_ENV]
        return LLMConfig.model_validate(values)
    except (OSError, tomllib.TOMLDecodeError, ValidationError) as error:
        msg = f"configuration LLM invalide ({source}) : {error}"
        raise ConfigError(msg) from error
