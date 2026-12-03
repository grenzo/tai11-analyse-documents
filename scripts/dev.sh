#!/usr/bin/env bash
# Lance une cible du Makefile dans le conteneur de développement (équivalent
# de scripts/dev.ps1 pour Git Bash, Linux et macOS).
#   scripts/dev.sh check | up | down | shell | dev | <cible du Makefile>
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
compose=(docker compose -f "$root/compose.dev.yaml")
target="${1:-help}"
shift || true

case "$target" in
  up) exec "${compose[@]}" up -d --wait db ;;
  down) exec "${compose[@]}" down ;;
  shell) exec "${compose[@]}" run --rm dev bash ;;
  dev) exec "${compose[@]}" run --rm --service-ports dev make dev ;;
  *) exec "${compose[@]}" run --rm dev make "$target" "$@" ;;
esac
