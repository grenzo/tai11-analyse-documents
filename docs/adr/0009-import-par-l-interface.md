# ADR 0009 : import par l'interface — file d'attente en base, worker séparé, extraction isolée

- Statut : **accepté le 18/12/2026** (autonomie déléguée par l'équipe, consignée dans la PR)
- Décideurs : équipe TAI 11
- Lié à : SPEC F1 à F6, F28, UC1, UC4 ; [modèle de menace](../threat-model.md) (T4, T9) ; [ADR 0004](0004-modele-de-donnees.md), [ADR 0007](0007-comptes-sessions-journal.md) ; issues #18 et #21

## Contexte

Un éditeur dépose des PDF dans l'interface et suit leur extraction. Une extraction dure de 10 à 30 s et traite un fichier non fiable (T9) ; le rôle de l'API (`app_rw`) ne voit ni `raw` ni `core` (ADR 0007), et c'est `ingest_rw` qui y écrit. Il fallait donc relier deux processus aux droits disjoints.

## Décisions

### 1. Une table pour file d'attente, pas de courtier de messages

Le schéma `depot` (migration `0007`) est le seul point de rencontre de l'API et du worker :

| Objet | API (`app_rw`) | Worker (`ingest_rw`) |
|---|---|---|
| `depot.demandes` | ajoute une demande (type, empreinte, nom, document) et lit | lit, note le statut et l'issue ; ne peut pas créer de demande |
| vues `depot.documents`, `depot.anomalies` | lit | aucun droit |

Les droits sont posés colonne par colonne : l'API ne peut pas inscrire une issue, ni le worker un import. Les vues s'exécutent avec les droits du propriétaire : l'API lit l'état des documents sans droit sur `raw` ni `core`. Quelques imports par semaine ne justifient ni Redis ni Celery ; `FOR UPDATE SKIP LOCKED` et une interrogation toutes les 2 s suffisent.

### 2. L'API n'ouvre jamais un PDF

Elle reçoit **un fichier par requête, en corps brut** (`application/pdf`), vérifie la taille au fil de l'eau (20 Mo), l'en-tête `%PDF-` et l'empreinte, puis dépose `<sha256>.pdf` dans un dossier partagé et ajoute la demande. Le corps brut évite la dépendance `python-multipart` et son analyse d'un format de plus ; l'interface envoie plusieurs fichiers par plusieurs requêtes, ce qui donne aussi une progression et une erreur par fichier. Le nom d'origine, utile aux extracteurs et à l'utilisateur, passe par une liste blanche de caractères, revérifiée par le worker avant d'en faire un chemin.

### 3. Le worker extrait dans un processus jetable

`tai-ingest-worker` prend une demande à la fois, revérifie l'empreinte, et lance l'extraction dans un processus à part, tué au bout de 300 s et limité à 200 pages. Un PDF qui fait tomber l'extraction donne un échec lisible, pas un worker arrêté. Une demande interrompue est reprise au redémarrage, deux fois au plus. Un verrou consultatif garantit un seul worker par base. Le worker refuse un rôle plus puissant qu'`ingest_rw`. L'isolement réseau et les limites de mémoire relèvent du conteneur (déploiement, #24).

### 4. Départager deux fiches, sans double comptage

Une seconde fiche pour la même école, source et campagne attend une décision (F4). « Retenir ce document » est une demande comme une autre : le worker active l'un et remet l'autre « à départager » dans une seule transaction. Aucun document n'est supprimé.

### 5. Servir les PDF

L'ingestion range chaque PDF sous son empreinte (`TAI_STORAGE_DIR`). `GET /api/v1/documents/{id}/pdf` l'ouvre à tout compte connecté, en ligne, à la page citée par `#page=`. Le chemin vient de l'empreinte lue en base, jamais d'un nom de fichier. Réimporter le corpus avec `TAI_STORAGE_DIR` range les PDF des documents déjà extraits, sans rien retraiter.

### 6. Le moteur suit les imports

Le moteur lit la liste des écoles et campagnes au démarrage. Après un import, chaque processus relit ce catalogue à la première question, avec une vérification toutes les 10 s au plus ; si la relecture échoue, l'ancien moteur continue.

## Conséquences

- L'API et le worker partagent un dossier : même machine, ou volume commun. C'est le cas du déploiement prévu (un VPS).
- Les demandes en échec restent affichées un jour ; la table n'est pas purgée (quelques lignes par semaine).
- Tout compte voit l'état de tous les documents et en ouvre les PDF : ce sont des fiches publiques des écoles, déjà citées dans les réponses.
- La file est bornée à 100 demandes (2 Go de dépôt au plus). Un éditeur peut la remplir : accepté, ce sont des collègues authentifiés.
