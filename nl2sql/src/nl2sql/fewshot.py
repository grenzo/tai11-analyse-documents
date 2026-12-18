"""Exemples few-shot validés, choisis par proximité lexicale avec la question (S2 et suivantes).

Le magasin part des exemples livrés avec le paquet (`examples/seed.jsonl`, chacun vérifié
par le validateur et exécuté sur la base), complétés par un fichier JSONL désigné par
NL2SQL_EXAMPLES et par ceux que l'administration ajoute dans l'interface (F31, F44) : l'API les
lit dans `app.exemples_few_shot` et les transmet au moteur (`Engine.refreshed`).

Règle du banc (protocole §2.5) : aucun exemple ne doit recouvrir les questions évaluées.
`select` écarte la question posée elle-même et toute question passée dans `exclude` ;
`overlapping` fait le contrôle automatique du protocole (cosinus < 0,9 et SQL différent).
"""

from __future__ import annotations

import hashlib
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
OVERLAP_THRESHOLD = 0.9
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
    added: bool = False  # ajouté par l'administration, et non livré avec le moteur


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    return " ".join("".join(c for c in decomposed if not unicodedata.combining(c)).split())


def _canonical_sql(sql: str) -> str:
    return " ".join(sql.casefold().replace(";", " ").split())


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

    def __init__(self, examples: Sequence[Example], *, shipped: Sequence[Example] | None = None) -> None:
        self.examples = tuple(examples)
        self.shipped = self.examples if shipped is None else tuple(shipped)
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

    def with_added(self, added: Iterable[Example]) -> ExampleStore:
        """Les exemples livrés et ceux de l'administration, à la place des ajouts précédents. Pour une
        même question, l'exemple ajouté remplace l'exemple livré, qui revient quand on le retire."""
        added = list(added)
        replaced = {normalize(example.question) for example in added}
        kept = [example for example in self.shipped if normalize(example.question) not in replaced]
        return ExampleStore([*kept, *added], shipped=self.shipped)

    def _weights(self, vector: Counter[str]) -> dict[str, float]:
        return {term: count * self._idf.get(term, 1.0) for term, count in vector.items()}

    def similarities(self, question: str) -> list[float]:
        """Cosinus TF-IDF entre la question et chaque exemple, dans l'ordre des exemples."""
        query = self._weights(Counter(_terms(question)))
        query_norm = math.sqrt(sum(value * value for value in query.values())) or 1.0
        scores = []
        for vector in self._vectors:
            weights = self._weights(vector)
            norm = math.sqrt(sum(value * value for value in weights.values())) or 1.0
            dot = sum(value * weights.get(term, 0.0) for term, value in query.items())
            scores.append(dot / (norm * query_norm))
        return scores

    def select(self, question: str, k: int, *, exclude: Iterable[str] = ()) -> list[Example]:
        """Un exemple livré de même question est écarté (il donnerait la réponse au banc) ; un exemple
        ajouté ne l'est pas : il corrige justement cette question (UC7)."""
        if k <= 0:
            return []
        banned, asked = {normalize(text) for text in exclude}, normalize(question)
        scored = [
            (-score, example.id, example)
            for example, score in zip(self.examples, self.similarities(question), strict=True)
            if (text := normalize(example.question)) not in banned and (example.added or text != asked)
        ]
        scored.sort(key=lambda item: (item[0], item[1]))
        return [example for _, _, example in scored[:k]]

    def overlapping(
        self, items: Iterable[tuple[str, str]], *, threshold: float = OVERLAP_THRESHOLD
    ) -> list[tuple[str, str]]:
        """Couples (exemple, question) qui se recoupent : cosinus ≥ seuil ou même SQL (protocole §2.5).

        Le banc l'appelle avec les questions de test avant toute mesure, et refuse de mesurer
        si la liste n'est pas vide.
        """
        found = []
        for question, sql in items:
            same_sql = _canonical_sql(sql)
            for example, score in zip(self.examples, self.similarities(question), strict=True):
                if score >= threshold or _canonical_sql(example.sql) == same_sql:
                    found.append((example.id, question))
        return found

    @property
    def fingerprint(self) -> str:
        """Empreinte des exemples (identifiants, questions, SQL), pour l'empreinte de configuration."""
        text = json.dumps([[e.id, e.question, e.sql] for e in self.examples], ensure_ascii=False)
        return hashlib.sha256(text.encode("utf-8")).hexdigest()
