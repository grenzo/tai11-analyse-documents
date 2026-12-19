#!/usr/bin/env bash
# Installe ou met à jour TAI 11 sur un serveur Linux (F49). Peut être relancé sans risque.
#   deploy/installer.sh --site tai11.exemple.fr --admin prenom.nom@exemple.fr --corpus documents_brut
#   deploy/installer.sh                      # mise à jour, après un git pull
# Options :
#   --site <nom>      adresse du site ; « localhost » pour un essai (certificat interne)
#   --tls-interne     certificat de l'autorité interne de Caddy (nom ou adresse sans DNS public)
#   --moteur <m>      pipeline (défaut) ou fake (démonstration, sans modèle de langage)
#   --admin <email>   crée le premier compte administrateur (mot de passe demandé, ou TAI_NEW_PASSWORD)
#   --corpus <dossier>  importe les fiches PDF de ce dossier
#   --avec-docker     installe Docker s'il manque (Ubuntu 24.04, Debian 13 ou plus récents)
set -euo pipefail
depart="$PWD"
cd "$(dirname "$0")"
compose=(docker compose -f compose.yaml)
site='' tls='' moteur='' admin='' corpus='' avec_docker=''

erreur() { echo "Erreur : $*" >&2; exit 1; }
etape() { printf '\n== %s\n' "$*"; }

while [ $# -gt 0 ]; do
  case "$1" in
    --site) site="${2:?valeur attendue}"; shift ;;
    --tls-interne) tls='tls internal' ;;
    --moteur) moteur="${2:?valeur attendue}"; shift ;;
    --admin) admin="${2:?valeur attendue}"; shift ;;
    --corpus) corpus="$(cd "$depart" && realpath "${2:?valeur attendue}")"; shift ;;
    --avec-docker) avec_docker=1 ;;
    *) sed -n '2,12p' "$0"; erreur "option inconnue : $1" ;;
  esac
  shift
done
case "$moteur" in '' | pipeline | fake) ;; *) erreur "--moteur vaut pipeline ou fake" ;; esac
[[ "$site" =~ ^[A-Za-z0-9.-]*$ ]] || erreur "--site : un nom de domaine, sans https:// ni /"

if ! docker compose version >/dev/null 2>&1; then
  [ -n "$avec_docker" ] || erreur "Docker et Docker Compose sont requis (ou relancer avec --avec-docker)"
  etape "Installation de Docker"
  admin_systeme=(); [ "$(id -u)" = 0 ] || admin_systeme=(sudo)
  "${admin_systeme[@]}" apt-get update -q
  "${admin_systeme[@]}" apt-get install -yq docker.io docker-buildx docker-compose-v2 ||
    "${admin_systeme[@]}" apt-get install -yq docker.io docker-buildx docker-compose
  "${admin_systeme[@]}" systemctl enable --now docker
fi
docker info >/dev/null 2>&1 || erreur "Docker ne répond pas : démarrer le service, ou relancer avec sudo"
[ "$(docker version -f '{{.Server.Version}}' | cut -d. -f1)" -ge 25 ] || erreur "Docker 25 ou plus récent est requis"

etape "Configuration (deploy/.env)"
umask 077
regler() { # regler NOM VALEUR : remplace ou ajoute une ligne ; la valeur ne passe pas par sed
  local nouveau
  nouveau="$(mktemp .env.XXXXXX)"
  grep -v "^$1=" .env >"$nouveau" || true
  printf '%s=%s\n' "$1" "$2" >>"$nouveau"
  mv "$nouveau" .env
}
defini() { grep -q "^$1=." .env; }
secret() { od -An -N32 -tx1 /dev/urandom | tr -d ' \n'; }
[ -f .env ] || cp env.modele .env
chmod 600 .env
for nom in POSTGRES_PASSWORD NL2SQL_READER_PASSWORD APP_RW_PASSWORD INGEST_RW_PASSWORD TAI_PSEUDONYM_SECRET; do
  defini "$nom" || regler "$nom" "$(secret)"
done
[ -z "$site" ] || regler TAI_SITE "$site"
[ -z "$tls" ] || regler TAI_TLS "$tls"
[ -z "$moteur" ] || regler TAI_ENGINE "$moteur"
[ -z "${GROQ_API_KEY:-}" ] || regler GROQ_API_KEY "$GROQ_API_KEY"
defini TAI_UID || { regler TAI_UID "$(id -u)"; regler TAI_GID "$(id -g)"; }
defini TAI_SITE || erreur "indiquer l'adresse du site avec --site"
sauvegardes="$(sed -n 's/^TAI_BACKUP_DIR=//p' .env)"
mkdir -p "${sauvegardes:-./sauvegardes}" certs # créés par Docker, ils seraient à root
chmod 755 certs     # lu par Caddy, dont le compte n'a aucun privilège
chmod a+r pg_hba.conf # lu par le compte postgres du conteneur
if ! grep -q '^TAI_ENGINE=fake' .env && ! grep -Eq '^(GROQ|MISTRAL|GEMINI|OPENROUTER)_API_KEY=.' .env; then
  echo "Attention : aucune clé de fournisseur dans deploy/.env ; les questions échoueront d'ici là."
fi

etape "Construction des images"
"${compose[@]}" --profile outils build

etape "Base de données"
deja_installe=''
! docker volume inspect tai11_base >/dev/null 2>&1 || deja_installe=1
"${compose[@]}" up -d --wait db
# Un mot de passe changé dans .env vaut aussi pour une base déjà créée.
"${compose[@]}" exec -T db sh -c 'printf "ALTER ROLE tai11 PASSWORD '"'%s'"';" "$POSTGRES_PASSWORD" | psql -qU tai11 -d tai11'
if [ -n "$deja_installe" ]; then
  "${compose[@]}" run --rm -T sauvegarde maintenant || erreur "sauvegarde impossible : rien n'a été mis à jour"
fi
"${compose[@]}" run --rm gestion

if [ -n "$corpus" ]; then
  etape "Import des fiches (une dizaine de minutes ; celles déjà importées sont ignorées)"
  "${compose[@]}" run --rm -v "$corpus:/corpus:ro" gestion tai-ingest /corpus ||
    echo "Certaines fiches n'ont pas été importées : voir la page Documents."
fi

etape "Démarrage"
"${compose[@]}" up -d --wait --remove-orphans

if [ -n "$admin" ]; then
  etape "Compte administrateur"
  tty=(); [ -t 0 ] || tty=(-T)
  "${compose[@]}" exec "${tty[@]}" -e TAI_NEW_PASSWORD api tai-api-admin create-user --email "$admin" --role admin ||
    echo "Compte non créé, pour la raison ci-dessus. L'application, elle, est en marche."
fi

etape "Prêt"
"${compose[@]}" ps --format 'table {{.Service}}\t{{.Status}}'
echo "Adresse : https://$(sed -n 's/^TAI_SITE=//p' .env)"
