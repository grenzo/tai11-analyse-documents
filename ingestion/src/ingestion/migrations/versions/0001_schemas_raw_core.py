"""Schémas raw et core : documents, cellules, anomalies, dimensions et faits.

Révision : 0001
Précédente : aucune
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS raw")
    op.execute("CREATE SCHEMA IF NOT EXISTS core")
    op.create_table(
        "dim_campagne",
        sa.Column("annee", sa.Integer(), nullable=False),
        sa.Column("libelle", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("annee", name=op.f("pk_dim_campagne")),
        schema="core",
    )
    op.create_table(
        "dim_ecole",
        sa.Column("code", sa.Text(), nullable=False),
        sa.Column("nom", sa.Text(), nullable=False),
        sa.Column("nom_officiel", sa.Text(), nullable=False),
        sa.Column("ville", sa.Text(), nullable=False),
        sa.Column("academie", sa.Text(), nullable=False),
        sa.Column("reseau_polytech", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("code", name=op.f("pk_dim_ecole")),
        schema="core",
    )
    op.create_table(
        "dim_source",
        sa.Column("code", sa.Text(), nullable=False),
        sa.Column("libelle", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("code", name=op.f("pk_dim_source")),
        schema="core",
    )
    op.create_table(
        "dim_voie",
        sa.Column("code", sa.Text(), nullable=False),
        sa.Column("libelle", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("code", name=op.f("pk_dim_voie")),
        schema="core",
    )
    op.create_table(
        "documents",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("nom_fichier", sa.Text(), nullable=False),
        sa.Column("doublon_de", sa.Integer(), nullable=True),
        sa.Column("source", sa.Text(), nullable=False),
        sa.Column("ecole", sa.Text(), nullable=True),
        sa.Column("campagne", sa.Integer(), nullable=True),
        sa.Column("campagne_nom_fichier", sa.Integer(), nullable=True),
        sa.Column("etablissement", sa.Text(), server_default="", nullable=False),
        sa.Column("nb_pages", sa.Integer(), server_default="0", nullable=False),
        sa.Column("statut", sa.Text(), server_default="en_attente", nullable=False),
        sa.Column("statut_detail", sa.Text(), server_default="", nullable=False),
        sa.Column("actif", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("version_extracteur", sa.Text(), server_default="", nullable=False),
        sa.Column("nb_cellules", sa.Integer(), server_default="0", nullable=False),
        sa.Column("duree_extraction_s", sa.Double(), nullable=True),
        sa.Column("importe_le", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("extrait_le", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "statut IN ('en_attente', 'en_cours', 'extrait', 'erreur', 'doublon', 'a_decider')",
            name=op.f("ck_documents_statut"),
        ),
        sa.CheckConstraint(
            "NOT actif OR (ecole IS NOT NULL AND campagne IS NOT NULL)",
            name=op.f("ck_documents_actif_identifie"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_documents")),
        sa.CheckConstraint(
            "(statut = 'doublon') = (doublon_de IS NOT NULL)", name=op.f("ck_documents_doublon")
        ),
        sa.ForeignKeyConstraint(
            ["doublon_de"], ["raw.documents.id"], name=op.f("fk_documents_doublon_de"), ondelete="CASCADE"
        ),
        sa.UniqueConstraint("sha256", "nom_fichier", name=op.f("uq_documents_sha256_nom_fichier")),
        schema="raw",
        comment="Un PDF importé. Un seul document actif par (école, source, campagne) : F2, F3, F4.",
    )
    op.create_index(
        "uq_documents_sha256_original",
        "documents",
        ["sha256"],
        unique=True,
        schema="raw",
        postgresql_where=sa.text("statut <> 'doublon'"),
    )
    op.create_index(
        "uq_documents_actif_ecole_source_campagne",
        "documents",
        ["ecole", "source", "campagne"],
        unique=True,
        schema="raw",
        postgresql_where=sa.text("actif"),
    )
    op.create_table(
        "dim_formation",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("ecole", sa.Text(), nullable=False),
        sa.Column("intitule", sa.Text(), nullable=False),
        sa.Column("intitule_normalise", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(["ecole"], ["core.dim_ecole.code"], name=op.f("fk_dim_formation_ecole")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_dim_formation")),
        sa.UniqueConstraint(
            "ecole", "intitule_normalise", name=op.f("uq_dim_formation_ecole_intitule_normalise")
        ),
        schema="core",
    )
    op.create_table(
        "dim_indicateur",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("source", sa.Text(), nullable=False),
        sa.Column("code", sa.Text(), nullable=False),
        sa.Column("libelle", sa.Text(), nullable=False),
        sa.Column("section", sa.Text(), server_default="", nullable=False),
        sa.Column("theme", sa.Text(), server_default="", nullable=False),
        sa.Column("unite", sa.Text(), server_default="", nullable=False),
        sa.Column("type_valeur", sa.Text(), nullable=False),
        sa.Column("definition", sa.Text(), server_default="", nullable=False),
        sa.Column("par_formation", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("personnel", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.CheckConstraint(
            "type_valeur IN ('nombre', 'texte', 'booleen', 'date', 'mixte')",
            name=op.f("ck_dim_indicateur_type_valeur"),
        ),
        sa.ForeignKeyConstraint(["source"], ["core.dim_source.code"], name=op.f("fk_dim_indicateur_source")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_dim_indicateur")),
        sa.UniqueConstraint("source", "code", name=op.f("uq_dim_indicateur_source_code")),
        schema="core",
        comment="Catalogue des indicateurs (F8). `personnel` : jamais exposé au LLM (F9).",
    )
    op.create_table(
        "cellules",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("document_id", sa.Integer(), nullable=False),
        sa.Column("rang", sa.Integer(), nullable=False),
        sa.Column("page", sa.Integer(), nullable=False),
        sa.Column("code_brut", sa.Text(), nullable=False),
        sa.Column("section_majeure", sa.Text(), server_default="", nullable=False),
        sa.Column("titre_section_majeure", sa.Text(), server_default="", nullable=False),
        sa.Column("sous_section", sa.Text(), server_default="", nullable=False),
        sa.Column("population", sa.Text(), server_default="", nullable=False),
        sa.Column("titre_section", sa.Text(), server_default="", nullable=False),
        sa.Column("titre_tableau", sa.Text(), server_default="", nullable=False),
        sa.Column("ligne_groupe", sa.Text(), server_default="", nullable=False),
        sa.Column("ligne", sa.Text(), server_default="", nullable=False),
        sa.Column("colonne_groupe", sa.Text(), server_default="", nullable=False),
        sa.Column("colonne", sa.Text(), server_default="", nullable=False),
        sa.Column("colonne_chemin", sa.Text(), server_default="", nullable=False),
        sa.Column(
            "entetes",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "nombres",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "contexte",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column("valeur_texte", sa.Text(), server_default="", nullable=False),
        sa.Column("valeur_num", sa.Numeric(), nullable=True),
        sa.Column("type_valeur", sa.Text(), nullable=False),
        sa.Column("methode", sa.Text(), nullable=False),
        sa.Column("confiance", sa.REAL(), nullable=False),
        sa.ForeignKeyConstraint(
            ["document_id"], ["raw.documents.id"], name=op.f("fk_cellules_document_id"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_cellules")),
        sa.UniqueConstraint("document_id", "rang", name=op.f("uq_cellules_document_id_rang")),
        schema="raw",
        comment="Une valeur lue dans un PDF, avec ses libellés de ligne et de colonne (F6, F10).",
    )
    op.create_index(
        "ix_cellules_document_id_code_brut",
        "cellules",
        ["document_id", "code_brut"],
        unique=False,
        schema="raw",
    )
    op.create_table(
        "extraction_issues",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("document_id", sa.Integer(), nullable=False),
        sa.Column("page", sa.Integer(), nullable=True),
        sa.Column("section_code", sa.Text(), server_default="", nullable=False),
        sa.Column("code", sa.Text(), nullable=False),
        sa.Column("gravite", sa.Text(), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("cree_le", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint(
            "gravite IN ('info', 'avertissement', 'erreur')", name=op.f("ck_extraction_issues_gravite")
        ),
        sa.ForeignKeyConstraint(
            ["document_id"],
            ["raw.documents.id"],
            name=op.f("fk_extraction_issues_document_id"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_extraction_issues")),
        schema="raw",
        comment="Anomalies et corrections signalées pendant l'extraction ou le chargement (F5).",
    )
    op.create_index(
        "ix_extraction_issues_document_id", "extraction_issues", ["document_id"], unique=False, schema="raw"
    )
    op.create_table(
        "correspondance_code",
        sa.Column("source", sa.Text(), nullable=False),
        sa.Column("campagne", sa.Integer(), nullable=False),
        sa.Column("code_brut_normalise", sa.Text(), nullable=False),
        sa.Column("indicateur_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["indicateur_id"], ["core.dim_indicateur.id"], name=op.f("fk_correspondance_code_indicateur_id")
        ),
        sa.ForeignKeyConstraint(
            ["source"], ["core.dim_source.code"], name=op.f("fk_correspondance_code_source")
        ),
        sa.PrimaryKeyConstraint(
            "source", "campagne", "code_brut_normalise", name=op.f("pk_correspondance_code")
        ),
        schema="core",
        comment="Exceptions à l'identité code normalisé = indicateur (renumérotations DEFI).",
    )
    op.create_table(
        "fait_valeur",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("cellule_id", sa.BigInteger(), nullable=False),
        sa.Column("document_id", sa.Integer(), nullable=False),
        sa.Column("ecole", sa.Text(), nullable=False),
        sa.Column("campagne", sa.Integer(), nullable=False),
        sa.Column("source", sa.Text(), nullable=False),
        sa.Column("indicateur_id", sa.Integer(), nullable=False),
        sa.Column("formation_id", sa.Integer(), nullable=True),
        sa.Column("voie", sa.Text(), nullable=True),
        sa.Column("sexe", sa.Text(), nullable=True),
        sa.Column("ligne", sa.Text(), server_default="", nullable=False),
        sa.Column("colonne", sa.Text(), server_default="", nullable=False),
        sa.Column("valeur_num", sa.Numeric(), nullable=True),
        sa.Column("valeur_texte", sa.Text(), server_default="", nullable=False),
        sa.Column("page", sa.Integer(), nullable=False),
        sa.CheckConstraint("sexe IN ('H', 'F', 'T')", name=op.f("ck_fait_valeur_sexe")),
        sa.ForeignKeyConstraint(
            ["campagne"], ["core.dim_campagne.annee"], name=op.f("fk_fait_valeur_campagne")
        ),
        sa.ForeignKeyConstraint(
            ["cellule_id"], ["raw.cellules.id"], name=op.f("fk_fait_valeur_cellule_id"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["document_id"], ["raw.documents.id"], name=op.f("fk_fait_valeur_document_id"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["ecole"], ["core.dim_ecole.code"], name=op.f("fk_fait_valeur_ecole")),
        sa.ForeignKeyConstraint(
            ["formation_id"], ["core.dim_formation.id"], name=op.f("fk_fait_valeur_formation_id")
        ),
        sa.ForeignKeyConstraint(
            ["indicateur_id"], ["core.dim_indicateur.id"], name=op.f("fk_fait_valeur_indicateur_id")
        ),
        sa.ForeignKeyConstraint(["source"], ["core.dim_source.code"], name=op.f("fk_fait_valeur_source")),
        sa.ForeignKeyConstraint(["voie"], ["core.dim_voie.code"], name=op.f("fk_fait_valeur_voie")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_fait_valeur")),
        sa.UniqueConstraint("cellule_id", name=op.f("uq_fait_valeur_cellule_id")),
        schema="core",
        comment="Une valeur non vide d'un document actif, rattachée à son indicateur et à ses dimensions.",
    )
    op.create_index("ix_fait_valeur_document_id", "fait_valeur", ["document_id"], unique=False, schema="core")
    op.create_index(
        "ix_fait_valeur_indicateur_id_ecole_campagne",
        "fait_valeur",
        ["indicateur_id", "ecole", "campagne"],
        unique=False,
        schema="core",
    )
    op.create_table(
        "formation_indice",
        sa.Column("document_id", sa.Integer(), nullable=False),
        sa.Column("indice", sa.Text(), nullable=False),
        sa.Column("formation_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["document_id"],
            ["raw.documents.id"],
            name=op.f("fk_formation_indice_document_id"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["formation_id"], ["core.dim_formation.id"], name=op.f("fk_formation_indice_formation_id")
        ),
        sa.PrimaryKeyConstraint("document_id", "indice", name=op.f("pk_formation_indice")),
        schema="core",
        comment="Indice local D1…Dn d'une fiche CTI → formation reconnue par son intitulé.",
    )

    # Référentiels stables ; les écoles, campagnes et indicateurs sont mis à
    # jour par l'ingestion à partir des fichiers du paquet.
    op.bulk_insert(
        sa.table("dim_source", sa.column("code"), sa.column("libelle"), schema="core"),
        [
            {"code": "cti", "libelle": "Fiche « Données certifiées » de la CTI"},
            {"code": "defi", "libelle": "Fiche DEFI (CDEFI-CGE-CTI)"},
        ],
    )
    op.bulk_insert(
        sa.table("dim_voie", sa.column("code"), sa.column("libelle"), schema="core"),
        [
            {"code": "FISE", "libelle": "Formation initiale sous statut d'étudiant"},
            {"code": "FISA", "libelle": "Formation initiale sous statut d'apprenti"},
            {"code": "FISEA", "libelle": "Formation initiale mixte (statut d'étudiant puis d'apprenti)"},
            {"code": "FC", "libelle": "Formation continue"},
            {
                "code": "FISA+FISEA",
                "libelle": "Apprentissage ou formation mixte (regroupés dans les fiches CTI)",
            },
        ],
    )


def downgrade() -> None:
    op.execute("DROP SCHEMA IF EXISTS core CASCADE")
    op.execute("DROP SCHEMA IF EXISTS raw CASCADE")
