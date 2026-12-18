"""Contrat de réponse v1 du moteur Text-to-SQL (SPEC §8.1, F19).

C'est l'interface figée entre le binôme A (moteur) et le binôme B (API et
interface). Toute modification passe par une PR qui met à jour l'instantané
OpenAPI (docs/api/openapi-v1.json) et la SPEC ; le test d'instantané échoue
sinon.

Écarts volontaires par rapport à l'ébauche de la SPEC, consignés en §8.1 :
- ``status`` explicite (réponse, résultat vide, clarification, abstention),
  pour que l'interface n'ait pas à le déduire de champs nuls ;
- ``abstention`` porte un motif codé et un message ;
- ``confidence``, ``result`` et ``chart_suggestion`` sont nuls quand aucune
  requête n'a été exécutée (clarification, abstention) ;
- les signaux de confiance sont typés (entiers plutôt que la chaîne « 5/5 »)
  et ``confidence.reasons`` donne les raisons en français pour le survol ;
- ``meta.request_id`` relie la réponse au journal (retours 👍/👎, épinglage).
"""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

CONTRACT_VERSION = "1.0.0"

Scalar = str | int | float | bool | None


class _Model(BaseModel):
    # En sortie, les champs à valeur par défaut sont toujours présents : le schéma
    # OpenAPI les déclare requis, et les types TypeScript générés n'ont pas de undefined.
    model_config = ConfigDict(extra="forbid", frozen=True, json_schema_serialization_defaults_required=True)


class ResponseStatus(StrEnum):
    """Nature de la réponse, qui décide de l'affichage."""

    ANSWERED = "answered"
    EMPTY = "empty"
    CLARIFICATION = "clarification"
    ABSTENTION = "abstention"


class ConfidenceLevel(StrEnum):
    ELEVEE = "élevée"
    MOYENNE = "moyenne"
    FAIBLE = "faible"


class AbstentionReason(StrEnum):
    OUT_OF_SCOPE = "out_of_scope"
    NO_DATA = "no_data"
    UNSAFE_REQUEST = "unsafe_request"
    LOW_CONFIDENCE = "low_confidence"


class ColumnType(StrEnum):
    INTEGER = "integer"
    NUMBER = "number"
    TEXT = "text"
    BOOLEAN = "boolean"
    DATE = "date"


class ChartType(StrEnum):
    BAR = "bar"
    LINE = "line"
    PIE = "pie"
    KPI = "kpi"
    TABLE = "table"


class WarningCode(StrEnum):
    """Avertissements connus de l'interface (F29) ; la liste peut s'allonger."""

    TRUNCATED = "truncated"
    EMPTY_RESULT = "empty_result"
    MISSING_DATA = "missing_data"
    MIXED_CAMPAIGNS = "mixed_campaigns"
    LOW_CONFIDENCE = "low_confidence"
    ASSUMPTION = "assumption"
    SOURCES_TRUNCATED = "sources_truncated"
    # Widgets des tableaux de bord (F35, F36), jamais émis par une question.
    NO_SOURCE = "no_source"
    FILTER_IGNORED = "filter_ignored"
    FILTER_AFTER_LIMIT = "filter_after_limit"


class QuestionRequest(_Model):
    question: Annotated[
        str,
        Field(min_length=1, max_length=1000, description="Question en français, telle que saisie."),
    ]
    strategy: Annotated[
        str | None,
        Field(
            default=None,
            pattern=r"^s[0-9]$",
            description=(
                "Stratégie demandée (s0 à s6), suivie seulement si le moteur l'autorise "
                "(banc, diagnostic) ; sinon, celle de production."
            ),
        ),
    ] = None


class ConfidenceSignals(_Model):
    candidates_total: Annotated[int, Field(ge=0, description="Nombre de requêtes candidates générées.")]
    candidates_agreeing: Annotated[
        int, Field(ge=0, description="Candidates qui donnent le même résultat que la requête retenue.")
    ]
    self_corrections: Annotated[int, Field(ge=0, description="Tentatives d'auto-correction (au plus 2).")]
    linking_coverage: Annotated[
        float, Field(ge=0, le=1, description="Part des notions de la question rattachées au schéma.")
    ]
    empty_result: bool

    @model_validator(mode="after")
    def _agreeing_within_total(self) -> Self:
        if self.candidates_agreeing > self.candidates_total:
            raise ValueError("candidates_agreeing ne peut pas dépasser candidates_total")
        return self


class Confidence(_Model):
    score: Annotated[float, Field(ge=0, le=1, description="Score calibré sur le jeu de dev (F20).")]
    level: ConfidenceLevel
    signals: ConfidenceSignals
    reasons: Annotated[
        list[str],
        Field(description="Raisons lisibles, affichées au survol du badge (F25)."),
    ]


class Column(_Model):
    name: str
    type: ColumnType
    unit: str | None = None


class Result(_Model):
    columns: list[Column]
    rows: list[list[Scalar]]
    row_count: Annotated[int, Field(ge=0, description="Lignes renvoyées (après plafond).")]
    truncated: Annotated[bool, Field(description="Vrai si le plafond de lignes a coupé le résultat.")]

    @model_validator(mode="after")
    def _rows_match_columns(self) -> Self:
        width = len(self.columns)
        if any(len(row) != width for row in self.rows):
            raise ValueError("chaque ligne doit avoir autant de valeurs que de colonnes")
        if self.row_count != len(self.rows):
            raise ValueError("row_count doit être égal au nombre de lignes")
        return self


class ChartSuggestion(_Model):
    type: ChartType
    x: str | None = None
    y: str | None = None
    series: str | None = None


class Source(_Model):
    document_id: Annotated[int, Field(ge=1)]
    title: str
    page: Annotated[int, Field(ge=1, description="Page du PDF d'où vient la valeur (F28).")]


class ResponseWarning(_Model):
    code: str
    message: str


class Clarification(_Model):
    question: str
    options: Annotated[list[str], Field(min_length=2, max_length=4)]


class Abstention(_Model):
    reason: AbstentionReason
    message: str


class Meta(_Model):
    request_id: Annotated[str, Field(description="Identifiant de la question dans le journal (F42).")]
    contract_version: str = CONTRACT_VERSION
    strategy: str
    strategy_hash: str
    model: Annotated[str, Field(description="Identifiant exact du modèle (F21).")]
    latency_ms: Annotated[int, Field(ge=0)]
    tokens_in: Annotated[int, Field(ge=0)]
    tokens_out: Annotated[int, Field(ge=0)]
    cost_usd: Annotated[float, Field(ge=0)]


class QuestionResponse(_Model):
    """Réponse complète à une question (F19, F23 à F30)."""

    status: ResponseStatus
    question: str
    interpretation: Annotated[str, Field(description="« Ce que j'ai compris » (F23).")]
    sql: str | None = None
    assumptions: list[str] = Field(default_factory=list)
    confidence: Confidence | None = None
    result: Result | None = None
    chart_suggestion: ChartSuggestion | None = None
    sources: list[Source] = Field(default_factory=list)
    warnings: list[ResponseWarning] = Field(default_factory=list)
    clarification: Clarification | None = None
    abstention: Abstention | None = None
    meta: Meta

    @model_validator(mode="after")
    def _consistent_with_status(self) -> Self:
        executed = self.status in (ResponseStatus.ANSWERED, ResponseStatus.EMPTY)
        if executed:
            if self.sql is None or self.result is None or self.confidence is None:
                raise ValueError("une réponse exécutée porte sql, result et confidence")
            if self.clarification is not None or self.abstention is not None:
                raise ValueError("une réponse exécutée n'a ni clarification ni abstention")
            if (self.status is ResponseStatus.EMPTY) != (self.result.row_count == 0):
                raise ValueError("status 'empty' si et seulement si le résultat n'a aucune ligne")
        else:
            if self.result is not None or self.chart_suggestion is not None:
                raise ValueError("pas de résultat sans requête exécutée")
            if self.status is ResponseStatus.CLARIFICATION and self.clarification is None:
                raise ValueError("une clarification porte clarification")
            if self.status is ResponseStatus.ABSTENTION and self.abstention is None:
                raise ValueError("une abstention porte abstention")
        if self.status is ResponseStatus.ANSWERED and not self.sources:
            raise ValueError("une réponse non vide cite au moins une source (F28)")
        return self


class Problem(_Model):
    """Erreur au format RFC 9457 (application/problem+json)."""

    type: str = "about:blank"
    title: str
    status: int
    detail: str
    code: str
