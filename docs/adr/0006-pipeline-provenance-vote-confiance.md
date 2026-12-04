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
| **Dériver des requêtes de provenance de l'arbre sqlglot** (retenu) | exact pour les sélections, honnête pour les agrégats, sans appel au LLM | sur-citation possible (au plus 20 sources) pour un « top N » calculé hors d'une CTE |

Pour chaque `SELECT` qui lit une vue munie de `document_id`, une requête garde les mêmes sources, jointures et filtres et rend `document_id` et `page`. Un `SELECT` sans agrégat garde son tri et sa limite (le « top 5 » cite ses cinq lignes) ; un `SELECT` agrégé cite les lignes qui passent ses filtres ; la vue `documents` cite la couverture (page 1). Seul le niveau le plus externe qui produit des sources est retenu. Chaque requête dérivée repasse par le validateur et le bac à sable.

### 2. Vote : signature du résultat exécuté

Les candidates sont groupées par l'empreinte de leur résultat (lignes triées, nombres arrondis à 10⁻⁶), et non par leur texte SQL : deux requêtes différentes qui rendent les mêmes lignes sont d'accord. Le plus grand groupe l'emporte ; à égalité, celui de la première candidate (température 0). Le nombre de candidates d'accord alimente `confidence.signals`.

### 3. Sans source vérifiable, le pipeline s'abstient

Quand la requête ne lit aucune vue munie de `document_id` (catalogue des rubriques, liste des écoles), aucune page ne peut être citée. Plutôt que d'assouplir le contrat, le pipeline s'abstient (`low_confidence`). Il renvoie l'interprétation et le SQL, et explique qu'il ne répond pas sans source. Ces questions sur les métadonnées sont rares dans le banc ; la limite est connue et mesurée.

### 4. Confiance provisoire, signaux définitifs

Les signaux (`candidates_total`, `candidates_agreeing`, `self_corrections`, `linking_coverage`, `empty_result`) sont ceux du contrat et ne changeront pas. Le score est une pondération *a priori* (accord 0,35, couverture 0,25, corrections 0,2, résultat non vide 0,2, moins 10 % par hypothèse) :

- un signal non mesuré (pas de vote, pas de linking) vaut 0,6 ;
- sans vote ni linking, le score plafonne donc à 0,76, sous le seuil « élevée » (0,8) ;
- chaque réponse le signale : « Score provisoire : sa calibration sur le jeu de développement est à venir ».

La calibration (isotonique ou Platt, mesurée par l'ECE) remplacera ces poids en phase 5, sans changer le contrat.

## Autres choix par défaut

- **Auto-correction** : seuls le code et le message d'erreur du validateur ou du bac à sable sont renvoyés au modèle, jamais des lignes (T6). Un résultat vide déclenche une seule vérification des filtres, sans donnée.
- **Erreurs d'infrastructure** (connexion, rôle) : elles ne sont pas soumises au modèle et deviennent `503 database_unavailable`.
- **Intention** (S6) : une sortie illisible, ou une clarification sans 2 à 4 options, laisse le pipeline tenter de répondre plutôt que de bloquer l'usager.
- **Few-shot** : 21 exemples livrés, vérifiés sur la base, sans recouvrement avec les questions de référence de l'audit. Sélection TF-IDF, la question posée et les questions passées dans `exclude_examples` sont écartées (règle du banc).
- **Stratégie de production** : S4 tant que le banc n'a pas tranché ; `NL2SQL_STRATEGY` et `NL2SQL_MODEL` la remplacent.
- **Budget de tokens (NF4)** : avec le schema linking (S3 et suivantes), le schéma envoyé pèse environ 700 à 1 000 tokens. Sans linking (S1, S2), le schéma enrichi complet en pèse environ 4 000 : c'est voulu pour l'ablation, et c'est mesuré par le banc.

## Conséquences

- Chaque réponse non vide cite au moins une page de PDF obtenue par une requête vérifiable, ou bien le pipeline s'abstient.
- Le banc (phase 5) peut rejouer chaque stratégie, chaque ablation (`Strategy.without`) et chaque modèle, avec la trace des étapes (`PipelineRun.trace`).
- À reprendre en phase 5 : la calibration du score, le seuil d'abstention sur confiance faible, et la sur-citation des « top N » calculés hors d'une CTE.
