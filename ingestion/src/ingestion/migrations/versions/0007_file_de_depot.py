"""File d'attente des imports demandés par l'interface, et suivi des documents (F1, F4, F5).

Révision : 0007
Précédente : 0006

Le schéma `depot` est le seul point de rencontre de l'API (`app_rw`) et du worker d'import
(`ingest_rw`), qui gardent chacun leurs schémas (ADR 0007, ADR 0009) :

- `depot.demandes` : l'API y ajoute des demandes et les lit, le worker les prend et note leur
  issue. L'API ne peut ni modifier ni supprimer une demande ; le worker ne peut pas en créer ;
- `depot.documents` et `depot.anomalies` : vues en lecture sur `raw`, exécutées avec les droits du
  propriétaire. L'API voit l'état des documents sans aucun droit sur `raw` ni `core`.
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA depot")
    op.create_table(
        "demandes",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("type", sa.Text(), nullable=False),
        sa.Column("sha256", sa.String(64), nullable=True),
        sa.Column("nom_fichier", sa.Text(), nullable=True),
        sa.Column("document_id", sa.Integer(), nullable=True),
        # Compte qui a fait la demande (app.utilisateurs) ; sans clé étrangère : les schémas restent séparés.
        sa.Column("compte_id", sa.BigInteger(), nullable=True),
        sa.Column("statut", sa.Text(), server_default="en_attente", nullable=False),
        sa.Column("resultat", sa.Text(), nullable=True),
        sa.Column("detail", sa.Text(), server_default="", nullable=False),
        sa.Column("tentatives", sa.SmallInteger(), server_default="0", nullable=False),
        sa.Column("cree_le", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("fini_le", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("type IN ('import', 'activation')", name=op.f("ck_demandes_type")),
        sa.CheckConstraint(
            "statut IN ('en_attente', 'en_cours', 'terminee', 'echec')", name=op.f("ck_demandes_statut")
        ),
        sa.CheckConstraint(
            "CASE type WHEN 'import' THEN sha256 ~ '^[0-9a-f]{64}$' AND nom_fichier IS NOT NULL "
            "ELSE document_id IS NOT NULL END",
            name=op.f("ck_demandes_cible"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_demandes")),
        schema="depot",
        comment="Imports et activations demandés par l'interface, traités un par un par le worker.",
    )
    op.create_index(
        "ix_demandes_a_traiter",
        "demandes",
        ["id"],
        schema="depot",
        postgresql_where=sa.text("statut IN ('en_attente', 'en_cours')"),
    )
    op.execute(
        """
        CREATE VIEW depot.documents WITH (security_barrier = true) AS
        SELECT d.id, d.sha256, d.nom_fichier, d.doublon_de, d.source, d.ecole, d.campagne,
               d.campagne_nom_fichier, d.nb_pages, d.statut, d.statut_detail, d.actif,
               d.duree_extraction_s, d.importe_le, d.extrait_le,
               (SELECT count(*) FROM core.fait_valeur f WHERE f.document_id = d.id) AS nb_valeurs,
               (SELECT count(*) FROM raw.extraction_issues i
                WHERE i.document_id = d.id AND i.gravite <> 'info') AS nb_anomalies
        FROM raw.documents d
        """
    )
    op.execute(
        """
        CREATE VIEW depot.anomalies WITH (security_barrier = true) AS
        SELECT i.id, i.document_id, i.page, i.section_code, i.code, i.gravite, i.message
        FROM raw.extraction_issues i
        """
    )
    op.execute("GRANT USAGE ON SCHEMA depot TO app_rw, ingest_rw")
    op.execute("GRANT SELECT ON depot.demandes, depot.documents, depot.anomalies TO app_rw")
    # Colonne par colonne : l'API décrit la demande, le worker son déroulement.
    op.execute("GRANT INSERT (type, sha256, nom_fichier, document_id, compte_id) ON depot.demandes TO app_rw")
    op.execute("GRANT SELECT ON depot.demandes TO ingest_rw")
    op.execute(
        "GRANT UPDATE (statut, resultat, detail, tentatives, document_id, fini_le) ON depot.demandes TO ingest_rw"
    )


def downgrade() -> None:
    op.execute("DROP SCHEMA depot CASCADE")
