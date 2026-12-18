# ADR 0008 : tableaux de bord — requête reprise du journal, rejeu validé, filtres réécrits dans le SQL

- Statut : **accepté le 18/12/2026** (autonomie déléguée par l'équipe, consignée dans la PR)
- Décideurs : équipe TAI 11
- Lié à : SPEC F33 à F37 ; [modèle de menace](../threat-model.md) (T3 à T5, T8, T15) ; [ADR 0006](0006-pipeline-provenance-vote-confiance.md) et [ADR 0007](0007-comptes-sessions-journal.md) ; issues #18 et #20

## Contexte

Un utilisateur épingle une réponse dans un tableau de bord, le dispose, le rafraîchit, le filtre et le partage en lecture. La SPEC impose de stocker la requête validée et non le résultat (F35), et de propager des filtres aux widgets « dont la requête expose `ecole` » (F36). Restaient à trancher : d'où vient la requête stockée, ce qu'on vérifie quand on la rejoue, où le filtre s'insère dans le SQL, et qui a accès à quoi.

## Décisions

### 1. La requête épinglée vient du journal, jamais du navigateur

Épingler, c'est envoyer le `request_id` de sa réponse. Le serveur relit la requête dans `app.journal_questions`, à condition que la question soit celle de l'appelant et qu'elle ait un résultat ; sinon `404`. Accepter le SQL du navigateur aurait ouvert aux éditeurs une console SQL sur `analytics`, hors du journal et de la limite de débit.

Le widget **ne garde pas** le `request_id` : un tableau de bord désigne son propriétaire, et le journal un pseudonyme ; le lien entre les deux lèverait la pseudonymisation (F42). Risque résiduel, ajouté à T15 : le texte de la question et son SQL figurent dans les deux tables, et qui détient une copie de toute la base peut les rapprocher.

### 2. Rejouer, c'est revalider

La requête stockée repasse par `validate_sql`, puis par le bac à sable (rôle `nl2sql_reader`), comme celle d'une nouvelle question : le sceau d'une requête validée ne survit pas au processus qui l'a émis, les vues ont pu changer, et une base `app` altérée ne doit pas devenir un chemin d'exécution. Aucun appel au LLM. Les sources (F28) et les avertissements (F29) sont recalculés sur les données du moment. Une requête qui ne s'exécute plus donne `409 replay_failed`, avec une invitation à reposer la question.

### 3. Filtres : dans la requête quand c'est exact, autour sinon

| Cas | Écriture | Effet |
|---|---|---|
| La colonne de sortie est une simple colonne du SELECT externe | Condition ajoutée à son `WHERE` | Le filtre passe **avant** le tri et la limite : « les 5 écoles qui… » filtré sur le réseau Polytech rend les 5 premières du réseau. Dans un SELECT agrégé, une telle colonne est forcément une clé de regroupement : la valeur des groupes gardés ne change pas. |
| UNION, fonction de fenêtrage, `DISTINCT ON`, `ROLLUP`, colonne calculée | `SELECT * FROM (requête) WHERE …` | Le filtre s'applique aux lignes obtenues. Si la requête avait sa propre limite, l'avertissement `filter_after_limit` le dit. |
| La requête n'expose pas la colonne (« moyenne du réseau ») | Aucune | Filtre listé dans `filters_ignored`, avec l'avertissement `filter_ignored`. |

L'alternative, filtrer toutes les vues lues à tous les niveaux, aurait aussi filtré les moyennes du réseau ; mais elle change en silence le sens des comparaisons (« au-dessus de la moyenne » deviendrait « au-dessus de sa propre moyenne »). Un filtre affiché comme sans effet vaut mieux qu'un chiffre faux (A1).

Le moteur affiche souvent `nom_ecole` plutôt que le code : le filtre d'école passe par la vue `ecoles`, qui connaît les deux, et porte aussi le réseau Polytech. Les valeurs sont typées et vérifiées avant d'être écrites comme littéraux par sqlglot, et la requête filtrée est validée en entier. Si le filtre lui fait dépasser le plafond de complexité du validateur, il est abandonné et signalé.

### 4. Droits

- L'éditeur crée des tableaux et ne modifie que les siens. Le lecteur lit ceux qu'on partage avec lui. L'administrateur n'a pas d'accès particulier.
- Un compte qui n'est ni propriétaire ni destinataire reçoit `403` (critère de F37) ; les identifiants sont des UUID aléatoires, si bien que la différence avec `404` n'aide pas à deviner.
- Le partage désigne un compte par son adresse exacte ; une adresse inconnue ou un compte fermé donne `404`. Un éditeur peut donc tester l'existence d'un compte, adresse par adresse : accepté entre collègues authentifiés, et préféré à un annuaire de tous les comptes.

### 5. Charge

Les rejeux ont leurs propres places (`TAI_REPLAY_CONCURRENCY`, 2 à la fois par processus ; 16 en cours ou en attente, puis `503 busy`) : un tableau de 30 widgets ne prend ni les places des questions ni tous les fils de l'API. Avec les 8 places des questions, on reste aux 10 connexions de `nl2sql_reader` pour un processus. Bornes : 50 tableaux par compte, 30 widgets et 100 partages par tableau.

## Conséquences

- L'interface `Engine` gagne `replay` ; le contrat des questions (SPEC §8.1) ne change pas. Trois codes d'avertissement s'ajoutent, émis seulement par les widgets : `no_source`, `filter_ignored`, `filter_after_limit`.
- Avec deux processus uvicorn et le vrai moteur, les bornes par processus dépassent les 10 connexions de `nl2sql_reader` : à régler au déploiement (lot B5), soit un processus, soit des bornes divisées par deux.
- Quand un filtre s'applique autour de la requête, les sources citées restent celles de la requête non filtrée.
- L'export CSV et PNG (F38) se fera dans le navigateur, à partir des données déjà reçues (#20).
