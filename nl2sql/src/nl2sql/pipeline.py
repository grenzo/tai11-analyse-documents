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

Garde-fous de coût (T7, NF8) : la stratégie demandée par l'appelant n'est suivie que si
`allow_request_strategy` est vrai (banc, commande `nl2sql`), et une échéance par question
arrête les auto-corrections et les candidates restantes une fois dépassée (API seulement :
le banc tourne sans échéance, protocole §7). Elle est vérifiée entre les étapes et
n'interrompt pas un appel en cours, borné par le client LLM.
"""

from __future__ import annotations

import hashlib
import json
import logging
import math
import os
import time
import uuid
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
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
    WarningCode,
)
from nl2sql.curation import example_sql, outdated
from nl2sql.engine import (
    DATABASE_MESSAGE,
    CheckedSQL,
    DatabaseUnavailableError,
    EngineError,
    LLMUnavailableError,
    QuotaExceededError,
    SQLRefusedError,
)
from nl2sql.fewshot import Example, ExampleStore
from nl2sql.filters import Filters
from nl2sql.prompts import Generation, IntentDecision, Linking
from nl2sql.provenance import Cited, cite
from nl2sql.replay import Replay, replay
from nl2sql.sandbox import INFRASTRUCTURE_CODES, QueryResult, SandboxError, execute, reader_url
from nl2sql.schema import GLOSSARY, SAMPLES_ENV, SchemaCatalog, render
from nl2sql.strategy import Strategy, StrategyError, load_strategy
from nl2sql.validator import DEFAULT_MAX_ROWS, SQLRejectedError, ValidatedSQL, validate_sql
from tai_llm import LLMClient, Message

logger = logging.getLogger(__name__)

MODEL_ENV = "NL2SQL_MODEL"
DEADLINE_ENV = "NL2SQL_DEADLINE_S"
REQUEST_STRATEGY_ENV = "NL2SQL_ALLOW_REQUEST_STRATEGY"
DEFAULT_DEADLINE_S = 90.0  # défaut de `from_env` (API) ; le constructeur n'en impose aucune
MAX_DEADLINE_S = 600.0
MAX_ASSUMPTIONS = 5
# Au-delà, le schéma des vues retenues dépasserait le budget d'un appel (NF4 : 2 500 tokens) ;
# le prompt de linking demande d'ailleurs 1 à 4 vues.
MAX_LINKED_VIEWS = 4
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


class StrategyUnavailableError(EngineError):
    code = "strategy_unavailable"
    http_status = 400
    title = "Stratégie indisponible"


def _deadline(raw: str | None) -> float | None:
    """`NL2SQL_DEADLINE_S` : secondes (1 à 600), `off` pour aucune échéance, 90 s si absente."""
    text = (raw or "").strip().lower()
    if not text:
        return DEFAULT_DEADLINE_S
    if text in {"off", "aucune", "none"}:
        return None
    try:
        value = float(text)
    except ValueError:
        value = math.nan
    if not (math.isfinite(value) and 0 < value <= MAX_DEADLINE_S):
        raise ModelConfigurationError(f"{DEADLINE_ENV} : nombre de secondes entre 1 et 600, ou « off ».")
    return value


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
    executed: bool = False  # requête envoyée à la base (admise par le validateur), même en échec
    temperature: float | None = None
    seed: int | None = None
    system_fingerprint: str | None = None


@dataclass
class _Run:
    question: str
    strategy: Strategy
    started: float
    fingerprint: str = ""
    trace: list[StepTrace] = field(default_factory=list)
    model: str | None = None

    def record(
        self,
        step: str,
        completion: tai_llm.Completion,
        outcome: str,
        candidate: int | None,
        *,
        temperature: float,
        seed: int,
    ) -> None:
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
                temperature=temperature,
                seed=seed,
                system_fingerprint=completion.system_fingerprint,
            )
        )

    def note(
        self,
        step: str,
        outcome: str,
        *,
        candidate: int | None = None,
        sql: str | None = None,
        executed: bool = False,
    ) -> None:
        self.trace.append(
            StepTrace(step=step, candidate=candidate, outcome=outcome, sql=sql, executed=executed)
        )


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

    @property
    def fingerprint(self) -> str:
        """Empreinte de la configuration effective (`meta.strategy_hash`), pour le banc."""
        return self.response.meta.strategy_hash


class _Fixable(Exception):
    def __init__(self, code: str, detail: str, *, executed: str | None = None) -> None:
        super().__init__(code)
        self.code = code
        self.detail = detail
        self.executed = executed  # SQL envoyé à la base, None si le validateur l'a refusé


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
        allow_request_strategy: bool = False,
        deadline_s: float | None = None,
        monotonic: Callable[[], float] = time.monotonic,
        load_catalog: Callable[[], SchemaCatalog] | None = None,
    ) -> None:
        self.catalog = catalog
        self._load_catalog = load_catalog
        self.llm = llm
        self.examples = examples or ExampleStore.load()
        self.executor: Executor = executor or execute
        self.default_strategy = strategy
        self.model = model
        self.exclude_examples = tuple(exclude_examples)
        self.max_rows = max_rows
        self.allow_request_strategy = allow_request_strategy
        if deadline_s is not None and not (math.isfinite(deadline_s) and 0 <= deadline_s <= MAX_DEADLINE_S):
            raise ValueError(f"échéance hors de [0, {MAX_DEADLINE_S:g}] s : {deadline_s!r}")
        self.deadline_s = deadline_s
        self._known = {
            column: frozenset(values)
            for column in ("ecole", "campagne")
            if (values := catalog.samples_of(column))
        }
        self._monotonic = monotonic
        self._overview = catalog.render_overview()
        self._catalog_hash = hashlib.sha256(catalog.to_json().encode("utf-8")).hexdigest()

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> PipelineEngine:
        """Moteur de production : catalogue lu avec le rôle de lecture, client LLM, exemples livrés."""
        env = os.environ if env is None else env
        url = reader_url(env.get("NL2SQL_DATABASE_URL"))
        samples = env.get(SAMPLES_ENV, "on").strip().lower() not in {"off", "0", "false", "non"}
        try:
            strategy = load_strategy(env.get("NL2SQL_STRATEGY") or None)
        except StrategyError as error:
            raise ModelConfigurationError(str(error)) from None
        deadline = _deadline(env.get(DEADLINE_ENV))

        def load_catalog() -> SchemaCatalog:
            return SchemaCatalog.from_database(url, samples=samples)

        return cls(
            load_catalog(),
            LLMClient.from_env(env),
            executor=lambda query: execute(query, url=url),
            strategy=strategy,
            model=env.get(MODEL_ENV) or None,
            allow_request_strategy=env.get(REQUEST_STRATEGY_ENV, "").strip().lower() in {"1", "true", "oui"},
            deadline_s=deadline,
            load_catalog=load_catalog,
        )

    # --- Interface Engine ----------------------------------------------------------------

    def check(self, sql: str) -> CheckedSQL:
        try:
            validated = validate_sql(sql, self.catalog.names, max_rows=self.max_rows)
            text = example_sql(sql, max_rows=self.max_rows)
            result = self.executor(validated)
        except SQLRejectedError as error:
            raise SQLRefusedError(f"{error.code} : {error.detail}") from None
        except SandboxError as error:
            if error.code in INFRASTRUCTURE_CODES:
                logger.error("vérification d'un exemple impossible : %s", error.code)
                raise DatabaseUnavailableError(DATABASE_MESSAGE) from None
            raise SQLRefusedError(f"{error.code} : {error.detail}") from None
        return CheckedSQL(text, result.row_count)

    def refreshed(self, added: Sequence[Example], *, reload_catalog: bool) -> PipelineEngine:
        """Nouveau moteur ; celui-ci finit ses questions avec l'ancien catalogue et les anciens exemples."""
        catalog = self._load_catalog() if reload_catalog and self._load_catalog else self.catalog
        return PipelineEngine(
            catalog,
            self.llm,
            examples=self.examples.with_added(self._usable(added, catalog)),
            executor=self.executor,
            strategy=self.default_strategy,
            model=self.model,
            exclude_examples=self.exclude_examples,
            max_rows=self.max_rows,
            allow_request_strategy=self.allow_request_strategy,
            deadline_s=self.deadline_s,
            monotonic=self._monotonic,
            load_catalog=self._load_catalog,
        )

    def ask(self, request: QuestionRequest) -> QuestionResponse:
        return self.run(request).response

    @staticmethod
    def _usable(added: Sequence[Example], catalog: SchemaCatalog) -> Iterator[Example]:
        """Exemples encore valides : vues et colonnes ont pu changer depuis leur vérification."""
        columns = frozenset(column.name for view in catalog.views for column in view.columns)
        for example in added:
            if (reason := outdated(example.sql, catalog.names, columns)) is None:
                yield example
            else:
                logger.warning("exemple %s écarté : %s", example.id, reason)

    def replay(self, sql: str, question: str, filters: Filters) -> Replay:
        return replay(
            sql,
            question,
            filters,
            self.catalog,
            self.executor,
            max_rows=self.max_rows,
            known=self._known,
        )

    def strategy_for(self, request: QuestionRequest) -> Strategy:
        """Stratégie de la requête si l'appelant y est autorisé, sinon celle du moteur (T7)."""
        if request.strategy and self.allow_request_strategy:
            try:
                strategy = load_strategy(request.strategy)
            except StrategyError:
                raise StrategyUnavailableError(
                    f"La stratégie {request.strategy} n'est pas livrée (s0 à s6)."
                ) from None
        else:
            try:
                strategy = self.default_strategy or load_strategy()
            except StrategyError as error:  # configuration du serveur, pas erreur de l'appelant
                raise ModelConfigurationError(str(error)) from None
        return strategy.with_model(self.model) if self.model else strategy

    def fingerprint(self, strategy: Strategy) -> str:
        """`meta.strategy_hash` : empreinte de la stratégie, puis de tout ce qui façonne les prompts.

        Les 16 premiers caractères sont ceux de `Strategy.hash` (`nl2sql strategies`) ; les 8
        suivants couvrent les gabarits, le glossaire, les exemples, le catalogue, le plafond de
        tokens effectif et l'échéance (NF16). Le code qui assemble les prompts n'y entre pas :
        le banc enregistre aussi le commit.
        """
        parts = [prompts.PROMPTS_HASH, *GLOSSARY, self.examples.fingerprint, self._catalog_hash]
        parts += [str(self._output_limit(strategy)), str(self.deadline_s)]
        rest = hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()[:8]
        return f"{strategy.hash}.{rest}"

    def run(self, request: QuestionRequest, *, strategy: Strategy | None = None) -> PipelineRun:
        strategy = strategy or self.strategy_for(request)
        run = _Run(
            question=request.question,
            strategy=strategy,
            started=self._monotonic(),
            fingerprint=self.fingerprint(strategy),
        )
        steps = strategy.steps

        if steps.intent:
            messages = prompts.intent_messages(
                self._overview,
                run.question,
                campaigns=self.catalog.campaigns,
                schools=self.catalog.school_count or "plusieurs",
            )
            early = self._intent_response(run, self._call(run, "intent", IntentDecision, messages))
            if early is not None:
                return PipelineRun(early, tuple(run.trace))

        views: list[str] | None = None
        coverage: float | None = None  # None : couverture non mesurée (pas de linking exploitable)
        if steps.linking:
            messages = prompts.linking_messages(self._overview, run.question)
            views, coverage = self._linked(self._call(run, "linking", Linking, messages))

        schema = self._schema(steps.enriched_schema, views, linked=steps.linking)
        examples = self.examples.select(run.question, steps.few_shot, exclude=self.exclude_examples)
        messages = prompts.generation_messages(
            schema, examples, run.question, decomposition=steps.decomposition
        )
        found: list[Candidate] = []
        for index in range(steps.candidates):
            if found and self._late(run):
                run.note("echeance", f"{steps.candidates - index} candidates non générées")
                break
            found.append(self._candidate(run, index, messages))
        candidates = tuple(found)
        winner, agreeing = vote(candidates)
        if winner is None:
            return PipelineRun(self._failure(run, candidates), tuple(run.trace), candidates)
        response = self._answer(run, winner, agreeing, len(candidates), coverage)
        return PipelineRun(response, tuple(run.trace), candidates)

    def _schema(self, enriched: bool, views: list[str] | None, *, linked: bool) -> str:
        """Schéma de la génération : vues retenues, ou repli borné si le linking a échoué (NF4)."""
        if views is None and linked and enriched:
            return self.catalog.render_summary()
        return render(self.catalog, enriched=enriched, views=views)

    def _late(self, run: _Run) -> bool:
        if self.deadline_s is None:
            return False
        return self._monotonic() - run.started >= self.deadline_s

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
        temperature = strategy.candidate_temperature if later else strategy.temperature
        seed = strategy.seed + (candidate or 0)
        try:
            structured = self.llm.structured(
                strategy.model,
                messages,
                schema,
                max_tokens=self._output_limit(strategy),
                temperature=temperature,
                seed=seed,
            )
        except tai_llm.LLMOutputError as error:
            run.record(
                step, error.completion, "sortie_invalide", candidate, temperature=temperature, seed=seed
            )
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
        run.record(step, structured.completion, "ok", candidate, temperature=temperature, seed=seed)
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

    def _linked(self, linking: Linking | None) -> tuple[list[str] | None, float | None]:
        """Vues retenues (None : repli sur le schéma résumé) et couverture (None : non mesurée)."""
        if linking is None:
            return None, None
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
        coverage = mapped / len(linking.notions) if linking.notions else None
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
            if error.code in INFRASTRUCTURE_CODES:
                logger.error("bac à sable inutilisable : %s", error.code)
                raise DatabaseUnavailableError(DATABASE_MESSAGE) from None
            raise _Fixable(error.code, error.detail, executed=validated.sql) from None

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
                    run.note(
                        "execution",
                        error.code,
                        candidate=index,
                        sql=error.executed or output.sql,
                        executed=error.executed is not None,
                    )
                    feedback = prompts.ERROR_FEEDBACK.format(code=error.code, detail=error.detail)
                    last_error = error.code
                else:
                    run.note(
                        "execution",
                        "ok" if result.row_count else "vide",
                        candidate=index,
                        sql=validated.sql,
                        executed=True,
                    )
                    found = Candidate(index, output, validated, result, corrections)
                    if result.row_count or empty is not None or attempt == budget:
                        return found
                    empty = found  # résultat vide : une vérification des filtres, puis on s'en tient là
                    feedback = prompts.EMPTY_FEEDBACK
            if attempt == budget:
                break
            if self._late(run):
                run.note("echeance", "correction abandonnée", candidate=index)
                break
            corrections += 1
            messages = prompts.correction_messages(messages, output, feedback)
        return empty or Candidate(index, last_output, corrections=corrections, error=last_error)

    # --- Réponses ------------------------------------------------------------------------

    def _response(self, run: _Run, **fields: Any) -> QuestionResponse:
        meta = Meta(
            request_id=str(uuid.uuid4()),
            strategy=run.strategy.name,
            strategy_hash=run.fingerprint,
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
        # Aucun SQL dans cette abstention : seules des requêtes refusées ou en échec ont été écrites,
        # et un SQL non validé n'est jamais montré comme s'il avait été exécuté (il reste dans la trace).
        return self._response(
            run,
            status=ResponseStatus.ABSTENTION,
            interpretation=interpretation,
            abstention=Abstention(reason=reason, message=message),
        )

    def _answer(
        self,
        run: _Run,
        winner: Candidate,
        agreeing: int,
        total: int,
        coverage: float | None,
    ) -> QuestionResponse:
        output, validated, result = winner.output, winner.validated, winner.result
        if output is None or validated is None or result is None:
            raise TypeError("seule une candidate exécutée peut être retenue")
        assumptions = [text.strip() for text in output.assumptions if text.strip()][:MAX_ASSUMPTIONS]
        columns = answer.columns_of(result)
        status = ResponseStatus.ANSWERED if result.row_count else ResponseStatus.EMPTY
        cited = Cited()
        if status is ResponseStatus.ANSWERED:
            cited = cite(validated.sql, self.catalog, self.executor)
            run.note("provenance", "ok" if cited.sources else "sans_source")
            if not cited.sources:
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
            # Non mesurée : 1,0 par convention du contrat ; le score la tient pour neutre.
            linking_coverage=1.0 if coverage is None else round(min(max(coverage, 0.0), 1.0), 3),
            empty_result=result.row_count == 0,
        )
        confidence = assess(signals, linking_measured=coverage is not None, assumptions=len(assumptions))
        warnings = answer.warnings_for(
            run.question,
            result,
            columns,
            cited.documents,
            self.max_rows,
            sql=validated.sql,
            known=self._known,
        )
        if cited.truncated:
            warnings.append(
                ResponseWarning(code=WarningCode.SOURCES_TRUNCATED, message=answer.SOURCES_TRUNCATED_MESSAGE)
            )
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
            sources=cited.sources,
            warnings=warnings,
        )
