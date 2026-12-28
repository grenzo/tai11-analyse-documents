"""Transport HTTP réel contre un serveur local : redirections jamais suivies, erreurs rendues (T11)."""

from __future__ import annotations

import contextlib
import json
import socket
import threading
import time
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, ClassVar

import pytest

from tai_llm import HttpRequest, TransportError, urllib_transport

# Début de réponse envoyé d'un coup, puis un octet toutes les 0,1 s.
_DRIPPED = {
    "/goutte-statut": b"HTTP/1.1 200 ",
    "/goutte-en-tetes": b"HTTP/1.1 200 OK\r\nX-Lent: ",
    "/goutte-blocs": b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n",
    "/goutte-corps": b"HTTP/1.1 200 OK\r\nContent-Length: 1000\r\n\r\n",
    "/goutte-erreur": b"HTTP/1.1 503 Non\r\nContent-Length: 1000\r\n\r\n",
}


class _Handler(BaseHTTPRequestHandler):
    paths: ClassVar[list[str]] = []
    agents: ClassVar[list[str | None]] = []

    def do_POST(self) -> None:
        type(self).paths.append(self.path)
        body = self.rfile.read(int(self.headers.get("content-length", "0")))
        if self.path == "/tronque":
            self.send_response(200)
            self.send_header("Content-Length", "100")
            self.end_headers()
            self.wfile.write(b"0123456789")
            return
        if self.path in _DRIPPED:
            with contextlib.suppress(OSError):
                self.wfile.write(_DRIPPED[self.path])
                for _ in range(40):
                    self.wfile.write(b"1")
                    time.sleep(0.1)
            return
        if self.path == "/blocs":
            self.wfile.write(
                b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n3\r\nabc\r\n2\r\nde\r\n0\r\n\r\n"
            )
            return
        if self.path == "/redirection":
            self.send_response(307)
            self.send_header("Location", "http://127.0.0.1:9/vol-de-cle")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        payload = json.dumps({"recu": body.decode(), "auth": self.headers.get("authorization")}).encode()
        type(self).agents.append(self.headers.get("user-agent"))
        self.send_response(503 if self.path == "/erreur" else 200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Retry-After", "3")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format: str, *args: Any) -> None:
        pass


@pytest.fixture
def server() -> Iterator[str]:
    _Handler.paths.clear()
    _Handler.agents.clear()
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()
    httpd.server_close()


def _request(url: str) -> HttpRequest:
    return HttpRequest(url=url, headers={"authorization": "Bearer secret"}, body=b'{"a": 1}', timeout_s=5)


def test_post_and_response(server: str) -> None:
    response = urllib_transport(_request(f"{server}/ok"))
    assert response.status == 200
    assert json.loads(response.body) == {"recu": '{"a": 1}', "auth": "Bearer secret"}
    assert response.headers["content-type"] == "application/json"


def test_client_identifies_itself(server: str) -> None:
    """Groq refuse la signature par défaut d'urllib (403) : le client envoie la sienne."""
    urllib_transport(_request(f"{server}/ok"))
    custom = HttpRequest(url=f"{server}/ok", headers={"user-agent": "autre/1"}, body=b"{}", timeout_s=5)
    urllib_transport(custom)
    assert _Handler.agents == ["tai-llm/0.1", "autre/1"]


def test_http_errors_are_returned_not_raised(server: str) -> None:
    response = urllib_transport(_request(f"{server}/erreur"))
    assert response.status == 503
    assert response.headers["retry-after"] == "3"


def test_redirections_are_never_followed(server: str) -> None:
    response = urllib_transport(_request(f"{server}/redirection"))
    assert response.status == 307
    assert _Handler.paths == ["/redirection"]


def test_unreachable_host_is_a_transport_error() -> None:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    with pytest.raises(TransportError, match="connexion impossible"):
        urllib_transport(_request(f"http://127.0.0.1:{port}/"))


def test_only_http_schemes_are_allowed() -> None:
    with pytest.raises(TransportError, match="schéma"):
        urllib_transport(_request("file:///etc/passwd"))


def test_request_repr_hides_headers_and_body() -> None:
    text = repr(_request("https://x.example.test"))
    assert "secret" not in text
    assert '"a"' not in text


def test_truncated_response_is_a_transport_error(server: str) -> None:
    with pytest.raises(TransportError, match="tronquée"):
        urllib_transport(_request(f"{server}/tronque"))


def test_badly_encoded_header_never_exposes_the_key(server: str) -> None:
    key = "sk-test-cle-secrete\u200b"
    request = HttpRequest(url=f"{server}/ok", headers={"authorization": f"Bearer {key}"}, body=b"{}")
    with pytest.raises(TransportError) as info:
        urllib_transport(request)
    assert "sk-test" not in repr(info.value)
    assert info.value.__cause__ is None
    assert info.value.__context__ is None


def test_chunked_response_is_read_whole(server: str) -> None:
    assert urllib_transport(_request(f"{server}/blocs")).body == b"abcde"


@pytest.mark.parametrize("path", sorted(_DRIPPED))
def test_a_trickling_response_is_cut_at_the_deadline(server: str, path: str) -> None:
    """Chaque octet arrive bien avant le délai d'urllib : seul le délai total arrête la lecture."""
    request = HttpRequest(url=f"{server}{path}", headers={}, body=b"{}", timeout_s=0.5)
    started = time.monotonic()
    with pytest.raises(TransportError, match="TimeoutError"):
        urllib_transport(request)
    assert time.monotonic() - started < 2


def test_environment_proxy_is_ignored_on_request(server: str, monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("HTTP_PROXY", "http_proxy"):
        monkeypatch.setenv(name, "http://127.0.0.1:9")
    for name in ("NO_PROXY", "no_proxy"):
        monkeypatch.setenv(name, "")
    direct = HttpRequest(url=f"{server}/ok", headers={}, body=b"{}", timeout_s=5, use_proxy=False)
    assert urllib_transport(direct).status == 200
    with pytest.raises(TransportError):
        urllib_transport(HttpRequest(url=f"{server}/ok", headers={}, body=b"{}", timeout_s=5))
