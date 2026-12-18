"""Exemples few-shot ajoutés par l'administration (F31, F44).

Révision : 0008
Précédente : 0007

Le modèle de référence est `backend/src/tai_api/db.py`. Les droits d'`app_rw` viennent des droits
par défaut posés par la migration 0005. Un exemple promu depuis une question du journal n'en garde
pas l'identifiant (F42) ; pas de vecteur pgvector : la sélection est lexicale (ADR 0010).
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "exemples_few_shot",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("question", sa.Text(), nullable=False),
        sa.Column("sql", sa.Text(), nullable=False),
        sa.Column("actif", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("nb_lignes", sa.Integer(), nullable=False),
        sa.Column("cree_le", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("modifie_le", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint(
            "length(question) BETWEEN 1 AND 500", name=op.f("ck_exemples_few_shot_question_courte")
        ),
        sa.CheckConstraint("length(sql) BETWEEN 1 AND 2000", name=op.f("ck_exemples_few_shot_sql_court")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_exemples_few_shot")),
        schema="app",
    )


def downgrade() -> None:
    op.drop_table("exemples_few_shot", schema="app")
