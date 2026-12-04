# ADR 0003 — Organisation du dépôt et outillage de développement

- Statut : **accepté le 03/12/2026** (phase 2)
- Décideurs : équipe TAI 11
- Lié à : [ADR 0001](0001-refonte-ou-reprise.md), [SPEC](../../SPEC.md) NF14, NF16, NF17, [PLAN](../../PLAN.md) §2

## Contexte

La refonte ciblée (ADR 0001) remplace le stockage, le moteur et l'interface du prototype. Deux binômes vont travailler en parallèle sur des parties distinctes (données et IA, produit et déploiement), sur des postes Windows 11 où **ni Node ni make ne sont installés**, avec une CI GitHub sous Linux et un serveur de production Linux sans GPU. Le dépôt doit rester compréhensible et maintenable après le départ de l'équipe (NF17).

## Options étudiées

| Sujet | Options | Retenu |
|---|---|---|
| Structure | un seul paquet Python ; **monorepo à paquets indépendants** ; plusieurs dépôts | Monorepo : un dossier par paquet (`nl2sql/`, `backend/`, puis `ingestion/`, `llm/`, `eval/`), chacun avec son `pyproject.toml`, ses tests et son code dans `src/` |
| Dépendances Python | pip + requirements ; Poetry ; **uv (espace de travail)** | uv : un seul `uv.lock` pour tout le dépôt, résolution en secondes, Python 3.12 figé par `.python-version`, déjà utilisé pour l'audit |
| Outillage hors Python | installer Node sur chaque poste ; **conteneur de développement** | `.devcontainer/` (Python 3.12, uv, Node 24 LTS, client PostgreSQL, make), utilisable par VS Code ou en ligne de commande via `scripts/dev.ps1` |
| Orchestration des commandes | scripts épars ; justfile ; **Makefile** | Makefile (présent partout sous Linux et dans le conteneur) ; `scripts/dev.ps1` le relaie depuis Windows |
| Base de développement | SQLite ; PostgreSQL installé localement ; **PostgreSQL 16 + pgvector en conteneur** | `compose.dev.yaml`, port hôte 5433, même moteur qu'en production |
| Qualité | flake8 + black + isort ; **ruff** ; mypy | ruff (lint et format) et mypy strict ; pre-commit et CI appliquent les mêmes règles |

## Décision

```text
backend/        API FastAPI (paquet tai11-api, module tai_api)
nl2sql/         moteur Text-to-SQL (paquet tai11-nl2sql) : contrat v1, moteur simulé, puis pipeline S0–S6
ingestion/      extracteurs CTI/DEFI en plugins, migrations Alembic, chargement PostgreSQL, catalogue
llm/            (phase 4) abstraction des fournisseurs, cache, limiteur, coûts
eval/           (phase 5) banc d'évaluation ; eval/dataset/test/ illisible par Claude Code
frontend/       React 19 + TypeScript 5.9 + Vite 8, TanStack Query ; client typé généré depuis l'OpenAPI
deploy/         (phase 7) Compose de production, Caddy, sauvegardes
legacy/         prototype figé : mesure « avant » et oracle d'extraction
docs/           audit, ADR, API (instantané OpenAPI), modèle de menace, protocole du banc
scripts/        dev.ps1 / dev.sh (relais vers le conteneur), check-fast.sh (hook Stop)
documents_brut/ les 44 PDF publics du corpus
```

- **Contrat entre binômes** : `nl2sql/src/nl2sql/contract.py` (Pydantic) et son instantané `docs/api/openapi-v1.json`, comparé par un test. Le binôme B développe contre `nl2sql.fake.FakeEngine` jusqu'au jalon J4.
- **Vérifications** à trois niveaux, avec les mêmes outils : `scripts/check-fast.sh` (hôte, quelques secondes, hook Stop de Claude Code), `make check` (conteneur, complet), CI (Linux, plus l'image de développement et gitleaks sur tout l'historique).
- **Frontend** : TypeScript **5.9** (et non 7) avec **ESLint 9** + typescript-eslint (règles typées) + jsx-a11y (accessibilité, NF15). Au 03/12/2026, `openapi-typescript`, qui génère les types du client à partir du contrat, n'accepte que TypeScript 5, et `eslint-plugin-jsx-a11y` n'accepte pas encore ESLint 10. Le modèle Vite propose oxlint ; on garde ESLint, demandé par NF14, et seul à couvrir l'accessibilité dont on a besoin. Les types générés (`frontend/src/api/schema.d.ts`) sont vérifiés en CI contre l'instantané (`npm run api:check`) : l'interface ne peut pas diverger du contrat sans que la CI échoue.
- **Fins de ligne** LF partout (`.gitattributes`), sauf `*.ps1` en CRLF pour PowerShell 5.1.
- **Secrets** : `.env` (modèle `.env.example`), jamais commité ; gitleaks en pre-commit et en CI ; règles `deny` de Claude Code.

## Conséquences

- Chaque paquet se teste seul (`uv run pytest nl2sql/tests`), ce que demande la SPEC pour le moteur (« testable sans le web »).
- Les noms de fichiers de test doivent être uniques dans tout le dépôt : le mode d'import `importlib` de pytest créerait un module `nl2sql` pour le dossier `nl2sql/` et masquerait le paquet installé.
- Le premier `scripts\dev.ps1 check` construit l'image (≈ 2 min) ; les suivants réutilisent les volumes (environnement Python, caches, `node_modules`).
- Un nouveau paquet s'ajoute en trois lignes : dossier avec `pyproject.toml`, entrée dans `[tool.uv.workspace].members`, chemin dans `mypy_path` et `testpaths`.
