"""Schéma `app` (comptes, sessions, journal, retours) ; rôles `app_rw` et `ingest_rw` ; pgvector.

Révision : 0005
Précédente : 0004

SPEC F41, F42, NF8, NF9 ; ADR 0007. Le modèle de référence est `backend/src/tai_api/db.py`
(le schéma appartient au backend) ; un test d'intégration du backend vérifie que les
deux concordent.

- `app_rw`, rôle de connexion de l'API : lecture-écriture sur `app`, rien d'autre (les
  questions passent par `nl2sql_reader`) ; `app.roles` en lecture seule.
- `ingest_rw`, rôle de connexion de l'ingestion : lecture-écriture sur `raw` et `core`,
  rien sur `app` ni `analytics`.
- Comme `nl2sql_reader`, ces rôles sont créés sans droit de connexion : `tai-ingest`, à chaque migration,
  leur donne leur mot de passe depuis `APP_RW_PASSWORD` et `INGEST_RW_PASSWORD`. Ils sont
  communs à tout le serveur : le retour arrière retire leurs droits sur cette base sans
  les supprimer.
- pgvector (extension `vector`) est rangée dans `app`, que `nl2sql_reader` ne voit pas ;
  elle servira aux exemples few-shot curés (F44). Sa création exige un superutilisateur.
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None

ATTRIBUTES = "NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS"
# Rôle -> (schémas en lecture-écriture, nombre de connexions, réglages de session).
GRANTS = {
    "app_rw": (("app",), 20, ("search_path = app", "statement_timeout = '10s'")),
    "ingest_rw": (("raw", "core"), 5, ("search_path = core, raw", "statement_timeout = '5min'")),
}
COMMON_SETTINGS = ("idle_in_transaction_session_timeout = '60s'", "lock_timeout = '10s'")
ROLES = (("admin", "Administrateur"), ("editeur", "Éditeur"), ("lecteur", "Lecteur"))


def _created() -> sa.Column[object]:
    return sa.Column("cree_le", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False)


def upgrade() -> None:
    op.execute("CREATE SCHEMA app")
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT FROM pg_extension WHERE extname = 'vector') THEN
                -- Installée à la main ailleurs (base de développement) : rangée dans app.
                ALTER EXTENSION vector SET SCHEMA app;
            ELSE
                CREATE EXTENSION vector WITH SCHEMA app;
            END IF;
        END
        $$
        """
    )
    roles = op.create_table(
        "roles",
        sa.Column("code", sa.Text(), nullable=False),
        sa.Column("libelle", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("code", name=op.f("pk_roles")),
        schema="app",
    )
    op.bulk_insert(roles, [{"code": code, "libelle": label} for code, label in ROLES])
    op.create_table(
        "utilisateurs",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("email", sa.Text(), nullable=False),
        sa.Column("nom", sa.Text(), server_default="", nullable=False),
        sa.Column("role", sa.Text(), nullable=False),
        sa.Column("mot_de_passe", sa.Text(), nullable=False),
        sa.Column("actif", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        _created(),
        sa.CheckConstraint(
            "email = lower(email) AND position('@' IN email) > 1",
            name=op.f("ck_utilisateurs_email_normalise"),
        ),
        sa.ForeignKeyConstraint(["role"], ["app.roles.code"], name=op.f("fk_utilisateurs_role")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_utilisateurs")),
        sa.UniqueConstraint("email", name=op.f("uq_utilisateurs_email")),
        schema="app",
    )
    op.create_table(
        "sessions",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("utilisateur_id", sa.BigInteger(), nullable=False),
        sa.Column("csrf", sa.Text(), nullable=False),
        _created(),
        sa.Column("expire_le", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["utilisateur_id"],
            ["app.utilisateurs.id"],
            name=op.f("fk_sessions_utilisateur_id"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_sessions")),
        schema="app",
    )
    op.create_index("ix_sessions_expire_le", "sessions", ["expire_le"], schema="app")
    op.create_index("ix_sessions_utilisateur_id", "sessions", ["utilisateur_id"], schema="app")
    op.create_table(
        "tentatives_connexion",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("email", sa.Text(), nullable=False),
        sa.Column("ip", sa.Text(), server_default="", nullable=False),
        sa.Column("succes", sa.Boolean(), nullable=False),
        _created(),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_tentatives_connexion")),
        schema="app",
    )
    op.create_index(
        "ix_tentatives_connexion_email_cree_le", "tentatives_connexion", ["email", "cree_le"], schema="app"
    )
    op.create_index(
        "ix_tentatives_connexion_ip_cree_le", "tentatives_connexion", ["ip", "cree_le"], schema="app"
    )
    op.create_table(
        "journal_questions",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("request_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("utilisateur", sa.Text(), nullable=False),
        sa.Column("question", sa.Text(), nullable=False),
        sa.Column("statut", sa.Text(), nullable=False),
        sa.Column("erreur", sa.Text(), nullable=True),
        sa.Column("strategie", sa.Text(), nullable=True),
        sa.Column("empreinte", sa.Text(), nullable=True),
        sa.Column("modele", sa.Text(), nullable=True),
        sa.Column("sql", sa.Text(), nullable=True),
        sa.Column("confiance", sa.Double(), nullable=True),
        sa.Column("niveau_confiance", sa.Text(), nullable=True),
        sa.Column("latence_ms", sa.Integer(), server_default="0", nullable=False),
        sa.Column("tokens_in", sa.Integer(), server_default="0", nullable=False),
        sa.Column("tokens_out", sa.Integer(), server_default="0", nullable=False),
        sa.Column("cout_usd", sa.Numeric(12, 6), server_default="0", nullable=False),
        _created(),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_journal_questions")),
        sa.UniqueConstraint("request_id", name=op.f("uq_journal_questions_request_id")),
        schema="app",
    )
    op.create_index(
        "ix_journal_questions_utilisateur_cree_le",
        "journal_questions",
        ["utilisateur", "cree_le"],
        schema="app",
    )
    op.create_index("ix_journal_questions_cree_le", "journal_questions", ["cree_le"], schema="app")
    op.create_table(
        "retours",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("request_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("note", sa.SmallInteger(), nullable=False),
        sa.Column("commentaire", sa.Text(), server_default="", nullable=False),
        sa.Column("traite", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        _created(),
        sa.CheckConstraint("note IN (-1, 1)", name=op.f("ck_retours_note")),
        sa.CheckConstraint("length(commentaire) <= 1000", name=op.f("ck_retours_commentaire_court")),
        sa.ForeignKeyConstraint(
            ["request_id"],
            ["app.journal_questions.request_id"],
            name=op.f("fk_retours_request_id"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_retours")),
        sa.UniqueConstraint("request_id", name=op.f("uq_retours_request_id")),
        schema="app",
    )

    # --- Rôles de connexion --------------------------------------------------------
    for role, (schemas, connections, settings) in GRANTS.items():
        _create_role(role, connections, settings)
        for schema in schemas:
            _grant_schema(role, schema)
        _database(f"GRANT CONNECT ON DATABASE %I TO {role}")
    # Les rôles de l'application sont une liste fixe, gérée par les migrations.
    op.execute("REVOKE INSERT, UPDATE, DELETE ON app.roles FROM app_rw")


def _create_role(role: str, connections: int, settings: tuple[str, ...]) -> None:
    op.execute(
        f"""
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = '{role}') THEN
                CREATE ROLE {role} NOLOGIN {ATTRIBUTES} CONNECTION LIMIT {connections};
            END IF;
        END
        $$
        """
    )
    op.execute(f"ALTER ROLE {role} {ATTRIBUTES} CONNECTION LIMIT {connections}")
    for setting in (*settings, *COMMON_SETTINGS):
        op.execute(f"ALTER ROLE {role} SET {setting}")


def _grant_schema(role: str, schema: str) -> None:
    op.execute(f"GRANT USAGE ON SCHEMA {schema} TO {role}")
    op.execute(f"GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA {schema} TO {role}")
    op.execute(f"GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA {schema} TO {role}")
    op.execute(
        f"ALTER DEFAULT PRIVILEGES IN SCHEMA {schema} GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO {role}"
    )
    op.execute(f"ALTER DEFAULT PRIVILEGES IN SCHEMA {schema} GRANT USAGE, SELECT ON SEQUENCES TO {role}")


def _revoke_schema(role: str, schema: str) -> None:
    op.execute(f"ALTER DEFAULT PRIVILEGES IN SCHEMA {schema} REVOKE ALL ON TABLES FROM {role}")
    op.execute(f"ALTER DEFAULT PRIVILEGES IN SCHEMA {schema} REVOKE ALL ON SEQUENCES FROM {role}")
    op.execute(f"REVOKE ALL ON ALL TABLES IN SCHEMA {schema} FROM {role}")
    op.execute(f"REVOKE ALL ON ALL SEQUENCES IN SCHEMA {schema} FROM {role}")
    op.execute(f"REVOKE ALL ON SCHEMA {schema} FROM {role}")


def _database(statement: str) -> None:
    """Instruction sur la base courante, dont le nom n'est connu qu'à l'exécution."""
    op.execute(
        f"""
        DO $$
        BEGIN
            EXECUTE format('{statement}', current_database());
        END
        $$
        """
    )


def downgrade() -> None:
    for role, (schemas, _, _) in GRANTS.items():
        _database(f"REVOKE CONNECT ON DATABASE %I FROM {role}")
        for schema in schemas:
            _revoke_schema(role, schema)
    # Sans CASCADE : échoue plutôt que d'emporter des colonnes `vector` créées hors de app.
    op.execute("DROP EXTENSION IF EXISTS vector")
    op.execute("DROP SCHEMA app CASCADE")
