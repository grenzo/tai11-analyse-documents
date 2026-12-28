"""Client LLM unique (F21, F22, NF5) : cache, limiteur, coût, plafond de dépense, reprise.

Ordre d'un appel :

1. corps de la requête construit (sans secret) ; s'il est déjà en cache, la réponse
   est rendue sans aucun appel réseau ;
2. clé lue dans l'environnement (absente ou mal formée : refus immédiat, rien n'est réservé) ;
3. réservation dans le journal d'usage, après vérification des quotas journaliers,
   du plafond de dépense (fournisseur et global) et du débit par minute : les deux
   premiers refusent aussitôt, le troisième fait attendre au plus `max_wait_s` ;
4. envoi, avec reprise sur les erreurs passagères (408, 429, 5xx, réseau) ;
5. usage réel et coût inscrits au journal ; réponse mise en cache si elle est exploitable.

Le contrôle de dépense est prudent : le coût réservé est une borne haute (un token
d'entrée couvre au moins un octet, la sortie est bornée par `max_tokens`), et chaque
envoi que le fournisseur a pu traiter sans réponse exploitable (délai dépassé, 5xx,
réponse illisible) reste compté à ce montant. Le plafond n'est donc pas dépassé tant
que le fournisseur respecte `max_tokens`.

Les refus sont explicites (`QuotaExceededError`), journalisés au niveau WARNING et
inscrits au journal d'usage. Rien de ce qui est journalisé ne contient la clé, les
messages ou la réponse.
"""

from __future__ import annotations

import json
import logging
import os
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pydantic import BaseModel, SecretStr, ValidationError

from tai_llm.adapters import (
    Parsed,
    build_body,
    endpoint,
    extract_json,
    parse_response,
    provider_message,
    rejected_output,
    request_headers,
)
from tai_llm.cache import DiskCache
from tai_llm.config import LLMConfig, ModelConfig, ProviderConfig, load_config
from tai_llm.errors import LLMError, LLMOutputError, LLMUnavailableError, QuotaExceededError
from tai_llm.ledger import LedgerTransaction, UsageLedger
from tai_llm.results import Completion, Message, Structured
from tai_llm.transport import HttpRequest, HttpResponse, Transport, TransportError, urllib_transport

logger = logging.getLogger("tai_llm")

STATE_DIR_ENV = "TAI_LLM_STATE_DIR"
CACHE_ENV = "TAI_LLM_CACHE"
MINUTE = 60.0
DAY = 86_400.0
CHARS_PER_TOKEN = 4  # estimation pour le limiteur ; l'usage réel la remplace ensuite
TRUNCATED = frozenset({"length", "max_tokens"})
_RETRYABLE = frozenset({408, 409, 425, 429, 500, 502, 503, 504})
_CACHE_FORMAT = 2  # 2 : la graine entre dans la clé, même quand le fournisseur ne la reçoit pas
_EPSILON = 1e-9


def cost_usd(model: ModelConfig, tokens_in: int, tokens_out: int) -> float:
    return (tokens_in * model.price_in_per_mtok + tokens_out * model.price_out_per_mtok) / 1_000_000


def default_state_dir(env: Mapping[str, str]) -> Path:
    """Dossier unique par utilisateur, hors du dépôt : un seul journal (donc un seul plafond) pour
    tous les processus lancés depuis n'importe quel dossier, et aucun prompt commitable."""
    if env.get(STATE_DIR_ENV):
        return Path(env[STATE_DIR_ENV])
    base = Path(env["XDG_CACHE_HOME"]) if env.get("XDG_CACHE_HOME") else Path.home() / ".cache"
    return base / "tai11" / "llm"


def _until(oldest: float | None, window: float, now: float) -> float | None:
    return None if oldest is None else max(oldest + window - now, 0.0)


def _retry_after(headers: Mapping[str, str]) -> float | None:
    try:
        value = float(headers.get("retry-after", ""))
    except ValueError:
        return None  # absent ou date HTTP : délai par défaut
    return value if 0 <= value < float("inf") else None


def _usable(completion: Completion) -> bool:
    return bool(completion.text.strip()) and completion.finish_reason not in TRUNCATED


def _printable(secret: SecretStr) -> bool:
    return all(0x21 <= ord(char) <= 0x7E for char in secret.get_secret_value())


def _blocked(tx: LedgerTransaction, model_key: str, now: float) -> QuotaExceededError | None:
    """Refus 429 du fournisseur encore en vigueur, retenu par un appel précédent."""
    until = tx.blocked_until(model_key)
    if until is None or until <= now:
        return None
    detail = f"{model_key} : le fournisseur a refusé (HTTP 429), réessayer dans {until - now:.0f} s"
    return QuotaExceededError(detail, limit="fournisseur", retry_after_s=until - now)


@dataclass
class _Sends:
    """Envois que le fournisseur a pu traiter, donc facturer, sans réponse exploitable."""

    billable: int = 0


class LLMClient:
    def __init__(
        self,
        config: LLMConfig,
        *,
        ledger: UsageLedger,
        cache: DiskCache | None = None,
        transport: Transport = urllib_transport,
        env: Mapping[str, str] | None = None,
        clock: Callable[[], float] = time.time,
        monotonic: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.config = config
        self.ledger = ledger
        self.cache = cache
        self._transport = transport
        self._env = os.environ if env is None else env
        self._clock = clock
        self._monotonic = monotonic
        self._sleep = sleep
        self.waited_s = 0.0  # attentes cumulées (limites de débit, reprises), à ne pas compter comme latence

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> LLMClient:
        """Client de production : configuration, cache et journal d'après l'environnement, purgés."""
        env = os.environ if env is None else env
        state = default_state_dir(env)
        cache = None if env.get(CACHE_ENV, "").lower() == "off" else DiskCache(state / "responses")
        client = cls(load_config(env=env), ledger=UsageLedger(state / "usage.sqlite3"), cache=cache, env=env)
        client.purge()
        return client

    def purge(self) -> None:
        """Applique les durées de conservation du cache et du journal (NF9)."""
        now = self._clock()
        self.ledger.purge(before=now - self.config.usage_retention_days * DAY)
        if self.cache is not None:
            self.cache.purge(older_than=now - self.config.cache_retention_days * DAY)

    # --- API publique -----------------------------------------------------------------

    def complete(
        self,
        model_key: str,
        messages: Sequence[Message],
        *,
        max_tokens: int | None = None,
        temperature: float = 0.0,
        seed: int | None = None,
        use_cache: bool = True,
    ) -> Completion:
        """Texte libre. `use_cache=False` ignore le cache en lecture comme en écriture ; une
        réponse vide ou tronquée n'est jamais mise en cache."""
        return self._complete(
            model_key,
            messages,
            max_tokens=max_tokens,
            temperature=temperature,
            seed=seed,
            schema=None,
            use_cache=use_cache,
            cacheable=_usable,
        )[0]

    def structured[T: BaseModel](
        self,
        model_key: str,
        messages: Sequence[Message],
        schema: type[T],
        *,
        max_tokens: int | None = None,
        temperature: float = 0.0,
        seed: int | None = None,
        use_cache: bool = True,
    ) -> Structured[T]:
        """Sortie validée strictement par `schema` (T14) ; validée avant toute mise en cache."""

        def validate(completion: Completion) -> T:
            return schema.model_validate_json(extract_json(completion.text), strict=True)

        def cacheable(completion: Completion) -> bool:
            try:
                validate(completion)
            except ValidationError:
                return False
            return _usable(completion)

        completion, key = self._complete(
            model_key,
            messages,
            max_tokens=max_tokens,
            temperature=temperature,
            seed=seed,
            schema=schema,
            use_cache=use_cache,
            cacheable=cacheable,
        )
        try:
            value = validate(completion)
        except ValidationError as error:
            if completion.cached and self.cache is not None:
                self.cache.discard(key)
            if completion.finish_reason in TRUNCATED:
                detail = "sortie tronquée : max_tokens atteint avant la fin du JSON"
            else:
                detail = f"sortie non conforme au schéma {schema.__name__} ({error.error_count()} erreur(s))"
            raise LLMOutputError(detail, completion) from None
        return Structured(value, completion)

    # --- Déroulé d'un appel -------------------------------------------------------------

    def _complete(
        self,
        model_key: str,
        messages: Sequence[Message],
        *,
        max_tokens: int | None,
        temperature: float,
        seed: int | None,
        schema: type[BaseModel] | None,
        use_cache: bool,
        cacheable: Callable[[Completion], bool],
    ) -> tuple[Completion, str]:
        model, provider = self.config.resolve(model_key)
        max_tokens = model.max_output_tokens if max_tokens is None else max_tokens
        if not 0 < max_tokens <= model.max_output_tokens:
            msg = f"max_tokens doit être compris entre 1 et {model.max_output_tokens} pour {model_key}"
            raise ValueError(msg)
        base_url = provider.resolved_base_url(self._env)
        body = build_body(
            provider.api,
            model,
            messages,
            max_tokens=max_tokens,
            temperature=temperature,
            seed=seed,
            schema=schema,
        )
        # La graine compte dans la clé même si l'API l'ignore (Anthropic) : sinon N candidates
        # « indépendantes » reliraient la même réponse en cache et voteraient à l'unanimité.
        key = DiskCache.key(
            {"format": _CACHE_FORMAT, "api": provider.api, "url": base_url, "body": body, "seed": seed}
        )
        cache = self.cache if use_cache else None
        if cache is not None and (hit := cache.get(key)) is not None:
            completion = self._from_cache(model_key, model.provider, hit)
            if completion is not None:
                self.ledger.record(
                    ts=self._clock(), provider=model.provider, model_key=model_key, status="cache"
                )
                return completion, key

        api_key = self._api_key(model.provider, provider)
        payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
        bound_in = len(payload)  # borne haute des tokens d'entrée : un token couvre au moins un octet
        reserved_tokens = len(payload) // CHARS_PER_TOKEN + 1 + max_tokens
        reserved_cost = cost_usd(model, bound_in, max_tokens)
        row = self._reserve(model_key, model, provider, tokens=reserved_tokens, cost=reserved_cost)
        request = HttpRequest(
            url=endpoint(provider.api, base_url),
            headers=request_headers(provider.api, api_key),
            body=payload,
            timeout_s=provider.timeout_s,
            use_proxy=provider.external,
        )
        sends = _Sends()
        started = self._monotonic()
        try:
            response = self._send(model.provider, provider, request, sends, structured=schema is not None)
            rejected = None if 200 <= response.status < 300 else rejected_output(response.body)
            try:
                if rejected is not None:
                    # Usage non communiqué : l'estimation de la réservation le remplace.
                    parsed = Parsed(
                        text=rejected[0],
                        model=model.model,
                        system_fingerprint=None,
                        finish_reason="length" if rejected[1] else "json_validate_failed",
                        tokens_in=reserved_tokens - max_tokens,
                        tokens_out=max_tokens,
                    )
                else:
                    parsed = parse_response(
                        provider.api, response.body, provider=model.provider, requested_model=model.model
                    )
            except LLMError:
                sends.billable += 1  # réponse générée, donc facturée, mais illisible
                raise
        except BaseException as error:
            refused = isinstance(error, QuotaExceededError)
            self.ledger.finish(
                row,
                status="refused" if refused else "error",
                tokens=reserved_tokens * sends.billable,
                cost_usd=reserved_cost * sends.billable,
                detail=getattr(error, "code", type(error).__name__),
            )
            if isinstance(error, QuotaExceededError):
                self._remember_refusal(model_key, error)
            raise
        latency_ms = round((self._monotonic() - started) * 1000)
        tokens_in = bound_in if parsed.tokens_in is None else parsed.tokens_in
        tokens_out = max_tokens if parsed.tokens_out is None else parsed.tokens_out
        cost = reserved_cost if rejected is not None else cost_usd(model, tokens_in, tokens_out)
        cost += reserved_cost * sends.billable
        self.ledger.finish(
            row,
            status="ok",
            model=parsed.model,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            tokens=tokens_in + tokens_out + reserved_tokens * sends.billable,
            cost_usd=cost,
            latency_ms=latency_ms,
        )
        logger.info(
            "%s (%s) : %d + %d tokens, %.6f $, %d ms",
            model_key,
            parsed.model,
            tokens_in,
            tokens_out,
            cost,
            latency_ms,
        )
        completion = Completion(
            model_key=model_key,
            provider=model.provider,
            model=parsed.model,
            system_fingerprint=parsed.system_fingerprint,
            text=parsed.text,
            finish_reason=parsed.finish_reason,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            cost_usd=cost,
            latency_ms=latency_ms,
            cached=False,
        )
        if use_cache and self.cache is not None and cacheable(completion):
            self.cache.put(key, self._to_cache(completion))
        return completion, key

    def _api_key(self, provider_name: str, provider: ProviderConfig) -> SecretStr | None:
        """Clé enveloppée : une trace d'erreur qui affiche les variables locales la montre masquée."""
        if provider.api_key_env is None:
            return None
        value = SecretStr(self._env.get(provider.api_key_env, "").strip())
        if not value:
            msg = f"clé absente pour {provider_name} : définir {provider.api_key_env} dans .env"
            raise LLMUnavailableError(msg)
        if not _printable(value):
            msg = (
                f"clé invalide dans {provider.api_key_env} : seuls les caractères ASCII imprimables "
                "sont admis (espace ou caractère invisible collé avec la clé ?)"
            )
            raise LLMUnavailableError(msg)
        return value

    # --- Limiteur et plafond --------------------------------------------------------------

    def _reserve(
        self, model_key: str, model: ModelConfig, provider: ProviderConfig, *, tokens: int, cost: float
    ) -> int:
        deadline = self._clock() + self.config.max_wait_s
        while True:
            now = self._clock()
            wait, limit = 0.0, ""
            with self.ledger.transaction() as tx:
                refusal = _blocked(tx, model_key, now) or self._refusal(
                    tx, now=now, model_key=model_key, model=model, provider=provider, tokens=tokens, cost=cost
                )
                if refusal is None:
                    wait, limit = self._minute_wait(tx, now, model_key, model, tokens)
                    if wait <= 0:
                        return tx.insert(
                            ts=now,
                            provider=model.provider,
                            model_key=model_key,
                            status="pending",
                            tokens=tokens,
                            cost_usd=cost,
                        )
                else:
                    tx.insert(
                        ts=now,
                        provider=model.provider,
                        model_key=model_key,
                        status="refused",
                        detail=refusal.limit,
                    )
            if refusal is None and now + wait > deadline:
                refusal = QuotaExceededError(
                    f"débit maximal de {model_key} atteint ({limit}) : réessayer dans {wait:.0f} s",
                    limit=limit,
                    retry_after_s=wait,
                )
                self.ledger.record(
                    ts=now, provider=model.provider, model_key=model_key, status="refused", detail=limit
                )
            if refusal is not None:
                logger.warning("appel refusé (%s, %s) : %s", model_key, refusal.limit, refusal.detail)
                raise refusal
            self._pause(wait)

    def _refusal(
        self,
        tx: LedgerTransaction,
        *,
        now: float,
        model_key: str,
        model: ModelConfig,
        provider: ProviderConfig,
        tokens: int,
        cost: float,
    ) -> QuotaExceededError | None:
        """Limites qu'aucune attente raisonnable ne lève : refus immédiat."""
        day = tx.window(model_key, now - DAY)
        retry = _until(day.oldest, DAY, now)
        if model.requests_per_day and day.requests + 1 > model.requests_per_day:
            detail = f"{model_key} : {model.requests_per_day} requêtes sur 24 h atteintes"
            return QuotaExceededError(detail, limit="requests_per_day", retry_after_s=retry)
        if model.tokens_per_day and day.tokens + tokens > model.tokens_per_day:
            detail = (
                f"{model_key} : {day.tokens} tokens consommés sur 24 h, {tokens} estimés pour cet appel, "
                f"limite {model.tokens_per_day}"
            )
            return QuotaExceededError(detail, limit="tokens_per_day", retry_after_s=retry)
        if model.tokens_per_minute and tokens > model.tokens_per_minute:
            detail = (
                f"{model_key} : appel estimé à {tokens} tokens, au-delà de la limite de "
                f"{model.tokens_per_minute} par minute ; réduire le prompt ou max_tokens"
            )
            return QuotaExceededError(detail, limit="tokens_per_minute")
        spent = tx.spend(now - DAY, model.provider)
        if spent + cost > provider.daily_budget_usd + _EPSILON:
            detail = (
                f"plafond journalier de {provider.daily_budget_usd:.2f} $ pour {model.provider} : "
                f"déjà {spent:.4f} $ sur 24 h, appel estimé à {cost:.4f} $ au plus"
            )
            return QuotaExceededError(detail, limit="budget_fournisseur", retry_after_s=retry)
        total = tx.spend(now - DAY)
        if total + cost > self.config.daily_budget_usd + _EPSILON:
            detail = (
                f"plafond journalier global de {self.config.daily_budget_usd:.2f} $ : "
                f"déjà {total:.4f} $ sur 24 h, appel estimé à {cost:.4f} $ au plus"
            )
            return QuotaExceededError(detail, limit="budget_global")
        return None

    @staticmethod
    def _minute_wait(
        tx: LedgerTransaction, now: float, model_key: str, model: ModelConfig, tokens: int
    ) -> tuple[float, str]:
        minute = tx.window(model_key, now - MINUTE)
        limits = []
        if model.requests_per_minute and minute.requests + 1 > model.requests_per_minute:
            limits.append("requests_per_minute")
        if model.tokens_per_minute and minute.tokens + tokens > model.tokens_per_minute:
            limits.append("tokens_per_minute")
        if not limits:
            return 0.0, ""
        wait = _until(minute.oldest, MINUTE, now) or 0.0
        return wait + 0.001, ", ".join(limits)

    def _remember_refusal(self, model_key: str, error: QuotaExceededError) -> None:
        logger.warning("appel refusé par le fournisseur (%s) : %s", model_key, error)
        # Un délai court s'attend (ou se retente) au lieu de refuser les appels suivants.
        if error.retry_after_s is not None and error.retry_after_s > self.config.max_wait_s:
            self.ledger.block(model_key, self._clock() + min(error.retry_after_s, DAY))

    def _pause(self, seconds: float) -> None:
        self._sleep(seconds)
        self.waited_s += seconds

    # --- Envoi et reprise -----------------------------------------------------------------

    def _send(
        self,
        provider_name: str,
        provider: ProviderConfig,
        request: HttpRequest,
        sends: _Sends,
        *,
        structured: bool,
    ) -> HttpResponse:
        """Réponse 2xx, ou 400 portant une sortie structurée refusée (`rejected_output`).

        L'ensemble des envois tient dans `timeout_s` + `max_wait_s` : chaque reprise n'a que le reste.
        """
        attempt = 0
        deadline = self._monotonic() + provider.timeout_s + self.config.max_wait_s
        while True:
            left = deadline - self._monotonic()
            if left <= 0:  # la pause a débordé : rien n'est envoyé, donc rien n'est compté
                raise LLMUnavailableError(f"{provider_name} : échéance dépassée après {attempt} envoi(s)")
            try:
                response = self._transport(replace(request, timeout_s=min(provider.timeout_s, left)))
            except TransportError as error:
                sends.billable += 1  # le fournisseur a pu générer avant l'interruption
                delay = float(2**attempt)
                late = self._monotonic() + delay >= deadline
                if not error.retryable or attempt >= provider.max_retries or late:
                    msg = f"{provider_name} : échec après {attempt + 1} envoi(s) : {error}"
                    raise LLMUnavailableError(msg) from None
            else:
                if 200 <= response.status < 300:
                    return response
                if structured and response.status == 400 and rejected_output(response.body) is not None:
                    return response
                if response.status >= 500:
                    sends.billable += 1
                retry_after = _retry_after(response.headers)
                delay = retry_after if retry_after is not None else float(2**attempt)
                too_long = retry_after is not None and retry_after > self.config.max_wait_s
                too_long = too_long or self._monotonic() + delay >= deadline
                if response.status not in _RETRYABLE or attempt >= provider.max_retries or too_long:
                    raise self._http_error(provider_name, provider, response, retry_after)
            self._pause(delay)
            attempt += 1

    @staticmethod
    def _http_error(
        provider_name: str, provider: ProviderConfig, response: HttpResponse, retry_after: float | None
    ) -> LLMError:
        status = response.status
        message = provider_message(response.body)
        suffix = f" : {message}" if message else ""
        if status in {401, 403}:
            return LLMUnavailableError(
                f"{provider_name} refuse la clé ({provider.api_key_env}) : HTTP {status}{suffix}"
            )
        if status == 429:
            return QuotaExceededError(
                f"quota de {provider_name} atteint (HTTP 429){suffix}",
                limit="fournisseur",
                retry_after_s=retry_after,
            )
        return LLMUnavailableError(f"{provider_name} : HTTP {status}{suffix}")

    # --- Cache --------------------------------------------------------------------------

    def _to_cache(self, completion: Completion) -> dict[str, Any]:
        return {
            "format": _CACHE_FORMAT,
            "created_at": datetime.fromtimestamp(self._clock(), UTC).isoformat(),
            "model": completion.model,
            "system_fingerprint": completion.system_fingerprint,
            "text": completion.text,
            "finish_reason": completion.finish_reason,
            "tokens_in": completion.tokens_in,
            "tokens_out": completion.tokens_out,
            "cost_usd": completion.cost_usd,
            "latency_ms": completion.latency_ms,
        }

    @staticmethod
    def _from_cache(model_key: str, provider: str, entry: Mapping[str, Any]) -> Completion | None:
        try:
            if entry["format"] != _CACHE_FORMAT or not isinstance(entry["text"], str):
                return None
            fingerprint, finish = entry.get("system_fingerprint"), entry.get("finish_reason")
            return Completion(
                model_key=model_key,
                provider=provider,
                model=str(entry["model"]),
                system_fingerprint=fingerprint if isinstance(fingerprint, str) else None,
                text=entry["text"],
                finish_reason=finish if isinstance(finish, str) else None,
                tokens_in=int(entry["tokens_in"]),
                tokens_out=int(entry["tokens_out"]),
                cost_usd=0.0,
                latency_ms=0,
                cached=True,
            )
        except (KeyError, TypeError, ValueError, OverflowError):
            return None
