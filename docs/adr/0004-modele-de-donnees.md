# ADR 0004 — Modèle de données : faits d'indicateurs et vues thématiques

- Statut : **accepté le 03/12/2026** (phase 3)
- Décideurs : équipe TAI 11
- Lié à : [ADR 0001](0001-refonte-ou-reprise.md), [modèle de données](../data-model.md), [SPEC](../../SPEC.md) F2–F9, §8.2

## Contexte

Le prototype stocke une table physique par section de formulaire : 681 tables, 18 467 colonnes aux noms générés. Le LLM doit d'abord retrouver la bonne table, et toute comparaison entre écoles se heurte aux indices de diplôme (`D6` ne désigne pas le même diplôme d'une école à l'autre) et au double comptage de Dijon 2026 (audit §2.5, §3.2). Les formulaires sont pourtant réguliers : chaque valeur porte un code de rubrique stable, et les axes des tableaux sont toujours les mêmes (voie, sexe, diplôme, avec ou sans prime).

## Options étudiées

| Option | Pour | Contre |
|---|---|---|
| **A. Une table par section** (prototype) | Fidèle au PDF ; pas de modélisation | 681 tables ; le *schema linking* devient le problème principal ; prompts énormes (5 000 à 7 500 tokens) ; comparaisons fragiles |
| **B. Une table large par école et campagne** (une colonne par indicateur) | Requêtes très simples | Des milliers de colonnes ; impossible pour les rubriques ventilées (voie × sexe × diplôme) ; chaque nouvelle rubrique est une migration |
| **C. Faits d'indicateurs + dimensions (étoile), vues thématiques par-dessus** | Une table de faits, des dimensions partagées ; comparaisons entre écoles et campagnes naturelles ; provenance par fait ; les vues donnent au LLM une surface petite et lisible | Une couche de vues à écrire et maintenir ; la règle d'extraction des dimensions depuis les libellés doit être testée |

## Décision

Option **C**, en trois couches :

- `raw` conserve les cellules lues par l'extracteur, telles quelles (traçabilité, test oracle) ;
- `core` les structure en étoile : `fait_valeur` (une ligne par valeur non vide d'un document actif) et les dimensions école, campagne, source, indicateur, formation, voie, plus le sexe en attribut ;
- `analytics` expose une douzaine de vues thématiques larges et commentées, plus une vue générique ; c'est la seule surface accessible au LLM et au rôle `nl2sql_reader`.

Règles structurantes :

1. **Indicateur stable** = code normalisé sans indice de diplôme ; table de correspondance par campagne pour les renumérotations DEFI.
2. **Formation** identifiée par école + intitulé normalisé ; l'indice `Dn` n'est qu'une clé locale à un document.
3. **Campagne lue dans le PDF** ; unicité (école, source, campagne) des documents actifs garantie par un index unique partiel.
4. **Dimensions extraites des libellés par des règles déterministes testées** ; le reste est conservé dans `ligne` et `colonne`.
5. **Rubriques personnelles** (nom du directeur, téléphone, messagerie) marquées dans le catalogue, exclues des vues `analytics`.

## Conséquences

- Le schéma vu par le LLM passe de 681 tables (931 Ko de description) à une douzaine de vues : c'est le premier levier pour tenir NF4 (≤ 2 500 tokens par appel).
- Une question comme « enseignants-chercheurs à Marseille, Nice et Montpellier en 2026 » devient un `SELECT … FROM analytics.personnels WHERE …` sans jointure.
- Les vues thématiques ne couvrent pas tout : la vue générique `analytics.indicateurs` reste le recours pour les rubriques rares, au prix de requêtes plus difficiles. Le banc dira combien de questions en dépendent.
- Ajouter un type de document = un plugin d'extraction + des lignes de catalogue + éventuellement une vue ; aucune table nouvelle dans `core`.
- Les vues sont la partie à relire avec le plus de soin : un test vérifie que les questions de référence B01–B18 y trouvent leur réponse attendue.
