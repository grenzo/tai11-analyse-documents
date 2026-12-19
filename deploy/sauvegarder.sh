#!/usr/bin/env bash
# Service « sauvegarde » : une archive par jour (base et PDF), gardée $JOURS jours (F50).
#   docker compose -f deploy/compose.yaml exec sauvegarde bash /sauvegarder.sh maintenant
set -euo pipefail
umask 077
dossier=/sauvegardes

sauvegarder() {
  local nom travail
  nom="tai11-$(date -u +%Y%m%d-%H%M%S)"
  travail="$(mktemp -d "$dossier/.en-cours.XXXXXX")"
  # Base d'abord : un PDF importé entre les deux est en trop dans l'archive, jamais manquant.
  if pg_dump --format=custom --file="$travail/base.dump" &&
    pg_restore --list "$travail/base.dump" >/dev/null &&
    sha256sum <"$travail/base.dump" >"$travail/base.sha256" &&
    tar -cf "$travail/archive.tar" -C "$travail" base.sha256 base.dump -C /donnees pdf; then
    mv "$travail/archive.tar" "$dossier/$nom.tar"
    rm -rf "$travail"
    echo "Sauvegarde : $nom.tar ($(du -h "$dossier/$nom.tar" | cut -f1))"
  else
    rm -rf "$travail"
    echo "Sauvegarde en échec." >&2
    return 1
  fi
}

# Les $JOURS archives les plus récentes restent toujours, même vieilles : un serveur neuf n'efface
# pas celles qu'on vient d'y recopier. Seule la sauvegarde quotidienne fait ce ménage.
nettoyer() {
  find "$dossier" -maxdepth 1 -name 'tai11-*.tar' | LC_ALL=C sort | head -n "-$JOURS" |
    while read -r ancienne; do find "$ancienne" -mtime "+$((JOURS - 1))" -delete; done
}

if [ "${1:-}" = maintenant ]; then
  sauvegarder
  exit
fi
trap 'exit 0' TERM
rm -rf "$dossier"/.en-cours.*
while :; do
  # Une par jour, y compris après un redémarrage ; un échec est retenté au bout d'une heure.
  if [ -z "$(find "$dossier" -maxdepth 1 -name 'tai11-*.tar' -mmin -1430)" ]; then
    if sauvegarder; then nettoyer; fi
  fi
  sleep 3600 &
  wait $!
done
