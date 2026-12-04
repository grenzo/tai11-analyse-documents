"""Rôle `nl2sql_reader` : exécution en bac à sable du SQL produit par le LLM.

Révision : 0003
Précédente : 0002

SPEC F17, NF7 ; menaces T3 à T5 du modèle de menace. Seconde ligne de défense
après le validateur (`nl2sql/validator.py`) : elle doit tenir même si celui-ci
est contourné.

- Rôle de connexion dédié, et non un `SET ROLE` depuis le compte applicatif :
  un `RESET ROLE` glissé dans une requête rendrait les droits du propriétaire.
- Droits : USAGE sur `analytics` et SELECT sur ses vues, rien d'autre (aucun
  droit sur `raw`, `core`, `public`, ni sur les futures tables de `app`).
- Paramètres attachés au rôle, appliqués à chaque connexion : transactions en
  lecture seule, délai de 5 s par requête, `search_path` réduit à `analytics`,
  mémoire de tri bornée ; au plus 10 connexions simultanées. Un rôle ordinaire
  peut lever ses propres réglages (`SET TRANSACTION READ WRITE`, `ALTER ROLE` sur
  lui-même) : ils ne sont qu'un filet, le bac à sable les réimpose localement.
- Ce que le rôle pourrait écrire malgré l'absence de droits, une fois en
  lecture-écriture, est retiré à PUBLIC sur cette base : tables temporaires et
  objets volumineux (`lo_*`). La connexion à la base est réservée aux rôles nommés.

Les rôles sont communs à tout le serveur (bases de développement et de test) :
la création est idempotente, et le retour arrière retire les droits sur cette
base sans supprimer le rôle. Aucun secret ici : le rôle est créé sans droit de
connexion ; `configure_reader_role` (ingestion/db.py) lui donne son mot de passe
à chaque migration, depuis `NL2SQL_READER_PASSWORD`.
"""

from __future__ import annotations

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

ROLE = "nl2sql_reader"
ATTRIBUTES = "NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS CONNECTION LIMIT 10"
# Fonctions de pg_catalog exécutables par PUBLIC qui créent ou modifient des objets
# volumineux, persistants (lo_import et lo_export sont déjà réservés aux superutilisateurs).
LARGE_OBJECT_WRITERS = (
    "lo_create(oid)", "lo_creat(integer)", "lo_from_bytea(oid, bytea)", "lo_put(oid, bigint, bytea)",
    "lowrite(integer, bytea)", "lo_open(oid, integer)", "lo_unlink(oid)", "lo_truncate(integer, integer)",
    "lo_truncate64(integer, bigint)",
    # Un rôle peut interrompre ses propres sessions : celles des autres utilisateurs du moteur.
    "pg_terminate_backend(integer, bigint)", "pg_cancel_backend(integer)",
)  # fmt: skip


def upgrade() -> None:
    op.execute(
        f"""
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = '{ROLE}') THEN
                CREATE ROLE {ROLE} NOLOGIN {ATTRIBUTES};
            END IF;
        END
        $$
        """
    )
    # Réimposés même si le rôle existait déjà (rôle commun à tout le serveur).
    op.execute(f"ALTER ROLE {ROLE} {ATTRIBUTES}")
    for setting in (
        "default_transaction_read_only = on",
        "statement_timeout = '5s'",
        "idle_in_transaction_session_timeout = '10s'",
        "lock_timeout = '1s'",
        "search_path = analytics",
        "work_mem = '16MB'",
        "temp_file_limit = '64MB'",
    ):
        op.execute(f"ALTER ROLE {ROLE} SET {setting}")
    # `public` reste visible via PUBLIC, mais n'y contient aucune table lisible
    # (alembic_version n'est lisible que par son propriétaire) : test d'intégration.
    op.execute(f"GRANT USAGE ON SCHEMA analytics TO {ROLE}")
    op.execute(f"GRANT SELECT ON ALL TABLES IN SCHEMA analytics TO {ROLE}")
    # Une vue ajoutée plus tard à analytics par le même propriétaire sera lisible d'office.
    op.execute(f"ALTER DEFAULT PRIVILEGES IN SCHEMA analytics GRANT SELECT ON TABLES TO {ROLE}")
    op.execute(
        f"""
        DO $$
        BEGIN
            EXECUTE format('REVOKE CONNECT, TEMPORARY ON DATABASE %I FROM PUBLIC', current_database());
            EXECUTE format('GRANT CONNECT ON DATABASE %I TO {ROLE}', current_database());
        END
        $$
        """
    )
    for function in LARGE_OBJECT_WRITERS:
        op.execute(f"REVOKE EXECUTE ON FUNCTION pg_catalog.{function} FROM PUBLIC")


def downgrade() -> None:
    for function in LARGE_OBJECT_WRITERS:
        op.execute(f"GRANT EXECUTE ON FUNCTION pg_catalog.{function} TO PUBLIC")
    op.execute(
        f"""
        DO $$
        BEGIN
            EXECUTE format('REVOKE CONNECT ON DATABASE %I FROM {ROLE}', current_database());
            EXECUTE format('GRANT CONNECT, TEMPORARY ON DATABASE %I TO PUBLIC', current_database());
        END
        $$
        """
    )
    op.execute(f"ALTER DEFAULT PRIVILEGES IN SCHEMA analytics REVOKE SELECT ON TABLES FROM {ROLE}")
    op.execute(f"REVOKE ALL ON ALL TABLES IN SCHEMA analytics FROM {ROLE}")
    op.execute(f"REVOKE ALL ON SCHEMA analytics FROM {ROLE}")
