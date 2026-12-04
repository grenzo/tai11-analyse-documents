"""Commande `nl2sql` : ask, strategies, schema, erreurs."""

from __future__ import annotations

import io
import json
from pathlib import Path

import pytest
from pipeline_fakes import FakeLLM, engine, generation

from nl2sql.cli import main
from nl2sql.engine import LLMUnavailableError
from nl2sql.prompts import Generation, IntentDecision

CATALOG_FILE = Path(__file__).parent / "data" / "catalogue.json"


def run(argv: list[str], **options: object) -> tuple[int, str]:
    out = io.StringIO()
    code = main(argv, out=out, **options)  # type: ignore[arg-type]
    return code, out.getvalue()


def test_ask_affiche_la_reponse_et_la_trace(capsys: pytest.CaptureFixture[str]) -> None:
    llm = FakeLLM({Generation: [generation(assumptions=["Campagne 2026."])]})
    code, text = run(["ask", "Combien ?", "--strategy", "s0", "--trace"], build=lambda: engine(llm))
    assert code == 0
    assert "Statut : answered" in text
    assert "Hypothèse : Campagne 2026." in text
    assert "Source : Fiche CTI — Polytech Marseille — campagne 2026, page 5" in text
    assert "stratégie s0" in text
    assert "generation[0] ok : 100+20 tokens" in capsys.readouterr().err


def test_ask_json_et_modele_impose() -> None:
    llm = FakeLLM({Generation: [generation()]})
    code, text = run(
        ["ask", "Combien ?", "--strategy", "s0", "--json", "--model", "mistral-small"],
        build=lambda: engine(llm),
    )
    assert code == 0
    assert json.loads(text)["status"] == "answered"
    assert llm.calls[0].model_key == "mistral-small"


def test_ask_clarification_et_abstention() -> None:
    clarify = IntentDecision(
        decision="clarify", reason="ambiguous", message="Quel critère ?", options=["A", "B"]
    )
    _, text = run(
        ["ask", "La meilleure ?", "--strategy", "s6"],
        build=lambda: engine(FakeLLM({IntentDecision: [clarify]})),
    )
    assert "Précision demandée : Quel critère ?" in text
    assert "  - B" in text
    llm = FakeLLM({Generation: [generation(None)]})
    _, text = run(["ask", "La météo ?", "--strategy", "s0"], build=lambda: engine(llm))
    assert "Abstention (out_of_scope)" in text


def test_ask_erreur_du_moteur(capsys: pytest.CaptureFixture[str]) -> None:
    def broken():  # type: ignore[no-untyped-def]
        raise LLMUnavailableError("Le modèle de langage ne répond pas.")

    code, _ = run(["ask", "Combien ?"], build=broken)
    assert code == 2
    assert "Erreur : Le modèle de langage ne répond pas." in capsys.readouterr().err


def test_strategies() -> None:
    code, text = run(["strategies"])
    assert code == 0
    assert text.count("\n   étapes : ") == 7
    assert "s6 " in text
    assert "intent" in text


def test_schema_depuis_un_catalogue_enregistre(tmp_path: Path) -> None:
    code, text = run(["schema", "--catalog", str(CATALOG_FILE), "--raw", "--views", "effectifs, personnels"])
    assert code == 0
    assert "CREATE VIEW analytics.personnels" in text
    assert "salaires" not in text
    assert "≈ " in text
    assert text.rstrip().endswith("tokens")
    saved = tmp_path / "copie.json"
    run(["schema", "--catalog", str(CATALOG_FILE), "--save", str(saved)])
    assert json.loads(saved.read_text(encoding="utf-8")) == json.loads(
        CATALOG_FILE.read_text(encoding="utf-8")
    )


def test_schema_sans_base_configuree(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("NL2SQL_DATABASE_URL", raising=False)
    code, _ = run(["schema"])
    assert code == 2
    assert "NL2SQL_DATABASE_URL" in capsys.readouterr().err
