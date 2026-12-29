"""Ingestion dans PostgreSQL : idempotence, doublons, unicité, reprise, provenance (F2–F6)."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from sqlalchemy import Connection, Engine, delete, func, select, update

from ingestion.cli import main, migrate
from ingestion.db import cellules, documents, extraction_issues, fait_valeur
from ingestion.facts import load_document_facts, sync_catalogue
from ingestion.pipeline import FactLoader, Outcome, ingest_paths, reextract_paths, stale_documents

pytestmark = pytest.mark.integration


def ingest(engine: Engine, *paths: Path) -> dict[str, Outcome]:
    with engine.begin() as conn:
        sync_catalogue(conn)
    return {r.path.name: r.outcome for r in ingest_paths(engine, paths, facts=load_document_facts)}


def count(engine: Engine, table: object) -> int:
    with engine.connect() as conn:
        return int(conn.execute(select(func.count()).select_from(table)).scalar_one())  # type: ignore[arg-type]


def test_migrations_match_the_model(empty_db: Engine, test_database_url: str) -> None:
    from alembic import command  # noqa: PLC0415

    from ingestion.cli import alembic_config  # noqa: PLC0415

    command.check(alembic_config(test_database_url))
    migrate(test_database_url)  # déjà à jour : sans effet


def test_reimporting_the_same_file_changes_nothing(empty_db: Engine, corpus: Path) -> None:
    pdf = corpus / "ENSIM-cti-2025.pdf"
    assert ingest(empty_db, pdf) == {pdf.name: Outcome.EXTRACTED}
    before = (count(empty_db, documents), count(empty_db, fait_valeur))
    assert before[1] > 300
    assert ingest(empty_db, pdf) == {pdf.name: Outcome.ALREADY_DONE}
    assert (count(empty_db, documents), count(empty_db, fait_valeur)) == before


def test_a_copy_under_another_name_is_a_duplicate(empty_db: Engine, corpus: Path, tmp_path: Path) -> None:
    original = corpus / "ENSIM-cti-2025.pdf"
    copy = tmp_path / "copie-ENSIM.pdf"
    shutil.copyfile(original, copy)
    assert ingest(empty_db, original, copy) == {
        original.name: Outcome.EXTRACTED,
        copy.name: Outcome.DUPLICATE,
    }
    with empty_db.connect() as conn:
        dup = conn.execute(select(documents).where(documents.c.nom_fichier == copy.name)).one()
    assert dup.statut == "doublon"
    assert dup.doublon_de is not None
    assert not dup.actif
    # Réimporter la copie ne crée rien de plus.
    assert ingest(empty_db, copy) == {copy.name: Outcome.ALREADY_DONE}
    assert count(empty_db, documents) == 2


def test_two_documents_for_the_same_campaign_are_not_both_counted(empty_db: Engine, corpus: Path) -> None:
    # DIJON-cti-2025.pdf est en réalité la campagne 2026 (même contenu que DIJON-cti-2026.pdf).
    misnamed, regular = corpus / "DIJON-cti-2025.pdf", corpus / "DIJON-cti-2026.pdf"
    outcomes = ingest(empty_db, misnamed, regular)
    assert outcomes == {regular.name: Outcome.EXTRACTED, misnamed.name: Outcome.PENDING_DECISION}
    with empty_db.connect() as conn:
        docs = {r.nom_fichier: r for r in conn.execute(select(documents))}
        facts_by_doc = dict(
            conn.execute(
                select(fait_valeur.c.document_id, func.count()).group_by(fait_valeur.c.document_id)
            ).all()
        )
        issues = {r.code for r in conn.execute(select(extraction_issues.c.code))}
    assert docs[misnamed.name].campagne == docs[regular.name].campagne == 2026
    assert docs[misnamed.name].campagne_nom_fichier == 2025
    assert not docs[misnamed.name].actif
    assert set(facts_by_doc) == {docs[regular.name].id}
    assert {"campagne_nom_fichier", "document_concurrent"} <= issues


def test_a_failure_does_not_block_the_other_documents(empty_db: Engine, corpus: Path, tmp_path: Path) -> None:
    broken = tmp_path / "ABIME-cti-2026.pdf"
    broken.write_bytes(b"%PDF-1.4 ceci n'est pas un PDF lisible")
    good = corpus / "ENSIM-cti-2025.pdf"
    assert ingest(empty_db, broken, good) == {broken.name: Outcome.ERROR, good.name: Outcome.EXTRACTED}
    with empty_db.connect() as conn:
        failed = conn.execute(select(documents).where(documents.c.nom_fichier == broken.name)).one()
    assert failed.statut == "erreur"
    assert failed.statut_detail
    # Au passage suivant, seul le document en erreur est retenté.
    assert ingest(empty_db, broken, good) == {broken.name: Outcome.ERROR, good.name: Outcome.ALREADY_DONE}


def test_facts_have_provenance_and_decomposed_dimensions(empty_db: Engine, corpus: Path) -> None:
    ingest(empty_db, corpus / "MARSEILLE-cti-2026.pdf")
    with empty_db.connect() as conn:
        missing = conn.execute(
            select(func.count()).where((fait_valeur.c.page.is_(None)) | (fait_valeur.c.document_id.is_(None)))
        ).scalar_one()
        rows = conn.execute(
            select(fait_valeur.c.valeur_num)
            .select_from(fait_valeur)
            .where(fait_valeur.c.ecole == "MARSEILLE", fait_valeur.c.campagne == 2026)
        ).all()
    assert missing == 0
    assert len(rows) > 1000


def test_parallel_import_gives_the_same_result_as_serial(
    empty_db: Engine, corpus: Path, tmp_path: Path
) -> None:
    """Extractions en parallèle, enregistrement dans l'ordre : mêmes statuts qu'en série."""
    original = corpus / "ENSIM-cti-2025.pdf"
    copy = tmp_path / "copie-ENSIM.pdf"
    shutil.copyfile(original, copy)
    other = corpus / "ENSIM-defi-2025.pdf"
    with empty_db.begin() as conn:
        sync_catalogue(conn)
    results = ingest_paths(empty_db, [copy, other, original], facts=load_document_facts, workers=2)
    assert {r.path.name: r.outcome for r in results} == {
        original.name: Outcome.EXTRACTED,  # premier dans l'ordre d'import (tri par nom)
        other.name: Outcome.EXTRACTED,
        copy.name: Outcome.DUPLICATE,
    }
    with empty_db.connect() as conn:
        dup = conn.execute(select(documents).where(documents.c.nom_fichier == copy.name)).one()
    # Enregistrée avant la fin de l'extraction de l'original : source propagée ensuite.
    assert dup.source == "cti"


OLD = "cti-1.0.0"


def reextract(engine: Engine, *paths: Path, facts: FactLoader = load_document_facts) -> list[Outcome]:
    return [r.outcome for r in reextract_paths(engine, paths, facts=facts)]


def alter(engine: Engine, **values: object) -> None:
    with engine.begin() as conn:
        conn.execute(update(documents).values(**values))


def content(engine: Engine) -> list[object]:
    """Tout ce qu'une relecture remplace, sauf les identifiants."""
    cells = select(cellules.c.rang, cellules.c.page, cellules.c.valeur_texte).order_by(cellules.c.rang)
    facts = select(fait_valeur.c.page, fait_valeur.c.ligne, fait_valeur.c.valeur_texte)
    issues = select(extraction_issues.c.code, extraction_issues.c.message)
    docs = select(documents.c.statut, documents.c.actif, documents.c.ecole, documents.c.campagne)
    with engine.connect() as conn:
        return [sorted(map(str, conn.execute(query))) for query in (cells, facts, issues, docs)]


def test_only_documents_read_by_an_older_extractor_are_read_again(
    empty_db: Engine, corpus: Path, tmp_path: Path
) -> None:
    pdf = corpus / "ENSIM-cti-2025.pdf"
    ingest(empty_db, pdf)
    before = content(empty_db)
    assert reextract(empty_db, pdf, corpus / "ENSIM-defi-2025.pdf") == []  # à jour ; jamais importé

    alter(empty_db, version_extracteur=OLD)
    with empty_db.begin() as conn:
        conn.execute(update(fait_valeur).values(valeur_texte="ancienne lecture"))
    assert [name for _, name in stale_documents(empty_db).values()] == [pdf.name]
    stored = tmp_path / "2019abc.pdf"  # PDF conservé sous un autre nom : le nom d'origine compte
    shutil.copyfile(pdf, stored)
    assert reextract(empty_db, stored) == [Outcome.EXTRACTED]
    assert content(empty_db) == before
    assert stale_documents(empty_db) == {}


def test_a_failed_reextraction_keeps_the_old_values(empty_db: Engine, corpus: Path) -> None:
    pdf = corpus / "ENSIM-cti-2025.pdf"
    ingest(empty_db, pdf)
    alter(empty_db, version_extracteur=OLD)
    before = content(empty_db)

    def failing(conn: Connection, document_id: int) -> int:
        load_document_facts(conn, document_id)
        raise RuntimeError("panne après suppression et insertion")

    assert reextract(empty_db, pdf, facts=failing) == [Outcome.ERROR]
    assert content(empty_db) == before
    alter(empty_db, nb_cellules=100_000)  # lecture très appauvrie
    assert reextract(empty_db, pdf) == [Outcome.ERROR]
    alter(empty_db, nb_cellules=1, campagne=2024)  # une autre fiche
    before = content(empty_db)
    assert reextract(empty_db, pdf) == [Outcome.ERROR]
    assert content(empty_db) == before
    assert len(stale_documents(empty_db)) == 1


def test_reextraction_keeps_the_pending_decision(empty_db: Engine, corpus: Path) -> None:
    """F4 : la fiche écartée le reste, sans faits, avec son anomalie."""
    misnamed, regular = corpus / "DIJON-cti-2025.pdf", corpus / "DIJON-cti-2026.pdf"
    ingest(empty_db, misnamed, regular)
    before = content(empty_db)
    alter(empty_db, version_extracteur=OLD)
    results = reextract_paths(empty_db, [misnamed, regular], facts=load_document_facts, workers=2)
    assert {r.path.name: r.outcome for r in results} == {
        misnamed.name: Outcome.PENDING_DECISION,
        regular.name: Outcome.EXTRACTED,
    }
    assert content(empty_db) == before


def test_a_document_identified_at_last_becomes_active(empty_db: Engine, corpus: Path) -> None:
    pdf = corpus / "ENSIM-cti-2025.pdf"
    ingest(empty_db, pdf)
    before = content(empty_db)
    alter(empty_db, version_extracteur=OLD, ecole=None, statut="a_decider", actif=False)
    with empty_db.begin() as conn:
        conn.execute(delete(fait_valeur))
    assert reextract(empty_db, pdf) == [Outcome.EXTRACTED]
    assert content(empty_db) == before


def test_deposited_pdfs_are_left_to_the_isolated_worker(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """T9 : jamais lus avec le rôle propriétaire de la base."""
    monkeypatch.setenv("TAI_STORAGE_DIR", str(tmp_path / "pdf"))
    (tmp_path / "pdf").mkdir()
    for path in (tmp_path / "pdf" / "fiche.pdf", tmp_path / f"{'a' * 64}.pdf"):
        path.write_bytes(b"%PDF-")
        with pytest.raises(SystemExit):
            main(["--reextraire", str(path)])
        assert "tai-ingest-worker --reextraire" in capsys.readouterr().err
