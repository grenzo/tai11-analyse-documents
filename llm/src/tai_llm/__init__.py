"""Fournisseurs LLM interchangeables par configuration (F21) avec cache, limiteur et plafond (F22, NF5).

from tai_llm import LLMClient, Message

client = LLMClient.from_env()
réponse = client.structured("groq-gpt-oss-20b", [Message(role="user", content="…")], MonSchéma)
"""

from tai_llm.cache import DiskCache
from tai_llm.client import LLMClient, cost_usd
from tai_llm.config import (
    Api,
    ConfigError,
    LLMConfig,
    ModelConfig,
    ProviderConfig,
    StructuredMode,
    load_config,
)
from tai_llm.errors import LLMError, LLMOutputError, LLMUnavailableError, QuotaExceededError
from tai_llm.ledger import UsageLedger, UsageRow
from tai_llm.results import Completion, Message, Structured
from tai_llm.transport import HttpRequest, HttpResponse, Transport, TransportError, urllib_transport

__all__ = [
    "Api",
    "Completion",
    "ConfigError",
    "DiskCache",
    "HttpRequest",
    "HttpResponse",
    "LLMClient",
    "LLMConfig",
    "LLMError",
    "LLMOutputError",
    "LLMUnavailableError",
    "Message",
    "ModelConfig",
    "ProviderConfig",
    "QuotaExceededError",
    "Structured",
    "StructuredMode",
    "Transport",
    "TransportError",
    "UsageLedger",
    "UsageRow",
    "cost_usd",
    "load_config",
    "urllib_transport",
]
