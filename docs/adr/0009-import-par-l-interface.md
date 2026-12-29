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
| `depot.demandes` | ajoute une demande (type, empreinte, nom, document, compte demandeur) et lit | lit, note le statut et l'issue ; ne peut pas créer de demande |
| vues `depot.documents`, `depot.anomalies` | lit | aucun droit |

Les droits sont posés colonne par colonne : l'API ne peut pas inscrire une issue, ni le worker un import. Les vues s'exécutent avec les droits du propriétaire : l'API lit l'état des documents sans droit sur `raw` ni `core`. Quelques imports par semaine ne justifient ni Redis ni Celery ; `FOR UPDATE SKIP LOCKED` et une interrogation toutes les 2 s suffisent.

### 2. L'API n'ouvre jamais un PDF

Elle reçoit **un fichier par requête, en corps brut** (`application/pdf`), vérifie la taille au fil de l'eau (20 Mo), l'en-tête `%PDF-` et l'empreinte, puis dépose `<sha256>.pdf` dans un dossier partagé et ajoute la demande. Le corps brut évite la dépendance `python-multipart` et son analyse d'un format de plus ; l'interface envoie plusieurs fichiers par plusieurs requêtes, ce qui donne aussi une progression et une erreur par fichier. Le nom d'origine, utile aux extracteurs et à l'utilisateur, passe par une liste blanche de caractères, revérifiée par le worker avant d'en faire un chemin (200 octets au plus : Linux compte en octets, pas en lettres).

Quatre réceptions à la fois par processus, 120 s chacune : des envois lents ou abandonnés ne remplissent ni le disque ni la table des fichiers ouverts. La file pleine est annoncée avant la réception.

### 3. Le worker extrait dans un processus jetable

`tai-ingest-worker` prend une demande à la fois, revérifie l'empreinte, et lance l'extraction dans un processus à part (`ingestion.isolated`), tué au bout de 300 s et limité à 200 pages, 50 000 valeurs et 2 Go de mémoire. Ce processus ne reçoit aucune variable d'environnement secrète et répond en JSON, relu champ par champ : un `pickle` renvoyé par un processus compromis exécuterait du code dans le worker. Tout échec est noté sur la demande ; seule une panne de la base arrête le worker. Les messages d'erreur internes vont au journal, pas aux utilisateurs. Une demande interrompue est reprise au redémarrage, deux fois au plus. Un verrou consultatif garantit un seul worker par base. Le worker refuse un rôle plus puissant qu'`ingest_rw`. Le processus d'extraction garde le compte système du worker : la vraie frontière est le conteneur, dont le réseau se limite à la base (déploiement, #24).

Le PDF déposé est supprimé dès qu'aucune demande ne l'attend ; un ménage, au démarrage puis chaque heure, retire les réceptions interrompues.

`tai-ingest-worker --reextraire` relit les PDF conservés après une correction de l'extracteur, avec le même rôle, le même verrou et la même isolation ; `tai-ingest`, qui a le rôle propriétaire, refuse de les relire.

### 4. Départager deux fiches, sans double comptage

Une seconde fiche pour la même école, source et campagne attend une décision (F4). « Retenir ce document » est une demande comme une autre : le worker active l'un et remet l'autre « à départager » dans une seule transaction. Aucun document n'est supprimé, et l'anomalie « document concurrent » suit le document écarté.

### 5. Servir les PDF

L'ingestion range chaque PDF sous son empreinte (`TAI_STORAGE_DIR`). `GET /api/v1/documents/{id}/pdf` l'ouvre à tout compte connecté, en ligne, à la page citée par `#page=`. Le chemin vient de l'empreinte lue en base, jamais d'un nom de fichier. Réimporter le corpus avec `TAI_STORAGE_DIR` range les PDF des documents déjà extraits, sans rien retraiter.

### 6. Le moteur suit les imports

Le moteur lit la liste des écoles et campagnes au démarrage. Après un import, chaque processus relit ce catalogue à la première question, avec une vérification toutes les 10 s au plus ; si la relecture échoue, l'ancien moteur continue.

## Conséquences

- L'API et le worker partagent un dossier où tous deux doivent pouvoir écrire et supprimer (même compte, ou groupe commun) : même machine, ou volume commun. C'est le cas du déploiement prévu (un VPS).
- Les demandes en échec restent affichées un jour ; la table n'est pas purgée (quelques lignes par semaine).
- Tout compte voit l'état de tous les documents et en ouvre les PDF : ce sont des fiches publiques des écoles, déjà citées dans les réponses.
- La file est bornée à 100 demandes (2 Go de dépôt au plus). Un éditeur peut la remplir : accepté, ce sont des collègues authentifiés, et chaque demande garde le compte qui l'a faite (`compte_id`, lisible par l'équipe en base seulement).
