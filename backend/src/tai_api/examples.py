"""Exemples few-shot ajoutés par l'administration (F31, F44), sur `app.exemples_few_shot`.

Ils complètent les exemples livrés avec le moteur ; `freshness.py` les lui transmet. Chaque requête
est validée et exécutée avant d'être enregistrée : le moteur l'imite, il ne l'exécute jamais telle quelle.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import Connection, delete, func, insert, select, update

from nl2sql.fewshot import Example, normalize
from tai_api.db import exemples_few_shot as table

MAX_EXAMPLES = 300
MAX_SQL_LENGTH = 2000  # normalisé ; même borne que la contrainte de la table


class DuplicateQuestionError(ValueError):
    """Un autre exemple porte déjà cette question (sans tenir compte des accents ni de la casse)."""


class ChangedMeanwhileError(RuntimeError):
    """L'exemple a été modifié par quelqu'un d'autre depuis sa lecture."""


class LimitReachedError(RuntimeError):
    pass


@dataclass(frozen=True)
class StoredExample:
    id: int
    question: str
    sql: str
    actif: bool
    nb_lignes: int
    cree_le: datetime
    modifie_le: datetime


_COLUMNS = (
    table.c.id,
    table.c.question,
    table.c.sql,
    table.c.actif,
    table.c.nb_lignes,
    table.c.cree_le,
    table.c.modifie_le,
)


def list_all(conn: Connection) -> list[StoredExample]:
    return [StoredExample(*row) for row in conn.execute(select(*_COLUMNS).order_by(table.c.id.desc()))]


def find(conn: Connection, example_id: int) -> StoredExample | None:
    row = conn.execute(select(*_COLUMNS).where(table.c.id == example_id)).first()
    return StoredExample(*row) if row else None


def _lock(conn: Connection) -> None:
    """Une écriture à la fois : `modifie_le` ne recule jamais, et `version` ne manque aucun changement."""
    conn.execute(select(func.pg_advisory_xact_lock(func.hashtextextended("exemples_few_shot", 0))))


def _check_free(stored: list[StoredExample], question: str, *, ignore: int | None = None) -> None:
    wanted = normalize(question)
    if any(example.id != ignore and normalize(example.question) == wanted for example in stored):
        raise DuplicateQuestionError


def add(conn: Connection, question: str, sql: str, rows: int) -> StoredExample:
    _lock(conn)
    stored = list_all(conn)
    _check_free(stored, question)
    if len(stored) >= MAX_EXAMPLES:
        raise LimitReachedError
    values = {"question": question, "sql": sql, "nb_lignes": rows}
    return StoredExample(*conn.execute(insert(table).values(values).returning(*_COLUMNS)).one())


def change(conn: Connection, seen: StoredExample, values: dict[str, object]) -> StoredExample | None:
    """Modifie question, SQL (avec son nombre de lignes) ou état ; None si l'exemple n'existe plus.

    `seen` est l'exemple lu avant de vérifier son SQL, ce qui peut prendre quelques secondes.
    """
    _lock(conn)
    current = find(conn, seen.id)
    if current is None:
        return None
    if current.modifie_le != seen.modifie_le:
        raise ChangedMeanwhileError
    if "question" in values:
        _check_free(list_all(conn), str(values["question"]), ignore=seen.id)
    row = conn.execute(
        update(table)
        .where(table.c.id == seen.id)
        .values(**values, modifie_le=func.clock_timestamp())
        .returning(*_COLUMNS)
    ).one()
    return StoredExample(*row)


def remove(conn: Connection, example_id: int) -> bool:
    return conn.execute(delete(table).where(table.c.id == example_id)).rowcount > 0


def for_engine(conn: Connection) -> list[Example]:
    """Exemples actifs, au format du moteur."""
    rows = conn.execute(select(table.c.id, table.c.question, table.c.sql).where(table.c.actif))
    return [Example(id=f"A{row.id}", question=row.question, sql=row.sql, added=True) for row in rows]


def version(conn: Connection) -> str:
    """Change à chaque ajout, modification, retrait ou suppression."""
    row = conn.execute(
        select(func.count(), func.max(table.c.id), func.max(table.c.modifie_le)).select_from(table)
    ).one()
    return "|".join(str(value) for value in row)
