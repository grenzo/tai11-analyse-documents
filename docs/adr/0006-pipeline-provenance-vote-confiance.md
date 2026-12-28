# ADR 0006 : pipeline S0–S6 : provenance dérivée du SQL, vote sur le résultat, abstention sans source

- Statut : **accepté le 04/12/2026** (autonomie déléguée par l'équipe, consignée dans la PR)
- Décideurs : équipe TAI 11
- Lié à : SPEC F13 à F20 et F28, NF4, [protocole du banc](../benchmark/protocol.md) §3.1, [modèle de menace](../threat-model.md) (T1, T2, T6, T12, T14), [ADR 0005](0005-client-llm-maison.md), issue #15

## Contexte

Le pipeline doit enchaîner des étapes activables une à une (F13), décrites par des stratégies versionnées et hachées (F14), et rendre une réponse conforme au contrat v1 (F19). Quatre choix structurants n'étaient pas tranchés par la SPEC :

1. **Comment citer la page du PDF** (F28) de chaque valeur, alors que le LLM écrit un SQL libre ?
2. **Comment départager N candidates** (S5, S6) ?
3. **Que répondre quand aucune source ne peut être citée**, puisque le contrat exige au moins une source pour une réponse non vide ?
4. **Quel score de confiance avant la calibration** de la phase 5 ?

## Options et décisions

### 1. Provenance : requêtes dérivées du SQL validé, sans le LLM

| Option | Pour | Contre |
|---|---|---|
| Demander au LLM d'ajouter `document_id` et `page` | simple | dépend du modèle, casse les agrégats, invérifiable |
| Citer les documents des écoles et campagnes filtrées | simple | ne donne pas la page ; faux dès qu'une jointure ou un calcul intervient |
| **Dériver des requêtes de provenance de l'arbre sqlglot** (retenu) | exact pour les sélections, honnête pour les agrégats, sans appel au LLM | sur-citation pour un agrégat trié et limité (« les 3 écoles qui… ») : les groupes écartés sont cités aussi ; au-delà de 20 sources, la liste est coupée et signalée |

Pour chaque `SELECT` qui lit une vue munie de `document_id`, une requête garde les mêmes sources, jointures et filtres et rend `document_id` et `page`. Un `SELECT` sans agrégat garde son tri et sa limite (le « top 5 » cite ses cinq lignes) ; un `SELECT` agrégé cite les lignes qui passent ses filtres ; la vue `documents` cite la couverture (page 1). Seul le niveau le plus externe qui produit des sources est retenu. Chaque requête dérivée repasse par le validateur et le bac à sable. Au-delà de 20 couples (document, page), seuls les premiers sont cités et l'avertissement `sources_truncated` le dit.

*(Précisé le 28/12/2026.)* Les vues `personnels` et `recherche_innovation` réunissent sur une ligne des rubriques de pages différentes ; leur colonne `page` ne donne que la première, et 181 cellules sur 548 étaient citées à une mauvaise page (écart de 1 à 7 pages). La page citée est désormais celle des rubriques dont la requête utilise les colonnes, lue dans `indicateurs`. Contrôle : pour 37 questions du banc dont la réponse figure telle quelle dans la fiche, la valeur se trouve bien dans la page citée. Reste 4 cellules de `effectifs` et `international` où un tableau déborde sur une autre page.

### 2. Vote : signature du résultat exécuté

Les candidates sont groupées par l'empreinte de leur résultat (lignes triées, nombres arrondis à 10⁻⁶), et non par leur texte SQL : deux requêtes différentes qui rendent les mêmes lignes sont d'accord. Le plus grand groupe l'emporte ; à égalité, celui de la première candidate (température 0). Le nombre de candidates d'accord alimente `confidence.signals`.

### 3. Sans source vérifiable, le pipeline s'abstient

Quand la requête ne lit aucune vue munie de `document_id` (catalogue des rubriques, liste des écoles), aucune page ne peut être citée. Plutôt que d'assouplir le contrat, le pipeline s'abstient (`low_confidence`). Il renvoie l'interprétation et le SQL, et explique qu'il ne répond pas sans source. Ces questions sur les métadonnées sont rares dans le banc ; la limite est connue et mesurée.

### 4. Confiance provisoire, signaux définitifs

Les signaux (`candidates_total`, `candidates_agreeing`, `self_corrections`, `linking_coverage`, `empty_result`) sont ceux du contrat et ne changeront pas. Le score est une pondération *a priori* (accord 0,35, couverture 0,25, corrections 0,2, résultat non vide 0,2, moins 10 % par hypothèse) :

- un signal non mesuré vaut 0,6 : pas de vote, pas de linking, ou un linking dont la sortie est illisible ou ne nomme aucune notion ; le contrat exige une valeur, et `linking_coverage` vaut alors 1,0 par convention : la calibration de la phase 5 lira la trace (étape `linking`) pour distinguer « non mesuré » de « complet » ;
- sans vote ni linking, le score plafonne donc à 0,76, sous le seuil « élevée » (0,8) ;
- chaque réponse le signale : « Score provisoire : sa calibration sur le jeu de développement est à venir ».

La calibration (isotonique ou Platt, mesurée par l'ECE) remplacera ces poids en phase 5, sans changer le contrat.

## Autres choix par défaut

- **Auto-correction** : seuls le code et le message d'erreur du validateur ou du bac à sable sont renvoyés au modèle, jamais des lignes (T6). Un résultat vide déclenche une seule vérification des filtres, sans donnée.
- **Erreurs d'infrastructure** (connexion, rôle) : elles ne sont pas soumises au modèle et deviennent `503 database_unavailable`.
- **Intention** (S6) : une sortie illisible, ou une clarification sans 2 à 4 options, laisse le pipeline tenter de répondre plutôt que de bloquer l'usager.
- **Few-shot** : 21 exemples livrés, vérifiés sur la base, sans recouvrement avec les questions de référence de l'audit. Sélection TF-IDF, la question posée et les questions passées dans `exclude_examples` sont écartées (règle du banc). `ExampleStore.overlapping` fait le contrôle du protocole (§2.5 : cosinus < 0,9 et SQL différent) ; le banc l'appellera avant toute mesure.
- **Candidates** : la première à température 0, les suivantes à 0,7, graines fixes (protocole §3.1, précisé le 04/12/2026). La graine entre dans la clé du cache du client LLM même quand le fournisseur ne la reçoit pas (Anthropic) : sinon les candidates reliraient la même réponse et le vote serait unanime par construction.
- **Stratégie de production** : S4 tant que le banc n'a pas tranché ; `NL2SQL_STRATEGY` et `NL2SQL_MODEL` la remplacent. Le champ `strategy` de la requête est **ignoré par défaut** : S6 coûte jusqu'à 17 appels au LLM contre 4 en S4, et l'API n'a pas encore de limite par utilisateur (T7, NF8). Le banc et la commande `nl2sql` l'activent (`NL2SQL_ALLOW_REQUEST_STRATEGY`) ; une stratégie non livrée donne alors `400 strategy_unavailable`.
- **Échéance par question** (`NL2SQL_DEADLINE_S`, 90 s par défaut pour l'API, `off` pour aucune) : une fois dépassée, plus d'auto-correction ni de nouvelle candidate ; la première génération a toujours lieu. Le vote porte sur les candidates obtenues, et la trace le note. Elle est vérifiée entre les étapes, sans interrompre un appel en cours. Le banc tourne sans échéance (protocole §7) : sinon N dépendrait des attentes de quota. Elle entre dans l'empreinte.
- **Abstention après échec** : elle ne porte aucun SQL. Un SQL refusé par le validateur ou en échec n'est jamais présenté comme une réponse ; il reste dans `PipelineRun.trace` pour le diagnostic.
- **Empreinte** (`meta.strategy_hash`, NF16) : `<Strategy.hash>.<8 caractères>`, la seconde partie couvrant les gabarits de prompts, le glossaire, les exemples, le catalogue, le plafond de tokens effectif et l'échéance. Le code qui assemble les prompts n'y entre pas : le banc enregistre aussi le commit. La trace porte aussi, pour chaque appel, la température, la graine et l'empreinte du fournisseur (`system_fingerprint`).
- **Valeurs d'exemple** : liste blanche sans `formation` (texte libre recopié des PDF), rendues comme des littéraux SQL (apostrophes doublées, T2), désactivables avec `NL2SQL_SCHEMA_SAMPLES=off` (T6).
- **Budget de tokens (NF4)**, estimé à 4 caractères par token sur le catalogue réel :
  - S4, avec les vues lues par le SQL de chacun des 21 exemples : prompt de génération de 1 270 tokens en moyenne, 1 440 au plus ;
  - le linking retient au plus 4 vues (le prompt en demande 1 à 4) ; pire cas, avec les 4 vues les plus lourdes : environ 2 660 tokens ;
  - linking illisible ou trop large : repli sur un schéma résumé de toutes les vues (environ 1 340 tokens de schéma, 2 000 pour le prompt), au lieu du schéma enrichi complet ;
  - sans linking (S1, S2), le schéma enrichi complet pèse environ 4 070 tokens, et le prompt 4 600 : c'est voulu pour l'ablation, et c'est mesuré par le banc.
  - `test_prompt_de_generation_s4_dans_le_budget_nf4` vérifie la moyenne (≤ 2 500) et borne le pire cas (≤ 3 000).
- **Avertissements** (F29) : en plus de la troncature, du résultat vide, des valeurs manquantes et des campagnes mélangées, une école ou une campagne fixée par un filtre `=` ou `IN` et absente du résultat est signalée (« Aucune donnée dans les fiches pour : école NICE »). Un filtre dans une sous-requête de comparaison (« plus que Marseille ») ne compte pas. Quand le résultat n'affiche que `nom_ecole`, le code est cherché dans les noms (« ANNECY-CHAMBERY » dans « Polytech Annecy-Chambéry »). Seuls des littéraux en forme de code, connus du catalogue, sont recopiés dans l'avertissement (T14).
- **Écarts assumés à la lettre de la SPEC** :
  - F13 : la validation et l'exécution ne sont pas des étapes désactivables, ce sont des garde-fous (T3 à T5) ;
  - la décomposition (S3) est un champ `plan` rempli dans le même appel que le SQL, et non un appel séparé : un appel de moins par question (NF4) ;
  - F20 : faute de « colonnes ambiguës » mesurables avant la calibration, le score retient le nombre d'hypothèses déclarées par le modèle.

## Conséquences

- Chaque réponse non vide cite au moins une page de PDF obtenue par une requête vérifiable, ou bien le pipeline s'abstient.
- Le banc (phase 5) peut rejouer chaque stratégie, chaque ablation (`Strategy.without`) et chaque modèle, avec la trace des étapes (`PipelineRun.trace`).
- À reprendre en phase 5 : la calibration du score, le seuil d'abstention sur confiance faible, et la sur-citation des agrégats triés et limités (restreindre la provenance aux groupes du résultat).
- Avant d'exposer `TAI_ENGINE=pipeline` hors du poste de développement : la limite de débit par utilisateur (NF8, phase 6). Fait : [ADR 0007](0007-comptes-sessions-journal.md), le vrai moteur exige désormais des comptes.
