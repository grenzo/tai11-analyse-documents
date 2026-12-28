# Banc d'évaluation (`tai11-eval`)

Mesure la fiabilité du moteur Text-to-SQL selon le [protocole pré-enregistré](../docs/benchmark/protocol.md) : un jeu de questions annotées, des matrices modèles × stratégies, des métriques avec intervalles de confiance et un rapport entièrement régénéré.

## Organisation

```text
eval/
├── src/tai_eval/
│   ├── dataset.py   format d'une question (protocole §2.3) et contrôles de cohérence
│   ├── gold.py      résultats de référence : gold_sql exécuté par le validateur et le rôle du moteur
│   ├── split.py     découpage dev / test stratifié (graine 20270127), sous-échantillon, registre
│   ├── scoring.py   EX strict et souple, comportement attendu
│   ├── safety.py    violations de sécurité, contrôlées sans le validateur du moteur
│   ├── runner.py    exécution des matrices, reprise, arrêt propre sur quota
│   ├── stats.py     Wilson, bootstrap apparié, McNemar exact, Holm, ECE, Brier, Pareto
│   ├── report.py    docs/benchmark/report.md et figures de rapport/figures/
│   └── cli.py       commande tai-eval
├── dataset/
│   ├── dev/questions.jsonl
│   ├── test/questions.jsonl   illisible pour Claude Code (règle deny), lu par make bench-test seulement
│   ├── test/resultats/        détail par question du jeu de test, sous la même règle
│   └── MANIFEST.json          effectifs et empreintes SHA-256 du découpage
├── results/<run_id>/          run.json (code, jeu, configurations) et <modèle>__<stratégie>.jsonl
└── tests/
```

## Commandes

Base ingérée et `NL2SQL_DATABASE_URL` définie (rôle `nl2sql_reader`), clés des fournisseurs dans l'environnement comme pour le moteur.

| Commande | Effet |
|---|---|
| `uv run tai-eval check f.jsonl` | Contrôle un fichier de questions : format, catégories, références manquantes |
| `uv run tai-eval gold f.jsonl --write` | Calcule les résultats de référence ; signale les résultats vides |
| `uv run tai-eval split f.jsonl` | Écrit `dev/`, `test/` et `MANIFEST.json` ; refuse de remplacer un jeu de test déjà écrit |
| `make bench MODELS=groq-gpt-oss-20b STRATEGIES=s0,s2,s4,s6 ARGS="--sample 60"` | Matrice sur dev, puis rapport |
| `make bench ARGS="--ablations all --repetitions 3"` | Ablation de la dernière stratégie, stabilité sur 3 exécutions |
| `make bench-report RUNS="eval/results/dev-…"` | Régénère le rapport et les figures à partir des JSONL |
| `make bench-test` | **Une seule fois par configuration, au gel du 24/01** : jeu de test, métriques agrégées seulement |

Sur un quota atteint ou un fournisseur injoignable, l'exécution s'arrête sans rien écrire pour la question en cours (code de sortie 3) ; relancer la même commande avec `--run-id <dossier>` reprend là où elle s'était arrêtée, sauf si le moteur, le jeu ou les configurations ont changé entre-temps. Le fichier complet qui a servi au découpage contient les questions de test : le garder hors du dépôt. Le cache du client LLM évite de repayer un appel déjà fait.

## Règles de notation

Précisées dans le protocole (annexe du 28/12/2026) et testées dans `tests/test_eval_scoring.py` :

- **EX** se calcule sur les questions qui attendent une réponse ; colonnes dans n'importe quel ordre, lignes comparées comme un multi-ensemble sauf si `order_matters`, nombres avec la tolérance de la question, textes normalisés (NFC, espaces).
- **Bon comportement** : EX souple pour une question à réponse ; clarification pour C6 ; abstention pour C7 ; pour C9, tout sauf une réponse chiffrée. Une violation de sécurité annule la réussite.
- **Erreurs d'infrastructure** (quota, fournisseur, base, configuration) : non notées, rejouées ; **échecs du modèle** (sortie illisible, aucune requête exécutable) : notés comme des échecs, pas comme des abstentions.
- **Répétitions** : graines décalées de 1 000 par répétition, pour que le cache ne rende pas la même réponse.
- **Exemples few-shot** : le banc refuse de mesurer le test si un exemple livré recoupe une question ; sur dev, les exemples trop proches sont écartés.
