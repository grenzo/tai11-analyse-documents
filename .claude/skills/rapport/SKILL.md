---
name: rapport
description: Met à jour une section du rapport LaTeX (rapport/, modèle de l'école) à partir des ADR, de l'audit, de la SPEC et des résultats du banc. À utiliser pour rédiger ou actualiser une partie du rapport final de 8 pages.
argument-hint: "[section], ex. benchmark | architecture | audit | deploiement"
---

# Rédaction du rapport

Le rapport fait environ 8 pages, en français, avec le modèle LaTeX imposé par l'école (dans `rapport/`). Nom du PDF rendu : `TAI_11_rapport_NOM1_NOM2.pdf`.

## Sources autorisées (dans cet ordre)

1. Mesures : `docs/benchmark/report.md`, `docs/audit.md`, résultats de recette et de charge. **Aucun chiffre sans source dans le dépôt.**
2. Décisions : `docs/adr/*.md` (contexte, options, décision, conséquences).
3. Objectifs : `SPEC.md` (exigences et critères d'acceptation), `PLAN.md`.

## Plan attendu

Contexte et objectifs · Audit de l'existant · Architecture et modèle de données · Moteur et stratégies de prompting · Protocole et résultats du banc (tableaux, IC, Pareto, ablation, taxonomie) · Information de l'usager et calibration · Déploiement et tests · Limites et perspectives.

## Étapes

1. Identifie la section demandée ($ARGUMENTS) et lis le fichier `.tex` correspondant.
2. Rassemble les faits dans les sources ci-dessus ; note pour chaque chiffre le fichier d'origine en commentaire LaTeX (`% source : docs/benchmark/report.md`).
3. Les figures viennent de `rapport/figures/`, générées par script (`make bench-report`, scripts de `docs/`) : aucune capture floue, aucune figure faite à la main.
4. Rédige sobrement, à la première personne du pluriel, sans superlatifs ; chaque affirmation de fiabilité porte son intervalle de confiance.
5. Compile (`make rapport` si disponible, sinon `latexmk -pdf` dans le conteneur) et vérifie la longueur totale (≈ 8 pages).
