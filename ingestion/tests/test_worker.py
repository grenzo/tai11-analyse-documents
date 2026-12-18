"""Worker d'import : file d'attente, extraction isolée, reprise, activation (F1 à F5, T9)."""

from __future__ import annotations

import hashlib
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Any

import pytest
from sqlalchemy import Engine, create_engine, text

from ingestion import worker
from ingestion.db import documents
from ingestion.pipeline import Extracted, ImportRefusedError, extract_timed
from ingestion.plugins import ExtractorPlugin, discover_plugins
from ingestion.worker import Settings

BROKEN = b"%PDF-1.4 ceci n'est pas un PDF lisible"


# --- Extraction isolée (sans base) -------------------------------------------------------


def test_un_pdf_illisible_devient_un_refus_lisible(tmp_path: Path) -> None:
    path = tmp_path / "abime.pdf"
    path.write_bytes(BROKEN)
    with pytest.raises(ImportRefusedError) as caught:
        worker.extract_isolated(path, discover_plugins(), timeout_s=60)
    assert str(caught.value)


def test_une_extraction_trop_longue_est_tuee(corpus: Path) -> None:
    with pytest.raises(ImportRefusedError, match="interrompue après"):
        worker.extract_isolated(corpus / "ENSIM-cti-2025.pdf", discover_plugins(), timeout_s=0.01)


def test_trop_de_pages(corpus: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    sent: list[Any] = []

    class Pipe:
        send = staticmethod(sent.append)

    monkeypatch.setattr(worker, "MAX_PAGES", 3)
    worker._child(corpus / "ENSIM-cti-2025.pdf", discover_plugins(), Pipe())  # type: ignore[arg-type]
    assert sent == ["31 pages : le maximum est de 3"]


def test_reglages_requis(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    for name in (worker.URL_ENV, worker.DEPOSIT_ENV, worker.STORAGE_ENV, worker.TIMEOUT_ENV):
        monkeypatch.delenv(name, raising=False)
    assert worker.main(["--une-fois"]) == 2
    with pytest.raises(RuntimeError, match=worker.DEPOSIT_ENV):
        Settings.from_env()
    monkeypatch.setenv(worker.DEPOSIT_ENV, str(tmp_path))
    monkeypatch.setenv(worker.STORAGE_ENV, str(tmp_path))
    assert Settings.from_env().timeout_s == worker.DEFAULT_TIMEOUT_S


# --- File d'attente ----------------------------------------------------------------------


@pytest.fixture(scope="session")
def extraction(corpus: Path) -> Extracted:
    """Une vraie extraction, faite une fois et rejouée par les tests de la file."""
    return extract_timed(corpus / "ENSIM-cti-2025.pdf", discover_plugins())


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    deposit, storage = tmp_path / "depot", tmp_path / "pdf"
    deposit.mkdir()
    storage.mkdir()
    return Settings(deposit_dir=deposit, storage_dir=storage, timeout_s=60)


@pytest.fixture
def ingest_rw(empty_db: Engine, test_database_url: str) -> Iterator[Engine]:
    """Connexion sous le rôle `ingest_rw`, sans toucher à son mot de passe."""
    del empty_db  # migrations d'abord
    engine = create_engine(test_database_url, connect_args={"options": "-c role=ingest_rw"})
    worker.prepare(engine)
    yield engine
    engine.dispose()


def ask(owner: Engine, settings: Settings, name: str, content: bytes = BROKEN) -> str:
    """Ce que fait l'API : déposer le fichier, ajouter la demande."""
    digest = hashlib.sha256(content).hexdigest()
    (settings.deposit_dir / f"{digest}.pdf").write_bytes(content)
    with owner.begin() as conn:
        conn.execute(
            text("INSERT INTO depot.demandes (type, sha256, nom_fichier) VALUES ('import', :sha, :nom)"),
            {"sha": digest, "nom": name},
        )
    return digest


def outcomes(owner: Engine) -> list[tuple[str, str | None]]:
    with owner.connect() as conn:
        rows = conn.execute(text("SELECT statut, resultat FROM depot.demandes ORDER BY id"))
        return [(row.statut, row.resultat) for row in rows]


@pytest.mark.integration
def test_demande_traitee_sous_le_role_ingest_rw(
    empty_db: Engine, ingest_rw: Engine, settings: Settings, extraction: Extracted
) -> None:
    def extractor(path: Path, plugins: Sequence[ExtractorPlugin]) -> Extracted:
        del plugins
        assert path.name == "Fiche ENSIM.pdf"  # nom d'origine, pas l'empreinte
        return extraction

    digest = ask(empty_db, settings, "Fiche ENSIM.pdf")
    assert worker.drain(ingest_rw, settings, extractor=extractor) == 1
    assert outcomes(empty_db) == [("terminee", "extrait")]
    with empty_db.connect() as conn:
        document = conn.execute(text("SELECT * FROM depot.documents")).one()
        linked = conn.execute(text("SELECT document_id FROM depot.demandes")).scalar_one()
    assert (document.id, document.statut, document.actif, document.ecole) == (
        linked,
        "extrait",
        True,
        "ENSIM",
    )
    assert document.nb_valeurs > 300
    # Le PDF est rangé pour être servi, le dépôt est vidé.
    assert (settings.storage_dir / f"{digest}.pdf").read_bytes() == BROKEN
    assert list(settings.deposit_dir.iterdir()) == []
    # Redéposé sous le même nom : rien n'est retraité ; sous un autre nom : doublon.
    ask(empty_db, settings, "Fiche ENSIM.pdf")
    ask(empty_db, settings, "copie.pdf")
    assert worker.drain(ingest_rw, settings, extractor=extractor) == 2
    assert outcomes(empty_db)[1:] == [("terminee", "deja_importe"), ("terminee", "doublon")]
    # Document importé avant que les PDF soient conservés : le redéposer range son PDF.
    (settings.storage_dir / f"{digest}.pdf").unlink()
    ask(empty_db, settings, "Fiche ENSIM.pdf")
    worker.drain(ingest_rw, settings, extractor=extractor)
    assert (settings.storage_dir / f"{digest}.pdf").exists()


@pytest.mark.integration
def test_un_echec_est_note_et_n_arrete_pas_la_file(
    empty_db: Engine, ingest_rw: Engine, settings: Settings
) -> None:
    ask(empty_db, settings, "abime.pdf")
    altered = ask(empty_db, settings, "altere.pdf", BROKEN + b"2")
    (settings.deposit_dir / f"{altered}.pdf").write_bytes(b"autre contenu")
    missing = ask(empty_db, settings, "absent.pdf", BROKEN + b"3")
    (settings.deposit_dir / f"{missing}.pdf").unlink()
    ask(empty_db, settings, "../../evasion.pdf", BROKEN + b"4")
    assert worker.drain(ingest_rw, settings) == 4
    assert outcomes(empty_db) == [("echec", None)] * 4
    with empty_db.connect() as conn:
        details = conn.execute(text("SELECT detail FROM depot.demandes ORDER BY id")).scalars().all()
        imported = conn.execute(documents.select()).all()
    assert all(details)
    assert "abîmé" in details[1]
    assert "introuvable" in details[2]
    assert "non valide" in details[3]
    assert [(row.nom_fichier, row.statut) for row in imported] == [("abime.pdf", "erreur")]


@pytest.mark.integration
def test_le_depot_est_garde_tant_qu_une_demande_l_attend(
    empty_db: Engine, ingest_rw: Engine, settings: Settings
) -> None:
    digest = ask(empty_db, settings, "a.pdf")
    ask(empty_db, settings, "b.pdf")
    first = worker.claim(ingest_rw)
    assert first is not None
    worker.process(ingest_rw, first, settings)
    assert (settings.deposit_dir / f"{digest}.pdf").exists()
    worker.drain(ingest_rw, settings)
    assert not (settings.deposit_dir / f"{digest}.pdf").exists()


@pytest.mark.integration
def test_une_demande_interrompue_est_reprise_puis_abandonnee(
    empty_db: Engine, ingest_rw: Engine, settings: Settings
) -> None:
    ask(empty_db, settings, "a.pdf")
    for attempt in range(1, worker.MAX_ATTEMPTS + 1):
        claimed = worker.claim(ingest_rw)  # le worker meurt ici
        assert claimed is not None
        assert worker.claim(ingest_rw) is None
        worker.prepare(ingest_rw)
        expected = "en_attente" if attempt < worker.MAX_ATTEMPTS else "echec"
        assert outcomes(empty_db) == [(expected, None)]


@pytest.mark.integration
def test_activation_d_un_document_a_departager(
    empty_db: Engine, ingest_rw: Engine, settings: Settings, extraction: Extracted
) -> None:
    for index, name in enumerate(("premier.pdf", "second.pdf")):
        ask(empty_db, settings, name, BROKEN + bytes([index]))
    worker.drain(ingest_rw, settings, extractor=lambda _path, _plugins: extraction)
    assert outcomes(empty_db) == [("terminee", "extrait"), ("terminee", "a_decider")]

    def state() -> dict[str, tuple[str, bool, bool]]:
        with empty_db.connect() as conn:
            rows = conn.execute(text("SELECT * FROM depot.documents"))
            return {row.nom_fichier: (row.statut, row.actif, row.nb_valeurs > 0) for row in rows}

    def activate(name: str) -> None:
        with empty_db.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO depot.demandes (type, document_id) "
                    "SELECT 'activation', id FROM raw.documents WHERE nom_fichier = :nom"
                ),
                {"nom": name},
            )
        worker.drain(ingest_rw, settings)

    activate("second.pdf")
    assert state() == {"premier.pdf": ("a_decider", False, False), "second.pdf": ("extrait", True, True)}
    activate("second.pdf")  # déjà actif : refusé, rien ne change
    assert outcomes(empty_db)[-1] == ("echec", None)
    activate("premier.pdf")
    assert state() == {"premier.pdf": ("extrait", True, True), "second.pdf": ("a_decider", False, False)}


@pytest.mark.integration
def test_role_trop_puissant_refuse(empty_db: Engine) -> None:
    with pytest.raises(RuntimeError, match="ingest_rw"):
        worker.prepare(empty_db)


@pytest.mark.integration
def test_un_seul_worker_par_base(ingest_rw: Engine) -> None:
    with (
        worker.single_worker(ingest_rw),
        pytest.raises(RuntimeError, match="un autre worker"),
        worker.single_worker(ingest_rw),
    ):
        pass
    with worker.single_worker(ingest_rw):
        pass
