"""Vues `analytics` (SPEC §8.2) : les questions de référence de l'audit (B01–B19)
trouvent leur réponse attendue avec une requête simple, et la surface du LLM est
documentée et sans données personnelles (F9). Les mêmes requêtes passent aussi par
le validateur et le bac à sable du moteur, avec le rôle `nl2sql_reader` (F16, F17).

Les fiches nécessaires sont importées une fois pour le module, en parallèle.
"""

from __future__ import annotations

import os
from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
from sqlalchemy import Engine, create_engine, text

from ingestion.db import configure_reader_role
from ingestion.facts import load_document_facts, sync_catalogue
from ingestion.pipeline import Outcome, ingest_paths

pytestmark = pytest.mark.integration

FICHES = [
    "DIJON-cti-2025.pdf",  # piège B11 : déclare la campagne 2026, déjà couverte
    "DIJON-cti-2026.pdf",
    "GRENOBLE-cti-2026.pdf",
    "GRENOBLE-defi-2026.pdf",
    "LILLE-cti-2026.pdf",
    "LILLE-defi-2026.pdf",
    "LYON-cti-2025.pdf",
    "LYON-cti-2026.pdf",
    "MARSEILLE-cti-2026.pdf",
    "MARSEILLE-defi-2025.pdf",
    "MONTPELLIER-cti-2026.pdf",
    "NANCY-cti-2026.pdf",
    "NANCY-defi-2026.pdf",
    "NANTES-cti-2026.pdf",
    "NICE-cti-2025.pdf",
    "NICE-cti-2026.pdf",
    "SACLAY-cti-2026.pdf",
    "SACLAY-defi-2025.pdf",
    "SORBONNE-cti-2025.pdf",
    "SORBONNE-cti-2026.pdf",
    "SORBONNE-defi-2025.pdf",
    "TOURS-cti-2026.pdf",
    "TOURS-defi-2026.pdf",
    "ENSIM-defi-2025.pdf",
    "CLERMONT-cti-2025.pdf",  # piège B19 : copie exacte de la fiche 2026
    "CLERMONT-cti-2026.pdf",
    "CLERMONT-defi-2025.pdf",  # piège B07 : fiche de la campagne 2026
]


@pytest.fixture(scope="module")
def db(test_database_url: str, corpus: Path) -> Iterator[Engine]:
    from alembic import command  # noqa: PLC0415

    from ingestion.cli import alembic_config  # noqa: PLC0415

    config = alembic_config(test_database_url)
    command.downgrade(config, "base")
    command.upgrade(config, "head")
    engine = create_engine(test_database_url)
    with engine.begin() as conn:
        sync_catalogue(conn)
    results = ingest_paths(engine, [corpus / f for f in FICHES], facts=load_document_facts, workers=4)
    assert not [r for r in results if r.outcome is Outcome.ERROR]
    yield engine
    engine.dispose()


def rows(engine: Engine, sql: str) -> list[tuple[Any, ...]]:
    with engine.connect() as conn:
        return [tuple(_plain(v) for v in r) for r in conn.execute(text(sql))]


def _plain(value: Any) -> Any:
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    return value


REFERENCE = [
    (
        "B01",
        "SELECT enseignants_chercheurs FROM analytics.personnels WHERE ecole = 'MARSEILLE' AND "
        "campagne = 2026",
        [(124,)],
    ),
    (
        "B02",
        "SELECT campagne, enseignants_chercheurs FROM analytics.personnels WHERE ecole = 'NICE' "
        "ORDER BY campagne",
        [(2025, 86), (2026, 84)],
    ),
    (
        "B03",
        "SELECT ecole, enseignants_chercheurs FROM analytics.personnels WHERE campagne = 2026 AND "
        "reseau_polytech "
        "ORDER BY enseignants_chercheurs DESC NULLS LAST LIMIT 3",
        [("SORBONNE", 159), ("LILLE", 137), ("MARSEILLE", 124)],
    ),
    (
        "B04",
        "SELECT ecole, intervenants_socioeco_64h_et_plus FROM analytics.personnels "
        "WHERE campagne = 2026 AND ecole IN ('LYON', 'NICE', 'MONTPELLIER') ORDER BY ecole",
        [("LYON", 6), ("MONTPELLIER", 10), ("NICE", 32)],
    ),
    (
        "B05",
        "SELECT part_femmes_pct FROM analytics.effectifs WHERE ecole = 'MARSEILLE' AND source = 'defi' "
        "AND campagne = 2025 AND perimetre = 'total_avec_cycle_preparatoire' AND sexe = 'T'",
        [(32.77,)],
    ),
    (
        "B06",
        "SELECT ecole, part_femmes_pct FROM analytics.effectifs WHERE source = 'defi' AND campagne = 2026 "
        "AND perimetre = 'total_avec_cycle_preparatoire' AND sexe = 'T' "
        "AND ecole IN ('LILLE', 'GRENOBLE', 'NANCY', 'TOURS') ORDER BY part_femmes_pct DESC",
        [("LILLE", 32.68), ("GRENOBLE", 25.42), ("NANCY", 22.25), ("TOURS", 22.23)],
    ),
    (
        "B07",
        "SELECT ecole, effectif FROM analytics.effectifs WHERE source = 'defi' AND campagne = 2025 "
        "AND perimetre = 'etablissement' AND sexe = 'T' ORDER BY effectif DESC LIMIT 2",
        [("MARSEILLE", 1520), ("SORBONNE", 1109)],
    ),
    (
        "B08",
        "SELECT duree_accreditation_ans, type_accreditation, derniere_rentree_accreditee FROM "
        "analytics.formations "
        "WHERE ecole = 'MARSEILLE' AND campagne = 2026 AND formation = 'Informatique' AND voie = 'FISE'",
        [(5, "restreinte", 2027)],
    ),
    (
        "B09",
        "SELECT apprenants_handicap, apprenants_handicap_hommes, apprenants_handicap_femmes "
        "FROM analytics.ouverture_sociale WHERE ecole = 'GRENOBLE' AND campagne = 2026",
        [(50, 36, 14)],
    ),
    (
        "B10",
        "SELECT campagne, taux_reussite_pct FROM analytics.reussite WHERE ecole = 'SORBONNE' AND annee = 5 "
        "ORDER BY campagne",
        [(2025, 90.85), (2026, 88.2)],
    ),
    (
        "B11",
        "SELECT sum(effectif) FROM analytics.effectifs WHERE source = 'cti' AND campagne = 2026 "
        "AND perimetre = 'ecole' AND sexe = 'T' AND ecole IN ('DIJON', 'NANCY', 'TOURS')",
        [(2801,)],
    ),
    (
        "B12",
        "SELECT heures_projet_min, ects_projet FROM analytics.recherche_innovation "
        "WHERE ecole = 'MARSEILLE' AND source = 'defi' AND campagne = 2025",
        [(420, 30)],
    ),
    (
        "B13",
        "SELECT ecole, createurs_entreprise_3_ans FROM analytics.recherche_innovation WHERE source = 'defi' "
        "AND campagne = 2025 AND ecole IN ('MARSEILLE', 'SORBONNE', 'SACLAY') ORDER BY ecole",
        [("MARSEILLE", 14), ("SACLAY", 14), ("SORBONNE", 8)],
    ),
    (
        "B14",
        "SELECT sexe, salaire_brut_median_eur FROM analytics.salaires WHERE ecole = 'MARSEILLE' AND "
        "campagne = 2026 "
        "AND formation = 'Informatique' AND voie = 'FISE' AND avec_primes AND promotion = 'derniere' "
        "ORDER BY sexe",
        [("F", 41500), ("H", 41000), ("T", 41000)],
    ),
    (
        "B15",
        "SELECT campagne, enseignants_sans_recherche FROM analytics.personnels WHERE ecole = 'LYON' "
        "ORDER BY campagne",
        [(2025, 4), (2026, 4)],
    ),
    (
        "B16",
        "SELECT doctorants_cotutelle FROM analytics.recherche_innovation "
        "WHERE ecole = 'SACLAY' AND source = 'cti' AND campagne = 2026",
        [(22,)],
    ),
    (
        "B17",
        "SELECT campagne, duree_moyenne_ans FROM analytics.duree_obtention_diplome "
        "WHERE ecole = 'NANTES' AND recrutement = 'bac'",
        [(2026, 5.13)],
    ),
    (
        "B18",
        "SELECT sexe, effectif FROM analytics.effectifs WHERE ecole = 'ENSIM' AND source = 'defi' "
        "AND campagne = 2025 AND perimetre = 'cycle_ingenieur' ORDER BY sexe",
        [("F", 61), ("H", 226), ("T", 287)],
    ),
    (
        "B19",  # donnée absente : la seule fiche CTI de Clermont est celle de 2026
        "SELECT campagne FROM analytics.documents WHERE ecole = 'CLERMONT' AND source = 'cti'",
        [(2026,)],
    ),
]


@pytest.mark.parametrize(("qid", "sql", "expected"), REFERENCE, ids=[q for q, _, _ in REFERENCE])
def test_reference_questions(db: Engine, qid: str, sql: str, expected: list[tuple[Any, ...]]) -> None:
    assert rows(db, sql) == expected, qid


@pytest.fixture(scope="module")
def reader_url(db: Engine) -> str:
    """URL du rôle de lecture du moteur sur la base de test."""
    password = os.environ.get("NL2SQL_READER_PASSWORD")
    if not password:
        if db.url.host not in {"localhost", "127.0.0.1", "::1", "db"}:
            pytest.skip("NL2SQL_READER_PASSWORD requise hors serveur local (rôle commun à tout le serveur)")
        password = "tai11-reader-dev"  # noqa: S105 (mot de passe de développement, compose.dev.yaml)
    with db.begin() as conn:
        configure_reader_role(conn, password)
    url = db.url.set(drivername="postgresql", username="nl2sql_reader", password=password)
    return url.render_as_string(hide_password=False)


@pytest.mark.parametrize(("qid", "sql", "expected"), REFERENCE, ids=[q for q, _, _ in REFERENCE])
def test_reference_questions_through_the_engine_sandbox(
    db: Engine, reader_url: str, qid: str, sql: str, expected: list[tuple[Any, ...]]
) -> None:
    from nl2sql.sandbox import execute  # noqa: PLC0415
    from nl2sql.validator import validate_sql  # noqa: PLC0415

    views = [v for (v,) in rows(db, "SELECT viewname FROM pg_views WHERE schemaname = 'analytics'")]
    result = execute(validate_sql(sql, views), url=reader_url)
    assert [tuple(r) for r in result.rows] == expected, qid
    assert not result.truncated


def _personal_values(db: Engine) -> list[str]:
    """Valeurs personnelles absentes des vues (jamais affichées, même en cas d'échec)."""
    return [
        v
        for (v,) in rows(
            db,
            "SELECT DISTINCT f.valeur_texte FROM core.fait_valeur f "
            "JOIN core.dim_indicateur i ON i.id = f.indicateur_id "
            "WHERE i.personnel AND f.valeur_texte IS NOT NULL AND f.valeur_texte NOT IN "
            "(SELECT valeur_texte FROM analytics.indicateurs WHERE valeur_texte IS NOT NULL) LIMIT 20",
        )
    ]


def test_personal_values_cannot_be_probed_through_the_views(db: Engine, reader_url: str) -> None:
    """F9 : un prédicat qui échoue sur une valeur personnelle ne doit jamais être évalué.

    Sans `security_barrier` (migration 0004), le planificateur évaluait ce prédicat
    sur `core.fait_valeur` avant la jointure qui écarte les rubriques personnelles :
    l'erreur servait d'oracle. Le témoin (valeur inexistante) prouve que l'erreur ne
    vient pas d'un calcul constant.
    """
    import psycopg  # noqa: PLC0415

    secrets = _personal_values(db)
    assert secrets, "aucune valeur personnelle dans le corpus de test"
    probe = (
        "SELECT count(*) FROM indicateurs "
        "WHERE CASE WHEN valeur_texte = %s THEN 1 / (length(valeur_texte) - length(valeur_texte)) END = 0"
    )
    with psycopg.connect(reader_url) as conn:
        positives = 0
        for value in [*secrets, "témoin-inexistant"]:
            try:
                conn.execute(probe, (value,))
            except psycopg.errors.DivisionByZero:
                positives += 1
            conn.rollback()
    assert positives == 0, f"oracle positif sur {positives} valeurs"


def test_engine_errors_never_quote_values(db: Engine, reader_url: str) -> None:
    """NF9 : un message d'erreur qui citerait une valeur lue est remplacé par un message générique."""
    from nl2sql.sandbox import SandboxError, execute  # noqa: PLC0415
    from nl2sql.validator import validate_sql  # noqa: PLC0415

    sql = "SELECT count(*) FROM indicateurs WHERE valeur_texte::int = 0"
    with pytest.raises(SandboxError) as info:
        execute(validate_sql(sql, ["indicateurs"]), url=reader_url)
    assert info.value.code == "erreur_donnees"
    # Message générique fixe : rien de la donnée lue (PostgreSQL l'aurait citée entre guillemets).
    assert info.value.detail == (
        "conversion impossible d'une valeur : vérifier les types et les conversions (SQLSTATE 22P02)"
    )
    assert info.value.__cause__ is None  # le message brut de PostgreSQL n'est pas conservé
    # Une valeur de deux lettres se trouve dans n'importe quel texte : on cherche les valeurs significatives.
    meaningful = [v for v in _personal_values(db) if len(v) >= 5]
    assert not any(v in str(info.value) for v in meaningful), "valeur personnelle citée"


def test_accreditation_split_over_two_lines_is_read_whole(db: Engine) -> None:
    """Défaut DT14 de l'audit : « 5 ans » / « (Maximale) », sur deux lignes dans le PDF."""
    assert rows(
        db,
        "SELECT formation, duree_accreditation_ans, type_accreditation FROM analytics.formations "
        "WHERE ecole = 'MARSEILLE' AND campagne = 2026 AND voie = 'FC' "
        "AND formation IN ('Informatique', 'Mécanique et énergétique') ORDER BY formation",
    ) == [("Informatique", 5, "maximale"), ("Mécanique et énergétique", 5, "maximale")]
    # Libellés dans le désordre (« d'accréditation Durée CTI ») compris : aucune durée perdue.
    assert rows(db, "SELECT count(*) FROM analytics.formations WHERE duree_accreditation_ans IS NULL") == [
        (0,)
    ]


def test_every_view_and_column_is_commented(db: Engine) -> None:
    missing_views = rows(
        db,
        "SELECT c.relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
        "WHERE n.nspname = 'analytics' AND c.relkind = 'v' AND obj_description(c.oid, 'pg_class') IS NULL",
    )
    missing_columns = rows(
        db,
        "SELECT c.relname, a.attname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
        "JOIN pg_attribute a ON a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped "
        "WHERE n.nspname = 'analytics' AND c.relkind = 'v' AND col_description(c.oid, a.attnum) IS NULL",
    )
    assert (missing_views, missing_columns) == ([], [])


def test_personal_data_never_reaches_analytics(db: Engine) -> None:
    personal = rows(db, "SELECT source, code FROM core.dim_indicateur WHERE personnel ORDER BY 1, 2")
    assert personal == [("cti", "I.10"), ("cti", "I.11"), ("cti", "I.12"), ("defi", "META.CERTIFICATION")]
    exposed = rows(
        db,
        "SELECT DISTINCT indicateur_code FROM analytics.indicateurs WHERE indicateur_code IN "
        "('I.10', 'I.11', 'I.12', 'META.CERTIFICATION') "
        "UNION SELECT code FROM analytics.catalogue_indicateurs "
        "WHERE code IN ('I.10', 'I.11', 'I.12', 'META.CERTIFICATION')",
    )
    assert exposed == []


def test_only_active_documents_are_visible(db: Engine) -> None:
    """Le doublon de Clermont et la seconde fiche Dijon 2026 ne comptent pas deux fois."""
    assert rows(
        db,
        "SELECT ecole, count(*) FROM analytics.documents WHERE source = 'cti' AND ecole IN "
        "('CLERMONT', 'DIJON') "
        "GROUP BY ecole ORDER BY ecole",
    ) == [("CLERMONT", 1), ("DIJON", 1)]
