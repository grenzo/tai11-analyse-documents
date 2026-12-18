# ADR 0010 : exemples few-shot curés dans l'interface, sélection lexicale conservée

- Statut : **accepté le 18/12/2026** (autonomie déléguée par l'équipe, consignée dans la PR)
- Décideurs : équipe TAI 11
- Lié à : SPEC F31, F44, UC7 ; [modèle de menace](../threat-model.md) (T1, T2, T6, T15) ; [ADR 0006](0006-pipeline-provenance-vote-confiance.md), [ADR 0007](0007-comptes-sessions-journal.md), [ADR 0009](0009-import-par-l-interface.md) ; issue #18

## Contexte

Le moteur montre au LLM trois exemples proches de la question, choisis parmi ceux livrés avec le code. L'administrateur doit pouvoir y ajouter de bonnes réponses, les corriger et les retirer, sans redéploiement.

## Décisions

### 1. Promouvoir, c'est créer un exemple relu

L'administrateur part d'un retour positif ou négatif, relit question et SQL, les corrige au besoin et les envoie. `request_id` marque le retour comme traité, mais n'est pas conservé avec l'exemple : le journal reste pseudonymisé et purgeable (F42). Un exemple garde donc le texte d'une question au-delà des 12 mois ; l'administrateur en retire toute donnée personnelle avant de promouvoir.

### 2. Aucun SQL enregistré sans avoir été validé et exécuté

Le SQL passe par le validateur et le bac à sable, comme celui du LLM, à la création, à la modification et à la réactivation. Il est stocké normalisé, sans commentaire : un commentaire serait un texte libre de plus dans le prompt. Le moteur revalide chaque exemple quand il le charge et écarte ceux qu'un changement de vue a rendus faux. Il ne les exécute jamais : il les montre au LLM.

### 3. Pas de `pgvector`

La sélection reste lexicale (TF-IDF sur la question). Le data-model prévoyait un vecteur par exemple, mais il faudrait un modèle d'embeddings, donc un fournisseur de plus, pour quelques dizaines de questions courtes au vocabulaire commun. À revoir si le banc montre que les exemples choisis sont mauvais.

### 4. Prise en compte à chaud

Chaque processus compare la version des exemples à celle de son moteur, avec le catalogue (ADR 0009 §6), à l'occasion d'une question et toutes les 10 s au plus. Un exemple ajouté remplace l'exemple livré de même question.

## Conséquences

- Les exemples entrent dans l'empreinte `strategy_hash` : une réponse dit avec quels exemples elle a été produite. Le banc d'évaluation n'utilise que les exemples livrés, versionnés avec le code.
- 300 exemples au plus, question de 500 caractères et SQL de 2 000 : trois exemples tiennent dans le budget d'un appel (NF4).
- Les exemples livrés ne se modifient pas dans l'interface ; on les remplace en ajoutant la même question.
