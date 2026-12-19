# `backend/` — API FastAPI

Paquet `tai11-api` (module `tai_api`). Décisions : [ADR 0007](../docs/adr/0007-comptes-sessions-journal.md) (comptes, sessions, journal), [ADR 0008](../docs/adr/0008-tableaux-de-bord.md) (tableaux de bord), [ADR 0009](../docs/adr/0009-import-par-l-interface.md) (documents) ;
contrat des questions : [SPEC §8.1](../SPEC.md) et [`docs/api/openapi-v1.json`](../docs/api/openapi-v1.json) ; exigences : F1 à F6, F19, F33 à F37, F41 à F43, NF8, NF9.

```powershell
uv run uvicorn tai_api.app:create_app --factory --reload   # http://localhost:8000/docs
uv run tai-api-admin create-user --email admin@exemple.fr --role admin
uv run tai-api-admin purge                                 # conservation de 12 mois (NF9), chaque jour
uv run tai-api-openapi                                     # instantané du contrat, après un changement voulu
```

## Deux modes

| Mode | Activé par | Comportement |
|---|---|---|
| **Démonstration** (défaut) | rien | Questions anonymes, ni journal ni limite ; routes de comptes en `404 accounts_disabled` ; `GET /api/health` renvoie `"accounts": "off"`. Seulement avec le moteur simulé, sauf `TAI_ALLOW_ANONYMOUS_PIPELINE=true` sur un poste de développement. |
| **Comptes** | `TAI_DATABASE_URL` (rôle `app_rw`) et `TAI_PSEUDONYM_SECRET` | Connexion requise, jeton CSRF sur les requêtes qui écrivent, 30 questions par heure et par utilisateur, journal pseudonymisé, page d'administration. |

Pour essayer le mode comptes en développement (base migrée par `make ingest` ou `uv run tai-ingest --migrer-seulement`, avec `APP_RW_PASSWORD` défini) :

```bash
export TAI_DATABASE_URL=postgresql://app_rw:tai11-app-dev@127.0.0.1:5433/tai11
export TAI_PSEUDONYM_SECRET=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
export TAI_COOKIE_SECURE=false      # HTTP en local ; à laisser à true derrière HTTPS
uv run tai-api-admin create-user --email admin@exemple.fr --role admin
uv run uvicorn tai_api.app:create_app --factory --reload
```

## Routes

| Route | Anonyme | Lecteur | Éditeur | Admin | Rôle |
|---|---|---|---|---|---|
| `GET /api/health` | ✓ | ✓ | ✓ | ✓ | Sonde de vie (F51), mode des comptes |
| `POST /api/v1/auth/login` | ✓ | ✓ | ✓ | ✓ | Ouvre une session : cookie et jeton CSRF |
| `GET /api/v1/auth/me` | 401 | ✓ | ✓ | ✓ | Compte connecté et jeton CSRF (après un rechargement de page) |
| `POST /api/v1/auth/logout` | 401 | ✓ | ✓ | ✓ | Ferme la session |
| `POST /api/v1/questions` | 401 | ✓ | ✓ | ✓ | Question (contrat §8.1), inscrite au journal, 30 par heure |
| `POST /api/v1/questions/{request_id}/feedback` | 401 | ses questions | ses questions | ses questions | Retour 👍/👎 avec commentaire |
| `GET /api/v1/dashboards` | 401 | ✓ | ✓ | ✓ | Ses tableaux de bord et ceux partagés avec soi |
| `POST /api/v1/dashboards` | 401 | 403 | ✓ | ✓ | Crée un tableau de bord |
| `GET /api/v1/dashboards/{id}`, `GET …/widgets/{wid}/data` | 401 | siens ou partagés | siens ou partagés | siens ou partagés | Widgets et disposition ; données rejouées (F35), filtrées par `?ecole=&campagne=&source=&reseau_polytech=` (F36) |
| `PATCH /api/v1/dashboards/{id}`, `PUT …/layout`, `POST …/widgets`, `PATCH`, `DELETE …/widgets/{wid}` | 401 | 403 | les siens | les siens | Renommer, disposer (F34), épingler une de ses réponses par son `request_id` (F33) |
| `POST …/shares` | 401 | 403 | les siens | les siens | Partage en lecture, par adresse (F37) |
| `DELETE /api/v1/dashboards/{id}`, `GET …/shares`, `DELETE …/shares/{compte}` | 401 | les siens | les siens | les siens | Supprimer, voir et retirer les partages : ouvert à un ancien éditeur |
| `GET /api/v1/documents`, `GET …/{id}`, `GET …/{id}/issues`, `GET …/{id}/pdf`, `GET …/requests/{id}` | 401 | ✓ | ✓ | ✓ | État des documents et des demandes, anomalies (F5), PDF d'origine (F6, F28) |
| `POST /api/v1/documents?nom=…` (corps `application/pdf`), `POST …/{id}/activation` | 401 | 403 | ✓ | ✓ | Importer un PDF (F1) ; retenir une fiche parmi deux (F4) ; `202`, le worker fait la suite |
| `GET`, `POST /api/v1/admin/users`, `PATCH /api/v1/admin/users/{id}` | 401 | 403 | 403 | ✓ | Comptes et rôles (F41) |
| `GET /api/v1/admin/stats?days=30` | 401 | 403 | 403 | ✓ | Succès, abstention, coût, latences p50/p95 (F43) ; taux de succès = réponses (non vides ou vides) sur toutes les questions, erreurs comprises ; taux d'abstention = abstentions sur les questions qui n'ont pas échoué |
| `GET /api/v1/admin/feedback`, `POST …/feedback/{request_id}/handled` | 401 | 403 | 403 | ✓ | Retours négatifs à traiter |

En mode démonstration, seules les deux premières lignes et `POST /api/v1/questions` (anonyme) répondent. Les erreurs suivent la RFC 9457 (`application/problem+json`, champ `code` stable), sauf les `422` de validation des entrées, au format par défaut de FastAPI (`detail` : liste des champs refusés) :

| Code HTTP | `code` | Cas |
|---|---|---|
| 401 | `authentication_required`, `invalid_credentials` | pas de session ; identifiants refusés (même message dans tous les cas) |
| 403 | `forbidden`, `csrf_failed` | rôle insuffisant ; en-tête `X-CSRF-Token` absent ou faux |
| 404 | `not_found`, `accounts_disabled` | ressource inconnue ou d'un autre ; mode démonstration |
| 409 | `email_taken`, `last_admin`, `limit_reached`, `own_dashboard`, `replay_failed`, `not_pending` | adresse déjà prise ; dernier administrateur actif ; 50 tableaux par compte, 30 widgets ou 100 partages par tableau ; partage avec soi-même ; widget dont la requête ne s'exécute plus ; document qui n'attend pas de décision |
| 413 | `file_too_large` | PDF de plus de `TAI_MAX_UPLOAD_MB` |
| 415 | `unsupported_media_type`, `not_a_pdf` | connexion sans `Content-Type: application/json` ; import qui n'est pas un PDF |
| 422 | `invalid_name` | nom de fichier qui ne finit pas par `.pdf` |
| 429 | `too_many_refreshes` (plus de 4 widgets rafraîchis à la fois par compte), `rate_limited`, `question_in_progress`, `too_many_attempts`, `quota_exceeded` | 30 questions par heure ; 2 questions à la fois ; 10 échecs de connexion en 15 min (tous ceux-là avec l'en-tête `Retry-After`) ; quota du fournisseur |
| 503 | `busy`, `llm_unavailable`, `database_unavailable`, `import_unavailable` | trop de questions, de connexions ou de widgets rafraîchis en même temps, ou file d'import pleine ; panne du LLM ou de la base ; import non configuré |

## Configuration

Variables d'environnement (préfixe `TAI_`, lues aussi dans `.env`) :

| Variable | Défaut | Rôle |
|---|---|---|
| `TAI_ENGINE` | `fake` | `fake` (réponses enregistrées) ou `pipeline` (vrai moteur, voir le [README du moteur](../nl2sql/README.md)) |
| `TAI_DATABASE_URL` | (vide) | Base du schéma `app`, rôle `app_rw` ; vide = mode démonstration |
| `TAI_PSEUDONYM_SECRET` | (vide) | Clé HMAC des pseudonymes du journal, 32 caractères au moins ; la changer anonymise l'historique |
| `TAI_COOKIE_SECURE` | `true` | `false` seulement en HTTP local |
| `TAI_SESSION_HOURS` | `12` | Durée absolue d'une session |
| `TAI_QUESTIONS_PER_HOUR` | `30` | Limite par utilisateur (NF8) |
| `TAI_QUESTIONS_IN_FLIGHT` | `2` | Questions en cours à la fois par utilisateur (`429 question_in_progress` au-delà) |
| `TAI_ENGINE_CONCURRENCY` | `20` | Questions en cours à la fois par processus (`503 busy` au-delà) ; leurs requêtes SQL attendent leur tour, 8 à la fois, sous les 10 connexions de `nl2sql_reader` |
| `TAI_REPLAY_CONCURRENCY` | `2` | Widgets rafraîchis à la fois par processus (16 en cours ou en attente, puis `503 busy`) |
| `TAI_LOGIN_ATTEMPTS`, `TAI_LOGIN_ATTEMPTS_PER_IP`, `TAI_LOGIN_WINDOW_MINUTES` | `10`, `50`, `15` | Échecs de connexion admis par adresse, par IP, et fenêtre |
| `TAI_DEPOSIT_DIR` | (vide) | Dossier partagé avec le worker où l'API dépose les PDF ; vide : import désactivé |
| `TAI_STORAGE_DIR` | (vide) | Dossier des PDF importés, lu pour `GET …/pdf` |
| `TAI_MAX_UPLOAD_MB` | `20` | Taille maximale d'un PDF (T9) |
| `TAI_RETENTION_DAYS` | `365` | Conservation du journal (NF9) |
| `TAI_CORS_ORIGINS` | `["http://localhost:5173"]` | Origines autorisées (l'interface passe normalement par le proxy de Vite ou de Caddy, même origine) |
| `TAI_ALLOW_ANONYMOUS_PIPELINE` | `false` | Vrai moteur sans comptes, poste de développement seulement |

## Exploitation

- **Rôle** : l'API refuse de démarrer avec un rôle superutilisateur ou propriétaire ; utiliser `app_rw`.
- **Processus** : un seul avec le vrai moteur, car chacun peut ouvrir 8 connexions sous `nl2sql_reader`, qui en admet 10. Il suffit pour 20 personnes ([test de charge](../deploy/charge/README.md)).
- **Proxy** : derrière Caddy, lancer uvicorn avec `--forwarded-allow-ips=<IP de Caddy>` (jamais `*`), sinon la limite par IP s'applique à l'IP du proxy, c'est-à-dire à tout le monde.
- **Conservation** : `tai-api-admin purge` doit passer chaque jour (service `purge` de `deploy/compose.yaml`) ; sans elle, la conservation de 12 mois n'est pas tenue.

## Modules

| Module | Rôle |
|---|---|
| `app.py` | Construction de l'application, traduction des erreurs en problem+json |
| `settings.py` | Configuration validée au démarrage (secret exigé avec les comptes, vrai moteur derrière des comptes) |
| `routes/` | `questions.py` (contrat §8.1, journal, limite, retours), `auth.py` (connexion), `dashboards.py` (tableaux de bord), `documents.py` (import, état, PDF), `admin.py` (comptes, indicateurs, retours) |
| `auth.py` | Session par cookie, CSRF, rôles ordonnés (lecteur < éditeur < administrateur) |
| `security.py` | argon2id borné, jetons, pseudonymes HMAC |
| `accounts.py`, `journal.py`, `dashboards.py` | Accès au schéma `app` (SQLAlchemy Core) : comptes, sessions, tentatives ; journal, retours, statistiques, purge ; tableaux de bord, widgets, partages |
| `documents.py`, `freshness.py` | Dépôt des PDF, demandes et état par le schéma `depot` ; relecture du catalogue du moteur après un import |
| `db.py` | Modèle du schéma `app` ; les migrations `0005` et `0006` (chaîne Alembic de `ingestion/`) le créent, un test vérifie qu'ils concordent |
| `cli.py` | `tai-api-admin` : premier compte, mot de passe, purge |

## Vérifications

- `uv run pytest backend/tests -m "not integration"` : moteur simulé, mode démonstration, sécurité, réglages, instantané OpenAPI.
- `uv run pytest backend/tests -m integration` (avec `DATABASE_URL` et `APP_RW_PASSWORD`, jamais de valeur par défaut pour ce rôle commun au serveur) : base dédiée `<base>_test`, API connectée avec le rôle `app_rw` ; matrice de droits route par route et rôle par rôle, cookie, CSRF, limites, journal complet et pseudonymisé, retours, statistiques, purge, ligne de commande, concordance du modèle et des migrations ; tableaux de bord : chaque route essayée par un étranger, un destinataire et l'administrateur, épinglage, disposition, filtres, bornes.
