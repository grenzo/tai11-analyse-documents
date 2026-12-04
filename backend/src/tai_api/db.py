"""Schéma `app` (SQLAlchemy Core) : comptes, sessions, journal des questions, retours.

Le schéma appartient au backend ; ses tables sont créées par la migration
`0005_schema_app` de la chaîne Alembic commune (`tai-ingest --migrer-seulement`), et un test
d'intégration vérifie que ce modèle et la base concordent. Rôle de connexion de
l'API : `app_rw`, lecture-écriture sur `app` seulement (ADR 0007).
"""

from __future__ import annotations

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Double,
    Engine,
    ForeignKey,
    Identity,
    Index,
    Integer,
    MetaData,
    Numeric,
    SmallInteger,
    Table,
    Text,
    create_engine,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID

SCHEMA = "app"
NAMING = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_N_name)s",
    "pk": "pk_%(table_name)s",
}
metadata = MetaData(schema=SCHEMA, naming_convention=NAMING)

ROLES = (("admin", "Administrateur"), ("editeur", "Éditeur"), ("lecteur", "Lecteur"))


def _now() -> Column[object]:
    return Column("cree_le", DateTime(timezone=True), nullable=False, server_default=func.now())


roles = Table(
    "roles",
    metadata,
    Column("code", Text, primary_key=True),
    Column("libelle", Text, nullable=False),
)

utilisateurs = Table(
    "utilisateurs",
    metadata,
    Column("id", BigInteger, Identity(always=True), primary_key=True),
    Column("email", Text, nullable=False, unique=True),
    Column("nom", Text, nullable=False, server_default=""),
    Column("role", Text, ForeignKey("app.roles.code"), nullable=False),
    Column("mot_de_passe", Text, nullable=False),  # empreinte argon2id, jamais le mot de passe
    Column("actif", Boolean, nullable=False, server_default=text("true")),
    _now(),
    CheckConstraint("email = lower(email) AND position('@' IN email) > 1", name="email_normalise"),
)

sessions = Table(
    "sessions",
    metadata,
    Column("id", Text, primary_key=True),  # SHA-256 du jeton du cookie : le jeton n'est pas stocké
    Column(
        "utilisateur_id", BigInteger, ForeignKey("app.utilisateurs.id", ondelete="CASCADE"), nullable=False
    ),
    Column("csrf", Text, nullable=False),
    _now(),
    Column("expire_le", DateTime(timezone=True), nullable=False),
    Index("ix_sessions_expire_le", "expire_le"),
    Index("ix_sessions_utilisateur_id", "utilisateur_id"),
)

tentatives_connexion = Table(
    "tentatives_connexion",
    metadata,
    Column("id", BigInteger, Identity(always=True), primary_key=True),
    Column("email", Text, nullable=False),
    Column("ip", Text, nullable=False, server_default=""),
    Column("succes", Boolean, nullable=False),
    _now(),
    Index("ix_tentatives_connexion_email_cree_le", "email", "cree_le"),
    Index("ix_tentatives_connexion_ip_cree_le", "ip", "cree_le"),
)

journal_questions = Table(
    "journal_questions",
    metadata,
    Column("id", BigInteger, Identity(always=True), primary_key=True),
    Column("request_id", UUID(as_uuid=True), nullable=False, unique=True),
    Column("utilisateur", Text, nullable=False),  # pseudonyme HMAC (F42), non réversible sans le secret
    Column("question", Text, nullable=False),
    Column("statut", Text, nullable=False),  # statut de la réponse, ou `erreur`
    Column("erreur", Text, nullable=True),  # code problem+json quand le moteur a échoué
    Column("strategie", Text, nullable=True),
    Column("empreinte", Text, nullable=True),
    Column("modele", Text, nullable=True),
    Column("sql", Text, nullable=True),
    Column("confiance", Double, nullable=True),
    Column("niveau_confiance", Text, nullable=True),
    Column("latence_ms", Integer, nullable=False, server_default="0"),
    Column("tokens_in", Integer, nullable=False, server_default="0"),
    Column("tokens_out", Integer, nullable=False, server_default="0"),
    Column("cout_usd", Numeric(12, 6), nullable=False, server_default="0"),
    _now(),
    Index("ix_journal_questions_utilisateur_cree_le", "utilisateur", "cree_le"),
    Index("ix_journal_questions_cree_le", "cree_le"),
)

retours = Table(
    "retours",
    metadata,
    Column("id", BigInteger, Identity(always=True), primary_key=True),
    Column(
        "request_id",
        UUID(as_uuid=True),
        ForeignKey("app.journal_questions.request_id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    ),
    Column("note", SmallInteger, nullable=False),
    Column("commentaire", Text, nullable=False, server_default=""),
    Column("traite", Boolean, nullable=False, server_default=text("false")),
    _now(),
    CheckConstraint("note IN (-1, 1)", name="note"),
    CheckConstraint("length(commentaire) <= 1000", name="commentaire_court"),
)


def make_engine(url: str) -> Engine:
    """Moteur SQLAlchemy de l'API (pilote psycopg 3), depuis TAI_DATABASE_URL."""
    for prefix in ("postgresql://", "postgres://"):
        if url.startswith(prefix):
            url = "postgresql+psycopg://" + url.removeprefix(prefix)
    # hide_parameters : les traces d'erreur ne recopient ni empreintes, ni jetons, ni questions.
    # Réserve de 10 connexions au plus : processus uvicorn × 10 ≤ 20 (limite du rôle app_rw).
    return create_engine(url, pool_pre_ping=True, pool_size=5, max_overflow=5, hide_parameters=True)
