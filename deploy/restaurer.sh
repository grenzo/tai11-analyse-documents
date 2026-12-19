#!/usr/bin/env bash
# Remplace la base et les PDF par ceux d'une sauvegarde (F50).
#   deploy/restaurer.sh deploy/sauvegardes/tai11-20270115-020000.tar [--oui] [--sans-filet]
# L'état courant est d'abord sauvegardé ; --sans-filet s'en passe, si la base est inutilisable.
# Sur un serveur neuf : lancer d'abord deploy/installer.sh, puis cette commande.
set -euo pipefail
archive="$(realpath "${1:?usage : deploy/restaurer.sh <archive.tar> [--oui] [--sans-filet]}")"
cd "$(dirname "$0")"
compose=(docker compose -f compose.yaml)

options=" ${*:2} "
# Avant de toucher à quoi que ce soit : pg_restore, lui, ne voit pas toutes les altérations.
if ! tar -tf "$archive" >/dev/null ||
  [ "$(tar -xOf "$archive" base.sha256)" != "$(tar -xOf "$archive" base.dump | sha256sum)" ]; then
  echo "Archive illisible ou abîmée, rien n'a été modifié : $archive" >&2
  exit 1
fi
if [[ "$options" != *" --oui "* ]]; then
  read -rp "Remplacer toutes les données par celles de $(basename "$archive") ? (oui/non) " reponse
  [ "$reponse" = oui ] || { echo "Abandon."; exit 1; }
fi

"${compose[@]}" up -d --wait db
if [[ "$options" != *" --sans-filet "* ]]; then
  echo "Sauvegarde de l'état courant :"
  "${compose[@]}" run --rm -T sauvegarde maintenant ||
    { echo "Rien n'a été modifié. Si la base est inutilisable, relancer avec --sans-filet." >&2; exit 1; }
fi
"${compose[@]}" stop api worker purge sauvegarde
trap 'echo "Restauration interrompue : corriger, puis la relancer. Les services restent arrêtés." >&2' ERR
"${compose[@]}" exec -T db psql -qU tai11 -d postgres -v ON_ERROR_STOP=1 \
  -c 'DROP DATABASE IF EXISTS tai11 WITH (FORCE)'
# --create : recrée la base avec ses propres droits (CONNECT, TEMPORARY), absents d'une base neuve.
tar -xOf "$archive" base.dump |
  "${compose[@]}" exec -T db pg_restore -U tai11 -d postgres --create --exit-on-error
"${compose[@]}" run --rm -T --no-deps --entrypoint tar gestion -xf - -C /donnees --no-same-owner pdf <"$archive"
# Mots de passe des rôles de ce serveur, et migrations plus récentes que la sauvegarde.
"${compose[@]}" run --rm gestion
"${compose[@]}" up -d --wait
echo "Restauration terminée."
