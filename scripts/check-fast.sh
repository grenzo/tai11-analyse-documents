#!/usr/bin/env bash
# Vérification rapide : lint, format, typage et tests unitaires Python (sur
# l'hôte, avec uv), plus les vérifications frontend dans le conteneur si des
# fichiers frontend ont changé et que Docker répond.
#
# Lancée par le hook Stop de Claude Code (.claude/settings.json) : un échec
# renvoie le code 2 et le détail sur stderr, ce qui empêche de finir un tour
# sur du code cassé. Utilisable aussi à la main : bash scripts/check-fast.sh
#
# Ignorée si rien n'a changé depuis le dernier passage réussi (empreinte du
# commit courant, des modifications et des fichiers non suivis).
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

state_dir=.cache/check-fast
mkdir -p "$state_dir"

hook_input=""
if [ ! -t 0 ]; then
  hook_input="$(cat || true)"
fi

fingerprint() {
  {
    git rev-parse HEAD 2>/dev/null
    git diff HEAD --binary 2>/dev/null
    git ls-files --others --exclude-standard -z 2>/dev/null | xargs -0 -r git hash-object -- 2>/dev/null
  } | sha256sum | cut -d' ' -f1
}

stamp="$(fingerprint)"
if [ "$stamp" = "$(cat "$state_dir/ok" 2>/dev/null)" ]; then
  exit 0
fi

# Garde-fou contre les boucles : si le hook a déjà bloqué ce tour et que rien
# n'a changé depuis, on laisse finir en le signalant au lieu de bloquer encore.
if printf '%s' "$hook_input" | grep -q '"stop_hook_active": *true' \
  && [ "$stamp" = "$(cat "$state_dir/failed" 2>/dev/null)" ]; then
  echo "check-fast : toujours en échec, aucun changement depuis le dernier blocage." >&2
  exit 0
fi

report=""
run() {
  local name="$1"
  shift
  local output
  if ! output="$("$@" 2>&1)"; then
    report+=$'\n'"=== ÉCHEC : $name ==="$'\n'"$(printf '%s\n' "$output" | tail -n 60)"$'\n'
  fi
}

if ! command -v uv >/dev/null 2>&1; then
  echo "check-fast : uv est introuvable sur l'hôte (https://docs.astral.sh/uv/)." >&2
  exit 2
fi

run "ruff check" uv run --frozen ruff check .
run "ruff format" uv run --frozen ruff format --check .
run "mypy" uv run --frozen mypy
run "pytest (unitaires)" uv run --frozen pytest -q -p no:cacheprovider -m "not integration and not adversarial"

changed_frontend="$(
  {
    git diff HEAD --name-only -- frontend
    git ls-files --others --exclude-standard -- frontend
  } 2>/dev/null
)"
if [ -n "$changed_frontend" ] && [ -f frontend/package.json ]; then
  if docker info >/dev/null 2>&1; then
    run "frontend (conteneur)" docker compose -f compose.dev.yaml run --rm -T dev make frontend-check
  else
    echo "check-fast : frontend modifié mais Docker ne répond pas ; vérification frontend ignorée." >&2
  fi
fi

if [ -n "$report" ]; then
  printf '%s\n' "$stamp" >"$state_dir/failed"
  {
    echo "check-fast : la vérification rapide échoue, corriger avant de terminer."
    printf '%s\n' "$report"
  } >&2
  exit 2
fi

printf '%s\n' "$stamp" >"$state_dir/ok"
rm -f "$state_dir/failed"
exit 0
