"""Commande `nl2sql` : poser une question au vrai moteur depuis un terminal.

    nl2sql ask "Combien d'enseignants-chercheurs à Polytech Lyon en 2026 ?" --strategy s4
    nl2sql strategies
    nl2sql schema --enriched --views effectifs,personnels

`ask` lit NL2SQL_DATABASE_URL (rôle `nl2sql_reader`) et la configuration du client LLM
(`tai_llm`, clés dans l'environnement). `schema` peut lire un catalogue enregistré
(`--catalog fichier.json`) pour travailler sans base.
"""

from __future__ import annotations

import argparse
import io
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import TextIO

from nl2sql.contract import QuestionRequest, QuestionResponse
from nl2sql.engine import EngineError
from nl2sql.pipeline import PipelineEngine, PipelineRun
from nl2sql.sandbox import reader_url
from nl2sql.schema import SchemaCatalog, estimate_tokens, render
from nl2sql.strategy import StrategyError, load_strategy

MAX_PRINTED_ROWS = 20
STRATEGIES = tuple(f"s{number}" for number in range(7))


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="nl2sql", description="Moteur Text-to-SQL du TAI 11.")
    commands = parser.add_subparsers(dest="command", required=True)
    ask = commands.add_parser("ask", help="poser une question")
    ask.add_argument("question")
    ask.add_argument("--strategy", choices=STRATEGIES, help="stratégie (défaut : production)")
    ask.add_argument("--model", help="clé d'un modèle de la configuration tai_llm")
    ask.add_argument("--json", action="store_true", help="réponse complète au format du contrat")
    ask.add_argument("--trace", action="store_true", help="étapes, tokens et latences sur la sortie d'erreur")
    commands.add_parser("strategies", help="lister les stratégies et leur empreinte")
    schema = commands.add_parser("schema", help="afficher le schéma tel que le voit le modèle")
    schema.add_argument("--raw", action="store_true", help="DDL brut (S0) au lieu du schéma enrichi")
    schema.add_argument("--views", help="vues à garder, séparées par des virgules")
    schema.add_argument("--catalog", type=Path, help="catalogue JSON enregistré (sinon la base)")
    schema.add_argument("--save", type=Path, help="enregistrer le catalogue lu en JSON")
    return parser


def _print_response(response: QuestionResponse, out: TextIO) -> None:
    print(f"Statut : {response.status.value}", file=out)
    print(f"Compris : {response.interpretation}", file=out)
    for assumption in response.assumptions:
        print(f"Hypothèse : {assumption}", file=out)
    if response.clarification is not None:
        print(f"Précision demandée : {response.clarification.question}", file=out)
        for option in response.clarification.options:
            print(f"  - {option}", file=out)
    if response.abstention is not None:
        print(f"Abstention ({response.abstention.reason.value}) : {response.abstention.message}", file=out)
    if response.sql:
        print(f"SQL : {response.sql}", file=out)
    if response.result is not None:
        print(" | ".join(column.name for column in response.result.columns), file=out)
        for row in response.result.rows[:MAX_PRINTED_ROWS]:
            print(" | ".join("" if value is None else str(value) for value in row), file=out)
        if response.result.row_count > MAX_PRINTED_ROWS:
            print(f"… {response.result.row_count - MAX_PRINTED_ROWS} lignes de plus", file=out)
    for source in response.sources:
        print(f"Source : {source.title}, page {source.page}", file=out)
    if response.confidence is not None:
        confidence = response.confidence
        print(f"Confiance : {confidence.level.value} ({confidence.score})", file=out)
    for warning in response.warnings:
        print(f"Avertissement ({warning.code}) : {warning.message}", file=out)
    meta = response.meta
    print(
        f"Modèle {meta.model}, stratégie {meta.strategy} ({meta.strategy_hash}), {meta.tokens_in} + "
        f"{meta.tokens_out} tokens, {meta.cost_usd} $, {meta.latency_ms} ms",
        file=out,
    )


def _print_trace(run: PipelineRun, out: TextIO) -> None:
    for step in run.trace:
        where = f"[{step.candidate}]" if step.candidate is not None else ""
        cached = " (cache)" if step.cached else ""
        sampling = f", t={step.temperature} graine {step.seed}" if step.temperature is not None else ""
        print(
            f"{step.step}{where} {step.outcome} : {step.tokens_in}+{step.tokens_out} tokens, "
            f"{step.latency_ms} ms{sampling}{cached}",
            file=out,
        )


def _ask(arguments: argparse.Namespace, build: Callable[[], PipelineEngine], out: TextIO) -> int:
    engine = build()
    engine.allow_request_strategy = True  # la commande est un outil de diagnostic local (F15)
    request = QuestionRequest(question=arguments.question, strategy=arguments.strategy)
    strategy = engine.strategy_for(request)
    if arguments.model:
        strategy = strategy.with_model(arguments.model)
    run = engine.run(request, strategy=strategy)
    if arguments.trace:
        _print_trace(run, sys.stderr)
    if arguments.json:
        print(run.response.model_dump_json(indent=2), file=out)
    else:
        _print_response(run.response, out)
    return 0


def _strategies(out: TextIO) -> int:
    for name in STRATEGIES:
        strategy = load_strategy(name)
        steps = strategy.steps
        active = [key for key, value in steps.model_dump().items() if value and key != "candidates"]
        active.append(f"candidates={steps.candidates}")
        print(f"{name} {strategy.hash} {strategy.model} : {strategy.description}", file=out)
        print(f"   étapes : {', '.join(active)}", file=out)
    return 0


def _schema(arguments: argparse.Namespace, out: TextIO) -> int:
    catalog = (
        SchemaCatalog.from_file(arguments.catalog)
        if arguments.catalog
        else SchemaCatalog.from_database(reader_url())
    )
    if arguments.save:
        arguments.save.write_text(catalog.to_json(), encoding="utf-8", newline="\n")
    views = [view.strip() for view in arguments.views.split(",")] if arguments.views else None
    text = render(catalog, enriched=not arguments.raw, views=views)
    print(text, file=out)
    print(f"\n≈ {estimate_tokens(text)} tokens", file=out)
    return 0


def main(
    argv: Sequence[str] | None = None,
    *,
    build: Callable[[], PipelineEngine] = PipelineEngine.from_env,
    out: TextIO | None = None,
) -> int:
    if out is None:
        out = sys.stdout
        if isinstance(out, io.TextIOWrapper):
            out.reconfigure(encoding="utf-8")  # console Windows : accents
    arguments = _parser().parse_args(argv)
    try:
        if arguments.command == "ask":
            return _ask(arguments, build, out)
        if arguments.command == "strategies":
            return _strategies(out)
        return _schema(arguments, out)
    except (EngineError, StrategyError, RuntimeError) as error:
        detail = error.detail if isinstance(error, EngineError) else str(error)
        print(f"Erreur : {detail}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
