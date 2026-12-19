#!/usr/bin/env bash
# Test de charge (NF1, NF3) d'une installation « --site localhost », avec un modèle simulé.
# Crée 20 comptes et change deploy/.env le temps de l'essai : à réserver à une machine jetable.
#   deploy/charge/charge.sh --machine-jetable [délai médian d'un appel au modèle, en secondes]
set -euo pipefail
[ "${1:-}" = --machine-jetable ] || { sed -n '2,4p' "$0"; exit 2; }
delai="${2:-1.5}"
cd "$(dirname "$0")/../.."
compose=(docker compose -f deploy/compose.yaml)

cp -p deploy/.env deploy/.env.avant-charge
trap 'mv deploy/.env.avant-charge deploy/.env; docker rm -f tai11-modele >/dev/null 2>&1 || true' EXIT
sed -i -E '/^(TAI_QUESTIONS_PER_HOUR|TAI_LLM_LOCAL_URL|NL2SQL_MODEL)=/d' deploy/.env
cat >>deploy/.env <<'REGLAGES'
TAI_QUESTIONS_PER_HOUR=1000
TAI_LLM_LOCAL_URL=http://172.31.111.5:9000/v1
NL2SQL_MODEL=local-qwen3-4b
REGLAGES
deploy/installer.sh --moteur pipeline >/dev/null

MDP="$(od -An -N16 -tx1 /dev/urandom | tr -d ' \n')"
export MDP
for i in $(seq 20); do
  for commande in "create-user --role editeur" set-password; do
    # shellcheck disable=SC2086
    TAI_NEW_PASSWORD="$MDP" "${compose[@]}" exec -T -e TAI_NEW_PASSWORD api tai-api-admin $commande \
      --email "charge$i@example.org" >/dev/null 2>&1 || true
  done
done

docker rm -f tai11-modele >/dev/null 2>&1 || true
docker run -d --name tai11-modele --network tai11_public --ip 172.31.111.5 -e "DELAI_MEDIAN_S=$delai" \
  -v "$PWD/deploy/charge/modele_simule.py:/modele.py:ro" tai11-application python /modele.py >/dev/null

echo "Modèle simulé : $delai s par appel (médiane), deux appels par question ; $(nproc) processeurs."
code=0
docker run --rm -i --network host -e MDP -e DUREE grafana/k6:1.4.0 run --quiet - <deploy/charge/charge.js || code=$?
docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}' tai11-api-1 tai11-db-1 tai11-caddy-1
echo "Réglages remis dans deploy/.env ; relancer deploy/installer.sh pour les appliquer."
exit "$code"
