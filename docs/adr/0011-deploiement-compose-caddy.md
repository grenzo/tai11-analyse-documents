# ADR 0011 : déploiement — une machine, Docker Compose, Caddy, un réseau par usage

- Statut : **accepté le 19/12/2026** (autonomie déléguée par l'équipe, consignée dans la PR)
- Décideurs : équipe TAI 11
- Lié à : SPEC F49 à F53, NF8, NF9 ; [modèle de menace](../threat-model.md) (T8 à T11, T13, R4, R5) ; [ADR 0007](0007-comptes-sessions-journal.md), [ADR 0009](0009-import-par-l-interface.md) ; issue #24

## Contexte

Le département fournit un serveur Linux x86-64 sans GPU (SPEC, D3). Les personnes qui reprendront l'application ne l'ont pas écrite : l'installation, la mise à jour et la restauration doivent tenir en une commande chacune, sans service payant.

## Options

| Option | Pour | Contre |
|---|---|---|
| **Docker Compose** sur la machine | même outil qu'en développement, une commande, rien d'autre à installer | une seule machine, donc une courte coupure à chaque mise à jour |
| Kubernetes (k3s) | redémarrage et déploiement progressif | démesuré pour un serveur et une vingtaine de personnes |
| Services systemd sans conteneur | léger | Python, Node, PostgreSQL et pgvector à installer et à suivre à la main ; pas d'isolation du worker (T9) |

## Décisions

1. **Docker Compose, images construites sur le serveur.** Deux images (`deploy/Dockerfile`) : une pour Python (API, worker, migrations, administration), une pour Caddy avec l'interface compilée. Pas de registre à gérer. Les images de base sont figées par empreinte (T13), les dépendances par `uv.lock` et `package-lock.json`.
2. **Caddy, seul service exposé.** Il obtient et renouvelle les certificats, pose la CSP et les autres en-têtes, et relaie `/api`. L'API n'accepte `X-Forwarded-For` que de son adresse, fixe : la limite d'essais de connexion par IP compte les vraies adresses (T8). Les ports ne sont publiés qu'en IPv4 : en IPv6, Docker masquerait ces adresses. Hors de l'import de PDF, un corps de requête est limité à 1 Mo, car l'API le lit avant d'authentifier.
3. **Un réseau par usage.** `public` (Caddy, API), `moteur` (API, purge, base), `imports` (worker, base), `gestion` (migrations, sauvegardes, base). Les trois derniers n'ont aucun accès extérieur : un PDF piégé qui prendrait le worker ne peut pas joindre Internet (T9). Il pourrait encore joindre les services que l'hôte lui-même ouvre à toutes ses interfaces. `pg_hba.conf` n'accepte chaque rôle que depuis le réseau de son service et vers la seule base de l'application (R5). Contrepartie : les sous-réseaux `172.31.111.0/28` à `172.31.114.0/28` sont fixes.
4. **Conteneurs sans privilège.** API, worker, purge et sauvegarde : compte sans droits, système de fichiers en lecture seule, aucune capacité Linux, mémoire et processus bornés. Deux exceptions : Caddy reste root dans son conteneur, avec une seule capacité (ouvrir les ports 80 et 443) ; PostgreSQL garde l'image officielle telle quelle, limitée à 2 Go (R4).
5. **Tâches planifiées dans des conteneurs.** Purge (NF9) et sauvegarde tournent chacune dans un petit service, sans cron sur l'hôte. Un échec est retenté au bout d'une heure ; sans succès depuis 26 heures, le service passe à l'état `unhealthy`.
6. **Une sauvegarde = un fichier** : la base (`pg_dump`) et les PDF. La restauration recrée la base avec `pg_restore --create`, car les droits posés sur la base elle-même (`CONNECT`, `TEMPORARY` retirés à tous) n'existent pas dans une base neuve : sans cette option, la restauration semblait réussir en perdant une protection. L'archive porte l'empreinte SHA-256 de la base : elle est vérifiée, et l'état courant sauvegardé, avant tout effacement ; `pg_restore` seul ne voyait pas quelques octets altérés.
7. **Un seul processus API.** Il suffit à 20 personnes à la fois (NF3, [test de charge](../../deploy/charge/README.md)) et tient dans les limites de connexions des rôles PostgreSQL.

## Vérification

`deploy/recette.sh` rejoue tout sur une machine Linux neuve, à chaque PR (travail CI `Déploiement`) : installation, HTTPS et en-têtes, cloisonnement, arrêt de l'API, du worker, de la base et de Caddy, sauvegarde, refus d'une archive abîmée, destruction des données, restauration comparée ligne à ligne, mise à jour.

## Conséquences

- Une mise à jour coupe brièvement le service.
- L'import initial (`--corpus`) analyse les PDF dans le conteneur d'administration, qui détient tous les mots de passe de la base : réservé à un dossier de confiance.
- Les sauvegardes restent sur le serveur : il faut les copier ailleurs (guide administrateur).
- L'archive n'est pas chiffrée. Elle contient les comptes et le journal : elle n'est lisible que par le compte qui administre.
- Le travail de CI construit les images à chaque PR, ce qui ajoute quelques minutes.
