"""Documents par l'API : dépôt, droits, état, anomalies, activation, PDF source (F1 à F6, F28, T9)."""

from __future__ import annotations

import hashlib
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

import pytest
from api_fixtures import Api
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import Engine, text

from nl2sql.engine import Engine as QuestionEngine
from nl2sql.fake import FakeEngine
from tai_api import documents
from tai_api.accounts import Role
from tai_api.freshness import INTERVAL_S, EngineRefresher

ROOT = "/api/v1/documents"
PDF = b"%PDF-1.4 contenu de test"
DIGEST = hashlib.sha256(PDF).hexdigest()


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("MARSEILLE-cti-2026.pdf", "MARSEILLE-cti-2026.pdf"),
        ("Fiche École (v2).PDF", "Fiche École (v2).pdf"),
        ("../../etc/passwd.pdf", "passwd.pdf"),
        ("C:\\Temp\\fiche.pdf", "fiche.pdf"),
        ('a"b\n<c>;d.pdf', "a_b_c_d.pdf"),
        (".pdf", None),
        ("..pdf", None),
        ("fiche.exe", None),
        ("fiche", None),
        ("a" * 400 + ".pdf", "a" * documents.MAX_NAME_LENGTH + ".pdf"),
    ],
)
def test_file_names_are_cleaned(raw: str, expected: str | None) -> None:
    assert documents.safe_name(raw) == expected


def test_accepted_names_are_accepted_by_the_worker() -> None:
    """L'API et le worker appliquent la même règle, chacun de son côté."""
    from ingestion.worker import SAFE_NAME  # noqa: PLC0415

    for raw in ("Fiche École (v2).PDF", "a" * 400 + ".pdf", "l'été – 2026.pdf", "_x.pdf", "é.pdf"):
        name = documents.safe_name(raw)
        assert name is not None
        assert SAFE_NAME.match(name), name


def test_documents_need_accounts() -> None:
    from tai_api.app import create_app  # noqa: PLC0415
    from tai_api.settings import Settings  # noqa: PLC0415

    client = TestClient(create_app(Settings(_env_file=None, database_url=None)))  # type: ignore[call-arg]
    assert client.get(ROOT).json()["code"] == "accounts_disabled"


# --- Contre PostgreSQL -------------------------------------------------------------------


@dataclass
class Site:
    api: Api
    owner: Engine
    deposit: Path
    storage: Path

    def document(self, name: str = "fiche.pdf", statut: str = "extrait", content: bytes = PDF) -> int:
        """Document enregistré comme le fait l'ingestion."""
        with self.owner.begin() as conn:
            document_id: int = conn.execute(
                text(
                    "INSERT INTO raw.documents (sha256, nom_fichier, source, ecole, campagne, statut, actif) "
                    "VALUES (:sha, :nom, 'cti', 'NICE', 2026, :statut, :actif) RETURNING id"
                ),
                {
                    "sha": hashlib.sha256(content).hexdigest(),
                    "nom": name,
                    "statut": statut,
                    "actif": statut == "extrait",
                },
            ).scalar_one()
        return document_id


@pytest.fixture
def site(make_api: Callable[..., Api], owner: Engine, tmp_path: Path) -> Iterator[Site]:
    clean = text("TRUNCATE raw.documents, depot.demandes RESTART IDENTITY CASCADE")
    with owner.begin() as conn:
        conn.execute(clean)
        conn.execute(
            text("INSERT INTO core.dim_ecole (code, nom) VALUES ('NICE', 'Nice') ON CONFLICT DO NOTHING")
        )
        conn.execute(
            text(
                "INSERT INTO core.dim_campagne (annee, libelle) VALUES (2026, '2026') ON CONFLICT DO NOTHING"
            )
        )
    deposit, storage = tmp_path / "depot", tmp_path / "pdf"
    storage.mkdir()
    api = make_api(deposit_dir=deposit, storage_dir=storage, max_upload_mb=1)
    yield Site(api, owner, deposit, storage)
    with owner.begin() as conn:
        conn.execute(clean)


@pytest.fixture
def editor(site: Site) -> TestClient:
    return site.api.login(site.api.user(Role.EDITEUR))


def send(
    client: TestClient, content: object = PDF, nom: str = "fiche.pdf", mime: str = "application/pdf"
) -> Response:
    return client.post(ROOT, params={"nom": nom}, content=content, headers={"Content-Type": mime})  # type: ignore[arg-type]


@pytest.mark.integration
def test_rights(site: Site, editor: TestClient) -> None:
    """F41 : tout compte lit, seul l'éditeur importe et départage."""
    document = site.document()
    (site.storage / f"{DIGEST}.pdf").write_bytes(PDF)
    reads = [ROOT, f"{ROOT}/{document}", f"{ROOT}/{document}/issues", f"{ROOT}/{document}/pdf"]
    anonymous, reader = TestClient(site.api.client.app), site.api.login(site.api.user())
    for path in reads:
        assert anonymous.get(path).status_code == 401
        assert reader.get(path).status_code == 200, path
    for client, status in ((anonymous, 401), (reader, 403)):
        assert send(client).status_code == status
        assert client.post(f"{ROOT}/{document}/activation").status_code == status
    assert not site.deposit.exists()
    del editor.headers["X-CSRF-Token"]
    assert send(editor).json()["code"] == "csrf_failed"


@pytest.mark.integration
def test_a_deposited_pdf_waits_for_the_worker(site: Site, editor: TestClient) -> None:
    response = send(editor, nom="../Fiche Nice.PDF")
    assert response.status_code == 202, response.text
    request = response.json()["demande"]
    assert (request["nom_fichier"], request["statut"]) == ("Fiche Nice.pdf", "en_attente")
    assert [path.name for path in site.deposit.iterdir()] == [f"{DIGEST}.pdf"]
    assert (site.deposit / f"{DIGEST}.pdf").read_bytes() == PDF
    # Renvoyé pendant l'attente : la même demande.
    assert send(editor, nom="Fiche Nice.pdf").json()["demande"]["id"] == request["id"]
    assert [item["id"] for item in editor.get(ROOT).json()["demandes"]] == [request["id"]]
    assert editor.get(f"{ROOT}/requests/{request['id']}").json() == request
    assert editor.get(f"{ROOT}/requests/999").status_code == 404


@pytest.mark.integration
def test_an_imported_file_is_not_queued_again(site: Site, editor: TestClient) -> None:
    document = site.document()
    body = send(editor).json()
    assert body["demande"] is None
    assert body["deja_importe"]["id"] == document
    assert list(site.deposit.iterdir()) == []
    assert send(editor, nom="autre-nom.pdf").json()["demande"] is not None  # le worker notera le doublon


@pytest.mark.integration
def test_refused_files_leave_nothing_behind(site: Site, editor: TestClient) -> None:
    big = PDF + b"0" * (1024 * 1024)

    def chunks() -> Iterator[bytes]:  # sans Content-Length : la taille se découvre en route
        for start in range(0, len(big), 65536):
            yield big[start : start + 65536]

    refused = [
        (send(editor, big), 413, "file_too_large"),
        (send(editor, chunks()), 413, "file_too_large"),
        (send(editor, b"PK\x03\x04 archive"), 415, "not_a_pdf"),
        (send(editor, b"0" * 5000 + PDF), 415, "not_a_pdf"),
        (send(editor, b""), 415, "not_a_pdf"),
        (send(editor, mime="text/plain"), 415, "unsupported_media_type"),
        (send(editor, nom="fiche.exe"), 422, "invalid_name"),
    ]
    for response, status, code in refused:
        assert (response.status_code, response.json()["code"]) == (status, code)
    assert not site.deposit.exists() or list(site.deposit.iterdir()) == []
    assert editor.get(ROOT).json()["demandes"] == []


@pytest.mark.integration
def test_the_queue_is_bounded(site: Site, editor: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(documents, "MAX_PENDING", 1)
    assert send(editor).status_code == 202
    full = send(editor, PDF + b"2")
    assert (full.status_code, full.json()["code"]) == (503, "busy")
    assert len(list(site.deposit.iterdir())) == 1


@pytest.mark.integration
def test_import_can_be_left_unconfigured(site: Site, make_api: Callable[..., Api]) -> None:
    del site
    api = make_api(deposit_dir=None)
    response = send(api.login(api.user(Role.ADMIN)))
    assert (response.status_code, response.json()["code"]) == (503, "import_unavailable")


@pytest.mark.integration
def test_status_and_issues(site: Site, editor: TestClient) -> None:
    document = site.document()
    with site.owner.begin() as conn:
        for gravite, page in (("info", 1), ("erreur", 9), ("avertissement", 3)):
            conn.execute(
                text(
                    "INSERT INTO raw.extraction_issues (document_id, page, code, gravite, message) "
                    "VALUES (:id, :page, 'code', :gravite, 'message')"
                ),
                {"id": document, "page": page, "gravite": gravite},
            )
    listed = editor.get(ROOT).json()["documents"]
    assert [(item["id"], item["statut"], item["nb_anomalies"]) for item in listed] == [
        (document, "extrait", 2)
    ]
    issues = editor.get(f"{ROOT}/{document}/issues").json()
    assert [issue["gravite"] for issue in issues] == ["erreur", "avertissement", "info"]
    assert len(editor.get(f"{ROOT}/{document}/issues?limit=1").json()) == 1
    for path in (f"{ROOT}/999", f"{ROOT}/999/issues", f"{ROOT}/999/pdf"):
        assert editor.get(path).status_code == 404


@pytest.mark.integration
def test_activation_is_asked_once(site: Site, editor: TestClient) -> None:
    active = site.document()
    pending = site.document("autre.pdf", "a_decider", PDF + b"2")
    assert editor.post(f"{ROOT}/{active}/activation").json()["code"] == "not_pending"
    assert editor.post(f"{ROOT}/999/activation").status_code == 404
    first = editor.post(f"{ROOT}/{pending}/activation")
    assert (first.status_code, first.json()["type"]) == (202, "activation")
    assert editor.post(f"{ROOT}/{pending}/activation").json()["id"] == first.json()["id"]


@pytest.mark.integration
def test_the_source_pdf_is_served_inline(site: Site, editor: TestClient) -> None:
    document = site.document("Fiche École.pdf")
    missing = editor.get(f"{ROOT}/{document}/pdf")
    assert (missing.status_code, missing.json()["code"]) == (404, "pdf_unavailable")
    (site.storage / f"{DIGEST}.pdf").write_bytes(PDF)
    response = editor.get(f"{ROOT}/{document}/pdf")
    assert response.content == PDF
    assert response.headers["content-type"] == "application/pdf"
    assert response.headers["content-disposition"] == "inline; filename*=UTF-8''Fiche%20%C3%89cole.pdf"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["cache-control"].startswith("private")


# --- Moteur relu après un import ---------------------------------------------------------


class CountingEngine(FakeEngine):
    def __init__(self, generation: int = 0, *, broken: bool = False) -> None:
        super().__init__()
        self.generation, self.broken = generation, broken

    def refreshed(self) -> FakeEngine:
        if self.broken:
            raise RuntimeError("base en panne")
        return CountingEngine(self.generation + 1)


@pytest.mark.integration
def test_the_engine_catalog_follows_imports(site: Site) -> None:
    now = [0.0]
    refresher = EngineRefresher(site.api.db, monotonic=lambda: now[0])

    def generation(engine: QuestionEngine) -> int:
        current = refresher.current(engine)
        assert isinstance(current, CountingEngine)
        return current.generation

    assert generation(CountingEngine()) == 0  # rien n'a changé
    site.document()
    assert generation(CountingEngine()) == 0  # pas plus d'une vérification par intervalle
    now[0] += INTERVAL_S
    assert generation(CountingEngine(broken=True)) == 0  # échec : l'ancien moteur continue
    now[0] += INTERVAL_S
    assert generation(CountingEngine()) == 1
    now[0] += INTERVAL_S
    assert generation(CountingEngine(1)) == 1
