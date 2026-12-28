"""Formats d'échange : « Chat Completions » (OpenAI et compatibles) et API Messages d'Anthropic."""

from __future__ import annotations

import json
import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, SecretStr

from tai_llm.config import Api, ModelConfig, StructuredMode
from tai_llm.errors import LLMUnavailableError
from tai_llm.results import Message

ANTHROPIC_VERSION = "2023-06-01"
SCHEMA_INSTRUCTION = (
    "Réponds uniquement par un objet JSON valide, sans texte autour, conforme à ce schéma JSON :\n"
)
_SCHEMA_NAME = re.compile(r"[^A-Za-z0-9_-]")
MAX_TOKENS_REPORTED = 10_000_000  # au-delà, l'usage déclaré est aberrant : l'estimation le remplace
_KEY_PREFIXES = ("sk-", "sk_", "gsk_", "org-", "org_", "proj_", "aiza", "key-", "key_", "pk-", "rk-")
_WORD_PUNCTUATION = ".,;:!?()[]{}<>'\"`"


@dataclass(frozen=True)
class Parsed:
    """Réponse lue. Un nombre de tokens absent ou aberrant vaut None : le client garde son estimation."""

    text: str
    model: str
    system_fingerprint: str | None
    finish_reason: str | None
    tokens_in: int | None
    tokens_out: int | None


def endpoint(api: Api, base_url: str) -> str:
    return f"{base_url}/messages" if api is Api.ANTHROPIC else f"{base_url}/chat/completions"


def request_headers(api: Api, api_key: SecretStr | None) -> dict[str, str]:
    headers = {"content-type": "application/json", "accept": "application/json"}
    if api is Api.ANTHROPIC:
        headers["anthropic-version"] = ANTHROPIC_VERSION
        if api_key:
            headers["x-api-key"] = api_key.get_secret_value()
    elif api_key:
        headers["authorization"] = f"Bearer {api_key.get_secret_value()}"
    return headers


def _with_instruction(turns: list[dict[str, str]], instruction: str) -> list[dict[str, str]]:
    if turns and turns[0]["role"] == "system":
        return [{"role": "system", "content": f"{turns[0]['content']}\n\n{instruction}"}, *turns[1:]]
    return [{"role": "system", "content": instruction}, *turns]


def build_body(
    api: Api,
    model: ModelConfig,
    messages: Sequence[Message],
    *,
    max_tokens: int,
    temperature: float,
    seed: int | None,
    schema: type[BaseModel] | None,
) -> dict[str, Any]:
    """Corps exact de la requête, sans secret : il sert aussi de clé de cache."""
    turns = [{"role": message.role, "content": message.content} for message in messages]
    response_format: dict[str, Any] | None = None
    if schema is not None:
        schema_json = schema.model_json_schema()
        if model.structured_output is StructuredMode.JSON_SCHEMA:
            name = _SCHEMA_NAME.sub("_", schema.__name__)[:64]
            response_format = {
                "type": "json_schema",
                "json_schema": {"name": name, "schema": schema_json, "strict": model.strict_schema},
            }
        else:
            described = json.dumps(schema_json, ensure_ascii=False, sort_keys=True)
            turns = _with_instruction(turns, SCHEMA_INSTRUCTION + described)
            if model.structured_output is StructuredMode.JSON_OBJECT:
                response_format = {"type": "json_object"}
    body: dict[str, Any]
    if api is Api.ANTHROPIC:
        system = "\n\n".join(turn["content"] for turn in turns if turn["role"] == "system")
        body = {
            "model": model.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [turn for turn in turns if turn["role"] != "system"],
        }
        if system:
            body["system"] = system
    else:
        body = {"model": model.model, "messages": turns, "max_tokens": max_tokens, "temperature": temperature}
        if seed is not None:
            body["seed"] = seed
        if response_format is not None:
            body["response_format"] = response_format
    return {**model.extra_body, **body}


def _text(value: Any) -> str | None:
    return value if isinstance(value, str) else None


def _label(value: Any) -> str | None:
    """Chaîne courte venue du fournisseur, sans caractère de contrôle (journaux, SQLite)."""
    if not isinstance(value, str):
        return None
    clean = "".join(char for char in value if char.isprintable())[:200]
    return clean or None


def _count(value: Any) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value if 0 <= value <= MAX_TOKENS_REPORTED else None


def parse_response(api: Api, raw: bytes, *, provider: str, requested_model: str) -> Parsed:
    try:
        data = json.loads(raw)
        if api is Api.ANTHROPIC:
            text = "".join(block.get("text", "") for block in data["content"] if block.get("type") == "text")
            usage = data.get("usage") or {}
            return Parsed(
                text=text,
                model=_label(data.get("model")) or requested_model,
                system_fingerprint=None,
                finish_reason=_label(data.get("stop_reason")),
                tokens_in=_count(usage.get("input_tokens")),
                tokens_out=_count(usage.get("output_tokens")),
            )
        choice = data["choices"][0]
        usage = data.get("usage") or {}
        return Parsed(
            text=_text(choice["message"].get("content")) or "",
            model=_label(data.get("model")) or requested_model,
            system_fingerprint=_label(data.get("system_fingerprint")),
            finish_reason=_label(choice.get("finish_reason")),
            tokens_in=_count(usage.get("prompt_tokens")),
            tokens_out=_count(usage.get("completion_tokens")),
        )
    except (ValueError, KeyError, IndexError, TypeError, AttributeError, RecursionError) as error:
        msg = f"réponse inattendue de {provider} ({type(error).__name__})"
        raise LLMUnavailableError(msg) from None


def rejected_output(raw: bytes) -> tuple[str, bool] | None:
    """Sortie du modèle refusée par le fournisseur, et si elle a été tronquée ; None pour une autre erreur.

    Groq valide lui-même le JSON demandé et répond HTTP 400 (`json_validate_failed`, texte dans
    `failed_generation`) : c'est une faute du modèle (T14), pas une panne du service.
    """
    try:
        error = json.loads(raw)["error"]
        if error["code"] != "json_validate_failed":
            return None
        truncated = "max completion tokens" in str(error.get("message", "")).lower()
        return _text(error.get("failed_generation")) or "", truncated
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return None


def _mask(word: str) -> str:
    core = word.strip(_WORD_PUNCTUATION)
    looks_like_key = core.lower().startswith(_KEY_PREFIXES) or (
        len(core) >= 8 and any(char.isdigit() or char in "*…" for char in core)
    )
    return word.replace(core, "[masqué]") if core and looks_like_key else word


def provider_message(raw: bytes) -> str:
    """Message d'erreur du fournisseur (`{"error": {"message": …}}`), expurgé et tronqué.

    Texte non fiable : les caractères de contrôle (faux journaux) sont retirés, et les
    mots qui ressemblent à une clé ou à un identifiant (« sk-…abcd », « org_01… ») masqués.
    """
    try:
        data = json.loads(raw)
    except (ValueError, RecursionError):
        return ""
    error = data.get("error") if isinstance(data, dict) else None
    message = error.get("message") if isinstance(error, dict) else error
    if not isinstance(message, str):
        return ""
    clean = "".join(char if char.isprintable() else " " for char in message[:2000])
    return " ".join(_mask(word) for word in clean.split())[:200]


def extract_json(text: str) -> str:
    """Objet JSON contenu dans la réponse, débarrassé d'éventuelles balises Markdown ou de texte autour."""
    start, end = text.find("{"), text.rfind("}")
    return text[start : end + 1] if 0 <= start < end else text.strip()
