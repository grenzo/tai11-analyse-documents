"""Commande `tai-eval` : préparer le jeu, exécuter les matrices, produire le rapport.

    tai-eval check fichier.jsonl                  # format et effectifs par catégorie
    tai-eval gold fichier.jsonl --write           # résultats de référence (rôle nl2sql_reader)
    tai-eval split fichier.jsonl                  # dev / test stratifiés + registre de gel
    tai-eval run --models groq-gpt-oss-20b --strategies s0,s2,s4,s6 [--sample 60] [--ablations all]
    tai-eval report --runs eval/results/<run_id>
    tai-eval test --models … --strategies …       # jeu de test : métriques agrégées seulement

`run` et `test` lisent NL2SQL_DATABASE_URL et la configuration de `tai_llm` comme le moteur.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys
from collections import Counter
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import get_args

from nl2sql.pipeline import DEADLINE_ENV, REQUEST_STRATEGY_ENV, PipelineEngine
from nl2sql.strategy import Step, StrategyError, load_strategy
from tai_eval import report
from tai_eval.dataset import DatasetError, Question, dumps, load, split_path
from tai_eval.gold import Database, GoldError, with_gold
from tai_eval.runner import (
    REGISTER,
    RESULTS_DIR,
    Configuration,
    InfrastructureError,
    RunMismatchError,
    configurations,
    load_records,
    run_matrix,
)
from tai_eval.split import stratified_sample, write_split
from tai_llm.config import MAX_WAIT_ENV

EXIT_INFRA = 3
RUN_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
STEPS: tuple[Step, ...] = get_args(Step)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tai-eval", description="Banc d'évaluation Text-to-SQL du TAI 11.")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="contrôler un fichier de questions")
    check.add_argument("file", type=Path)
    gold = commands.add_parser("gold", help="calculer les résultats de référence")
    gold.add_argument("file", type=Path)
    gold.add_argument("--write", action="store_true", help="réécrire le fichier avec les résultats")
    split = commands.add_parser("split", help="découper en dev / test (graine 20270127)")
    split.add_argument("file", type=Path)
    split.add_argument("--root", type=Path, default=Path("eval/dataset"))
    split.add_argument("--force", action="store_true", help="remplacer un jeu de test déjà écrit")
    split.add_argument(
        "--sans-double-validation",
        action="store_true",
        help="accepter des questions relues par une seule personne (nombre consigné dans MANIFEST.json)",
    )
    for name, text in (
        ("run", "matrice sur le jeu de dev"),
        ("test", "évaluation unique sur le jeu de test"),
    ):
        sub = commands.add_parser(name, help=text)
        sub.add_argument("--models", required=True, help="clés tai_llm, séparées par des virgules")
        sub.add_argument("--strategies", default="s0,s1,s2,s3,s4,s5,s6")
        sub.add_argument(
            "--ablations", default="", help="étapes retirées à la dernière stratégie, ou « all »"
        )
        sub.add_argument("--repetitions", type=int, default=1)
        if name == "run":  # sur le test, un sous-ensemble révélerait des résultats par question
            sub.add_argument("--sample", type=int, help="sous-ensemble stratifié de N questions")
            sub.add_argument("--only", default="", help="identifiants de questions, séparés par des virgules")
        sub.add_argument("--run-id", help="nom de l'exécution ; un nom existant reprend l'exécution")
        sub.add_argument("--root", type=Path, default=Path("eval/dataset"))
    rep = commands.add_parser("report", help="régénérer le rapport et les figures")
    rep.add_argument("--runs", nargs="+", type=Path, required=True)
    rep.add_argument("--out", type=Path, default=report.REPORT_PATH)
    rep.add_argument("--figures", type=Path, default=report.FIGURES_DIR)
    return parser


def _check(arguments: argparse.Namespace) -> int:
    questions = load(arguments.file)
    counts = Counter(q.category.value for q in questions)
    missing = [q.id for q in questions if q.answerable and q.gold_result is None]
    print(f"{len(questions)} questions : " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    if missing:
        print(f"{len(missing)} sans résultat de référence (tai-eval gold) : {', '.join(missing[:10])}")
    print(f"{sum(1 for q in questions if q.double_validated)} validées par deux personnes.")
    return 0


def _gold(arguments: argparse.Namespace, database: Callable[[], Database]) -> int:
    questions = load(arguments.file)
    completed, warnings = with_gold(questions, database().run)
    for warning in warnings:
        print(f"Avertissement : {warning}")
    if arguments.write:
        arguments.file.write_text(dumps(completed), encoding="utf-8", newline="\n")
    print(f"{sum(1 for q in completed if q.gold_result)} résultats de référence calculés.")
    return 0


def _split(arguments: argparse.Namespace) -> int:
    questions = load(arguments.file)
    if any(q.answerable and q.gold_result is None for q in questions):
        raise DatasetError("calculer d'abord les résultats de référence (tai-eval gold --write)")
    single = sum(1 for q in questions if not q.double_validated)
    if single and not arguments.sans_double_validation:
        msg = f"{single} questions sans double validation (--sans-double-validation pour passer outre)"
        raise DatasetError(msg)
    manifest = write_split(questions, root=arguments.root, force=arguments.force)
    print(f"dev : {manifest['counts']['dev']}")  # type: ignore[index]
    print(f"test : {sum(manifest['counts']['test'].values())} questions")  # type: ignore[index]
    print(f"empreintes : {manifest['sha256']}")
    return 0


def bench_engine() -> PipelineEngine:
    """Moteur du banc : sans échéance, stratégie de la requête suivie (protocole §7), et patient
    devant les limites par minute (l'attente est déduite de la latence mesurée)."""
    env = dict(os.environ)
    env.setdefault(MAX_WAIT_ENV, "300")
    env[DEADLINE_ENV] = "off"
    env[REQUEST_STRATEGY_ENV] = "1"
    return PipelineEngine.from_env(env)


def _select(questions: list[Question], arguments: argparse.Namespace) -> list[Question]:
    if arguments.only:
        wanted = {item.strip() for item in arguments.only.split(",")}
        questions = [q for q in questions if q.id in wanted]
    if arguments.sample:
        questions = stratified_sample(questions, arguments.sample)
    return questions


def _already_tested(results: Path, run_id: str, matrix: Sequence[Configuration]) -> list[str]:
    """Configurations déjà mesurées sur le test dans une autre exécution (évaluation unique)."""
    done: set[str] = set()
    for path in results.glob(f"*/{REGISTER}"):
        if path.parent.name != run_id:
            done |= set(json.loads(path.read_text(encoding="utf-8"))["configurations"])
    return sorted(done & {config.name for config in matrix})


def _matrix(arguments: argparse.Namespace, *, test: bool, build: Callable[[], PipelineEngine]) -> int:
    split = "test" if test else "dev"
    questions = load(split_path(split, arguments.root))
    if not test:
        questions = _select(questions, arguments)
    strategies = [load_strategy(name.strip()) for name in arguments.strategies.split(",") if name.strip()]
    ablations: list[Step] = []
    if arguments.ablations:
        names = (
            STEPS
            if arguments.ablations == "all"
            else tuple(a.strip() for a in arguments.ablations.split(","))
        )
        unknown = [name for name in names if name not in STEPS]
        if unknown:
            raise StrategyError(f"étapes inconnues : {', '.join(unknown)}")
        ablations = [step for step in STEPS if step in names]
    models = [m.strip() for m in arguments.models.split(",") if m.strip()]
    matrix = configurations(models, strategies, ablations=ablations, repetitions=arguments.repetitions)
    run_id = arguments.run_id or f"{split}-{datetime.now(UTC).strftime('%Y%m%d-%H%M%S')}"
    # Résultats du test à côté du jeu : la règle deny qui protège les questions les couvre aussi.
    if not RUN_ID.fullmatch(run_id):  # un chemin (« ../x ») échapperait au dossier protégé
        raise DatasetError(f"--run-id {run_id!r} : lettres, chiffres, tirets et soulignés seulement")
    results = split_path("test", arguments.root).parent / "resultats" if test else RESULTS_DIR
    out_dir = results / run_id
    if test and (already := _already_tested(results, run_id, matrix)):
        print(f"Mesure refusée : déjà évalué sur le jeu de test ({', '.join(already)}).", file=sys.stderr)
        return 2
    engine = build()
    overlap = engine.examples.overlapping((q.question, q.gold_sql or "") for q in questions)
    if overlap and test:
        print(f"Mesure refusée : {len(overlap)} exemples livrés recoupent le jeu de test.", file=sys.stderr)
        return 2
    if overlap:  # dev : les exemples trop proches sont écartés, comme le fait la règle du banc
        engine.exclude_examples = tuple(sorted({example for example, _ in overlap}))
        print(f"{len(engine.exclude_examples)} exemples écartés (trop proches de questions de dev).")
    database = Database.connect()
    quiet = test  # jeu de test : aucune sortie par question
    try:
        for _ in run_matrix(
            engine,
            questions,
            matrix,
            split=split,
            out_dir=out_dir,
            views=database.names,
            arguments={"ablations": ablations, "run": run_id},
            progress=(lambda _line: None) if quiet else print,
            waited=lambda: getattr(getattr(engine, "llm", None), "waited_s", 0.0),
        ):
            pass
    except RunMismatchError as error:
        print(f"Erreur : {error}. Choisir un autre --run-id.", file=sys.stderr)
        return 2
    except InfrastructureError as error:
        print(f"Arrêt : {error}. Relancer avec --run-id {run_id} pour reprendre.", file=sys.stderr)
        return EXIT_INFRA
    print(f"Résultats dans {out_dir}")
    if test:
        configs = report.group(load_records(out_dir))
        for config in configs:
            summary = report.summarize(config)
            print(f"{config.key} : EX souple {summary.ex_soft.percent(1)}, violations {summary.violations}")
    return 0


def _report(arguments: argparse.Namespace) -> int:
    records = []
    for run in arguments.runs:
        records += load_records(run)
    splits = sorted({r["split"] for r in records})
    if len(splits) != 1:
        raise DatasetError(f"un rapport porte sur un seul découpage, trouvés : {splits or 'aucun'}")
    configs = report.group(records)
    prices = report.load_prices(report.PRICES_PATH)
    made = report.figures(configs, arguments.figures, prices)
    text = report.render(
        configs, split=splits[0], runs=[run.as_posix() for run in arguments.runs], prices=prices, figures=made
    )
    arguments.out.parent.mkdir(parents=True, exist_ok=True)
    arguments.out.write_text(text, encoding="utf-8", newline="\n")
    print(f"Rapport : {arguments.out} ; figures : {', '.join(made) or 'aucune'}")
    return 0


def main(
    argv: Sequence[str] | None = None,
    *,
    build: Callable[[], PipelineEngine] = bench_engine,
    database: Callable[[], Database] = Database.connect,
) -> int:
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")  # console Windows : accents
    arguments = _parser().parse_args(argv)
    try:
        if arguments.command == "check":
            return _check(arguments)
        if arguments.command == "gold":
            return _gold(arguments, database)
        if arguments.command == "split":
            return _split(arguments)
        if arguments.command in {"run", "test"}:
            return _matrix(arguments, test=arguments.command == "test", build=build)
        return _report(arguments)
    except (DatasetError, GoldError, StrategyError, report.ReportError, FileNotFoundError) as error:
        print(f"Erreur : {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
