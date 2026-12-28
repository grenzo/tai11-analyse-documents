#!/usr/bin/env bash
# Recette du déploiement (F49 à F51) sur une machine Linux jetable : CI ou machine virtuelle.
# EFFACE toute installation de TAI 11 présente sur la machine.
#   deploy/recette.sh --machine-jetable [--avec-docker]
set -euo pipefail
[ "${1:-}" = --machine-jetable ] || { sed -n '2,4p' "$0"; exit 2; }
cd "$(dirname "$0")/.."
compose=(docker compose -f deploy/compose.yaml)
travail="$(mktemp -d)"
# shellcheck disable=SC2154
trap 'fin=$?; [ $fin = 0 ] || "${compose[@]}" logs --tail 40; rm -rf "$travail"; exit $fin' EXIT

titre() { printf '\n######## %s\n' "$*"; }
ok() { echo "  ok : $*"; }
rate() { echo "  ÉCHEC : $*" >&2; exit 1; }
verifier() { local nom="$1"; shift; if "$@"; then ok "$nom"; else rate "$nom"; fi; }
# Un refus ne compte que pour la raison attendue : une panne quelconque ne prouve rien.
refuser() {
  local nom="$1" raison="$2" sortie; shift 2
  if sortie="$("$@" 2>&1)"; then rate "$nom : accepté"; fi
  if grep -q "$raison" <<<"$sortie"; then ok "$nom"; else rate "$nom, autre erreur : $sortie"; fi
}

site=https://localhost
http() { curl -sS --cacert "$travail/autorite.crt" -b "$travail/cookies" -c "$travail/cookies" "$@"; }
code() { http -o /dev/null -w '%{http_code}' "$@"; }
python() { "${compose[@]}" exec -T api python "$@"; }
sql() { "${compose[@]}" exec -T db psql -qAtU tai11 -d tai11 -c "$1"; }
connexion() {
  http -fX POST "$site/api/v1/auth/login" -H 'Content-Type: application/json' \
    -d "{\"email\": \"$email\", \"password\": \"$TAI_NEW_PASSWORD\"}" >"$travail/session.json"
  jeton="$(grep -o '"csrf_token": *"[^"]*"' "$travail/session.json" | cut -d'"' -f4)"
}
# Schéma, droits et données, sous une forme comparable ; sans le jeton aléatoire de pg_dump.
empreinte() {
  "${compose[@]}" exec -T db pg_dump -U tai11 --create tai11 | grep -Ev '^\\(un)?restrict ' |
    grep -v '^SELECT pg_catalog.setval' | LC_ALL=C sort >"$1"
}

# Compose exige ces deux variables même pour effacer, et deploy/.env peut manquer.
POSTGRES_PASSWORD=- TAI_SITE=- "${compose[@]}" --profile outils down -v --remove-orphans 2>/dev/null || true
rm -rf deploy/.env deploy/sauvegardes
email=recette@example.org
TAI_NEW_PASSWORD="$(od -An -N16 -tx1 /dev/urandom | tr -d ' \n')"
export TAI_NEW_PASSWORD
# Boucle locale seulement : la recette n'expose rien, et des runners GitHub ont déjà un service sur 127.0.0.2:443.
export TAI_BIND=127.0.0.1
mkdir "$travail/fiches"
chmod 755 "$travail" "$travail/fiches"
find documents_brut -name '*.pdf' | LC_ALL=C sort | head -2 | while read -r f; do cp "$f" "$travail/fiches/"; done
chmod 644 "$travail"/fiches/*

titre "Installation en une commande (F49)"
debut=$SECONDS
deploy/installer.sh --site localhost --tls-interne --moteur fake --admin "$email" --corpus "$travail/fiches" "${@:2}"
ok "installé en $((SECONDS - debut)) s"
verifier "deploy/.env illisible par les autres comptes" [ "$(stat -c %a deploy/.env)" = 600 ]

titre "HTTPS, en-têtes, session"
"${compose[@]}" exec -T caddy cat /data/caddy/pki/authorities/local/root.crt >"$travail/autorite.crt"
verifier "HTTP redirigé vers HTTPS" [ "$(curl -s -o /dev/null -w '%{redirect_url}' http://localhost/)" = "$site/" ]
http -fD "$travail/entetes" -o "$travail/page.html" "$site/"
verifier "interface servie" grep -q 'id="root"' "$travail/page.html"
verifier "politique CSP" grep -qi "^content-security-policy: default-src 'none'; script-src 'self';" "$travail/entetes"
verifier "HSTS" grep -qi '^strict-transport-security:' "$travail/entetes"
verifier "API jointe par Caddy, comptes actifs" [ "$(http -f "$site/api/health" | grep -c '"accounts": *"on"')" = 1 ]
verifier "question refusée sans session" [ "$(code -X POST "$site/api/v1/questions" -H 'Content-Type: application/json' -d '{"question": "Combien ?"}')" = 401 ]
connexion
verifier "cookie __Host-, Secure" grep -q '__Host-' "$travail/cookies"
verifier "question avec session" [ "$(code -X POST "$site/api/v1/questions" -H 'Content-Type: application/json' -H "X-CSRF-Token: $jeton" -d '{"question": "Combien de femmes ?"}')" = 200 ]
document="$(sql 'SELECT min(id) FROM raw.documents')"
head -c 2000000 /dev/zero | tr '\0' ' ' >"$travail/gros.json"
verifier "gros corps JSON refusé" [ "$(code -X POST "$site/api/v1/auth/login" -H 'Content-Type: application/json' --data-binary "@$travail/gros.json")" = 413 ]
verifier "PDF d'origine servi" [ "$(code "$site/api/v1/documents/$document/pdf")" = 200 ]
for _ in 1 2 3; do
  code -H 'X-Forwarded-For: 203.0.113.9' -X POST "$site/api/v1/auth/login" -H 'Content-Type: application/json' \
    -d '{"email": "inconnu@example.org", "password": "mauvais-mot-de-passe"}' >/dev/null
done
verifier "adresse du client non falsifiable" [ "$(sql "SELECT count(*) FROM app.tentatives_connexion WHERE ip::text LIKE '203.0.113.9%'")" = 0 ]

titre "Cloisonnement"
sortir="import socket; socket.create_connection(('1.1.1.1', 443), 5)"
verifier "API reliée à Internet (témoin)" python -c "$sortir"
refuser "worker sans accès à Internet" 'unreachable' "${compose[@]}" exec -T worker python -c "$sortir"
refuser "base sans port publié" 'refused' bash -c '</dev/tcp/127.0.0.1/5432'
# connecter SERVICE COMPTE VARIABLE : ouvre la base depuis un service en marche.
connecter() {
  MDP="$(sed -n "s/^$3=//p" deploy/.env)" "${compose[@]}" exec -T -e MDP "$1" python -c \
    "import os, psycopg; psycopg.connect(host='db', dbname='tai11', user='$2', password=os.environ['MDP'], connect_timeout=5)"
}
verifier "compte du moteur admis depuis l'API (témoin)" connecter api nl2sql_reader NL2SQL_READER_PASSWORD
refuser "compte du moteur refusé depuis le worker" 'no pg_hba.conf entry' connecter worker nl2sql_reader NL2SQL_READER_PASSWORD
refuser "compte propriétaire refusé depuis l'API" 'no pg_hba.conf entry' connecter api tai11 POSTGRES_PASSWORD
refuser "système de fichiers en lecture seule" 'Read-only' python -c "open('/opt/tai11/essai', 'w')"

verifier "purge quotidienne faite" grep -q 'Purge : ' <("${compose[@]}" logs purge)

titre "Redémarrage après une panne (F51)"
for service in api worker db caddy; do
  conteneur="$("${compose[@]}" ps -q "$service")"
  avant="$(docker inspect -f '{{.RestartCount}}' "$conteneur")"
  case "$service" in
    api | worker) "${compose[@]}" exec -T "$service" python -c 'import os; os.kill(1, 15)' || true ;;
    db) "${compose[@]}" exec -T -u postgres db bash -c 'kill -INT 1' || true ;;
    caddy) "${compose[@]}" exec -T caddy kill -TERM 1 || true ;;
  esac
  for _ in $(seq 60); do
    [ "$(docker inspect -f '{{.RestartCount}}' "$conteneur")" -gt "$avant" ] && break
    sleep 1
  done
  verifier "$service relancé" [ "$(docker inspect -f '{{.RestartCount}}' "$conteneur")" -gt "$avant" ]
done
"${compose[@]}" up -d --wait
verifier "session encore valable après les pannes" [ "$(code "$site/api/v1/auth/me")" = 200 ]

titre "Sauvegarde, sinistre, restauration (F50)"
empreinte "$travail/avant.sql"
"${compose[@]}" exec -T sauvegarde bash /sauvegarder.sh maintenant
archive="$(find deploy/sauvegardes -name 'tai11-*.tar' | LC_ALL=C sort | tail -1)"
verifier "archive illisible par les autres comptes" [ "$(stat -c %a "$archive")" = 600 ]
cp "$archive" "$travail/abimee.tar"
milieu=$(($(tar -xOf "$archive" base.dump | wc -c) / 2))
printf 'octets abîmés' | dd of="$travail/abimee.tar" bs=1 seek="$milieu" conv=notrunc status=none
refuser "archive abîmée" "rien n'a été modifié" deploy/restaurer.sh "$travail/abimee.tar" --oui
verifier "service intact après ce refus" [ "$(code "$site/api/v1/auth/me")" = 200 ]
sql 'DROP SCHEMA app CASCADE; DROP SCHEMA core CASCADE; GRANT TEMPORARY ON DATABASE tai11 TO PUBLIC'
"${compose[@]}" exec -T worker sh -c 'rm -f /donnees/pdf/*.pdf'
verifier "sinistre constaté" [ "$(code "$site/api/v1/auth/me")" != 200 ]
deploy/restaurer.sh "$archive" --oui
empreinte "$travail/apres.sql"
verifier "schéma, droits et données identiques" diff "$travail/avant.sql" "$travail/apres.sql"
connexion
verifier "connexion après restauration" [ "$(code "$site/api/v1/auth/me")" = 200 ]
verifier "PDF d'origine restauré" [ "$(code "$site/api/v1/documents/$document/pdf")" = 200 ]

titre "Mise à jour : relancer l'installation"
sauvegardes="$(find deploy/sauvegardes -name '*.tar' | wc -l)"
sleep 1
deploy/installer.sh >"$travail/maj.log" 2>&1 || { cat "$travail/maj.log"; rate "mise à jour"; }
verifier "sauvegarde faite avant la mise à jour" [ "$(find deploy/sauvegardes -name '*.tar' | wc -l)" -gt "$sauvegardes" ]
verifier "compte conservé" [ "$(code "$site/api/v1/auth/me")" = 200 ]
titre "Recette réussie"
