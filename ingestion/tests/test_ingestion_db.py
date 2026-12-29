"""Ingestion dans PostgreSQL : idempotence, doublons, unicité, reprise, provenance (F2–F6)."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from sqlalchemy import Engine, func, select, update

from ingestion.cli import migrate
from ingestion.db import cellules, documents, extraction_issues, fait_valeur
from ingestion.facts import load_document_facts, sync_catalogue
from ingestion.pipeline import Outcome, ingest_paths, reextract_paths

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


def test_only_documents_read_by_an_older_extractor_are_read_again(
    empty_db: Engine, corpus: Path, tmp_path: Path
) -> None:
    pdf = corpus / "ENSIM-cti-2025.pdf"
    ingest(empty_db, pdf)

    def snapshot() -> tuple[int, int, int]:
        return count(empty_db, documents), count(empty_db, cellules), count(empty_db, fait_valeur)

    def reextract(*paths: Path) -> list[Outcome]:
        return [r.outcome for r in reextract_paths(empty_db, paths, facts=load_document_facts)]

    def alter(**values: object) -> None:
        with empty_db.begin() as conn:
            conn.execute(update(documents).values(**values))

    before = snapshot()
    never_imported = corpus / "ENSIM-defi-2025.pdf"
    assert reextract(pdf, never_imported) == [Outcome.ALREADY_DONE, Outcome.ALREADY_DONE]

    alter(version_extracteur="cti-1.0.0")
    with empty_db.begin() as conn:
        conn.execute(update(fait_valeur).values(valeur_texte="ancienne lecture"))
    stored = tmp_path / "2019abc.pdf"  # PDF conservé par l'API sous son empreinte
    shutil.copyfile(pdf, stored)
    assert reextract(stored) == [Outcome.EXTRACTED]
    with empty_db.connect() as conn:
        assert not conn.execute(
            select(extraction_issues).where(extraction_issues.c.message.like("%2019%"))
        ).all()
    assert snapshot() == before
    with empty_db.connect() as conn:
        doc = conn.execute(select(documents)).one()
        stale = select(func.count()).where(fait_valeur.c.valeur_texte == "ancienne lecture")
        assert conn.execute(stale).scalar_one() == 0
    assert doc.actif
    assert doc.version_extracteur != "cti-1.0.0"

    # Identité différente : rien n'est remplacé.
    alter(version_extracteur="cti-1.0.0", campagne=2024)
    assert reextract(pdf) == [Outcome.ERROR]
    assert snapshot() == before
