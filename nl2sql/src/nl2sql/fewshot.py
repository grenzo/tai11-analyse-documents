"""Exemples few-shot validés, choisis par proximité lexicale avec la question (S2 et suivantes).

Le magasin part des exemples livrés avec le paquet (`examples/seed.jsonl`, chacun vérifié
par le validateur et exécuté sur la base), complétés par un fichier JSONL désigné par
NL2SQL_EXAMPLES (plus tard, la table `app.few_shot_examples` : #12).

Règle du banc (protocole §2) : aucun exemple ne doit recouvrir les questions évaluées.
`select` écarte donc la question posée elle-même et toute question passée dans `exclude`.
"""

from __future__ import annotations

import json
import math
import os
import re
import unicodedata
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from importlib import resources
from pathlib import Path

EXAMPLES_ENV = "NL2SQL_EXAMPLES"
_WORD = re.compile(r"[a-z0-9+]+")
# Mots trop fréquents pour départager deux questions.
_STOPWORDS_TEXT = (
    "a au aux avec ce ces combien comment compte dans de des du elle en est et il la le les leur lors "
    "par parmi pas plus pour que quel quelle quelles quels qui sa se selon ses son sont sur un une "
    "entre ont fiche fiches donnees polytech ecole ecoles campagne"
)
_STOPWORDS = frozenset(_STOPWORDS_TEXT.split())


class ExampleError(ValueError):
    """Fichier d'exemples illisible."""


@dataclass(frozen=True)
class Example:
    id: str
    question: str
    sql: str


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    return " ".join("".join(c for c in decomposed if not unicodedata.combining(c)).split())


def _terms(text: str) -> list[str]:
    return [word for word in _WORD.findall(normalize(text)) if len(word) > 1 and word not in _STOPWORDS]


def _parse(lines: Iterable[str], origin: str) -> list[Example]:
    examples = []
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            data = json.loads(line)
            examples.append(Example(str(data["id"]), str(data["question"]), str(data["sql"])))
        except (json.JSONDecodeError, KeyError, TypeError) as error:
            msg = f"{origin}, ligne {number} : exemple invalide ({error})"
            raise ExampleError(msg) from None
    return examples


class ExampleStore:
    """Exemples indexés en TF-IDF ; `select` rend les k plus proches (cosinus), à égalité par identifiant."""

    def __init__(self, examples: Sequence[Example]) -> None:
        self.examples = tuple(examples)
        self._vectors = [Counter(_terms(example.question)) for example in self.examples]
        frequency = Counter(term for vector in self._vectors for term in vector)
        total = len(self.examples)
        self._idf = {term: math.log((1 + total) / (1 + count)) + 1 for term, count in frequency.items()}

    @classmethod
    def load(cls, extra: Path | None = None) -> ExampleStore:
        seed = resources.files("nl2sql").joinpath("examples", "seed.jsonl").read_text(encoding="utf-8")
        examples = _parse(seed.splitlines(), "seed.jsonl")
        path = extra or (Path(value) if (value := os.environ.get(EXAMPLES_ENV)) else None)
        if path is not None:
            examples += _parse(path.read_text(encoding="utf-8").splitlines(), str(path))
        return cls(examples)

    def _weights(self, vector: Counter[str]) -> dict[str, float]:
        return {term: count * self._idf.get(term, 1.0) for term, count in vector.items()}

    def select(self, question: str, k: int, *, exclude: Iterable[str] = ()) -> list[Example]:
        if k <= 0:
            return []
        banned = {normalize(text) for text in exclude} | {normalize(question)}
        query = self._weights(Counter(_terms(question)))
        query_norm = math.sqrt(sum(value * value for value in query.values())) or 1.0
        scored = []
        for example, vector in zip(self.examples, self._vectors, strict=True):
            if normalize(example.question) in banned:
                continue
            weights = self._weights(vector)
            norm = math.sqrt(sum(value * value for value in weights.values())) or 1.0
            dot = sum(value * weights.get(term, 0.0) for term, value in query.items())
            scored.append((-dot / (norm * query_norm), example.id, example))
        scored.sort(key=lambda item: (item[0], item[1]))
        return [example for _, _, example in scored[:k]]
