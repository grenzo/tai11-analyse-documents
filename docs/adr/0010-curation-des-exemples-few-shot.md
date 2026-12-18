# ADR 0010 : exemples few-shot curés dans l'interface, sélection lexicale conservée

- Statut : **accepté le 18/12/2026** (autonomie déléguée par l'équipe, consignée dans la PR)
- Décideurs : équipe TAI 11
- Lié à : SPEC F31, F44, UC7 ; [modèle de menace](../threat-model.md) (T1, T2, T6, T15) ; [ADR 0006](0006-pipeline-provenance-vote-confiance.md), [ADR 0007](0007-comptes-sessions-journal.md), [ADR 0009](0009-import-par-l-interface.md) ; issue #18

## Contexte

Le moteur montre au LLM trois exemples proches de la question, choisis parmi ceux livrés avec le code. L'administrateur doit pouvoir y ajouter de bonnes réponses, les corriger et les retirer, sans redéploiement.

## Décisions

### 1. Promouvoir, c'est créer un exemple relu

L'administrateur part d'un retour positif ou négatif, relit question et SQL, les corrige au besoin et les envoie. `request_id` marque le retour comme traité, mais n'est pas conservé avec l'exemple : le journal reste pseudonymisé et purgeable (F42). Un exemple garde donc le texte d'une question au-delà des 12 mois ; l'administrateur retire toute donnée personnelle de la question et du SQL avant de promouvoir.

### 2. Aucun SQL enregistré sans avoir été validé et exécuté

Le SQL passe par le validateur et le bac à sable, comme celui du LLM, à la création, à la modification et à la réactivation. Il est stocké normalisé, sans commentaire ni limite technique. Un saut de ligne, un caractère invisible ou une balise dans une valeur ou un nom est refusé : l'administrateur ne verrait pas une consigne cachée, et le LLM la lirait. Le moteur revalide chaque exemple quand il le charge et écarte ceux dont une vue ou une colonne a disparu. Il ne les exécute jamais : il les montre au LLM.

### 3. Pas de `pgvector`

La sélection reste lexicale (TF-IDF sur la question). Le data-model prévoyait un vecteur par exemple, mais il faudrait un modèle d'embeddings, donc un fournisseur de plus, pour quelques dizaines de questions courtes au vocabulaire commun. À revoir si le banc montre que les exemples choisis sont mauvais.

### 4. Prise en compte à chaud

Chaque processus compare la version des exemples à celle de son moteur, avec le catalogue (ADR 0009 §6), à l'occasion d'une question et toutes les 10 s au plus. Un exemple ajouté remplace l'exemple livré de même question, qui revient quand on le retire. Il sert aussi quand la même question est reposée, puisqu'il la corrige ; un exemple livré, lui, reste écarté dans ce cas (règle du banc).

## Conséquences

- Les exemples entrent dans l'empreinte `strategy_hash` : une réponse dit avec quels exemples elle a été produite. Le banc d'évaluation n'utilise que les exemples livrés, versionnés avec le code.
- 300 exemples au plus, question de 500 caractères et SQL normalisé de 2 000. Dans un prompt, les exemples prennent 4 000 octets au plus (environ 1 000 tokens, contre 300 pour les exemples livrés) ; ceux qui dépassent sont omis. Des exemples longs éloignent donc de la moyenne visée par NF4.
- Les exemples figurent dans le message système, entre balises : un administrateur malveillant pourrait orienter les réponses. Risque accepté : il peut déjà ouvrir et fermer les comptes.
- Les exemples livrés ne se modifient pas dans l'interface ; on les remplace en ajoutant la même question.
