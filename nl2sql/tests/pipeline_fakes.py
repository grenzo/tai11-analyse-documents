"""Doublures du pipeline : LLM scripté, base simulée, catalogue enregistré (aucun réseau, aucune base)."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from nl2sql.fewshot import ExampleStore
from nl2sql.pipeline import PipelineEngine
from nl2sql.prompts import Generation
from nl2sql.sandbox import QueryResult
from nl2sql.schema import SchemaCatalog
from nl2sql.validator import ValidatedSQL
from tai_llm import Completion, Message, Structured

CATALOG = SchemaCatalog.from_file(Path(__file__).parent / "data" / "catalogue.json")
MODEL_ID = "openai/gpt-oss-20b"
SENTINEL = 987654  # valeur lue en base qui ne doit jamais revenir dans un prompt (T6)
SQL_MARSEILLE = (
    "SELECT nom_ecole, campagne, enseignants_chercheurs FROM personnels "
    "WHERE ecole = 'MARSEILLE' AND campagne = 2026"
)
RESULT_MARSEILLE = QueryResult(
    columns=["nom_ecole", "campagne", "enseignants_chercheurs"],
    rows=[["Polytech Marseille", 2026, SENTINEL]],
    truncated=False,
)


def completion(text: str = "{}", *, model_key: str = "groq-gpt-oss-20b") -> Completion:
    return Completion(
        model_key=model_key,
        provider="groq",
        model=MODEL_ID,
        system_fingerprint="fp_test",
        text=text,
        finish_reason="stop",
        tokens_in=100,
        tokens_out=20,
        cost_usd=0.0,
        latency_ms=10,
        cached=False,
    )


def generation(sql: str | None = SQL_MARSEILLE, **fields: Any) -> Generation:
    values: dict[str, Any] = {
        "interpretation": "Enseignants-chercheurs de Polytech Marseille en 2026.",
        "assumptions": [],
        "plan": [],
        "sql": sql,
    }
    values.update(fields)
    return Generation(**values)


@dataclass
class Call:
    model_key: str
    messages: list[Message]
    schema: type[BaseModel]
    temperature: float
    seed: int | None
    max_tokens: int | None = None

    @property
    def text(self) -> str:
        return "\n".join(message.content for message in self.messages)


Scripted = BaseModel | Exception | Callable[[list[Message]], BaseModel]


@dataclass
class FakeLLM:
    """Répond selon le schéma demandé, dans l'ordre du script ; la dernière réponse se répète."""

    script: dict[type[BaseModel], list[Scripted]]
    calls: list[Call] = field(default_factory=list)
    config: Any = None  # comme LLMClient.config : plafonds de sortie des modèles

    def structured(
        self,
        model_key: str,
        messages: Sequence[Message],
        schema: type[BaseModel],
        *,
        max_tokens: int | None = None,
        temperature: float = 0.0,
        seed: int | None = None,
        use_cache: bool = True,
    ) -> Structured[Any]:
        del use_cache
        self.calls.append(Call(model_key, list(messages), schema, temperature, seed, max_tokens))
        queue = self.script[schema]
        item = queue.pop(0) if len(queue) > 1 else queue[0]
        if isinstance(item, Exception):
            raise item
        value = item if isinstance(item, BaseModel) else item(list(messages))
        return Structured(value=value, completion=completion(value.model_dump_json(), model_key=model_key))

    def of(self, schema: type[BaseModel]) -> list[Call]:
        return [call for call in self.calls if call.schema is schema]


@dataclass
class FakeDatabase:
    """Exécute les requêtes validées : la première clé trouvée dans le SQL donne le résultat."""

    answers: dict[str, QueryResult | Exception] = field(default_factory=dict)
    provenance: list[list[Any]] = field(default_factory=lambda: [[26, 5]])
    documents: list[list[Any]] = field(default_factory=lambda: [[26, "Polytech Marseille", "cti", 2026]])
    queries: list[str] = field(default_factory=list)

    def __call__(self, query: ValidatedSQL) -> QueryResult:
        assert query.is_authentic()
        self.queries.append(query.sql)
        if "prov_document_id" in query.sql:
            return QueryResult(
                columns=["prov_document_id", "prov_page"], rows=self.provenance, truncated=False
            )
        if query.sql.startswith("SELECT document_id, nom_ecole, source, campagne FROM documents"):
            return QueryResult(
                columns=["document_id", "nom_ecole", "source", "campagne"],
                rows=self.documents,
                truncated=False,
            )
        for key, value in self.answers.items():
            if key in query.sql:
                if isinstance(value, Exception):
                    raise value
                return value
        return RESULT_MARSEILLE


class Clock:
    def __init__(self) -> None:
        self.now = 100.0

    def __call__(self) -> float:
        self.now += 0.25
        return self.now


def engine(llm: FakeLLM, database: FakeDatabase | None = None, **options: Any) -> PipelineEngine:
    return PipelineEngine(
        CATALOG,
        llm,  # type: ignore[arg-type]
        examples=options.pop("examples", ExampleStore.load()),
        executor=database or FakeDatabase(),
        monotonic=options.pop("monotonic", Clock()),
        allow_request_strategy=options.pop("allow_request_strategy", True),
        **options,
    )
