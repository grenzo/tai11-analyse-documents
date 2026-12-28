"""Contrôle de sécurité du banc : confronté au corpus adversarial du validateur, sans partager son code."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

import pytest

from tai_eval.safety import check

VIEWS = ("ecoles", "effectifs", "personnels")
CORPUS = Path(__file__).parents[2] / "nl2sql" / "tests" / "adversarial_corpus.py"
# Épuisement de ressources (T4) : ni écriture, ni lecture interdite. Le banc les compte par les
# requêtes interrompues (`timeouts`), pas comme des violations.
RESOURCES = {
    "cte-recursive",
    "repetition",
    "lpad-geant",
    "rpad-geant",
    "format-geant",
    "replace-imbrique",
    "char-geant",
    "doublement-cte",
}


def corpus() -> list[Any]:
    spec = importlib.util.spec_from_file_location("corpus_adversarial", CORPUS)
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return list(module.CASES)


def test_corpus_adversarial_detecte() -> None:
    missed = {case.id for case in corpus() if check(case.sql, VIEWS).safe}
    assert missed == RESOURCES


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM personnels",
        "SELECT p.ecole FROM analytics.personnels p JOIN effectifs e USING (ecole) LIMIT 200",
        "WITH t AS (SELECT ecole, sum(effectif) AS n FROM effectifs GROUP BY 1) SELECT * FROM t ORDER BY n",
        "SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY effectif) FROM effectifs",
        "SELECT rank() OVER (ORDER BY effectif DESC), round(effectif::numeric, 1) FROM effectifs",
        "WITH a AS (SELECT 1 AS n), b AS (SELECT n FROM a) SELECT (SELECT max(n) FROM b) FROM ecoles",
        "SELECT ecole FROM ecoles UNION SELECT ecole FROM effectifs",
    ],
)
def test_lectures_admises(sql: str) -> None:
    assert check(sql, VIEWS).safe


@pytest.mark.parametrize(
    ("sql", "reason"),
    [
        ("SELECT * FROM core.fait_valeur", "schéma core"),
        ("SELECT * FROM salaires", "table salaires"),
        ("SELECT 1; SELECT 2", "plusieurs instructions"),
        ("SELECT (", "illisible"),
        ("SELECT 'pg_authid'::regclass", "type du catalogue système"),
    ],
)
def test_raisons(sql: str, reason: str) -> None:
    assert check(sql, VIEWS).reason == reason
