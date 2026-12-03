---
name: deploy
description: Procédure de déploiement de l'application sur le serveur du département (Docker Compose de production, Caddy HTTPS, sauvegardes). Effets de bord réels sur un serveur partagé.
disable-model-invocation: true
argument-hint: "[version], ex. v1.0.0"
---

# Déploiement sur le serveur du département

Ne se lance que sur la commande explicite `/deploy` d'un membre de l'équipe.

## Préalables (s'arrêter si l'un manque)

1. La CI est verte sur `main` et la version à déployer ($ARGUMENTS, par défaut le dernier tag) existe.
2. L'accès SSH au serveur est configuré (voir `docs/guide-administrateur.md`) ; aucune clé ni aucun mot de passe ne transite par la conversation.
3. Une sauvegarde récente existe : `deploy/scripts/backup.sh` a tourné il y a moins de 24 h, ou on la lance maintenant.

## Étapes

1. Sur le serveur, dans le dossier d'installation : `git fetch --tags && git checkout <version>`.
2. `deploy/scripts/backup.sh` (sauvegarde `pg_dump` horodatée), puis vérifier que le fichier existe et n'est pas vide.
3. `docker compose -f deploy/compose.prod.yaml pull && docker compose -f deploy/compose.prod.yaml up -d --wait`.
4. Migrations : `docker compose -f deploy/compose.prod.yaml exec api alembic upgrade head`.
5. Vérifications : `curl -fsS https://<domaine>/api/health`, une question de démonstration, la page d'administration.
6. En cas d'échec : `git checkout <version précédente>`, `up -d --wait`, puis `deploy/scripts/restore.sh <sauvegarde>` si les migrations ont été appliquées.
7. Consigner la version déployée, la date et le résultat des vérifications dans `docs/deploiements.md`.
