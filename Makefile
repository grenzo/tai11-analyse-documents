# Cibles du projet. Sous Linux, macOS ou dans le conteneur de développement :
# `make <cible>`. Sous Windows (ni make ni Node sur l'hôte) : `scripts\dev.ps1 <cible>`.
SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := help

UV ?= uv
COMPOSE ?= docker compose -f compose.dev.yaml
FRONTEND := $(wildcard frontend/package.json)
NOM1 ?= NOM1
NOM2 ?= NOM2

.PHONY: help setup hooks sync lint format typecheck test-unit test test-integration test-adversarial \
	check frontend-check openapi api dev api-types up down e2e bench bench-report bench-test ingest ingest-reload ingest-reextract worker oracle qualite deploy zip

help: ## Liste les cibles disponibles
	@grep -hE '^[a-z0-9-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "} {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

# --- Installation ------------------------------------------------------------
setup: sync ## Installe toutes les dépendances (Python, frontend)
ifneq ($(FRONTEND),)
	cd frontend && npm ci
endif

hooks: sync ## Installe les hooks pre-commit (à lancer là où l'on commite, en général l'hôte)
	$(UV) run pre-commit install

sync: ## Synchronise l'environnement Python avec uv.lock (rapide s'il est à jour)
	@$(UV) sync --all-packages --frozen --quiet

# --- Vérifications -----------------------------------------------------------
lint: sync ## ruff (lint + format vérifié)
	$(UV) run ruff check .
	$(UV) run ruff format --check .

format: sync ## Formate le code Python
	$(UV) run ruff check --fix .
	$(UV) run ruff format .

typecheck: sync ## mypy strict sur les paquets
	$(UV) run mypy

test-unit: sync ## Tests unitaires (sans base de données)
	$(UV) run pytest -q -m "not integration and not adversarial"

test-integration: sync ## Tests d'intégration (PostgreSQL requis : make up)
	$(UV) run pytest -q -m integration

test-adversarial: sync ## Corpus adversarial du validateur SQL (NF6)
	$(UV) run pytest -q -m adversarial

test: sync ## Tous les tests Python, avec couverture (seuil 80 % sur nl2sql)
	$(UV) run pytest -q --cov --cov-fail-under=80

# Réinstalle quand le verrou a changé, pas seulement quand le dossier manque.
frontend/node_modules/.package-lock.json: frontend/package-lock.json
	cd frontend && npm ci && touch node_modules/.package-lock.json

frontend-check: frontend/node_modules/.package-lock.json ## Lint, typage, tests et build du frontend
ifneq ($(FRONTEND),)
	cd frontend && npm run lint && npm run typecheck && npm test && npm run build && npm run api:check
else
	@echo "Pas encore de frontend : vérification ignorée."
endif

check: lint typecheck test-unit frontend-check ## Vérification complète avant une PR

openapi: sync ## Régénère l'instantané OpenAPI après un changement voulu du contrat
	$(UV) run tai-api-openapi

# --- Exécution ---------------------------------------------------------------
api: sync ## Lance l'API en mode développement (http://localhost:8000/docs)
	$(UV) run uvicorn tai_api.app:create_app --factory --reload --host 0.0.0.0 --port 8000

dev: sync frontend/node_modules/.package-lock.json ## API + interface en mode développement (http://localhost:5173)
	$(UV) run uvicorn tai_api.app:create_app --factory --reload --host 0.0.0.0 --port 8000 & \
	cd frontend && npm run dev

api-types: ## Régénère les types TypeScript du client à partir de l'instantané OpenAPI
	cd frontend && npm run api:types

up: ## Démarre PostgreSQL (à lancer sur l'hôte)
	$(COMPOSE) up -d --wait db

down: ## Arrête les services de développement
	$(COMPOSE) down

# --- Données : ingestion des fiches (phase 3) ---------------------------------
ingest: sync ## Importe les PDF de documents_brut/ dans PostgreSQL (DOCS=… pour un autre dossier)
	$(UV) run tai-ingest $(or $(DOCS),documents_brut)

worker: sync ## Traite les imports demandés par l'interface (rôle ingest_rw)
	$(UV) run tai-ingest-worker

ingest-reload: sync ## Recharge core.fait_valeur après une mise à jour du catalogue d'indicateurs
	$(UV) run tai-ingest --recharger-faits

ingest-reextract: sync ## Relit les fiches importées par une version plus ancienne de l'extracteur (DOCS=…)
	$(UV) run tai-ingest --reextraire $(or $(DOCS),documents_brut)

oracle: sync ## Compare l'extraction au prototype sur tout le corpus (docs/ingestion/oracle.md)
	$(UV) run python ingestion/scripts/oracle.py

qualite: sync ## Mesure la qualité de l'extraction sur les pages annotées (docs/ingestion/qualite.md)
	$(UV) run python ingestion/scripts/qualite.py

# --- Banc d'évaluation (protocole : docs/benchmark/protocol.md, eval/README.md) --
MODELS ?= groq-gpt-oss-20b
STRATEGIES ?= s0,s2,s4,s6
RUNS ?= $(lastword $(sort $(wildcard eval/results/dev-*)))

bench: sync ## Matrice sur le jeu de dev (MODELS=… STRATEGIES=… ARGS="--sample 60 --ablations all")
	$(UV) run tai-eval run --models $(MODELS) --strategies $(STRATEGIES) $(ARGS)
	$(MAKE) bench-report

bench-report: sync ## Régénère docs/benchmark/report.md et rapport/figures/ (RUNS=dossiers de eval/results)
	$(UV) run tai-eval report --runs $(RUNS)

bench-test: sync ## Évaluation UNIQUE par configuration sur le jeu de test, après le gel du 24/01 (agrégats)
	$(UV) run tai-eval test --models $(MODELS) --strategies $(STRATEGIES) $(ARGS)

e2e: sync frontend/node_modules/.package-lock.json ## Parcours Playwright et audit axe (base jetable tai11_e2e ; make up d'abord)
	cd frontend && npx playwright install chromium && npm run e2e

deploy: ## Installe ou met à jour la production sur ce serveur (docs/guide-administrateur.md)
	deploy/installer.sh $(ARGS)

zip: ## Archive de rendu contrôlée : make zip NOMS=NOM1_NOM2
	python3 scripts/make_zip.py "$(NOMS)"
