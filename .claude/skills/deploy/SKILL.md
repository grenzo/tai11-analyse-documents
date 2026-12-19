---
name: deploy
description: Procédure de déploiement de l'application sur le serveur du département (Docker Compose de production, Caddy HTTPS, sauvegardes). Effets de bord réels sur un serveur partagé.
disable-model-invocation: true
argument-hint: "[version], ex. v1.0.0"
---

# Déploiement sur le serveur du département

Ne se lance que sur la commande explicite `/deploy` d'un membre de l'équipe. Référence : `docs/guide-administrateur.md`.

## Préalables (s'arrêter si l'un manque)

1. La CI est verte sur `main`, travail « Déploiement » compris, et la version à déployer ($ARGUMENTS, par défaut le dernier tag) existe.
2. L'accès SSH au serveur est configuré ; aucune clé ni aucun mot de passe ne transite par la conversation. Ne jamais afficher `deploy/.env`.

## Étapes, dans le dossier d'installation du serveur

1. Noter la version en place : `git describe --tags --always`.
2. `git fetch --tags && git checkout <version>`.
3. `deploy/installer.sh` : sauvegarde, construit, migre et redémarre. La première installation demande `--site` et `--admin`, que seul un membre de l'équipe peut saisir.
4. Vérifier : `docker compose -f deploy/compose.yaml ps` (tout est « healthy » ou « Up »), `curl -fsS https://<domaine>/api/health`, une question de démonstration, la page Administration.
5. En cas d'échec : `git checkout <version notée>`, `deploy/installer.sh` ; s'il s'arrête sur « Can't locate revision », des migrations avaient été appliquées : `deploy/restaurer.sh <sauvegarde de l'étape 3>` après accord de l'équipe, car les données saisies depuis sont perdues.
6. Consigner la version, la date et le résultat des vérifications dans `docs/deploiements.md` (à créer au premier déploiement).
