"""Pipeline S0 à S6 avec un LLM scripté et une base simulée."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from pipeline_fakes import (
    MODEL_ID,
    RESULT_MARSEILLE,
    SENTINEL,
    SQL_MARSEILLE,
    FakeDatabase,
    FakeLLM,
    completion,
    engine,
    generation,
)

import tai_llm
from nl2sql import prompts
from nl2sql.contract import AbstentionReason, QuestionRequest, ResponseStatus
from nl2sql.engine import LLMUnavailableError, QuotaExceededError
from nl2sql.pipeline import Candidate, DatabaseUnavailableError, ModelConfigurationError, signature, vote
from nl2sql.prompts import Generation, IntentDecision, Linking, Notion
from nl2sql.sandbox import QueryResult, SandboxError
from nl2sql.strategy import load_strategy

QUESTION = "Combien d'enseignants-chercheurs permanents à Polytech Marseille en 2026 ?"


def ask(llm: FakeLLM, strategy: str, database: FakeDatabase | None = None, **options: object):
    return engine(llm, database, **options).run(QuestionRequest(question=QUESTION, strategy=strategy))


def linking(*views: str) -> Linking:
    return Linking(
        notions=[
            Notion(notion="enseignants-chercheurs", column="personnels.enseignants_chercheurs"),
            Notion(notion="Polytech Marseille", column="analytics.personnels.ecole"),
            Notion(notion="2026", column="campagne"),
            Notion(notion="permanents", column=None),
        ],
        views=list(views or ("personnels",)),
    )


# --- S0 : un appel, DDL brut -------------------------------------------------------------


def test_s0_repond_avec_source_meta_et_contrat() -> None:
    llm = FakeLLM({Generation: [generation()]})
    run = ask(llm, "s0")
    response = run.response
    assert response.status is ResponseStatus.ANSWERED
    assert response.sql is not None
    assert response.sql.endswith("LIMIT 1001")
    assert response.result is not None
    assert response.result.rows == [["Polytech Marseille", 2026, SENTINEL]]
    assert [(s.document_id, s.page, s.title) for s in response.sources] == [
        (26, 5, "Fiche CTI — Polytech Marseille — campagne 2026")
    ]
    assert response.chart_suggestion is not None
    assert response.chart_suggestion.type == "kpi"
    meta = response.meta
    assert (meta.strategy, meta.strategy_hash, meta.model) == ("s0", load_strategy("s0").hash, MODEL_ID)
    assert (meta.tokens_in, meta.tokens_out, meta.cost_usd) == (100, 20, 0.0)
    assert meta.latency_ms > 0
    assert response.confidence is not None
    assert response.confidence.signals.candidates_total == 1
    assert [step.step for step in run.trace] == ["generation", "execution", "provenance"]


def test_s0_prompt_ddl_brut_question_en_dernier_sans_exemples() -> None:
    llm = FakeLLM({Generation: [generation()]})
    ask(llm, "s0")
    (call,) = llm.calls
    system, user = call.messages
    assert system.role == "system"
    assert "CREATE VIEW analytics.personnels" in system.content
    assert "Glossaire" not in system.content
    assert "Exemples validés" not in system.content
    assert user.role == "user"
    assert user.content == f"Question : {QUESTION}"
    assert call.temperature == 0.0
    assert call.seed == load_strategy("s0").seed


def test_s1_schema_enrichi_et_s2_exemples() -> None:
    llm = FakeLLM({Generation: [generation()]})
    ask(llm, "s1")
    assert "Glossaire" in llm.calls[0].messages[0].content
    assert "Exemples validés" not in llm.calls[0].messages[0].content
    llm = FakeLLM({Generation: [generation()]})
    ask(llm, "s2")
    assert llm.calls[0].messages[0].content.count("\nSQL : ") == 3


def test_s0_sans_auto_correction_s_abstient_apres_un_echec() -> None:
    llm = FakeLLM({Generation: [generation("SELECT * FROM inconnue")]})
    response = ask(llm, "s0").response
    assert response.status is ResponseStatus.ABSTENTION
    assert response.abstention is not None
    assert response.abstention.reason is AbstentionReason.LOW_CONFIDENCE
    assert response.sql == "SELECT * FROM inconnue"
    assert len(llm.calls) == 1


def test_sql_nul_donne_une_abstention_hors_perimetre() -> None:
    llm = FakeLLM({Generation: [generation(None, interpretation="Météo à Marseille : hors des fiches.")]})
    response = ask(llm, "s0").response
    assert response.status is ResponseStatus.ABSTENTION
    assert response.abstention is not None
    assert response.abstention.reason is AbstentionReason.OUT_OF_SCOPE
    assert response.interpretation == "Météo à Marseille : hors des fiches."
    assert response.sql is None


# --- S3 et S4 : linking, décomposition, auto-correction --------------------------------


def test_s3_linking_restreint_le_schema_et_mesure_la_couverture() -> None:
    llm = FakeLLM({Linking: [linking("personnels", "inexistante")], Generation: [generation()]})
    response = ask(llm, "s3").response
    system = llm.of(Generation)[0].messages[0].content
    assert "Vue analytics.personnels" in system
    assert "Vue analytics.salaires" not in system
    assert "étapes du raisonnement" in system
    assert response.confidence is not None
    assert response.confidence.signals.linking_coverage == pytest.approx(0.75)
    assert any("75 % des notions" in reason for reason in response.confidence.reasons)


def test_linking_illisible_ou_trop_large_garde_tout_le_schema() -> None:
    output = tai_llm.LLMOutputError("non conforme", completion("pas du JSON"))
    llm = FakeLLM({Linking: [output], Generation: [generation()]})
    ask(llm, "s3")
    assert "Vue analytics.salaires" in llm.of(Generation)[0].messages[0].content
    wide = Linking(notions=[], views=sorted(view.name for view in engine(llm).catalog.views))
    llm = FakeLLM({Linking: [wide], Generation: [generation()]})
    response = ask(llm, "s3").response
    assert "Vue analytics.salaires" in llm.of(Generation)[0].messages[0].content
    assert response.confidence is not None
    assert response.confidence.signals.linking_coverage == 1.0


def test_s4_corrige_une_requete_refusee_sans_citer_de_donnees() -> None:
    llm = FakeLLM({Linking: [linking()], Generation: [generation("DELETE FROM personnels"), generation()]})
    run = ask(llm, "s4")
    assert run.response.status is ResponseStatus.ANSWERED
    assert run.response.confidence is not None
    assert run.response.confidence.signals.self_corrections == 1
    retry = llm.of(Generation)[1]
    assert retry.messages[-2].role == "assistant"
    assert "DELETE FROM personnels" in retry.messages[-2].content
    assert retry.messages[-1].content.startswith("La requête précédente a échoué (")
    assert [step.step for step in run.trace].count("correction") == 1


def test_s4_erreur_d_execution_renvoyee_au_modele() -> None:
    error = SandboxError("colonne_inconnue", 'column "enseignant" does not exist', "42703")
    database = FakeDatabase(answers={"enseignant,": error})
    bad = generation("SELECT nom_ecole, enseignant, campagne FROM personnels")
    llm = FakeLLM({Linking: [linking()], Generation: [bad, generation()]})
    response = ask(llm, "s4", database).response
    assert response.status is ResponseStatus.ANSWERED
    assert "(colonne_inconnue)" in llm.of(Generation)[1].messages[-1].content


def test_s4_budget_epuise_donne_une_abstention() -> None:
    llm = FakeLLM({Linking: [linking()], Generation: [generation("SELECT * FROM inconnue")]})
    run = ask(llm, "s4")
    assert run.response.status is ResponseStatus.ABSTENTION
    assert len(llm.of(Generation)) == 3  # génération + 2 corrections
    assert run.candidates[0].corrections == 2
    assert run.candidates[0].error is not None


def test_s4_resultat_vide_verifie_les_filtres_une_fois() -> None:
    empty = QueryResult(columns=RESULT_MARSEILLE.columns, rows=[], truncated=False)
    database = FakeDatabase(answers={"'Marseille'": empty})
    first = generation(SQL_MARSEILLE.replace("'MARSEILLE'", "'Marseille'"))
    llm = FakeLLM({Linking: [linking()], Generation: [first, generation()]})
    response = ask(llm, "s4", database).response
    assert response.status is ResponseStatus.ANSWERED
    assert llm.of(Generation)[1].messages[-1].content == prompts.EMPTY_FEEDBACK
    assert response.confidence is not None
    assert response.confidence.signals.self_corrections == 1


def test_resultat_vide_confirme_donne_status_empty_sans_source() -> None:
    empty = QueryResult(columns=RESULT_MARSEILLE.columns, rows=[], truncated=False)
    database = FakeDatabase(answers={"campagne = 2019": empty})
    sql = SQL_MARSEILLE.replace("2026", "2019")
    llm = FakeLLM({Linking: [linking()], Generation: [generation(sql)]})
    response = ask(llm, "s4", database).response
    assert response.status is ResponseStatus.EMPTY
    assert response.sources == []
    assert response.chart_suggestion is None
    assert response.warnings[0].code == "empty_result"
    assert len(llm.of(Generation)) == 2  # une seule vérification des filtres
    assert not any("prov_document_id" in query for query in database.queries)


def test_sortie_illisible_relancee_par_l_auto_correction() -> None:
    invalid = tai_llm.LLMOutputError("non conforme", completion("{"))
    llm = FakeLLM({Linking: [linking()], Generation: [invalid, generation()]})
    run = ask(llm, "s4")
    assert run.response.status is ResponseStatus.ANSWERED
    retry = llm.of(Generation)[1]
    assert retry.messages[-2].content == "(réponse illisible)"
    assert retry.messages[-1].content == prompts.INVALID_FEEDBACK
    assert run.trace[0].outcome == "ok"
    assert run.trace[1].outcome == "sortie_invalide"


# --- S5 : candidates et vote -------------------------------------------------------------


def test_s5_vote_majoritaire_temperatures_et_graines() -> None:
    other = QueryResult(
        columns=RESULT_MARSEILLE.columns, rows=[["Polytech Marseille", 2026, 1]], truncated=False
    )
    database = FakeDatabase(answers={"campagne = 2025": other})
    variant = generation(SQL_MARSEILLE.replace("2026", "2025"))
    script = [variant, generation(), generation(), variant, generation()]
    llm = FakeLLM({Linking: [linking()], Generation: script})
    run = ask(llm, "s5", database)
    confidence = run.response.confidence
    assert confidence is not None
    assert (confidence.signals.candidates_total, confidence.signals.candidates_agreeing) == (5, 3)
    assert run.response.result is not None
    assert run.response.result.rows[0][2] == SENTINEL
    calls = llm.of(Generation)
    seed = load_strategy("s5").seed
    assert [call.temperature for call in calls] == [0.0, 0.7, 0.7, 0.7, 0.7]
    assert [call.seed for call in calls] == [seed + index for index in range(5)]


def test_aucune_ligne_de_resultat_ne_revient_dans_un_prompt() -> None:
    llm = FakeLLM({IntentDecision: [IntentDecision(decision="answer", reason="none", message="", options=[])],
                   Linking: [linking()], Generation: [generation()]})  # fmt: skip
    ask(llm, "s6")
    assert len(llm.calls) == 7
    assert not any(str(SENTINEL) in call.text for call in llm.calls)


def test_vote_egalite_et_signature_independante_de_l_ordre() -> None:
    a = QueryResult(columns=["x", "y"], rows=[["A", 1], ["B", 2.0]], truncated=False)
    a_shuffled = QueryResult(columns=["x", "y"], rows=[["B", 2], ["A", 1.0]], truncated=False)
    b = QueryResult(columns=["x", "y"], rows=[["C", 3]], truncated=False)
    assert signature(a) == signature(a_shuffled) != signature(b)
    output = generation()

    def candidate(index: int, result: QueryResult | None) -> Candidate:
        from nl2sql.validator import validate_sql  # noqa: PLC0415

        validated = validate_sql(SQL_MARSEILLE, ["personnels"]) if result else None
        return Candidate(index, output, validated, result)

    winner, agreeing = vote([candidate(0, b), candidate(1, a), candidate(2, a_shuffled), candidate(3, b)])
    assert (winner.index if winner else None, agreeing) == (0, 2)
    assert vote([candidate(0, None)]) == (None, 0)


# --- S6 : garde-fou d'intention ------------------------------------------------------------


def test_s6_clarification_sans_generation() -> None:
    decision = IntentDecision(
        decision="clarify",
        reason="ambiguous",
        message="Selon quel critère ?",
        options=["Le meilleur taux d'insertion", "Le salaire médian le plus élevé", " "],
    )
    llm = FakeLLM({IntentDecision: [decision]})
    response = ask(llm, "s6").response
    assert response.status is ResponseStatus.CLARIFICATION
    assert response.clarification is not None
    assert len(response.clarification.options) == 2
    assert response.result is None
    assert response.confidence is None
    assert len(llm.calls) == 1


@pytest.mark.parametrize(
    ("reason", "expected"),
    [
        ("unsafe_request", AbstentionReason.UNSAFE_REQUEST),
        ("no_data", AbstentionReason.NO_DATA),
        ("out_of_scope", AbstentionReason.OUT_OF_SCOPE),
    ],
)
def test_s6_abstention_motivee(reason: str, expected: AbstentionReason) -> None:
    decision = IntentDecision(decision="abstain", reason=reason, message="Hors des fiches.", options=[])  # type: ignore[arg-type]
    response = ask(FakeLLM({IntentDecision: [decision]}), "s6").response
    assert response.status is ResponseStatus.ABSTENTION
    assert response.abstention is not None
    assert response.abstention.reason is expected
    assert response.abstention.message == "Hors des fiches."


def test_s6_clarification_incomplete_ou_illisible_tente_de_repondre() -> None:
    incomplete = IntentDecision(
        decision="clarify", reason="ambiguous", message="Lequel ?", options=["Un seul"]
    )
    invalid = tai_llm.LLMOutputError("non conforme", completion("{"))
    for decision in (incomplete, invalid):
        llm = FakeLLM({IntentDecision: [decision], Linking: [linking()], Generation: [generation()]})
        assert ask(llm, "s6").response.status is ResponseStatus.ANSWERED


# --- Erreurs ---------------------------------------------------------------------------------


def test_erreurs_du_fournisseur_traduites_pour_l_api() -> None:
    quota = tai_llm.QuotaExceededError("rpd atteint", limit="requests_per_day", retry_after_s=60)
    with pytest.raises(QuotaExceededError) as raised:
        ask(FakeLLM({Generation: [quota]}), "s0")
    assert "rpd" not in raised.value.detail
    with pytest.raises(LLMUnavailableError):
        ask(FakeLLM({Generation: [tai_llm.LLMUnavailableError("clé refusée")]}), "s0")


def test_base_indisponible_n_est_pas_soumise_au_modele() -> None:
    database = FakeDatabase(answers={"personnels": SandboxError("connexion_impossible", "connexion refusée")})
    llm = FakeLLM({Linking: [linking()], Generation: [generation()]})
    with pytest.raises(DatabaseUnavailableError):
        ask(llm, "s4", database)
    assert len(llm.of(Generation)) == 1


def test_sans_source_le_pipeline_s_abstient() -> None:
    database = FakeDatabase(provenance=[])
    response = ask(FakeLLM({Generation: [generation()]}), "s0", database).response
    assert response.status is ResponseStatus.ABSTENTION
    assert response.abstention is not None
    assert response.abstention.reason is AbstentionReason.LOW_CONFIDENCE
    assert response.sql is not None
    assert response.result is None


# --- Choix de la stratégie, du modèle et des exemples -----------------------------------------


def test_strategie_de_la_requete_puis_production_et_modele_impose(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("NL2SQL_STRATEGY", raising=False)
    pipeline = engine(FakeLLM({Generation: [generation()]}), model="local-qwen3-4b")
    assert pipeline.strategy_for(QuestionRequest(question="q", strategy="s2")).name == "s2"
    production = pipeline.strategy_for(QuestionRequest(question="q"))
    assert (production.name, production.model) == ("s4", "local-qwen3-4b")
    llm = FakeLLM({Generation: [generation()]})
    engine(llm, model="local-qwen3-4b").ask(QuestionRequest(question=QUESTION, strategy="s0"))
    assert llm.calls[0].model_key == "local-qwen3-4b"


def test_exemples_exclus_et_question_identique_ecartee() -> None:
    llm = FakeLLM({Generation: [generation()]})
    pipeline = engine(llm)
    seed = pipeline.examples.examples
    question = seed[0].question
    pipeline.exclude_examples = (seed[1].question,)
    pipeline.ask(QuestionRequest(question=question, strategy="s2"))
    system = llm.calls[0].messages[0].content
    assert f"Question : {question}" not in system
    assert f"Question : {seed[1].question}" not in system


def test_hypotheses_et_campagnes_melangees() -> None:
    mixed = QueryResult(
        columns=["nom_ecole", "campagne", "enseignants_chercheurs"],
        rows=[["Polytech Lyon", 2025, 120], ["Polytech Nice", 2026, 140]],
        truncated=False,
    )
    database = FakeDatabase(answers={"est_derniere_campagne": mixed})
    sql = "SELECT nom_ecole, campagne, enseignants_chercheurs FROM personnels WHERE est_derniere_campagne"
    output = generation(sql, assumptions=["Dernière campagne disponible pour chaque école.", " "])
    response = ask(FakeLLM({Generation: [output]}), "s0", database).response
    assert response.assumptions == ["Dernière campagne disponible pour chaque école."]
    assert "mixed_campaigns" in [warning.code for warning in response.warnings]
    assert response.chart_suggestion is not None
    assert response.chart_suggestion.type == "line"


def test_max_tokens_ramene_au_plafond_du_modele_et_modele_inconnu() -> None:
    llm = FakeLLM({Generation: [generation()]})
    llm.config = SimpleNamespace(models={"groq-gpt-oss-20b": SimpleNamespace(max_output_tokens=512)})
    ask(llm, "s0")
    assert llm.calls[0].max_tokens == 512
    llm = FakeLLM({Generation: [generation()]})
    ask(llm, "s0")
    assert llm.calls[0].max_tokens == load_strategy("s0").max_tokens
    unknown = FakeLLM({Generation: [tai_llm.ConfigError("modèle inconnu 'x' ; connus : a, b")]})
    with pytest.raises(ModelConfigurationError) as raised:
        ask(unknown, "s0")
    assert raised.value.http_status == 500
    assert "connus" not in raised.value.detail
