"""Règles propres au SQL d'un exemple few-shot ajouté par l'administration (F44, ADR 0010).

Un exemple est recopié dans le message système : en plus de la validation ordinaire, son texte ne
doit rien cacher à l'administrateur qui le relit, ni sortir de sa ligne dans le prompt (T1, T2).
"""

from __future__ import annotations

import unicodedata
from functools import lru_cache

from sqlglot import exp

from nl2sql.filters import own_limit
from nl2sql.prompts import neutralized
from nl2sql.validator import DIALECT, SQLRejectedError, parse_query, validate_sql

_HIDDEN = frozenset({"Cc", "Cn", "Co", "Cs", "Zl", "Zp"})


def _check_text(text: str) -> None:
    """Refuse balises et caractères invisibles. Le SQL normalisé tient sur une ligne : un saut de ligne
    vient forcément d'une valeur ou d'un nom entre guillemets."""
    plain = unicodedata.normalize("NFKC", text)
    if neutralized(text) != plain or any(unicodedata.category(char) in _HIDDEN for char in plain):
        raise SQLRejectedError(
            "texte_interdit", "saut de ligne, caractère invisible ou balise dans une valeur ou un nom"
        )


def example_sql(sql: str, *, max_rows: int) -> str:
    """Texte d'une requête déjà validée, tel qu'il sera montré au LLM : normalisé, sans commentaire ni
    limite technique (celle que le validateur ajoute, et que le journal conserve)."""
    tree = parse_query(sql)
    if isinstance(tree, exp.Query) and not own_limit(tree, max_rows):
        tree.set("limit", None)
    text = tree.sql(dialect=DIALECT, comments=False)
    _check_text(text)
    return text


@lru_cache(maxsize=2048)
def outdated(sql: str, views: frozenset[str], columns: frozenset[str]) -> str | None:
    """Pourquoi un exemple enregistré n'est plus utilisable, ou None : une migration peut avoir retiré
    une vue ou une colonne. Mémorisé, car chaque modification fait recharger tous les exemples."""
    try:
        validate_sql(sql, views)
        _check_text(sql)
    except SQLRejectedError as error:
        return error.code
    tree = parse_query(sql)
    known = columns | views
    known |= {alias.alias for alias in tree.find_all(exp.Alias)}
    for alias in tree.find_all(exp.TableAlias):
        known |= {alias.name, *(column.name for column in alias.columns)}
    used = {column.name for column in tree.find_all(exp.Column)} - {"*"}
    return None if used <= known else "colonne_inconnue"
