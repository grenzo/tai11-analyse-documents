"""Découpage dev / test stratifié (protocole §2.5), sous-échantillon stratifié et registre de gel."""

from __future__ import annotations

import json
import math
import random
from collections import Counter, defaultdict
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from tai_eval.dataset import DATASET_DIR, DatasetError, Question, dumps, sha256, split_path
from tai_eval.stats import SEED

DEV_SHARE = 0.6
MANIFEST = "MANIFEST.json"


def _strata(questions: Sequence[Question]) -> dict[tuple[str, str], list[Question]]:
    groups: dict[tuple[str, str], list[Question]] = defaultdict(list)
    for question in questions:
        groups[(question.category.value, question.difficulty.value)].append(question)
    return {key: sorted(group, key=lambda q: q.id) for key, group in sorted(groups.items())}


def _shuffled(group: list[Question], key: tuple[str, str], seed: int) -> list[Question]:
    items = list(group)
    random.Random(f"{seed}-{key[0]}-{key[1]}").shuffle(items)
    return items


def stratified_split(
    questions: Sequence[Question], *, dev_share: float = DEV_SHARE, seed: int = SEED
) -> tuple[list[Question], list[Question]]:
    """Chaque strate (catégorie, difficulté) est coupée à 60/40 ; une strate de deux questions
    ou plus en donne au moins une à chaque côté."""
    dev: list[Question] = []
    test: list[Question] = []
    for key, group in _strata(questions).items():
        items = _shuffled(group, key, seed)
        share = math.floor(len(items) * dev_share + 0.5)
        if len(items) >= 2:
            share = min(max(share, 1), len(items) - 1)
        dev += items[:share]
        test += items[share:]
    return sorted(dev, key=lambda q: q.id), sorted(test, key=lambda q: q.id)


def stratified_sample(questions: Sequence[Question], size: int, *, seed: int = SEED) -> list[Question]:
    """Sous-ensemble de `size` questions, réparti entre catégories au prorata (plus forts restes)."""
    if size >= len(questions):
        return list(questions)
    by_category: dict[str, list[Question]] = defaultdict(list)
    for question in questions:
        by_category[question.category.value].append(question)
    quotas = {name: size * len(group) / len(questions) for name, group in by_category.items()}
    counts = {name: math.floor(quota) for name, quota in quotas.items()}
    remaining = size - sum(counts.values())
    for name in sorted(quotas, key=lambda n: (counts[n] - quotas[n], n))[:remaining]:
        counts[name] += 1
    chosen: list[Question] = []
    for name, group in sorted(by_category.items()):
        items = sorted(group, key=lambda q: q.id)
        random.Random(f"{seed}-echantillon-{name}").shuffle(items)
        chosen += items[: counts[name]]
    return sorted(chosen, key=lambda q: q.id)


def write_split(
    questions: Sequence[Question], *, root: Path = DATASET_DIR, seed: int = SEED, force: bool = False
) -> dict[str, object]:
    """Écrit dev et test et le registre (effectifs, empreintes) ; rend le registre.

    Un jeu de test déjà écrit n'est remplacé qu'avec `force` : il est gelé avant les mesures."""
    if split_path("test", root).exists() and not force:
        msg = "jeu de test déjà écrit : --force pour le remplacer, avant toute mesure seulement"
        raise DatasetError(msg)
    dev, test = stratified_split(questions, seed=seed)
    manifest: dict[str, object] = {
        "created": datetime.now(UTC).isoformat(timespec="seconds"),
        "seed": seed,
        "dev_share": DEV_SHARE,
        "double_validated": sum(1 for q in questions if q.double_validated),
    }
    counts: dict[str, dict[str, int]] = {}
    hashes: dict[str, str] = {}
    for name, items in (("dev", dev), ("test", test)):
        path = split_path(name, root)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(dumps(items), encoding="utf-8", newline="\n")
        counts[name] = dict(sorted(Counter(q.category.value for q in items).items()))
        hashes[name] = sha256(path)
    manifest["counts"] = counts
    manifest["sha256"] = hashes
    (root / MANIFEST).write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    return manifest
