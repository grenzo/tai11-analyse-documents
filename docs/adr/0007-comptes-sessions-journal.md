# ADR 0007 : comptes locaux, sessions en base, journal pseudonymisé et rôles de connexion séparés

- Statut : **accepté le 04/12/2026** (autonomie déléguée par l'équipe, consignée dans la PR)
- Décideurs : équipe TAI 11
- Lié à : SPEC D4, F41 à F43, NF8, NF9 ; [modèle de menace](../threat-model.md) (T7, T8) ; [modèle de données](../data-model.md) §3.4 et §4 ; issues #12 et #18

## Contexte

La SPEC fixe des comptes locaux avec argon2id et trois rôles (D4, F41), un journal de chaque question où l'utilisateur est pseudonymisé de façon non réversible sans secret (F42), 30 questions par heure et 10 tentatives de connexion par 15 minutes (NF8), et une conservation de 12 mois (NF9). Restaient à trancher : la forme des sessions, la protection CSRF, la construction du pseudonyme, l'endroit où appliquer les limites, et le découpage des rôles PostgreSQL.

Contraintes : un seul serveur modeste, dont la mémoire est partagée avec PostgreSQL et un modèle local ; une interface servie sur la même origine que l'API ; aucune dépendance de plus si la bibliothèque standard et PostgreSQL suffisent.

## Options et décisions

### 1. Sessions : jeton opaque en base, plutôt qu'un JWT

| Option | Pour | Contre |
|---|---|---|
| JWT signé dans un cookie | sans état côté serveur | révocation impossible avant l'expiration (changement de rôle, compte fermé) sans liste noire, c'est-à-dire sans état |
| **Jeton aléatoire de 256 bits, dont la base garde le SHA-256** (retenu) | révocation immédiate (déconnexion, rôle changé, compte fermé, mot de passe changé) ; une fuite de la table ne donne aucun jeton utilisable | une requête par appel authentifié (indexée, négligeable devant un appel au LLM) |

Cookie `HttpOnly`, `SameSite=Strict`, `Path=/`, `Secure` avec le préfixe `__Host-` hors développement ; durée absolue de 12 heures (`TAI_SESSION_HOURS`). Une nouvelle connexion ferme la session précédente du navigateur (pas de fixation de session). Au plus 10 sessions par compte : les plus anciennes sont fermées, pour qu'un script muni d'un mot de passe volé ne remplisse pas la table.

### 2. CSRF : jeton par session dans un en-tête

Chaque session porte un second jeton aléatoire, rendu par la connexion et par `GET /api/v1/auth/me`. Toute requête qui écrit (POST, PATCH, PUT, DELETE) avec une session doit le renvoyer dans `X-CSRF-Token`, comparé en temps constant. `SameSite=Strict` suffirait sur les navigateurs récents ; le jeton couvre les autres et les sous-domaines du même site. La connexion, sans session, exige `Content-Type: application/json` (`415` sinon, vérifié par la route elle-même et non par la seule version de FastAPI) : un formulaire ou un `fetch` sans pré-vol d'un autre site ne peut pas en envoyer, et le pré-vol CORS est refusé hors des origines autorisées.

### 3. Mots de passe : argon2id aux paramètres minimaux de l'OWASP, calculs bornés

argon2id (`argon2-cffi`) avec 19 Mio, 2 passes et 1 fil. Les paramètres de la RFC 9106 (64 Mio, 3 passes, 4 fils) coûteraient 64 Mio par tentative : vingt tentatives simultanées suffiraient à épuiser la mémoire du serveur. Au plus 4 calculs ont lieu en même temps par processus (moins de 100 Mio) ; au-delà de 5 secondes d'attente, la requête reçoit `503 busy` au lieu d'occuper un fil. La route de connexion prend en plus l'une de ses 4 places **avant** toute connexion à la base (2 s d'attente au plus) : une rafale de tentatives n'occupe ni la réserve de connexions de l'API (10 par processus, 20 pour le rôle `app_rw` : 2 processus uvicorn au plus avec ces réglages) ni ses fils. Une empreinte jetable est vérifiée quand l'adresse est inconnue : la durée de la réponse ne dit pas quels comptes existent, et les trois refus (adresse inconnue, mot de passe faux, compte fermé) renvoient le même message. Mots de passe de 12 à 256 caractères ; empreintes recalculées à la connexion si les paramètres changent.

### 4. Pseudonyme du journal : HMAC-SHA256 de l'identifiant

`utilisateur = HMAC-SHA256(TAI_PSEUDONYM_SECRET, "utilisateur:<id>")`, tronqué à 128 bits. Un hachage sans clé de l'identifiant ou de l'adresse se renverserait par simple énumération ; avec la clé (32 caractères au moins, exigée au démarrage), le journal seul ne permet pas de retrouver la personne, et les statistiques par utilisateur restent possibles. Changer la clé rompt le lien avec l'historique : c'est le moyen d'anonymiser le journal existant.

### 5. Limites : dans PostgreSQL, plutôt qu'en mémoire ou dans Redis

| Limite | Mise en œuvre |
|---|---|
| 2 questions en cours à la fois par utilisateur (`TAI_QUESTIONS_IN_FLIGHT`) et 20 par processus (`TAI_ENGINE_CONCURRENCY` ; 8 avant le [test de charge](../../deploy/charge/README.md)) | Sans cette borne, un lecteur enverrait ses 30 questions d'un coup : chacune tient un fil jusqu'à 90 s. Leurs requêtes SQL passent à 8 à la fois (bac à sable), sous les 10 connexions de `nl2sql_reader`. Le compte des questions en cours se fait sous le même verrou que la limite horaire (lignes `en_cours` de moins de 5 minutes ; au-delà, une ligne est tenue pour abandonnée) : `429 question_in_progress`. La borne par processus est un sémaphore non bloquant pris avant la réservation : `503 busy`, sans entamer la limite horaire. |
| 30 questions par heure et par utilisateur (`TAI_QUESTIONS_PER_HOUR`) | La question est d'abord inscrite au journal (statut `en_cours`) dans une transaction qui compte les questions de l'heure sous un verrou consultatif propre à l'utilisateur : deux questions simultanées ne prennent pas toutes deux la dernière place. Les échecs (quota, panne) comptent. Réponse `429 rate_limited` avec `Retry-After`. |
| 10 échecs de connexion par adresse en 15 minutes (`TAI_LOGIN_ATTEMPTS`) | Chaque tentative est notée ; une tentative concurrente sur la même adresse est refusée tout de suite (verrou consultatif non bloquant), pour que des essais lancés en parallèle ne lisent pas tous le même compteur. `429 too_many_attempts`. |
| 50 échecs par adresse IP en 15 minutes (`TAI_LOGIN_ATTEMPTS_PER_IP`) | Plus large que la limite par adresse : le campus sort par peu d'adresses IP. Une adresse IPv6 compte pour son /64 (sinon, changer d'adresse dans son préfixe contournerait la limite) ; un client sans adresse compte comme « inconnue ». Derrière le proxy de production, uvicorn est lancé avec `--forwarded-allow-ips=<IP du proxy>`, jamais `*` (l'en-tête `X-Forwarded-For` serait alors falsifiable), et le proxy remplace l'en-tête reçu du client : sans cela, tous les clients partageraient l'IP du proxy et 50 échecs bloqueraient tout le monde. |

Seuls les **échecs** comptent dans les limites de connexion : c'est la lecture retenue de NF8 (« 10 tentatives de connexion par 15 min »), pour qu'un utilisateur qui se connecte souvent ne se bloque pas lui-même.

Le journal sert à la fois de trace (F42) et de compteur : une seule source de vérité, qui survit aux redémarrages et fonctionne avec plusieurs processus uvicorn. Un Redis aurait ajouté un service à exploiter pour quelques dizaines d'utilisateurs.

Revers assumé de la limite par adresse : un tiers peut bloquer un compte pendant 15 minutes en se trompant exprès. L'administrateur voit les tentatives dans `app.tentatives_connexion`, qui garde l'adresse saisie et l'IP **en clair** : c'est l'exception assumée à la pseudonymisation des journaux (NF9), parce que l'adresse est la clé de la limite et que l'enquête sur une attaque en a besoin. Elle est bornée : la purge quotidienne supprime ces lignes au bout d'un jour.

### 6. Rôles PostgreSQL : un rôle de connexion par composant

Le modèle de données prévoyait un rôle `tai11_app` commun à l'API et à l'ingestion. Il est découpé :

| Rôle | Droits | Composant |
|---|---|---|
| `app_rw` | lecture-écriture sur `app` (sauf `app.roles`, en lecture), rien d'autre | API |
| `ingest_rw` | lecture-écriture sur `raw` et `core`, rien sur `app` ni `analytics` | ingestion |
| `nl2sql_reader` | lecture des vues `analytics` (inchangé) | moteur |

Une faille de l'API ne donne ni l'écriture des faits ni la lecture des comptes à qui passerait par le moteur, et inversement. Les trois rôles sont créés sans droit de connexion par les migrations ; `tai-ingest` leur donne, à chaque migration, leur mot de passe depuis `NL2SQL_READER_PASSWORD`, `APP_RW_PASSWORD` et `INGEST_RW_PASSWORD` (vérificateur SCRAM calculé côté client) : aucun secret dans les migrations. Les migrations continuent de tourner avec le compte propriétaire de `DATABASE_URL`, et la commande `tai-ingest`, qui migre avant d'importer, aussi : `ingest_rw` servira au worker d'import de documents lancé par l'API (UC1, phase 6).

### 7. Contrôles au démarrage

L'API refuse de démarrer si `TAI_DATABASE_URL` désigne un rôle superutilisateur, propriétaire du schéma `app` ou lecteur des schémas d'ingestion : la séparation des rôles ne vaudrait plus rien. Les erreurs de configuration ne recopient pas les valeurs (l'URL et son mot de passe) ; les traces d'erreur SQL ne recopient pas les paramètres (empreintes, jetons, questions).

### 8. Mode démonstration sans comptes

Sans `TAI_DATABASE_URL`, l'API garde son comportement de la phase 2 : questions anonymes, ni journal ni limite, routes de comptes en `404 accounts_disabled`, et `GET /api/health` l'annonce (`"accounts": "off"`). Ce mode n'est admis qu'avec le moteur simulé : le vrai moteur (`TAI_ENGINE=pipeline`) exige des comptes, sauf `TAI_ALLOW_ANONYMOUS_PIPELINE=true` sur un poste de développement (T7 : chaque question coûte des appels au LLM).

## Autres choix par défaut

- **Matrice de droits** : le lecteur pose des questions et donne son avis sur les siennes ; l'administrateur gère les comptes, voit les indicateurs et traite les retours. L'éditeur a pour l'instant les droits du lecteur : l'import de documents et les tableaux de bord, qui lui reviennent, arrivent avec leurs routes.
- **Garde-fous de l'administration** : le dernier administrateur actif ne peut être ni rétrogradé ni fermé (`409 last_admin`, contrôle sérialisé par un verrou) ; changer le rôle, fermer un compte ou changer son mot de passe ferme ses sessions.
- **Retours** : un par question et par auteur, le dernier remplace le précédent et repasse « à traiter » ; la question d'un autre répond `404`, comme une question inconnue.
- **Premier compte** : `tai-api-admin create-user --role admin`, mot de passe lu sans écho ou dans `TAI_NEW_PASSWORD`, jamais sur la ligne de commande.
- **Conservation** : `tai-api-admin purge`, à planifier chaque jour, supprime le journal et ses retours de plus de 12 mois (`TAI_RETENTION_DAYS`), les sessions expirées et les tentatives de connexion de plus d'un jour.
- **Données minimales** : pas de date de dernière connexion (inutile à l'application, et elle aiderait à relier un pseudonyme à un compte) ; les adresses et IP des tentatives de connexion sont l'exception assumée, bornée à un jour.
- **Migration** : la création de l'extension `vector` exige un superutilisateur, et `tai-ingest` lit les PDF avec le compte qui migre. Acceptable tant que les PDF viennent de l'équipe ; avant l'import par les éditeurs (phase 6), l'import passera par `ingest_rw`, après une migration lancée à part.
- **Tables reportées** : `tableaux_de_bord`, `widgets`, `partages` et `exemples_few_shot` seront créées avec leurs routes ; l'extension pgvector est déjà installée, dans le schéma `app`, que `nl2sql_reader` ne voit pas.

## Conséquences

- Matrice de droits testée par rôle, route par route, contre PostgreSQL (`backend/tests/test_accounts_api.py`) ; droits exacts des trois rôles de connexion testés (`ingestion/tests/test_roles.py`).
- Le vrai moteur peut être exposé hors du poste de développement : la condition posée par l'[ADR 0006](0006-pipeline-provenance-vote-confiance.md) (limite de débit par utilisateur) est remplie, avec une borne sur les questions simultanées. Reste à planifier la purge quotidienne au déploiement (lot B5), sans quoi la conservation de 12 mois n'est pas tenue.
- L'interface doit gérer la connexion (`401`), le jeton CSRF et la limite (`429` avec `Retry-After`) : à faire avec les pages de la phase 6.
- À reprendre si le CAS de l'université devient disponible (D4) : il remplacerait `POST /api/v1/auth/login` et les mots de passe, le reste (sessions, rôles, journal) ne change pas.
