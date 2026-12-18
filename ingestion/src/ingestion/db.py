"""Schéma relationnel des couches `raw` et `core` (SQLAlchemy Core).

Les migrations Alembic (`ingestion/migrations`) créent ce schéma ; le test
`test_migrations.py` vérifie qu'il n'y a pas d'écart entre les deux.
Détail et justification : docs/data-model.md, ADR 0004.
"""

from __future__ import annotations

import os

import psycopg
from psycopg import sql as psql
from sqlalchemy import (
    REAL,
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    Connection,
    DateTime,
    Double,
    Engine,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    Numeric,
    String,
    Table,
    Text,
    UniqueConstraint,
    create_engine,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB

NAMING = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_N_name)s",
    "pk": "pk_%(table_name)s",
}
metadata = MetaData(naming_convention=NAMING)

DOCUMENT_STATUSES = ("en_attente", "en_cours", "extrait", "erreur", "doublon", "a_decider")


def _txt(name: str) -> Column[str]:
    return Column(name, Text, nullable=False, server_default="")


# --- raw : ce que l'extracteur a lu ------------------------------------------

documents = Table(
    "documents",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("sha256", String(64), nullable=False),
    Column("nom_fichier", Text, nullable=False),
    Column("doublon_de", Integer, ForeignKey("raw.documents.id", ondelete="CASCADE")),
    Column("source", Text, nullable=False),
    Column("ecole", Text),
    Column("campagne", Integer),
    Column("campagne_nom_fichier", Integer),
    _txt("etablissement"),
    Column("nb_pages", Integer, nullable=False, server_default="0"),
    Column("statut", Text, nullable=False, server_default="en_attente"),
    _txt("statut_detail"),
    Column("actif", Boolean, nullable=False, server_default=text("false")),
    _txt("version_extracteur"),
    Column("nb_cellules", Integer, nullable=False, server_default="0"),
    Column("duree_extraction_s", Double),
    Column("importe_le", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("extrait_le", DateTime(timezone=True)),
    CheckConstraint(f"statut IN {DOCUMENT_STATUSES!r}", name="statut"),
    CheckConstraint("NOT actif OR (ecole IS NOT NULL AND campagne IS NOT NULL)", name="actif_identifie"),
    CheckConstraint("(statut = 'doublon') = (doublon_de IS NOT NULL)", name="doublon"),
    UniqueConstraint("sha256", "nom_fichier"),
    # Un même contenu n'est extrait qu'une fois ; les autres copies sont des doublons.
    Index(
        "uq_documents_sha256_original", "sha256", unique=True, postgresql_where=text("statut <> 'doublon'")
    ),
    Index(
        "uq_documents_actif_ecole_source_campagne",
        "ecole",
        "source",
        "campagne",
        unique=True,
        postgresql_where=text("actif"),
    ),
    schema="raw",
    comment="Un PDF importé. Un seul document actif par (école, source, campagne) : F2, F3, F4.",
)

cellules = Table(
    "cellules",
    metadata,
    Column("id", BigInteger, primary_key=True),
    Column("document_id", Integer, ForeignKey("raw.documents.id", ondelete="CASCADE"), nullable=False),
    Column("rang", Integer, nullable=False),
    Column("page", Integer, nullable=False),
    Column("code_brut", Text, nullable=False),
    _txt("section_majeure"),
    _txt("titre_section_majeure"),
    _txt("sous_section"),
    _txt("population"),
    _txt("titre_section"),
    _txt("titre_tableau"),
    _txt("ligne_groupe"),
    _txt("ligne"),
    _txt("colonne_groupe"),
    _txt("colonne"),
    _txt("colonne_chemin"),
    Column("entetes", JSONB, nullable=False, server_default=text("'[]'::jsonb")),
    Column("nombres", JSONB, nullable=False, server_default=text("'[]'::jsonb")),
    Column("contexte", JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    _txt("valeur_texte"),
    Column("valeur_num", Numeric),
    Column("type_valeur", Text, nullable=False),
    Column("methode", Text, nullable=False),
    Column("confiance", REAL, nullable=False),
    UniqueConstraint("document_id", "rang"),
    Index("ix_cellules_document_id_code_brut", "document_id", "code_brut"),
    schema="raw",
    comment="Une valeur lue dans un PDF, avec ses libellés de ligne et de colonne (F6, F10).",
)

extraction_issues = Table(
    "extraction_issues",
    metadata,
    Column("id", BigInteger, primary_key=True),
    Column("document_id", Integer, ForeignKey("raw.documents.id", ondelete="CASCADE"), nullable=False),
    Column("page", Integer),
    _txt("section_code"),
    Column("code", Text, nullable=False),
    Column("gravite", Text, nullable=False),
    Column("message", Text, nullable=False),
    Column("cree_le", DateTime(timezone=True), nullable=False, server_default=func.now()),
    CheckConstraint("gravite IN ('info', 'avertissement', 'erreur')", name="gravite"),
    Index("ix_extraction_issues_document_id", "document_id"),
    schema="raw",
    comment="Anomalies et corrections signalées pendant l'extraction ou le chargement (F5).",
)

# --- core : le modèle en étoile ----------------------------------------------

dim_source = Table(
    "dim_source",
    metadata,
    Column("code", Text, primary_key=True),
    Column("libelle", Text, nullable=False),
    schema="core",
)

dim_ecole = Table(
    "dim_ecole",
    metadata,
    Column("code", Text, primary_key=True),
    Column("nom", Text, nullable=False),
    Column("nom_officiel", Text, nullable=False),
    Column("ville", Text, nullable=False),
    Column("academie", Text, nullable=False),
    Column("reseau_polytech", Boolean, nullable=False),
    schema="core",
)

dim_campagne = Table(
    "dim_campagne",
    metadata,
    Column("annee", Integer, primary_key=True),
    Column("libelle", Text, nullable=False),
    schema="core",
)

dim_voie = Table(
    "dim_voie",
    metadata,
    Column("code", Text, primary_key=True),
    Column("libelle", Text, nullable=False),
    schema="core",
)

dim_indicateur = Table(
    "dim_indicateur",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("source", Text, ForeignKey("core.dim_source.code"), nullable=False),
    Column("code", Text, nullable=False),
    Column("libelle", Text, nullable=False),
    _txt("section"),
    _txt("theme"),
    _txt("unite"),
    Column("type_valeur", Text, nullable=False),
    _txt("definition"),
    Column("par_formation", Boolean, nullable=False, server_default=text("false")),
    Column("personnel", Boolean, nullable=False, server_default=text("false")),
    UniqueConstraint("source", "code"),
    CheckConstraint("type_valeur IN ('nombre', 'texte', 'booleen', 'date', 'mixte')", name="type_valeur"),
    schema="core",
    comment="Catalogue des indicateurs (F8). `personnel` : jamais exposé au LLM (F9).",
)

correspondance_code = Table(
    "correspondance_code",
    metadata,
    Column("source", Text, ForeignKey("core.dim_source.code"), primary_key=True),
    Column("campagne", Integer, primary_key=True),
    Column("code_brut_normalise", Text, primary_key=True),
    Column("indicateur_id", Integer, ForeignKey("core.dim_indicateur.id"), nullable=False),
    schema="core",
    comment="Exceptions à l'identité code normalisé = indicateur (renumérotations DEFI).",
)

dim_formation = Table(
    "dim_formation",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("ecole", Text, ForeignKey("core.dim_ecole.code"), nullable=False),
    Column("intitule", Text, nullable=False),
    Column("intitule_normalise", Text, nullable=False),
    UniqueConstraint("ecole", "intitule_normalise"),
    schema="core",
)

formation_indice = Table(
    "formation_indice",
    metadata,
    Column("document_id", Integer, ForeignKey("raw.documents.id", ondelete="CASCADE"), primary_key=True),
    Column("indice", Text, primary_key=True),
    Column("formation_id", Integer, ForeignKey("core.dim_formation.id"), nullable=False),
    schema="core",
    comment="Indice local D1…Dn d'une fiche CTI → formation reconnue par son intitulé.",
)

fait_valeur = Table(
    "fait_valeur",
    metadata,
    Column("id", BigInteger, primary_key=True),
    Column(
        "cellule_id",
        BigInteger,
        ForeignKey("raw.cellules.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    ),
    Column("document_id", Integer, ForeignKey("raw.documents.id", ondelete="CASCADE"), nullable=False),
    Column("ecole", Text, ForeignKey("core.dim_ecole.code"), nullable=False),
    Column("campagne", Integer, ForeignKey("core.dim_campagne.annee"), nullable=False),
    Column("source", Text, ForeignKey("core.dim_source.code"), nullable=False),
    Column("indicateur_id", Integer, ForeignKey("core.dim_indicateur.id"), nullable=False),
    Column("formation_id", Integer, ForeignKey("core.dim_formation.id")),
    Column("voie", Text, ForeignKey("core.dim_voie.code")),
    Column("sexe", Text),
    _txt("ligne"),
    _txt("colonne"),
    Column("valeur_num", Numeric),
    _txt("valeur_texte"),
    Column("page", Integer, nullable=False),
    CheckConstraint("sexe IN ('H', 'F', 'T')", name="sexe"),
    Index("ix_fait_valeur_indicateur_id_ecole_campagne", "indicateur_id", "ecole", "campagne"),
    Index("ix_fait_valeur_document_id", "document_id"),
    schema="core",
    comment="Une valeur non vide d'un document actif, rattachée à son indicateur et à ses dimensions.",
)


def database_url(url: str | None = None) -> str:
    """URL SQLAlchemy (pilote psycopg 3) depuis l'argument ou `DATABASE_URL`."""
    raw = url or os.environ.get("DATABASE_URL")
    if not raw:
        msg = "DATABASE_URL n'est pas définie (voir .env.example)"
        raise RuntimeError(msg)
    for prefix in ("postgresql://", "postgres://"):
        if raw.startswith(prefix):
            return "postgresql+psycopg://" + raw.removeprefix(prefix)
    return raw


def make_engine(url: str | None = None) -> Engine:
    # hide_parameters : une erreur SQL ne recopie pas les valeurs lues dans les PDF.
    return create_engine(database_url(url), pool_pre_ping=True, hide_parameters=True)


READER_ROLE = "nl2sql_reader"
APP_ROLE = "app_rw"
INGEST_ROLE = "ingest_rw"
# Rôle créé sans connexion par une migration -> variable qui porte son mot de passe.
ROLE_PASSWORDS = {
    READER_ROLE: "NL2SQL_READER_PASSWORD",
    APP_ROLE: "APP_RW_PASSWORD",
    INGEST_ROLE: "INGEST_RW_PASSWORD",
}


def configure_role(conn: Connection, role: str, password: str) -> None:
    """Donne à un rôle des migrations (0003 et 0005) son mot de passe et le droit de connexion.

    Appelée à chaque migration depuis la variable de `ROLE_PASSWORDS` : le secret ne
    figure dans aucune migration. Seul un vérificateur SCRAM, calculé par libpq
    côté client, part au serveur : le mot de passe n'apparaît pas dans ses journaux.
    """
    if role not in ROLE_PASSWORDS:
        msg = f"rôle inconnu : {role}"
        raise ValueError(msg)
    driver = conn.connection.driver_connection
    if not isinstance(driver, psycopg.Connection):
        msg = "pilote psycopg 3 attendu"
        raise TypeError(msg)
    verifier = driver.pgconn.encrypt_password(password.encode(), role.encode(), b"scram-sha-256")
    statement = psql.SQL("ALTER ROLE {} LOGIN PASSWORD {}").format(
        psql.Identifier(role), psql.Literal(verifier.decode())
    )
    driver.execute(statement)


def configure_reader_role(conn: Connection, password: str) -> None:
    """Mot de passe du rôle `nl2sql_reader` (migration 0003), depuis `NL2SQL_READER_PASSWORD`."""
    configure_role(conn, READER_ROLE, password)
