# TAI 11 — Analyse de documents complexes assistée par IA

[![CI](https://github.com/grenzo/tai11-analyse-documents/actions/workflows/ci.yml/badge.svg)](https://github.com/grenzo/tai11-analyse-documents/actions/workflows/ci.yml)

Poser une question en français sur les fiches officielles des écoles d'ingénieurs, et obtenir une réponse **juste, vérifiable et honnête sur sa propre fiabilité**.

> « Combien d'enseignants-chercheurs permanents à Marseille, Nice et Montpellier en 2026 ? »
> → un tableau et un graphique, ce que le système a compris, son niveau de confiance et pourquoi, la requête SQL exécutée, et un lien vers **la page du PDF** d'où vient chaque chiffre.

Projet de Travaux d'Application Industrielle (TAI n° 11) de 5e année d'informatique à Polytech Marseille, encadré par S. Ayache et J.-M. Latarjet (Aix-Marseille Université). Rendu le 27/01/2027, soutenance le 29/01/2027.

---

## Sommaire

1. [Le problème](#1-le-problème)
2. [Ce que fait le système](#2-ce-que-fait-le-système)
3. [État d'avancement](#3-état-davancement)
4. [Architecture](#4-architecture)
5. [Organisation du dépôt](#5-organisation-du-dépôt)
6. [Démarrage rapide](#6-démarrage-rapide)
7. [Commandes](#7-commandes)
8. [Qualité et sécurité](#8-qualité-et-sécurité)
9. [Documentation](#9-documentation)
10. [Contribuer](#10-contribuer)

---

## 1. Le problème

Chaque année, les écoles d'ingénieurs publient des fiches de données normalisées :

- les **fiches CTI**, certifiées pour la Commission des titres d'ingénieur (≈ 84 pages chacune) ;
- les **fiches DEFI**, Données des écoles françaises d'ingénieurs (CDEFI-CGE-CTI, ≈ 45 pages).

Elles contiennent tout ce qu'un responsable de formation veut comparer : effectifs, recrutement, réussite, insertion, salaires, international, accréditations… Mais ce sont des PDF : comparer dix écoles sur trois campagnes, c'est ouvrir trente fichiers et recopier des cases à la main.

Un **prototype** issu d'un stage de 4e année ([`legacy/`](legacy/)) montrait qu'un LLM peut générer des requêtes SQL à partir de questions en langage naturel. Son audit ([`docs/audit.md`](docs/audit.md)) a montré ses limites : 681 tables qui recopient la mise en page des PDF, des prompts de 5 000 à 7 500 tokens, un garde-fou SQL contournable, aucun test, et une application qui ne démarre pas telle quelle. Le projet en fait une **solution clé en main**, mesurée et déployée sur le serveur du département pour les collègues du réseau Polytech.

## 2. Ce que fait le système

| Bloc | Rôle | Points clés |
|---|---|---|
| **Ingestion** | PDF → base PostgreSQL normalisée | Extracteurs du prototype repris et testés ; un modèle en étoile centré sur les **indicateurs** (et non une table par section) ; provenance document + page de chaque valeur ; campagne lue dans le PDF, pas dans le nom de fichier |
| **Moteur Text-to-SQL** | Question → SQL sûr → résultat | Pipeline en étapes activables (intention, *schema linking*, few-shot, N candidats, validation `sqlglot`, exécution en lecture seule, auto-correction, vote) ; stratégies S0 à S6 comparées sur un banc de 150 à 200 questions avec intervalles de confiance |
| **Application web** | Informer l'usager, composer des tableaux de bord | « Ce que j'ai compris », badge de confiance expliqué, hypothèses, SQL repliable, sources cliquables, abstention honnête ; épinglage des réponses dans des tableaux de bord rafraîchissables |
| **Déploiement** | Installation en une commande | Docker Compose, HTTPS, sauvegardes testées, guides utilisateur et administrateur |

Choix de fond : **budget nul**. Le système fonctionne avec des modèles open-weight locaux et les offres gratuites des fournisseurs d'API ; seuls le schéma, la question et des exemples partent vers une API externe, **jamais les lignes de résultat** ([ADR 0002](docs/adr/0002-fournisseurs-llm-gratuits.md)).

## 3. État d'avancement

| Phase | Contenu | Statut |
|---|---|---|
| 0 — Audit | Prototype lancé, mesuré et cartographié ; ADR « refonte ou reprise » | ✅ (mesure « avant » en cours, [#2](https://github.com/grenzo/tai11-analyse-documents/issues/2)) |
| 1 — Spécification | [SPEC](SPEC.md) (F1–F53, NF1–NF17), [PLAN](PLAN.md), modèle de menace, protocole du banc | ✅ validée le 03/12/2026 |
| 2 — Fondations | Monorepo uv, conteneur de dev, CI, contrat de réponse v1, API et moteur simulés, squelette de l'interface | ✅ |
| 3 — Données | MCD/MLD, migrations, ingestion des 43 documents, qualité d'extraction mesurée | en cours : modèle de données ✅, ingestion ✅, vues `analytics` ✅, schéma `app` et rôles de connexion ✅ ; qualité d'extraction à venir |
| 4 — Moteur | Validateur SQL, rôle en lecture seule, pipeline S0–S6, confiance | en cours : validateur SQL, rôle `nl2sql_reader`, bac à sable et corpus adversarial de 77 requêtes ✅ ([#31](https://github.com/grenzo/tai11-analyse-documents/pull/31)) ; abstraction des fournisseurs LLM ✅ ([#34](https://github.com/grenzo/tai11-analyse-documents/pull/34)) ; pipeline S0–S6, provenance et confiance provisoire ✅ ([ADR 0006](docs/adr/0006-pipeline-provenance-vote-confiance.md)) ; calibration en phase 5 |
| 5 — Banc | 150–200 questions doublement validées, matrice modèles × stratégies, rapport | à venir |
| 6 — Interface | API complète, pages Question, Tableaux de bord, Documents, Administration | en cours : comptes et rôles, sessions, CSRF, journal pseudonymisé, limite de 30 questions par heure, routes d'administration ✅ ([ADR 0007](docs/adr/0007-comptes-sessions-journal.md)) ; API des tableaux de bord (épinglage, disposition, rafraîchissement, filtres, partage) ✅ ([ADR 0008](docs/adr/0008-tableaux-de-bord.md)) ; API des documents et worker d'import (dépôt, état, anomalies, départage, PDF source) ✅ ([ADR 0009](docs/adr/0009-import-par-l-interface.md)) ; curation des exemples few-shot ✅ ([ADR 0010](docs/adr/0010-curation-des-exemples-few-shot.md)) ; connexion et page Question ✅ ([captures](docs/captures/page-question/)) ; page Tableaux de bord ✅ ([captures](docs/captures/tableaux-de-bord/)) ; pages Documents ([captures](docs/captures/documents/)) et Administration ([captures](docs/captures/administration/)) ✅ ; parcours de bout en bout et audit d'accessibilité automatisés en CI (`make e2e`) ✅ |
| 7 — Déploiement | Production, charge, recette avec des collègues | en cours : installation, sauvegarde et restauration rejouées en CI ([ADR 0011](docs/adr/0011-deploiement-compose-caddy.md), [guide administrateur](docs/guide-administrateur.md)) ; [guide utilisateur](docs/guide-utilisateur.md) ; [test de charge](deploy/charge/README.md) à 20 utilisateurs ; restent la recette et le serveur du département |
| 8 — Livrables | Rapport, vidéo, poster, archive | à venir |

Suivi au jour le jour : [feuille de route (#26)](https://github.com/grenzo/tai11-analyse-documents/issues/26) et [jalons](https://github.com/grenzo/tai11-analyse-documents/milestones).
Ce que le projet n'a pas pu faire et ce qu'il faut pour une mise en service réelle à Polytech : [docs/reste-a-faire.md](docs/reste-a-faire.md).

## 4. Architecture

```mermaid
flowchart LR
  PDF[(PDF CTI / DEFI)] --> ING[ingestion/<br/>extracteurs en plugins]
  ING --> RAW[(raw<br/>documents, pages)]
  ING --> CORE[(core<br/>modèle en étoile<br/>fait_valeur + dimensions)]
  CORE --> ANA[(analytics<br/>vues commentées)]
  subgraph PG[PostgreSQL 16 + pgvector]
    RAW
    CORE
    ANA
    APP[(app<br/>comptes, tableaux de bord,<br/>journal, few-shot)]
  end
  UI[frontend/<br/>React + ECharts] -->|HTTPS| API[backend/<br/>FastAPI]
  API --> ENG[nl2sql/<br/>pipeline S0–S6]
  ENG -->|schéma + question| LLM[llm/<br/>Groq, Mistral, Gemini,<br/>local llama.cpp/Ollama]
  ENG -->|SELECT validé,<br/>rôle lecture seule| ANA
  API --> APP
  EVAL[eval/<br/>banc d'évaluation] --> ENG
```

- Le LLM ne voit que le schéma `analytics` : une douzaine de vues lisibles, commentées colonne par colonne, au lieu des 681 tables du prototype.
- Toute requête générée passe par **deux barrières indépendantes** : un validateur syntaxique (`sqlglot`) puis un rôle PostgreSQL en lecture seule avec délai maximal ([modèle de menace](docs/threat-model.md)).
- Chaque composant se connecte à PostgreSQL avec **son propre rôle** : `app_rw` (API, schéma `app`), `ingest_rw` (ingestion, `raw` et `core`), `nl2sql_reader` (moteur, vues `analytics`) ; les comptes de l'application (argon2id, rôles lecteur, éditeur, administrateur) et le journal pseudonymisé des questions vivent dans `app` ([ADR 0007](docs/adr/0007-comptes-sessions-journal.md)).
- Le frontend et l'API se parlent selon un **contrat versionné** ([SPEC §8.1](SPEC.md#81-contrat-de-réponse-de-lapi-v100-figé-le-03122026), [`docs/api/openapi-v1.json`](docs/api/openapi-v1.json)) ; un moteur simulé permet de développer l'interface avant que le vrai moteur soit prêt.

## 5. Organisation du dépôt

```text
.
├── backend/                API FastAPI (paquet tai11-api)
│   ├── src/tai_api/        application, routes (questions, comptes, tableaux de bord, documents, administration), sécurité, journal,
│   │                       schéma app, commande d'administration tai-api-admin, export OpenAPI
│   └── tests/              dont la matrice de droits par rôle, contre PostgreSQL
├── nl2sql/                 moteur Text-to-SQL (paquet tai11-nl2sql, testable sans le web)
│   ├── src/nl2sql/         contrat v1, pipeline S0–S6, validateur SQL, bac à sable, provenance, rejeu filtré, moteur simulé
│   │   ├── strategies/     stratégies S0 à S6 (YAML versionnés, hachés dans chaque réponse)
│   │   ├── examples/       exemples few-shot validés
│   │   └── fixtures/       réponses enregistrées : succès, vide, clarification, abstention
│   └── tests/              dont le corpus adversarial (77 requêtes hostiles)
├── ingestion/              PDF → PostgreSQL : extracteurs en plugins, migrations (dont schéma app et rôles), catalogue
├── llm/                    fournisseurs LLM (paquet tai11-llm) : configuration, cache, limiteur, coût, plafond
├── eval/                   banc d'évaluation (paquet tai11-eval) : jeu de questions, matrices, métriques, rapport
├── frontend/               interface React + TypeScript + Vite + ECharts (connexion, pages Question, Tableaux de bord, Documents et Administration)
│   └── src/api/            client typé, types générés depuis l'instantané OpenAPI
├── deploy/                 production : Compose, Caddy, installation, sauvegarde, restauration, recette
├── legacy/                 prototype d'origine, figé (mesure « avant », oracle d'extraction)
├── documents_brut/         les 44 PDF publics du corpus (19 écoles, campagnes 2024–2026)
├── docs/
│   ├── adr/                décisions d'architecture (contexte, options, décision, conséquences)
│   ├── api/                instantané OpenAPI du contrat
│   ├── audit/              données et scripts reproductibles de l'audit
│   ├── benchmark/          protocole du banc d'évaluation
│   ├── audit.md            état des lieux du prototype
│   ├── data-model.md       modèle de données (MCD, MLD, vues, rôles)
│   └── threat-model.md     menaces, parades et vérifications
├── scripts/                dev.ps1 / dev.sh (relais vers le conteneur), check-fast.sh (vérification rapide)
├── .devcontainer/          image de développement (Python, uv, Node, client PostgreSQL)
├── .github/workflows/      intégration continue
├── .claude/                configuration Claude Code : règles, hook, relecteurs, skills
├── compose.dev.yaml        PostgreSQL 16 + pgvector et conteneur d'outillage
├── Makefile                toutes les commandes du projet
├── pyproject.toml          espace de travail uv, réglages ruff, mypy, pytest
├── SPEC.md                 exigences et critères d'acceptation (définition de « fini »)
└── PLAN.md                 jalons, lots, risques
```

Les choix d'organisation sont justifiés dans l'[ADR 0003](docs/adr/0003-organisation-du-depot-et-outillage.md).

## 6. Démarrage rapide

### Prérequis

- [Git](https://git-scm.com/), [uv](https://docs.astral.sh/uv/) et [Docker](https://docs.docker.com/get-docker/) (Docker Desktop sous Windows).
- Rien d'autre : Python 3.12 est installé par uv, Node et make vivent dans le conteneur de développement.

### Installation et vérification

```powershell
git clone https://github.com/grenzo/tai11-analyse-documents.git
cd tai11-analyse-documents
copy .env.example .env            # Linux / macOS : cp .env.example .env
uv sync --all-packages            # environnement Python local (pour l'éditeur et les tests rapides)
.\scripts\dev.ps1 check           # vérification complète dans le conteneur (Linux/macOS : make check)
.\scripts\dev.ps1 up              # PostgreSQL 16 + pgvector sur 127.0.0.1:5433
```

Avec VS Code, « Reopen in Container » ouvre directement le projet dans le conteneur de développement.

### Lancer l'application et poser une question

```powershell
.\scripts\dev.ps1 dev           # API + interface dans le conteneur (Linux/macOS : scripts/dev.sh dev)
```

- Interface : http://localhost:5173
- Documentation interactive de l'API : http://localhost:8000/docs

L'API seule se lance aussi sur l'hôte, sans Docker : `uv run uvicorn tai_api.app:create_app --factory --reload`. Par défaut, l'API répond avec le **moteur simulé** (le vrai moteur s'active avec `TAI_ENGINE=pipeline`, une base ingérée, `NL2SQL_DATABASE_URL`, une clé de fournisseur et des comptes, ou bien `TAI_ALLOW_ANONYMOUS_PIPELINE=true` sur un poste de développement, exportés dans le terminal : le moteur lit ces variables dans l'environnement du processus, pas dans `.env` : voir le [README du moteur](nl2sql/README.md#utilisation)) : des réponses enregistrées, construites à partir de vraies valeurs des fiches. Le scénario dépend de mots-clés de la question, ce qui permet de voir tous les états de l'interface :

| La question contient… | Réponse simulée |
|---|---|
| (rien de particulier) | réponse à une valeur (indicateur chiffré) |
| « évolution », « trois » | réponse à plusieurs lignes (graphique en barres) |
| « 2019 », « aucun » | résultat vide, avec avertissement |
| « meilleure » | question de clarification à choix |
| « météo », « Geipi » | abstention motivée (hors périmètre) |
| « panne », « quota » | erreurs 503 et 429 au format `application/problem+json` |

```bash
curl -s http://localhost:8000/api/v1/questions -H "Content-Type: application/json" \
  -d '{"question": "Quelle est la meilleure école Polytech ?"}'
```

### Comptes, journal et administration

Sans configuration, l'API tourne en **mode démonstration** : questions anonymes, ni comptes ni journal (`GET /api/health` renvoie `"accounts": "off"`). Avec `TAI_DATABASE_URL` (rôle `app_rw`) et `TAI_PSEUDONYM_SECRET`, elle exige une connexion, protège les requêtes qui écrivent par un jeton CSRF, limite chaque utilisateur à 30 questions par heure, inscrit chaque question au journal sous un pseudonyme et ouvre les routes d'administration (comptes, indicateurs, retours, exemples few-shot). Le vrai moteur (`TAI_ENGINE=pipeline`) n'est admis qu'avec des comptes.

```bash
uv run tai-ingest --migrer-seulement                       # schéma app et mots de passe des rôles (APP_RW_PASSWORD…)
uv run tai-api-admin create-user --email admin@exemple.fr --role admin   # mot de passe demandé sans écho
```

Variables, routes, matrice de droits et codes d'erreur : [README du backend](backend/README.md).

## 7. Commandes

Sous Windows, remplacer `make <cible>` par `.\scripts\dev.ps1 <cible>` (même chose avec `scripts/dev.sh` sous Git Bash).

| Commande | Effet |
|---|---|
| `make help` | Liste les cibles |
| `make setup` | Installe toutes les dépendances (Python, frontend) |
| `make check` | Lint, format, typage, tests unitaires et frontend : à lancer avant chaque PR |
| `make test` | Tous les tests Python avec couverture (seuil 80 % sur `nl2sql` et `llm`) |
| `make test-integration` | Tests qui ont besoin de PostgreSQL (après `make up`) |
| `make test-adversarial` | Corpus de 77 requêtes hostiles contre le validateur, le rôle `nl2sql_reader` et le bac à sable (PostgreSQL requis) |
| `make dev` | API (port 8000) et interface (port 5173) en mode développement |
| `make api` | API seule sur le port 8000 |
| `make api-types` | Régénère les types TypeScript du client depuis l'instantané OpenAPI |
| `make ingest` | Importe les PDF de `documents_brut/` (migrations comprises ; idempotent) |
| `make ingest-reload` | Recharge les faits après une modification du catalogue d'indicateurs |
| `make ingest-reextract` | Relit les fiches du corpus déjà importées, après une correction de l'extracteur |
| `make worker` | Traite les imports demandés par l'interface (rôle `ingest_rw`) |
| `make oracle` | Compare l'extraction au prototype sur tout le corpus (`docs/ingestion/oracle.md`) |
| `make qualite` | Mesure précision, rappel et F1 de l'extraction sur les pages annotées (`docs/ingestion/qualite.md`) |
| `uv run tai-api-admin create-user --email … --role admin` | Crée un compte (rôles `lecteur`, `editeur`, `admin`) ; `set-password` change un mot de passe et ferme les sessions |
| `uv run tai-api-admin purge` | Applique la conservation de 12 mois au journal et supprime les sessions expirées (à planifier chaque jour) |
| `uv run nl2sql ask "…" --strategy s4` | Pose une question au vrai moteur depuis le terminal (`--json`, `--trace`, `--model`) ; voir aussi `nl2sql strategies` et `nl2sql schema` |
| `make up` / `make down` | Démarre / arrête PostgreSQL |
| `make openapi` | Régénère l'instantané du contrat après un changement voulu |
| `make e2e` | Parcours Playwright et audit axe, sur une base jetable `tai11_e2e` (moteur simulé, vrai import) ; `make up` d'abord. Image de développement antérieure à cette commande : `docker compose -f compose.dev.yaml build dev` |
| `make deploy ARGS="--site … --admin …"` | Installe ou met à jour la production sur le serveur où on la lance ([guide administrateur](docs/guide-administrateur.md)) |
| `deploy/recette.sh --machine-jetable` | Recette du déploiement sur une machine Linux jetable (celle de la CI) : installation, cloisonnement, pannes, restauration. **Efface** l'installation présente |
| `deploy/charge/charge.sh --machine-jetable` | Test de charge k6 : 20 utilisateurs, modèle de langage simulé ([résultats](deploy/charge/README.md)) |
| `make zip NOMS=NOM1_NOM2` | Archive de rendu `TAI_11_code_NOM1_NOM2.zip`, sans PDF, contrôlée (secrets, artefacts, contacts) |
| `make bench MODELS=… STRATEGIES=…` | Matrice du banc sur le jeu de dev, puis rapport ([eval/README.md](eval/README.md)) |
| `make bench-report` | Régénère `docs/benchmark/report.md` et les figures à partir des résultats |
| `make bench-test` | Jeu de test, **une seule fois** au gel du 24/01, métriques agrégées seulement |
| `bash scripts/check-fast.sh` | Vérification rapide sur l'hôte (quelques secondes), aussi lancée automatiquement par Claude Code |

## 8. Qualité et sécurité

- **Vérifications** : ruff (lint et format), mypy strict, pytest avec couverture ; ESLint (règles typées et accessibilité), TypeScript strict, Vitest ; parcours Playwright et audit axe ; à trois niveaux : `check-fast.sh` sur le poste, `make check` dans le conteneur, CI GitHub Actions (plus construction de l'image et recherche de secrets sur tout l'historique).
- **pre-commit** (`uv run pre-commit install`) : mêmes règles au moment du commit, plus gitleaks et contrôle des gros fichiers.
- **Secrets** : uniquement dans `.env` (jamais commité ; modèle documenté dans [`.env.example`](.env.example)).
- **Défense en profondeur** du moteur, **budget de tokens**, **données personnelles** : voir le [modèle de menace](docs/threat-model.md) et l'[ADR 0002](docs/adr/0002-fournisseurs-llm-gratuits.md).
- **Comptes** : mots de passe en argon2id, sessions en base révocables, cookies `HttpOnly` / `Secure` / `SameSite=Strict`, jeton CSRF, 10 échecs de connexion par adresse en 15 minutes, 30 questions par heure et par utilisateur, journal pseudonymisé par HMAC et conservé 12 mois ; matrice de droits testée route par route ([README du backend](backend/README.md), [ADR 0007](docs/adr/0007-comptes-sessions-journal.md)).
- **Moteur** : toute requête générée passe par le validateur, puis s'exécute avec le rôle `nl2sql_reader` dans une transaction en lecture seule annulée. Un job CI dédié rejoue le corpus adversarial et exige zéro violation ([README du moteur](nl2sql/README.md)).
- **Coûts** : plafond de dépense journalier à 0 $ par défaut, vérifié avant chaque appel ; quotas par modèle ; cache des réponses ; clés jamais écrites ni journalisées ([README de `llm/`](llm/README.md), [ADR 0005](docs/adr/0005-client-llm-maison.md)).

## 9. Documentation

| Document | Contenu |
|---|---|
| [SPEC.md](SPEC.md) | Personas, cas d'usage, exigences numérotées et critères d'acceptation, contrats d'interface |
| [PLAN.md](PLAN.md) | Jalons datés, lots des deux binômes, risques et plans B |
| [docs/reste-a-faire.md](docs/reste-a-faire.md) | Pour les encadrants : ce qui n'a pas pu être fait, décisions et gestes pour une mise en service réelle à Polytech |
| [docs/audit.md](docs/audit.md) | Audit chiffré du prototype : extraction, moteur, sécurité, dette technique |
| [docs/data-model.md](docs/data-model.md) | Modèle de données : MCD, MLD par schéma, vues `analytics`, rôles, cycle de vie d'un document |
| [backend/README.md](backend/README.md) | API : modes démonstration et comptes, routes et matrice de droits, codes d'erreur, variables, `tai-api-admin` |
| [ingestion/README.md](ingestion/README.md) | Ingestion : chaîne de traitement, plugins, migrations et rôles, oracle d'extraction |
| [nl2sql/README.md](nl2sql/README.md) | Moteur : pipeline S0–S6, couches de sécurité (validateur, rôle, bac à sable), commande `nl2sql`, tests |
| [llm/README.md](llm/README.md) | Fournisseurs LLM : configuration, cache, limites, coût et plafond, garanties testées |
| [docs/adr/](docs/adr/README.md) | Décisions d'architecture |
| [docs/threat-model.md](docs/threat-model.md) | Menaces (injection de prompt, SQL destructeur, exfiltration…), parades, vérifications |
| [docs/benchmark/protocol.md](docs/benchmark/protocol.md) | Protocole du banc d'évaluation (pré-enregistré avant les mesures) |
| [eval/README.md](eval/README.md) | Banc : commandes `tai-eval`, règles de notation, reprise après quota |
| [docs/api/openapi-v1.json](docs/api/openapi-v1.json) | Contrat de l'API, version 1 |
| [legacy/README.md](legacy/README.md) | Faire tourner le prototype d'origine |
| [CLAUDE.md](CLAUDE.md) | Consignes pour Claude Code (commandes, conventions, pièges) |

## 10. Contribuer

- Jamais de travail direct sur `main` : une branche par sujet (`feat/…`, `fix/…`, `docs/…`, `bench/…`), puis une PR relisible en 10 minutes, fusionnée quand la CI est verte.
- Commits et PR en français, courts, à l'impératif ou au nom (« Ajout de… », « Corrige… »).
- Une fonctionnalité qui n'est pas dans [SPEC.md](SPEC.md) y est d'abord ajoutée, ou n'est pas faite. Une décision structurante donne lieu à un ADR.
- Toute affirmation de fiabilité (« la stratégie X est meilleure ») s'appuie sur le banc d'évaluation, avec intervalle de confiance.

Le corpus est constitué de documents publics et agrégés. Le prototype d'origine est l'œuvre d'Alexandre Roullet ([`Lex0os/RAG_Polytech`](https://github.com/Lex0os/RAG_Polytech)).
