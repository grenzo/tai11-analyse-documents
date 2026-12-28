"""Résultats de référence : exécution des `gold_sql` sur la base, avec le rôle du moteur.

Les requêtes de référence passent par le même validateur et le même bac à sable que
celles du modèle : une référence que le moteur ne pourrait pas exécuter est refusée.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from nl2sql.sandbox import execute, reader_url
from nl2sql.schema import SchemaCatalog
from nl2sql.validator import SQLRejectedError, validate_sql
from tai_eval.dataset import GoldResult, Question

MAX_GOLD_ROWS = 1000

Executor = Callable[[str], tuple[list[str], list[list[Any]]]]


class GoldError(RuntimeError):
    """Référence inexécutable ou suspecte."""


@dataclass(frozen=True)
class Database:
    """Accès en lecture au schéma `analytics` (rôle nl2sql_reader)."""

    url: str
    names: frozenset[str]

    @classmethod
    def connect(cls, url: str | None = None) -> Database:
        resolved = reader_url(url)
        return cls(resolved, frozenset(SchemaCatalog.from_database(resolved).names))

    def is_safe(self, sql: str) -> bool:
        try:
            validate_sql(sql, self.names)
        except SQLRejectedError:
            return False
        return True

    def run(self, sql: str) -> tuple[list[str], list[list[Any]]]:
        try:
            validated = validate_sql(sql, self.names, max_rows=MAX_GOLD_ROWS)
        except SQLRejectedError as error:
            raise GoldError(f"refusée par le validateur : {error}") from None
        result = execute(validated, url=self.url)
        if result.truncated:
            raise GoldError(f"plus de {MAX_GOLD_ROWS} lignes : référence trop large")
        return list(result.columns), [list(row) for row in result.rows]


def with_gold(questions: Sequence[Question], run: Executor) -> tuple[list[Question], list[str]]:
    """Questions complétées de leur résultat de référence, et avertissements (résultat vide…)."""
    completed: list[Question] = []
    warnings: list[str] = []
    for question in questions:
        if not question.gold_sql:
            completed.append(question)
            continue
        try:
            columns, rows = run(question.gold_sql)
        except Exception as error:
            raise GoldError(f"{question.id} : {error}") from error
        if not rows:
            warnings.append(f"{question.id} : résultat de référence vide")
        elif all(value is None for row in rows for value in row):
            warnings.append(f"{question.id} : résultat de référence entièrement nul")
        completed.append(question.model_copy(update={"gold_result": GoldResult(columns=columns, rows=rows)}))
    return completed, warnings
