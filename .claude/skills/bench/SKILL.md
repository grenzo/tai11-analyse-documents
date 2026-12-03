---
name: bench
description: Lance une matrice du banc d'évaluation Text-to-SQL (modèles × stratégies) sur le jeu de dev, puis régénère docs/benchmark/report.md et les figures de rapport/figures/. À utiliser pour mesurer l'effet d'un changement de prompt, de stratégie ou de modèle.
argument-hint: "[modèles] [stratégies], ex. groq-gpt-oss-20b s0,s2,s6"
---

# Banc d'évaluation (jeu de dev uniquement)

Le protocole de référence est `docs/benchmark/protocol.md` ; relis-le avant de lancer quoi que ce soit.

## Règles

- **Jamais le jeu de test** : `eval/dataset/test/` est interdit en lecture (règle `deny`). Seul `make bench-test` y accède, une seule fois, au gel du 24/01, et n'affiche que des métriques agrégées.
- **Quotas gratuits** : le cache disque évite de rappeler un modèle pour un prompt identique. Commence par un sous-ensemble (`--limit 20`), vérifie le coût estimé, puis élargis.
- **Aucun modèle payant** sans estimation de coût (tokens × prix) et accord explicite de l'équipe.

## Étapes

1. Vérifie que la base est ingérée et que le moteur répond : `uv run nl2sql ask "Combien d'écoles ?" --strategy s0`.
2. Lance la matrice demandée (arguments : $ARGUMENTS), par défaut toutes les stratégies sur les modèles de la matrice gelée :
   `make bench MODELS=... STRATEGIES=...`
3. Contrôle la sortie : nombre de questions évaluées, erreurs d'infrastructure (429, délais) séparées des erreurs du modèle, résultats bruts dans `eval/results/<horodatage>/*.jsonl`.
4. Régénère le rapport et les figures : `make bench-report` (EX avec IC 95 % bootstrap, McNemar, Pareto coût et latence, ablation, ECE).
5. Délègue l'analyse des échecs au subagent `eval-analyst`.
6. Résume en 10 lignes au plus : meilleure configuration avec son IC, écart au prototype, coût par question, hypothèses à tester ensuite. Ne conclus pas à une différence si les IC se recouvrent sans test apparié.
