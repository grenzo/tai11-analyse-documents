# Image de développement : tout l'outillage du projet (Python 3.12 + uv,
# Node LTS, client PostgreSQL, make). Node n'existe pas sur les postes
# Windows de l'équipe : les vérifications frontend passent par cette image.
ARG PYTHON_VERSION=3.12
ARG NODE_MAJOR=24
ARG UV_VERSION=0.13.0

FROM node:${NODE_MAJOR}-trixie-slim AS node
FROM ghcr.io/astral-sh/uv:${UV_VERSION} AS uv

FROM python:${PYTHON_VERSION}-slim-trixie

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        bash ca-certificates curl git make postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
    && ln -s ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx
COPY --from=uv /uv /uvx /usr/local/bin/

# Bibliothèques système de Chromium, pour `make e2e` ; le navigateur se télécharge au premier lancement.
ARG PLAYWRIGHT_VERSION=1.66.1
RUN npx --yes playwright@${PLAYWRIGHT_VERSION} install-deps chromium \
    && rm -rf /var/lib/apt/lists/* /root/.npm

# Utilisateur non root (uid 1000, comme la plupart des postes Linux et la CI).
# Les volumes nommés (environnement Python, caches, node_modules) héritent
# des droits de ces dossiers à leur création.
RUN useradd --create-home --shell /bin/bash --uid 1000 dev \
    && mkdir -p /home/dev/.venv /home/dev/.cache/uv /home/dev/.cache/ms-playwright /workspace/frontend/node_modules \
    && chown -R dev:dev /home/dev /workspace

USER dev
ENV UV_PROJECT_ENVIRONMENT=/home/dev/.venv \
    UV_CACHE_DIR=/home/dev/.cache/uv \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PATH=/home/dev/.venv/bin:$PATH
WORKDIR /workspace
RUN git config --global --add safe.directory /workspace
