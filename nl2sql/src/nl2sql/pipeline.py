"""Pipeline Text-to-SQL en étapes activables (F13 à F20) : le vrai moteur.

Déroulé d'une question, selon la stratégie (S0 à S6, fichiers `strategies/`) :

1. intention (S6) : répondre, demander une précision ou s'abstenir (F18) ;
2. schema linking (S3+) : notions de la question rattachées aux colonnes, vues utiles ;
3. génération : consignes, schéma (DDL brut en S0, enrichi ensuite), exemples few-shot
   (S2+), plan (S3+), puis la question ;
4. validation (`validate_sql`) et exécution en bac à sable (rôle `nl2sql_reader`) ;
5. auto-correction (S4+) : le code et le message d'erreur, jamais de données, sont
   renvoyés au modèle ; un résultat vide déclenche une vérification des filtres ;
6. N candidates (S5+) départagées par vote sur la signature de leur résultat ;
7. provenance (document, page), avertissements, graphique et confiance.

Le pipeline n'envoie au LLM que la question, le schéma et des exemples ; aucune ligne de
résultat (T6, ADR 0002). Un échec du fournisseur devient `LLMUnavailableError` ou
`QuotaExceededError` (problem+json 503 ou 429) ; un échec du modèle à produire une
requête valide devient une abstention motivée.
"""

from __future__ import annotations

import json
import logging
import os
import time
import uuid
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel

import tai_llm
from nl2sql import answer, prompts
from nl2sql.confidence import assess
from nl2sql.contract import (
    Abstention,
    AbstentionReason,
    Clarification,
    ConfidenceLevel,
    ConfidenceSignals,
    Meta,
    QuestionRequest,
    QuestionResponse,
    ResponseStatus,
    ResponseWarning,
    Result,
    Source,
    WarningCode,
)
from nl2sql.engine import EngineError, LLMUnavailableError, QuotaExceededError
from nl2sql.fewshot import ExampleStore
from nl2sql.prompts import Generation, IntentDecision, Linking
from nl2sql.provenance import describe_documents, find_sources
from nl2sql.sandbox import QueryResult, SandboxError, execute, reader_url
from nl2sql.schema import SchemaCatalog, render
from nl2sql.strategy import Strategy, load_strategy
from nl2sql.validator import DEFAULT_MAX_ROWS, SQLRejectedError, ValidatedSQL, validate_sql
from tai_llm import LLMClient, Message

logger = logging.getLogger(__name__)

MODEL_ENV = "NL2SQL_MODEL"
MAX_ASSUMPTIONS = 5
MAX_LINKED_VIEWS = 6
# Erreurs d'infrastructure : le modèle n'y peut rien, inutile de lui demander une correction.
_INFRASTRUCTURE = frozenset(
    {"connexion_impossible", "role_incorrect", "encodage_incorrect", "requete_non_validee"}
)

DATABASE_MESSAGE = "La base de données ne répond pas ; réessayez plus tard."
LOW_CONFIDENCE_MESSAGE = "Confiance faible : vérifiez la réponse dans les sources citées."
QUOTA_MESSAGE = "Le quota du fournisseur de modèle est atteint ; réessayez plus tard."
UNAVAILABLE_MESSAGE = "Le modèle de langage ne répond pas ; réessayez dans quelques instants."
NO_SOURCE_MESSAGE = (
    "J'ai trouvé un résultat, mais je ne peux pas le relier à une page des fiches : "
    "je préfère ne pas répondre sans source vérifiable."
)
FAILED_MESSAGE = (
    "Je n'ai pas réussi à écrire une requête valide pour cette question. "
    "Essayez de la reformuler, en précisant l'école, la campagne ou l'indicateur."
)
OUT_OF_SCOPE_MESSAGE = "Les fiches CTI et DEFI ne permettent pas de répondre à cette question."

Executor = Callable[[ValidatedSQL], QueryResult]


class ModelConfigurationError(EngineError):
    code = "engine_error"
    http_status = 500
    title = "Modèle mal configuré"


class DatabaseUnavailableError(EngineError):
    code = "database_unavailable"
    http_status = 503
    title = "Base de données indisponible"


@dataclass(frozen=True)
class StepTrace:
    """Une étape du déroulé, pour le banc d'évaluation et le diagnostic (jamais montrée à l'usager)."""

    step: str
    candidate: int | None = None
    outcome: str = "ok"
    model: str | None = None
    tokens_in: int = 0
    tokens_out: int = 0
    cost_usd: float = 0.0
    latency_ms: int = 0
    cached: bool = False
    sql: str | None = None


@dataclass
class _Run:
    question: str
    strategy: Strategy
    started: float
    trace: list[StepTrace] = field(default_factory=list)
    model: str | None = None

    def record(self, step: str, completion: tai_llm.Completion, outcome: str, candidate: int | None) -> None:
        self.model = completion.model or self.model
        self.trace.append(
            StepTrace(
                step=step,
                candidate=candidate,
                outcome=outcome,
                model=completion.model,
                tokens_in=completion.tokens_in,
                tokens_out=completion.tokens_out,
                cost_usd=completion.cost_usd,
                latency_ms=completion.latency_ms,
                cached=completion.cached,
            )
        )

    def note(self, step: str, outcome: str, *, candidate: int | None = None, sql: str | None = None) -> None:
        self.trace.append(StepTrace(step=step, candidate=candidate, outcome=outcome, sql=sql))


@dataclass(frozen=True)
class Candidate:
    index: int
    output: Generation | None
    validated: ValidatedSQL | None = None
    result: QueryResult | None = None
    corrections: int = 0
    error: str | None = None

    @property
    def succeeded(self) -> bool:
        return self.validated is not None and self.result is not None


@dataclass(frozen=True)
class PipelineRun:
    response: QuestionResponse
    trace: tuple[StepTrace, ...]
    candidates: tuple[Candidate, ...] = ()


class _Fixable(Exception):
    def __init__(self, code: str, detail: str) -> None:
        super().__init__(code)
        self.code = code
        self.detail = detail


def _normalized(value: Any) -> Any:
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return value
    if isinstance(value, int | float):
        return round(float(value), 6)
    return str(value)


def signature(result: QueryResult) -> str:
    """Empreinte d'un résultat, indépendante de l'ordre des lignes (vote entre candidates)."""
    rows = sorted(json.dumps([_normalized(v) for v in row], ensure_ascii=False) for row in result.rows)
    return json.dumps([len(result.columns), rows], ensure_ascii=False)


def vote(candidates: Sequence[Candidate]) -> tuple[Candidate | None, int]:
    """Candidate retenue et nombre de candidates d'accord avec elle.

    À égalité, le groupe de la candidate la plus ancienne (la première, à température 0).
    """
    groups: dict[str, list[Candidate]] = {}
    for candidate in candidates:
        if candidate.succeeded and candidate.result is not None:
            groups.setdefault(signature(candidate.result), []).append(candidate)
    if not groups:
        return None, 0
    best = min(groups.values(), key=lambda group: (-len(group), min(c.index for c in group)))
    return min(best, key=lambda c: c.index), len(best)


class PipelineEngine:
    """Moteur réel, conforme à l'interface `Engine`."""

    def __init__(
        self,
        catalog: SchemaCatalog,
        llm: LLMClient,
        *,
        examples: ExampleStore | None = None,
        executor: Executor | None = None,
        strategy: Strategy | None = None,
        model: str | None = None,
        exclude_examples: Iterable[str] = (),
        max_rows: int = DEFAULT_MAX_ROWS,
        monotonic: Callable[[], float] = time.monotonic,
    ) -> None:
        self.catalog = catalog
        self.llm = llm
        self.examples = examples or ExampleStore.load()
        self.executor: Executor = executor or execute
        self.default_strategy = strategy
        self.model = model
        self.exclude_examples = tuple(exclude_examples)
        self.max_rows = max_rows
        self._monotonic = monotonic

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> PipelineEngine:
        """Moteur de production : catalogue lu avec le rôle de lecture, client LLM, exemples livrés."""
        env = os.environ if env is None else env
        url = reader_url(env.get("NL2SQL_DATABASE_URL"))
        catalog = SchemaCatalog.from_database(url)
        return cls(
            catalog,
            LLMClient.from_env(env),
            executor=lambda query: execute(query, url=url),
            model=env.get(MODEL_ENV) or None,
        )

    # --- Interface Engine ----------------------------------------------------------------

    def ask(self, request: QuestionRequest) -> QuestionResponse:
        return self.run(request).response

    def strategy_for(self, request: QuestionRequest) -> Strategy:
        strategy = (
            load_strategy(request.strategy)
            if request.strategy
            else (self.default_strategy or load_strategy())
        )
        return strategy.with_model(self.model) if self.model else strategy

    def run(self, request: QuestionRequest, *, strategy: Strategy | None = None) -> PipelineRun:
        strategy = strategy or self.strategy_for(request)
        run = _Run(question=request.question, strategy=strategy, started=self._monotonic())
        steps = strategy.steps
        overview = self.catalog.render_overview()

        if steps.intent:
            decision = self._call(
                run, "intent", IntentDecision, prompts.intent_messages(overview, run.question)
            )
            early = self._intent_response(run, decision)
            if early is not None:
                return PipelineRun(early, tuple(run.trace))

        views: list[str] | None = None
        coverage = 1.0
        if steps.linking:
            linking = self._call(run, "linking", Linking, prompts.linking_messages(overview, run.question))
            views, coverage = self._linked(linking)

        schema = render(self.catalog, enriched=steps.enriched_schema, views=views)
        examples = self.examples.select(run.question, steps.few_shot, exclude=self.exclude_examples)
        messages = prompts.generation_messages(
            schema, examples, run.question, decomposition=steps.decomposition
        )
        candidates = tuple(self._candidate(run, index, messages) for index in range(steps.candidates))
        winner, agreeing = vote(candidates)
        if winner is None:
            return PipelineRun(self._failure(run, candidates), tuple(run.trace), candidates)
        response = self._answer(
            run, winner, agreeing, len(candidates), coverage, linking_measured=steps.linking
        )
        return PipelineRun(response, tuple(run.trace), candidates)

    # --- Étapes --------------------------------------------------------------------------

    def _call[T: BaseModel](
        self,
        run: _Run,
        step: str,
        schema: type[T],
        messages: Sequence[Message],
        *,
        candidate: int | None = None,
    ) -> T | None:
        strategy = run.strategy
        later = candidate is not None and candidate > 0
        try:
            structured = self.llm.structured(
                strategy.model,
                messages,
                schema,
                max_tokens=self._output_limit(strategy),
                temperature=strategy.candidate_temperature if later else strategy.temperature,
                seed=strategy.seed + (candidate or 0),
            )
        except tai_llm.LLMOutputError as error:
            run.record(step, error.completion, "sortie_invalide", candidate)
            return None
        except tai_llm.ConfigError as error:
            # Modèle inconnu ou URL refusée : le message peut citer la configuration, il reste au journal.
            logger.error("configuration du modèle %s invalide : %s", strategy.model, error)
            raise ModelConfigurationError(f"Le modèle {strategy.model!r} est mal configuré.") from None
        except tai_llm.QuotaExceededError as error:
            logger.warning("quota LLM atteint (%s) : %s", error.limit, error.detail)
            raise QuotaExceededError(QUOTA_MESSAGE) from None
        except tai_llm.LLMError as error:
            logger.warning("fournisseur LLM indisponible (%s) : %s", error.code, error.detail)
            raise LLMUnavailableError(UNAVAILABLE_MESSAGE) from None
        run.record(step, structured.completion, "ok", candidate)
        return structured.value

    def _output_limit(self, strategy: Strategy) -> int:
        """`max_tokens` de la stratégie, ramené au plafond du modèle (un modèle local en a un plus bas)."""
        models: Any = getattr(getattr(self.llm, "config", None), "models", None)
        model = models.get(strategy.model) if isinstance(models, dict) else None
        return min(strategy.max_tokens, model.max_output_tokens) if model is not None else strategy.max_tokens

    def _intent_response(self, run: _Run, decision: IntentDecision | None) -> QuestionResponse | None:
        if decision is None or decision.decision == "answer":
            return None  # sortie illisible : on tente de répondre plutôt que de bloquer
        message = decision.message.strip()
        if decision.decision == "clarify":
            options = [option.strip() for option in decision.options if option.strip()][:4]
            if len(options) < 2 or not message:
                return None
            return self._response(
                run,
                status=ResponseStatus.CLARIFICATION,
                interpretation="La question admet plusieurs lectures qui donnent des réponses différentes.",
                clarification=Clarification(question=message, options=options),
            )
        reason = {
            "unsafe_request": AbstentionReason.UNSAFE_REQUEST,
            "no_data": AbstentionReason.NO_DATA,
        }.get(decision.reason, AbstentionReason.OUT_OF_SCOPE)
        return self._response(
            run,
            status=ResponseStatus.ABSTENTION,
            interpretation=message or OUT_OF_SCOPE_MESSAGE,
            abstention=Abstention(reason=reason, message=message or OUT_OF_SCOPE_MESSAGE),
        )

    def _linked(self, linking: Linking | None) -> tuple[list[str] | None, float]:
        if linking is None:
            return None, 1.0
        names = self.catalog.names
        mapped = 0
        views = {view for view in linking.views if view in names}
        for notion in linking.notions:
            if notion.column is None:
                continue
            view, _, column = notion.column.rpartition(".")
            view = view.rpartition(".")[2]  # « analytics.vue.colonne » admis
            if view in names and (info := self.catalog.view(view)) is not None and info.column(column):
                mapped += 1
                views.add(view)
            elif not view and any(info.column(column) for info in self.catalog.views):
                mapped += 1
        coverage = mapped / len(linking.notions) if linking.notions else 1.0
        if not views or len(views) > MAX_LINKED_VIEWS:
            return None, coverage
        return sorted(views), coverage

    def _execute(self, sql: str) -> tuple[ValidatedSQL, QueryResult]:
        try:
            validated = validate_sql(sql, self.catalog.names, max_rows=self.max_rows)
        except SQLRejectedError as error:
            raise _Fixable(error.code, error.detail) from None
        try:
            return validated, self.executor(validated)
        except SandboxError as error:
            if error.code in _INFRASTRUCTURE:
                logger.error("bac à sable inutilisable : %s", error.code)
                raise DatabaseUnavailableError(DATABASE_MESSAGE) from None
            raise _Fixable(error.code, error.detail) from None

    def _candidate(self, run: _Run, index: int, messages: list[Message]) -> Candidate:
        budget = run.strategy.steps.self_correction
        corrections = 0
        last_output: Generation | None = None
        last_error = "sortie_invalide"
        empty: Candidate | None = None
        for attempt in range(budget + 1):
            step = "generation" if attempt == 0 else "correction"
            output = self._call(run, step, Generation, messages, candidate=index)
            if output is None:
                feedback = prompts.INVALID_FEEDBACK
                last_error = "sortie_invalide"
            elif not (output.sql or "").strip():
                run.note("execution", "sans_requete", candidate=index)
                return empty or Candidate(index, output, corrections=corrections, error="sans_requete")
            else:
                last_output = output
                try:
                    validated, result = self._execute(output.sql or "")
                except _Fixable as error:
                    run.note("execution", error.code, candidate=index, sql=output.sql)
                    feedback = prompts.ERROR_FEEDBACK.format(code=error.code, detail=error.detail)
                    last_error = error.code
                else:
                    run.note(
                        "execution", "ok" if result.row_count else "vide", candidate=index, sql=validated.sql
                    )
                    found = Candidate(index, output, validated, result, corrections)
                    if result.row_count or empty is not None or attempt == budget:
                        return found
                    empty = found  # résultat vide : une vérification des filtres, puis on s'en tient là
                    feedback = prompts.EMPTY_FEEDBACK
            if attempt == budget:
                break
            corrections += 1
            messages = prompts.correction_messages(messages, output, feedback)
        return empty or Candidate(index, last_output, corrections=corrections, error=last_error)

    # --- Réponses ------------------------------------------------------------------------

    def _response(self, run: _Run, **fields: Any) -> QuestionResponse:
        meta = Meta(
            request_id=str(uuid.uuid4()),
            strategy=run.strategy.name,
            strategy_hash=run.strategy.hash,
            model=run.model or run.strategy.model,
            latency_ms=max(0, round((self._monotonic() - run.started) * 1000)),
            tokens_in=sum(step.tokens_in for step in run.trace),
            tokens_out=sum(step.tokens_out for step in run.trace),
            cost_usd=round(sum(step.cost_usd for step in run.trace), 6),
        )
        return QuestionResponse(question=run.question, meta=meta, **fields)

    def _failure(self, run: _Run, candidates: Sequence[Candidate]) -> QuestionResponse:
        output = next((c.output for c in candidates if c.output is not None), None)
        out_of_scope = all(c.error == "sans_requete" for c in candidates)
        message = OUT_OF_SCOPE_MESSAGE if out_of_scope else FAILED_MESSAGE
        reason = AbstentionReason.OUT_OF_SCOPE if out_of_scope else AbstentionReason.LOW_CONFIDENCE
        interpretation = (
            output.interpretation.strip() if output and output.interpretation.strip() else message
        )
        return self._response(
            run,
            status=ResponseStatus.ABSTENTION,
            interpretation=interpretation,
            sql=None if out_of_scope or output is None else output.sql,
            abstention=Abstention(reason=reason, message=message),
        )

    def _answer(
        self,
        run: _Run,
        winner: Candidate,
        agreeing: int,
        total: int,
        coverage: float,
        *,
        linking_measured: bool,
    ) -> QuestionResponse:
        output, validated, result = winner.output, winner.validated, winner.result
        if output is None or validated is None or result is None:
            raise TypeError("seule une candidate exécutée peut être retenue")
        assumptions = [text.strip() for text in output.assumptions if text.strip()][:MAX_ASSUMPTIONS]
        columns = answer.columns_of(result)
        status = ResponseStatus.ANSWERED if result.row_count else ResponseStatus.EMPTY
        sources: list[Source] = []
        documents = []
        if status is ResponseStatus.ANSWERED:
            pairs = find_sources(validated.sql, self.catalog, self.executor)
            infos = describe_documents((document for document, _ in pairs), self.catalog, self.executor)
            documents = list(infos.values())
            sources = [
                Source(document_id=document, title=infos[document].title, page=page)
                for document, page in pairs
                if document in infos
            ]
            run.note("provenance", "ok" if sources else "sans_source")
            if not sources:
                return self._response(
                    run,
                    status=ResponseStatus.ABSTENTION,
                    interpretation=output.interpretation.strip() or NO_SOURCE_MESSAGE,
                    sql=validated.sql,
                    assumptions=assumptions,
                    abstention=Abstention(reason=AbstentionReason.LOW_CONFIDENCE, message=NO_SOURCE_MESSAGE),
                )
        signals = ConfidenceSignals(
            candidates_total=total,
            candidates_agreeing=agreeing,
            self_corrections=winner.corrections,
            linking_coverage=round(min(max(coverage, 0.0), 1.0), 3),
            empty_result=result.row_count == 0,
        )
        confidence = assess(signals, linking_measured=linking_measured, assumptions=len(assumptions))
        warnings = answer.warnings_for(run.question, result, columns, documents, self.max_rows)
        if confidence.level is ConfidenceLevel.FAIBLE:
            warnings.append(ResponseWarning(code=WarningCode.LOW_CONFIDENCE, message=LOW_CONFIDENCE_MESSAGE))
        return self._response(
            run,
            status=status,
            interpretation=output.interpretation.strip() or "Requête exécutée sur les fiches.",
            sql=validated.sql,
            assumptions=assumptions,
            confidence=confidence,
            result=Result(
                columns=columns, rows=result.rows, row_count=result.row_count, truncated=result.truncated
            ),
            chart_suggestion=answer.suggest_chart(result, columns),
            sources=sources,
            warnings=warnings,
        )
