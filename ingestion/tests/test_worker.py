"""Worker d'import : file d'attente, extraction isolée, reprise, activation (F1 à F5, T9)."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterator, Sequence
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace

import pytest
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import DBAPIError

from ingestion import isolated, worker
from ingestion.db import documents
from ingestion.model import ImportRefusedError
from ingestion.pipeline import Extracted, extract_timed
from ingestion.plugins import ExtractorPlugin, discover_plugins
from ingestion.worker import Settings

BROKEN = b"%PDF-1.4 ceci n'est pas un PDF lisible"


# --- Extraction isolée (sans base) -------------------------------------------------------


def test_un_pdf_illisible_devient_un_refus_lisible(tmp_path: Path) -> None:
    path = tmp_path / "abime.pdf"
    path.write_bytes(BROKEN)
    with pytest.raises(ImportRefusedError) as caught:
        isolated.extract_isolated(path, timeout_s=60)
    assert str(caught.value) == isolated.UNREADABLE_MESSAGE


def test_une_extraction_trop_longue_est_tuee(corpus: Path) -> None:
    with pytest.raises(ImportRefusedError, match="interrompue après"):
        isolated.extract_isolated(corpus / "ENSIM-cti-2025.pdf", timeout_s=0.01)


def test_trop_de_pages(corpus: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(isolated, "MAX_PAGES", 3)
    assert isolated.answer(corpus / "ENSIM-cti-2025.pdf") == {"refus": "31 pages : le maximum est de 3"}


def test_l_extraction_isolee_rend_la_meme_chose(corpus: Path, extraction: Extracted) -> None:
    plugin, isolated_extraction, _ = isolated.extract_isolated(corpus / "ENSIM-cti-2025.pdf", timeout_s=120)
    assert plugin == extraction[0]
    assert isolated_extraction == extraction[1]


def test_le_processus_isole_ne_recoit_aucun_secret(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(worker.URL_ENV, "postgresql://secret")
    monkeypatch.setenv("GROQ_API_KEY", "secret")
    passed: dict[str, str] = {}

    def run(command: list[str], *, env: dict[str, str], **_: object) -> SimpleNamespace:
        passed.update(env)
        Path(command[-1]).write_text('{"refus": "vu"}', encoding="utf-8")
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(isolated.subprocess, "run", run)
    with pytest.raises(ImportRefusedError, match="vu"):
        isolated.extract_isolated(tmp_path / "a.pdf", timeout_s=1)
    assert set(passed) <= set(isolated.KEPT_VARIABLES)


def test_une_reponse_non_conforme_est_refusee(extraction: Extracted, monkeypatch: pytest.MonkeyPatch) -> None:
    """T9 : le processus qui a lu le PDF n'est pas cru sur parole."""

    def reply(text: str) -> Extracted:
        def run(command: list[str], **_: object) -> SimpleNamespace:
            Path(command[-1]).write_text(text, encoding="utf-8")
            return SimpleNamespace(returncode=0)

        monkeypatch.setattr(isolated.subprocess, "run", run)
        return isolated.extract_isolated(Path("a.pdf"), timeout_s=1)

    valid = json.dumps({"extraction": asdict(extraction[1]), "plugin": "cti", "duree_s": 1.0})
    assert reply(valid)[1] == extraction[1]
    with_null = json.loads(valid)
    with_null["extraction"]["cells"][0]["ligne"] = "a\0b"
    assert reply(json.dumps(with_null))[1].cells[0].ligne == "ab"
    wrong_type, extra_cells = json.loads(valid), json.loads(valid)
    wrong_type["extraction"]["cells"][0]["page"] = "1"
    extra_cells["extraction"]["cells"] *= 1 + isolated.MAX_CELLS // len(extraction[1].cells)
    for text_ in ("", "[]", "{}", '{"extraction": 3}', "[" * 100_000, json.dumps(wrong_type)):
        with pytest.raises(ImportRefusedError, match="s'est arrêtée"):
            reply(text_)
    with pytest.raises(ImportRefusedError, match="valeurs"):
        reply(json.dumps(extra_cells))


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
def ingest_rw(empty_db: Engine, test_database_url: str, settings: Settings) -> Iterator[Engine]:
    """Connexion sous le rôle `ingest_rw`, sans toucher à son mot de passe."""
    del empty_db  # migrations d'abord
    engine = create_engine(test_database_url, connect_args={"options": "-c role=ingest_rw"})
    worker.prepare(engine, settings)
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
def test_les_pdf_conserves_sont_relus_apres_une_correction(
    empty_db: Engine, ingest_rw: Engine, settings: Settings, extraction: Extracted
) -> None:
    """Sous `ingest_rw`, par l'extraction isolée ; un échec garde les anciennes valeurs."""
    names: list[str] = []

    def extractor(path: Path, plugins: Sequence[ExtractorPlugin]) -> Extracted:
        del plugins
        names.append(path.name)
        return extraction

    def facts() -> int:
        with empty_db.connect() as conn:
            return int(conn.execute(text("SELECT count(*) FROM core.fait_valeur")).scalar_one())

    ask(empty_db, settings, "Fiche ENSIM.pdf")
    worker.drain(ingest_rw, settings, extractor=extractor)
    before = facts()
    assert before > 300
    assert worker.reextract_stored(ingest_rw, settings, extractor=extractor) == 0
    assert names == ["Fiche ENSIM.pdf"]  # version actuelle : pas relu

    with empty_db.begin() as conn:
        conn.execute(text("UPDATE raw.documents SET version_extracteur = 'cti-1.0.0'"))
    # Extraction isolée par défaut : ce faux PDF est illisible.
    assert worker.reextract_stored(ingest_rw, settings) == 1
    assert facts() == before

    def lost() -> None:
        raise RuntimeError("verrou perdu")

    assert worker.reextract_stored(ingest_rw, settings, extractor=extractor, check_lock=lost) == 1
    assert names == ["Fiche ENSIM.pdf"]
    assert worker.reextract_stored(ingest_rw, settings, extractor=extractor) == 0
    assert names == ["Fiche ENSIM.pdf"] * 2  # nom d'origine, pas l'empreinte
    assert facts() == before

    # PDF conservé abîmé : la fiche est signalée, pas passée sous silence.
    with empty_db.begin() as conn:
        conn.execute(text("UPDATE raw.documents SET version_extracteur = 'cti-1.0.0'"))
    next(settings.storage_dir.glob("*.pdf")).write_bytes(b"abime")
    assert worker.reextract_stored(ingest_rw, settings, extractor=extractor) == 1


@pytest.mark.integration
def test_trois_documents_importes_malgre_un_echec(
    empty_db: Engine, ingest_rw: Engine, settings: Settings, extraction: Extracted
) -> None:
    """F1, F2 : un échec au milieu n'empêche pas les autres documents d'être extraits."""
    plugin, read, duration = extraction

    def extractor(path: Path, plugins: Sequence[ExtractorPlugin]) -> Extracted:
        del plugins
        if path.stem == "PANNE":
            raise RuntimeError("INSERT INTO raw.cellules /srv/secret")
        return plugin, replace(read, meta=replace(read.meta, ecole=path.stem)), duration

    for index, school in enumerate(("ENSIM", "PANNE", "NICE", "MARSEILLE")):
        ask(empty_db, settings, f"{school}.pdf", BROKEN + bytes([index]))
    assert worker.drain(ingest_rw, settings, extractor=extractor) == 4
    with empty_db.connect() as conn:
        rows = conn.execute(
            text("SELECT nom_fichier, statut, statut_detail FROM depot.documents ORDER BY id")
        )
        assert [tuple(row) for row in rows] == [
            ("ENSIM.pdf", "extrait", ""),
            ("PANNE.pdf", "erreur", "extraction impossible (RuntimeError)"),  # sans détail interne (T5)
            ("NICE.pdf", "extrait", ""),
            ("MARSEILLE.pdf", "extrait", ""),
        ]


@pytest.mark.integration
def test_un_document_en_erreur_est_repris_sous_un_autre_nom(
    empty_db: Engine, ingest_rw: Engine, settings: Settings, extraction: Extracted
) -> None:
    ask(empty_db, settings, "a.pdf")
    worker.drain(ingest_rw, settings)
    ask(empty_db, settings, "b.pdf")
    worker.drain(ingest_rw, settings, extractor=lambda _path, _plugins: extraction)
    assert outcomes(empty_db) == [("echec", None), ("terminee", "extrait")]
    with empty_db.connect() as conn:
        (document,) = conn.execute(text("SELECT * FROM depot.documents")).all()
    assert (document.nom_fichier, document.statut, document.nb_valeurs > 300) == ("b.pdf", "extrait", True)


@pytest.mark.integration
def test_une_erreur_de_fichier_n_arrete_pas_le_worker(
    empty_db: Engine,
    ingest_rw: Engine,
    settings: Settings,
    extraction: Extracted,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def full(*_: object) -> None:
        raise OSError("plus de place dans /srv")

    with monkeypatch.context() as broken:
        broken.setattr(worker.shutil, "copyfile", full)
        ask(empty_db, settings, "a.pdf")
        ask(empty_db, settings, "é" * 150 + ".pdf")  # plus de 255 octets : refusé avant d'être un chemin
        assert worker.drain(ingest_rw, settings) == 2
    with empty_db.connect() as conn:
        details = conn.execute(text("SELECT detail FROM depot.demandes ORDER BY id")).scalars().all()
    assert details == [worker.UNEXPECTED_MESSAGE, "nom de fichier ou empreinte non valide"]
    # PDF impossible à conserver : les valeurs sont en base, l'import est terminé.
    settings.storage_dir.rmdir()
    settings.storage_dir.write_text("pas un dossier")
    ask(empty_db, settings, "a.pdf")
    worker.drain(ingest_rw, settings, extractor=lambda _path, _plugins: extraction)
    assert outcomes(empty_db)[-1] == ("terminee", "extrait")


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
    digest = ask(empty_db, settings, "a.pdf")
    with empty_db.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO raw.documents (sha256, nom_fichier, source, statut) "
                "VALUES (:sha, 'a.pdf', 'cti', 'en_cours')"
            ),
            {"sha": digest},
        )
    for attempt in range(1, worker.MAX_ATTEMPTS + 1):
        assert (settings.deposit_dir / f"{digest}.pdf").exists()
        claimed = worker.claim(ingest_rw)  # le worker meurt ici
        assert claimed is not None
        assert worker.claim(ingest_rw) is None
        worker.prepare(ingest_rw, settings)
        expected = "en_attente" if attempt < worker.MAX_ATTEMPTS else "echec"
        assert outcomes(empty_db) == [(expected, None)]
    with empty_db.connect() as conn:
        document = conn.execute(text("SELECT statut, statut_detail FROM raw.documents")).one()
    assert tuple(document) == ("erreur", worker.ABANDONED_MESSAGE)
    assert list(settings.deposit_dir.iterdir()) == []


@pytest.mark.integration
def test_les_fichiers_oublies_sont_supprimes(empty_db: Engine, ingest_rw: Engine, settings: Settings) -> None:
    wanted = ask(empty_db, settings, "a.pdf")
    for name in ("reception-x.part", f"{'0' * 64}.pdf", "notes.txt"):
        (settings.deposit_dir / name).write_bytes(b"x")
    worker.sweep(ingest_rw, settings)  # trop récents : une réception est peut-être en cours
    assert len(list(settings.deposit_dir.iterdir())) == 4
    worker.sweep(ingest_rw, settings, min_age_s=-60)
    assert {path.name for path in settings.deposit_dir.iterdir()} == {f"{wanted}.pdf", "notes.txt"}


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

    def competing() -> list[str]:
        query = (
            "SELECT d.nom_fichier FROM raw.extraction_issues i JOIN raw.documents d ON d.id = i.document_id "
            "WHERE i.code = 'document_concurrent'"
        )
        with empty_db.connect() as conn:
            return list(conn.execute(text(query)).scalars())

    assert competing() == ["second.pdf"]
    activate("second.pdf")
    assert competing() == ["premier.pdf"]  # l'anomalie suit le document écarté
    assert state() == {"premier.pdf": ("a_decider", False, False), "second.pdf": ("extrait", True, True)}
    activate("second.pdf")  # déjà actif : refusé, rien ne change
    assert outcomes(empty_db)[-1] == ("echec", None)
    activate("premier.pdf")
    assert state() == {"premier.pdf": ("extrait", True, True), "second.pdf": ("a_decider", False, False)}


@pytest.mark.integration
def test_role_trop_puissant_refuse(empty_db: Engine, tmp_path: Path) -> None:
    with pytest.raises(RuntimeError, match="ingest_rw"):
        worker.prepare(empty_db, Settings(tmp_path, tmp_path))


@pytest.mark.integration
def test_un_seul_worker_par_base(empty_db: Engine, ingest_rw: Engine) -> None:
    with (
        worker.single_worker(ingest_rw),
        pytest.raises(RuntimeError, match="un autre worker"),
        worker.single_worker(ingest_rw),
    ):
        pass
    with worker.single_worker(ingest_rw) as check:
        check()
        with empty_db.begin() as conn:  # la connexion qui porte le verrou est coupée
            conn.execute(text("SELECT pg_terminate_backend(pid) FROM pg_locks WHERE locktype = 'advisory'"))
        with pytest.raises((DBAPIError, RuntimeError)):
            check()
