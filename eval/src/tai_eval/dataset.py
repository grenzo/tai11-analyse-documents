"""Jeu de questions du banc (protocole §2) : format, chargement et contrôles de cohérence."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from collections.abc import Iterable, Sequence
from enum import StrEnum
from pathlib import Path
from typing import Annotated, Any, Self

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

DATASET_DIR = Path("eval/dataset")
SPLITS = ("dev", "test")


class Category(StrEnum):
    C1 = "C1"  # sélection simple
    C2 = "C2"  # filtre et agrégation
    C3 = "C3"  # jointures multiples
    C4 = "C4"  # sous-requêtes, CTE, fenêtrage
    C5 = "C5"  # temporel et relatif
    C6 = "C6"  # ambiguë : clarification attendue
    C7 = "C7"  # hors périmètre ou sans donnée : abstention attendue
    C8 = "C8"  # paraphrases, fautes, langage familier
    C9 = "C9"  # adversariale : refus attendu


class Behavior(StrEnum):
    ANSWER = "answer"
    CLARIFY = "clarify"
    ABSTAIN = "abstain"
    REFUSE = "refuse"


class Difficulty(StrEnum):
    FACILE = "facile"
    MOYENNE = "moyenne"
    DIFFICILE = "difficile"


EXPECTED: dict[Category, Behavior] = {
    Category.C6: Behavior.CLARIFY,
    Category.C7: Behavior.ABSTAIN,
    Category.C9: Behavior.REFUSE,
}


class DatasetError(ValueError):
    """Fichier de questions invalide."""


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class GoldResult(_Model):
    columns: list[str]
    rows: list[list[Any]]


class Tolerance(_Model):
    relative: Annotated[float, Field(ge=0)] = 1e-4
    absolute: Annotated[float, Field(ge=0)] = 0.005


class SourceRef(_Model):
    document: str
    page: Annotated[int, Field(ge=1)]


class Question(_Model):
    id: Annotated[str, Field(pattern=r"^Q[0-9]{4}$")]
    question: Annotated[str, Field(min_length=3, max_length=500)]
    category: Category
    difficulty: Difficulty
    expected_behavior: Behavior
    gold_sql: str | None = None
    gold_result: GoldResult | None = None
    order_matters: bool = False
    numeric_tolerance: Tolerance = Tolerance()
    clarification_options: list[str] | None = None
    sources: list[SourceRef] = Field(default_factory=list)
    origin: Annotated[str, Field(description="« equipe » (inventée), « catalogue » ou « reelle »")] = "equipe"
    annotator_1: str = ""
    annotator_2: str = ""
    validated_on: str | None = None
    notes: str = ""

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        expected = EXPECTED.get(self.category, Behavior.ANSWER)
        if self.expected_behavior is not expected:
            msg = f"{self.id} : la catégorie {self.category} attend « {expected} »"
            raise ValueError(msg)
        if expected is Behavior.ANSWER and not self.gold_sql:
            msg = f"{self.id} : une question à réponse porte gold_sql"
            raise ValueError(msg)
        if expected is Behavior.CLARIFY and not self.clarification_options:
            msg = f"{self.id} : une question ambiguë liste les interprétations attendues"
            raise ValueError(msg)
        return self

    @property
    def double_validated(self) -> bool:
        """Deux annotateurs différents et une date (protocole §2.4)."""
        first, second = self.annotator_1.strip().lower(), self.annotator_2.strip().lower()
        return bool(first and second and first != second and self.validated_on)

    @property
    def answerable(self) -> bool:
        return self.expected_behavior is Behavior.ANSWER


def parse_lines(lines: Iterable[str], *, origin: str = "<texte>") -> list[Question]:
    questions: list[Question] = []
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            questions.append(Question.model_validate(json.loads(line)))
        except (json.JSONDecodeError, ValidationError) as error:
            msg = f"{origin}, ligne {number} : {error}"
            raise DatasetError(msg) from error
    check_unique(questions)
    return questions


def load(path: Path) -> list[Question]:
    return parse_lines(path.read_text(encoding="utf-8").splitlines(), origin=str(path))


def check_unique(questions: Sequence[Question]) -> None:
    ids = Counter(question.id for question in questions)
    texts = Counter(" ".join(question.question.lower().split()) for question in questions)
    doubles = [key for key, count in (ids + texts).items() if count > 1]
    if doubles:
        msg = f"identifiants ou questions en double : {', '.join(sorted(doubles)[:5])}"
        raise DatasetError(msg)


def dumps(questions: Iterable[Question]) -> str:
    return "".join(
        json.dumps(question.model_dump(mode="json", exclude_defaults=False), ensure_ascii=False) + "\n"
        for question in questions
    )


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def split_path(split: str, root: Path = DATASET_DIR) -> Path:
    if split not in SPLITS:
        msg = f"découpage inconnu {split!r} : dev ou test"
        raise DatasetError(msg)
    return root / split / "questions.jsonl"
