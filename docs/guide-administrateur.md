# Guide administrateur

Installer, mettre à jour, sauvegarder et dépanner TAI 11 sur un serveur. Les choix techniques sont expliqués dans l'[ADR 0011](adr/0011-deploiement-compose-caddy.md).

Toutes les commandes se lancent depuis le dossier du projet.

## Ce qu'il faut

- Un serveur Linux x86-64 : 4 processeurs, 8 Go de mémoire au moins (16 conseillés), 20 Go de disque.
- Docker 25.0.5 ou plus récent avec Docker Compose. Sur Ubuntu 24.04, Debian 13 et leurs suites, l'option `--avec-docker` les installe.
- Un compte du groupe `docker`. Sinon, lancer avec `sudo` **toutes** les commandes de ce guide.
- Les ports 80 et 443 ouverts depuis le réseau des utilisateurs, et un accès sortant vers Internet.
- Un nom de domaine qui pointe vers le serveur en IPv4 (enregistrement A, pas d'AAAA).
- La clé d'au moins un fournisseur de modèles de langage. Les offres gratuites retenues sont dans l'[ADR 0002](adr/0002-fournisseurs-llm-gratuits.md).

## Installer

```bash
git clone https://github.com/grenzo/tai11-analyse-documents.git tai11
cd tai11
deploy/installer.sh --site tai11.exemple.fr --admin prenom.nom@exemple.fr --corpus documents_brut
```

La commande crée les mots de passe, construit les images, prépare la base, importe les fiches, démarre les services et demande le mot de passe du premier compte administrateur. Compter une dizaine de minutes, surtout pour l'import.

Ajouter ensuite la clé du fournisseur dans `deploy/.env` (par exemple à la ligne `GROQ_API_KEY=`), puis relancer `deploy/installer.sh`.

Pour un simple essai sur son poste, sans nom de domaine ni modèle de langage (réponses enregistrées) :

```bash
deploy/installer.sh --site localhost --moteur fake --admin prenom.nom@exemple.fr
```

Pour passer ensuite en production sur la même machine : `deploy/installer.sh --site <nom> --moteur pipeline`, car les réglages précédents sont gardés.

> `--corpus` est réservé à des fiches de confiance : les imports faits depuis l'interface sont mieux isolés.

> L'archive de rendu ne contient pas les fiches PDF, qui citent des personnes. Indiquer à `--corpus` le dossier où elles se trouvent, ou les déposer depuis la page Documents.

### Certificat HTTPS

| Situation | Réglage |
|---|---|
| Nom public, serveur joignable depuis Internet | Rien à faire : Caddy obtient et renouvelle le certificat |
| Nom interne, sans certificat fourni | `--tls-interne` : le navigateur affiche un avertissement tant que l'autorité de Caddy n'est pas installée sur les postes |
| Certificat fourni par l'établissement | Déposer `site.pem` et `site.key` dans `deploy/certs/`, les réserver à root (`sudo chown root: deploy/certs/site.* && sudo chmod 600 deploy/certs/site.key`), écrire `TAI_TLS=tls /certs/site.pem /certs/site.key` dans `deploy/.env`, relancer l'installation |

### Réglages

Ils sont dans `deploy/.env` ; `deploy/env.modele` les explique tous. Relancer `deploy/installer.sh` après chaque changement.

Ce fichier contient des secrets : ne pas l'envoyer, ne pas le commiter. En garder une copie en lieu sûr : sans `TAI_PSEUDONYM_SECRET`, les questions passées ne sont plus reliées à leurs auteurs.

## Au quotidien

```bash
alias tai='docker compose -f deploy/compose.yaml'
tai ps                          # état des services : tous doivent être « healthy » ou « Up »
tai logs -f --tail 100 api      # journal d'un service
tai stats --no-stream           # mémoire et processeur
```

Un service qui s'arrête est relancé automatiquement, y compris après un redémarrage du serveur.

### Comptes

La page **Administration** crée les comptes et change les rôles. En ligne de commande, par exemple si plus personne ne peut se connecter :

```bash
tai exec api tai-api-admin create-user --email prenom.nom@exemple.fr --role admin
tai exec api tai-api-admin set-password --email prenom.nom@exemple.fr   # le compte existe déjà
```

### Consommation

La page **Administration** affiche le coût et les temps de réponse. Le plafond de dépense est de 0 $ par jour : un modèle payant est refusé. Pour le relever, modifier `daily_budget_usd` dans `llm/src/tai_llm/models.toml` ([explications](../llm/README.md)), puis relancer l'installation.

### Modèle local

Pour ne rien envoyer à l'extérieur, installer [Ollama](https://ollama.com) sur le serveur, le faire écouter sur `172.17.0.1` (variable `OLLAMA_HOST`), puis activer `TAI_LLM_LOCAL_URL` et `NL2SQL_MODEL` dans `deploy/.env`. Sans GPU, les réponses sont nettement plus lentes.

## Mettre à jour

```bash
git pull
deploy/installer.sh
```

Une sauvegarde est faite avant toute modification. Les données et les comptes sont conservés. Le service est brièvement coupé. La mise à jour s'arrête si la sauvegarde échoue.

Si la nouvelle version corrige la lecture des PDF, les fiches déjà importées gardent leurs anciennes valeurs tant qu'on ne les relit pas :

```bash
tai stop worker
tai run --rm worker tai-ingest-worker --reextraire
tai start worker
```

Seules les fiches lues par une version plus ancienne sont relues, 10 à 30 s chacune ; les imports demandés pendant ce temps attendent. Une fiche en échec garde ses anciennes valeurs : elle est nommée à la fin, et la commande peut être relancée. Si son PDF n'est plus sur le serveur, le redéposer depuis la page Documents, puis relancer. Des réponses déjà données peuvent changer.

Ne pas utiliser `tai-ingest --reextraire` ici : il est réservé à un dossier de confiance et refuse les PDF déposés.

**Revenir en arrière** : `git checkout <version précédente>`, puis `deploy/installer.sh`. Si l'installation s'arrête sur « Can't locate revision », la base avait changé de version : c'est attendu, il faut alors [restaurer](#restaurer) la sauvegarde faite avant la mise à jour.

## Sauvegarder

Une sauvegarde est faite chaque jour dans `deploy/sauvegardes/` et gardée 14 jours (`TAI_BACKUP_DAYS`). Chaque fichier `tai11-<date>.tar` contient la base et les PDF.

```bash
tai exec sauvegarde bash /sauvegarder.sh maintenant   # sauvegarde immédiate
ls -lh deploy/sauvegardes                             # sauvegardes présentes
```

**À mettre en place : une copie hors du serveur.** Si le disque tombe en panne, ces fichiers disparaissent avec lui. Par exemple, depuis une autre machine : `rsync -a serveur:tai11/deploy/sauvegardes/ ~/sauvegardes-tai11/`. Ces fichiers contiennent les comptes et le journal des questions : les garder dans un endroit à accès restreint, et y supprimer les anciennes.

Si `tai ps` affiche `unhealthy` pour `sauvegarde`, aucune sauvegarde n'a réussi depuis 26 heures. Voir `tai logs sauvegarde` ; la cause habituelle est un disque plein.

## Restaurer

```bash
deploy/restaurer.sh deploy/sauvegardes/tai11-20270115-020000.tar
```

La commande vérifie l'archive, demande confirmation, sauvegarde l'état courant, puis **remplace** la base et remet les PDF. Ce qui a été fait après la sauvegarde disparaît : un compte fermé ou un mot de passe changé depuis retrouve son ancien état.

Sur un serveur neuf :

1. installer, sans `--admin` ni `--corpus` ;
2. remettre l'ancien `TAI_PSEUDONYM_SECRET` dans `deploy/.env` ;
3. restaurer.

## Données personnelles

| Donnée | Où | Conservation |
|---|---|---|
| Comptes : adresse, nom affiché, rôle | base | jusqu'à leur suppression en base ; la page Administration les ferme |
| Questions posées, sous pseudonyme | base | 12 mois |
| Adresses IP des connexions | base | 1 jour |
| Textes échangés avec le modèle de langage | volume `llm` | 30 jours |
| Noms et contacts cités dans les fiches | PDF et base | tant que la fiche est conservée ; jamais envoyés au modèle |
| Tout ce qui précède, sauf les textes échangés | sauvegardes | 14 jours, et la durée choisie pour les copies externes |

Le service `purge` applique ces durées chaque jour ; `tai ps` l'affiche `unhealthy` s'il échoue depuis 26 heures. Sauf modèle local, les questions partent chez le fournisseur choisi, jamais les résultats.

## Mises à jour de sécurité

Les dépendances et les images, PostgreSQL compris, sont figées dans le dépôt, où des propositions de mise à jour arrivent chaque mois. Le serveur les reçoit en se mettant à jour (`git pull`, puis `deploy/installer.sh`). Docker et le système se mettent à jour à part.

## Dépanner

| Symptôme | Cause probable | À faire |
|---|---|---|
| L'installation s'arrête sur « port is already allocated » | Un autre serveur web occupe le port 80 ou 443 | L'arrêter, ou changer `TAI_HTTP_PORT` et `TAI_HTTPS_PORT` (pas de certificat automatique hors de 80 et 443 ; ouvrir alors `https://nom:port`) |
| « Pool overlaps with other one on this address space » | Un autre réseau utilise `172.31.111.0` à `172.31.114.0` | Changer les sous-réseaux dans `deploy/compose.yaml` **et** `deploy/pg_hba.conf` |
| Le navigateur refuse le certificat | Nom de domaine mal dirigé ou ports fermés | `tai logs caddy` |
| Toutes les questions échouent | Clé absente ou refusée, quota du jour atteint | `tai logs api` ; vérifier `deploy/.env` |
| Un import reste « en attente » | Worker arrêté | `tai ps`, puis `tai logs worker` |
| Espace disque | Anciennes images | `docker image prune` |

## Désinstaller

`docker compose -f deploy/compose.yaml --profile outils down` arrête tout et garde les données. Ajouter `-v` **efface définitivement** la base, les PDF et les certificats ; les fichiers de `deploy/sauvegardes/` restent.
