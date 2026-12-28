# Images de production (ADR 0011), construites depuis la racine du dépôt par deploy/compose.yaml :
#   application : API, worker d'import, migrations, administration (un seul environnement Python)
#   web         : interface compilée, servie par Caddy
FROM ghcr.io/astral-sh/uv:0.14.0@sha256:63f073253f2826c7776cfd6072c08003422c4ada0ed87c7edc734ad2358f2c7f AS uv

FROM python:3.12-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS dependances
COPY --from=uv /uv /usr/local/bin/
ENV UV_PROJECT_ENVIRONMENT=/opt/tai11 UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1 UV_PYTHON_DOWNLOADS=never UV_NO_CACHE=1
WORKDIR /src
# Dépendances d'abord : elles ne sont réinstallées que si le verrou change.
COPY pyproject.toml uv.lock ./
COPY nl2sql/pyproject.toml nl2sql/
COPY backend/pyproject.toml backend/
COPY ingestion/pyproject.toml ingestion/
COPY llm/pyproject.toml llm/
# Le banc (eval/) n'entre pas dans l'image : son pyproject sert seulement à décrire l'espace de travail.
COPY eval/pyproject.toml eval/
RUN uv sync --package tai11-api --package tai11-ingestion --frozen --no-dev --no-install-workspace
COPY nl2sql nl2sql
COPY backend backend
COPY ingestion ingestion
COPY llm llm
RUN uv sync --package tai11-api --package tai11-ingestion --frozen --no-dev --no-editable

FROM python:3.12-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS application
COPY --from=dependances /opt/tai11 /opt/tai11
# Les volumes nommés prennent les droits de ces dossiers à leur création.
RUN useradd --system --uid 10001 --no-create-home --shell /usr/sbin/nologin tai11 \
    && install -d -o tai11 -g tai11 /donnees/depot /donnees/pdf /donnees/llm
# MALLOC_ARENA_MAX : sans lui, chaque fil garde sa réserve de mémoire (deploy/charge/README.md).
ENV PATH=/opt/tai11/bin:$PATH PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 MALLOC_ARENA_MAX=2
USER tai11
WORKDIR /donnees

FROM node:24-trixie-slim@sha256:dba4ec110a0d6a2f5c030319586a231e634325e344b80577e25f9cbf303aa6f7 AS interface
WORKDIR /src
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend .
# Les types sont vérifiés en CI ; ceux des tests demandent des fichiers absents d'ici.
RUN npx vite build

FROM caddy:2-alpine@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0 AS web
COPY deploy/Caddyfile /etc/caddy/Caddyfile
COPY --from=interface /src/dist /srv
