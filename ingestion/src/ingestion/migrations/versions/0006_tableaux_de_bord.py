"""Tableaux de bord, widgets et partages (F33 à F37).

Révision : 0006
Précédente : 0005

Le modèle de référence est `backend/src/tai_api/db.py` (le schéma `app` appartient au
backend). Les droits d'`app_rw` viennent des droits par défaut posés par la migration 0005.

- Un widget garde la requête SQL validée de la réponse épinglée, jamais son résultat (F35).
- Il ne garde pas le `request_id` du journal : ce lien donnerait le pseudonyme de l'auteur à
  qui lirait la base (F42, T15).
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def _uuid_key() -> sa.Column[object]:
    return sa.Column(
        "id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False
    )


def _timestamp(name: str) -> sa.Column[object]:
    return sa.Column(name, sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False)


def upgrade() -> None:
    op.create_table(
        "tableaux_de_bord",
        _uuid_key(),
        sa.Column("proprietaire_id", sa.BigInteger(), nullable=False),
        sa.Column("titre", sa.Text(), nullable=False),
        _timestamp("cree_le"),
        _timestamp("modifie_le"),
        sa.CheckConstraint("length(titre) BETWEEN 1 AND 120", name=op.f("ck_tableaux_de_bord_titre_court")),
        sa.ForeignKeyConstraint(
            ["proprietaire_id"],
            ["app.utilisateurs.id"],
            name=op.f("fk_tableaux_de_bord_proprietaire_id"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_tableaux_de_bord")),
        schema="app",
    )
    op.create_index(
        "ix_tableaux_de_bord_proprietaire_id", "tableaux_de_bord", ["proprietaire_id"], schema="app"
    )
    op.create_table(
        "widgets",
        _uuid_key(),
        sa.Column("tableau_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("titre", sa.Text(), nullable=False),
        sa.Column("question", sa.Text(), nullable=False),
        sa.Column("sql", sa.Text(), nullable=False),
        sa.Column("graphique", postgresql.JSONB(), nullable=False),
        sa.Column("niveau_confiance", sa.Text(), nullable=True),
        sa.Column("x", sa.SmallInteger(), nullable=False),
        sa.Column("y", sa.SmallInteger(), nullable=False),
        sa.Column("largeur", sa.SmallInteger(), nullable=False),
        sa.Column("hauteur", sa.SmallInteger(), nullable=False),
        _timestamp("cree_le"),
        sa.CheckConstraint("length(titre) BETWEEN 1 AND 200", name=op.f("ck_widgets_titre_court")),
        sa.CheckConstraint(
            "x >= 0 AND largeur >= 1 AND x + largeur <= 12 AND y BETWEEN 0 AND 1000 "
            "AND hauteur BETWEEN 1 AND 24",
            name=op.f("ck_widgets_dans_la_grille"),
        ),
        sa.CheckConstraint("octet_length(graphique::text) <= 2000", name=op.f("ck_widgets_graphique_court")),
        sa.ForeignKeyConstraint(
            ["tableau_id"],
            ["app.tableaux_de_bord.id"],
            name=op.f("fk_widgets_tableau_id"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_widgets")),
        schema="app",
    )
    op.create_index("ix_widgets_tableau_id", "widgets", ["tableau_id"], schema="app")
    op.create_table(
        "partages",
        sa.Column("tableau_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("utilisateur_id", sa.BigInteger(), nullable=False),
        _timestamp("cree_le"),
        sa.ForeignKeyConstraint(
            ["tableau_id"],
            ["app.tableaux_de_bord.id"],
            name=op.f("fk_partages_tableau_id"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["utilisateur_id"],
            ["app.utilisateurs.id"],
            name=op.f("fk_partages_utilisateur_id"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("tableau_id", "utilisateur_id", name=op.f("pk_partages")),
        schema="app",
    )
    op.create_index("ix_partages_utilisateur_id", "partages", ["utilisateur_id"], schema="app")


def downgrade() -> None:
    op.drop_table("partages", schema="app")
    op.drop_table("widgets", schema="app")
    op.drop_table("tableaux_de_bord", schema="app")
