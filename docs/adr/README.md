# Décisions d'architecture (ADR)

Chaque choix structurant fait l'objet d'un ADR court : contexte, options, décision, conséquences. Ces documents alimentent la section « choix techniques » du rapport.

| N° | Titre | Statut | Date |
|---|---|---|---|
| [0001](0001-refonte-ou-reprise.md) | Refonte ciblée plutôt que reprise du prototype | accepté | 03/12/2026 |
| [0002](0002-fournisseurs-llm-gratuits.md) | Fournisseurs LLM gratuits et règles d'envoi des données | accepté | 03/12/2026 |
| [0003](0003-organisation-du-depot-et-outillage.md) | Organisation du dépôt et outillage de développement | accepté | 03/12/2026 |
| [0004](0004-modele-de-donnees.md) | Modèle de données : faits d'indicateurs et vues thématiques | accepté | 03/12/2026 |
| [0005](0005-client-llm-maison.md) | Client LLM maison sur la bibliothèque standard, plutôt que LiteLLM ou les SDK | accepté | 04/12/2026 |
| [0006](0006-pipeline-provenance-vote-confiance.md) | Pipeline S0–S6 : provenance dérivée du SQL, vote sur le résultat, abstention sans source | accepté | 04/12/2026 |
| [0007](0007-comptes-sessions-journal.md) | Comptes locaux, sessions en base, journal pseudonymisé et rôles de connexion séparés | accepté | 04/12/2026 |
| [0008](0008-tableaux-de-bord.md) | Tableaux de bord : requête reprise du journal, rejeu validé, filtres réécrits dans le SQL | accepté | 18/12/2026 |
| [0009](0009-import-par-l-interface.md) | Import par l'interface : file d'attente en base, worker séparé, extraction isolée | accepté | 18/12/2026 |
| [0010](0010-curation-des-exemples-few-shot.md) | Exemples few-shot curés dans l'interface, sélection lexicale conservée | accepté | 18/12/2026 |
| [0011](0011-deploiement-compose-caddy.md) | Déploiement : une machine, Docker Compose, Caddy, un réseau par usage | accepté | 19/12/2026 |

Modèle de nommage : `NNNN-titre-en-kebab-case.md`. Une décision remplacée n'est pas supprimée : son statut devient « remplacé par NNNN ».
