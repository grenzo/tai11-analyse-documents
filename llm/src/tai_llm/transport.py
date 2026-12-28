"""Transport HTTP minimal sur la bibliothèque standard (ADR 0005), remplaçable dans les tests.

- Les redirections ne sont jamais suivies : urllib renverrait sinon l'en-tête
  d'authentification (la clé) vers l'hôte désigné par la redirection.
- Toute exception de la pile HTTP devient une `TransportError` au message générique,
  levée hors du bloc `except` : ni message, ni contexte ne peuvent citer un en-tête
  (une clé mal encodée apparaît en entier dans une `UnicodeEncodeError`).
- Sans `use_proxy`, le mandataire de l'environnement est ignoré : les prompts d'un
  modèle local ne partent pas vers un proxy.
- `timeout_s` borne aussi la lecture entière du corps : le délai d'urllib vaut pour chaque
  lecture, et un serveur qui envoie un octet de temps en temps tiendrait l'appel ouvert.
"""

from __future__ import annotations

import http.client
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from email.message import Message as HeaderMessage
from typing import IO, Any
from urllib.parse import urlsplit

MAX_RESPONSE_BYTES = 8 * 1024 * 1024
_CHUNK_BYTES = 64 * 1024


class TransportError(Exception):
    """Échec réseau ou HTTP sans réponse exploitable ; `retryable` dit si un nouvel envoi a un sens."""

    def __init__(self, message: str, *, retryable: bool = True) -> None:
        super().__init__(message)
        self.retryable = retryable


@dataclass(frozen=True)
class HttpRequest:
    url: str
    headers: Mapping[str, str] = field(repr=False)  # porte la clé : jamais affiché
    body: bytes = field(repr=False)
    timeout_s: float = 60.0
    use_proxy: bool = True


@dataclass(frozen=True)
class HttpResponse:
    status: int
    headers: Mapping[str, str]  # noms en minuscules
    body: bytes


Transport = Callable[[HttpRequest], HttpResponse]


# Le pare-feu de Groq refuse la signature par défaut d'urllib (HTTP 403, « error code: 1010 »).
USER_AGENT = "tai-llm/0.1"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(  # noqa: PLR0917 — signature imposée par urllib
        self,
        req: urllib.request.Request,
        fp: IO[bytes],
        code: int,
        msg: str,
        headers: HeaderMessage,
        newurl: str,
    ) -> urllib.request.Request | None:
        del req, fp, code, msg, headers, newurl
        return None  # la réponse 3xx remonte telle quelle


def _opener(use_proxy: bool) -> urllib.request.OpenerDirector:
    handlers: list[urllib.request.BaseHandler] = [_NoRedirect()]
    if not use_proxy:
        handlers.append(urllib.request.ProxyHandler({}))
    return urllib.request.build_opener(*handlers)


def _headers(raw: HeaderMessage | None) -> dict[str, str]:
    return {name.lower(): value for name, value in raw.items()} if raw is not None else {}


def _read(stream: Any, deadline: float) -> bytes:
    """Corps entier, par morceaux (`read1` rend la main à chaque réception) jusqu'à l'échéance."""
    body = bytearray()
    while chunk := stream.read1(_CHUNK_BYTES):
        body += chunk
        if len(body) > MAX_RESPONSE_BYTES:
            msg = f"réponse de plus de {MAX_RESPONSE_BYTES} octets"
            raise TransportError(msg, retryable=False)
        if time.monotonic() > deadline:
            raise TransportError("réponse trop lente : délai dépassé pendant la lecture")
    remaining = getattr(stream, "length", None)  # http.client : octets annoncés et non reçus
    if isinstance(remaining, int) and remaining > 0:
        raise TransportError("réponse tronquée : connexion fermée avant la fin")
    return bytes(body)


def urllib_transport(request: HttpRequest) -> HttpResponse:
    """Envoie un POST ; toute réponse HTTP, erreur comprise, est renvoyée, jamais levée."""
    if urlsplit(request.url).scheme not in {"http", "https"}:
        raise TransportError("schéma d'URL non autorisé", retryable=False)
    deadline = time.monotonic() + request.timeout_s
    try:
        prepared = urllib.request.Request(  # noqa: S310 — schéma vérifié juste au-dessus
            request.url, data=request.body, headers=dict(request.headers), method="POST"
        )
        if not prepared.has_header("User-agent"):  # urllib normalise ainsi la casse
            prepared.add_header("User-Agent", USER_AGENT)
        with _opener(request.use_proxy).open(prepared, timeout=request.timeout_s) as response:
            return HttpResponse(response.status, _headers(response.headers), _read(response, deadline))
    except urllib.error.HTTPError as error:
        with error:
            return HttpResponse(error.code, _headers(error.headers), _read(error, deadline))
    except TransportError:
        raise
    except (OSError, http.client.HTTPException) as error:  # URLError, délai, connexion, réponse tronquée
        failure = f"connexion impossible ou interrompue ({type(error).__name__})"
    except ValueError as error:  # en-tête mal encodé (UnicodeEncodeError), URL invalide
        failure = f"requête HTTP invalide ({type(error).__name__})"
    raise TransportError(failure)
