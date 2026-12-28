# À faire à la main : équipe et mise en place à Polytech

Ce document liste **tout ce que le code ne peut pas faire seul** : comptes à créer, personnes à contacter, décisions à prendre, argent à engager, gestes à faire sur le serveur. Il est mis à jour à chaque PR qui ajoute ou règle une de ces actions. Le suivi technique, lui, est dans l'[issue #26](https://github.com/grenzo/tai11-analyse-documents/issues/26) et dans [PLAN.md](../PLAN.md).

Dernière mise à jour : **28/12/2026**.

Légende : 🔴 bloque un livrable · 🟠 améliore nettement le résultat · 🟢 utile, peut attendre.
Quand une action dit « défaut pris », le projet avance déjà avec ce défaut : il suffit de le valider ou de le corriger.

## Sommaire

1. [Avant le rendu du 27/01 et la soutenance du 29/01](#1-avant-le-rendu-du-2701-et-la-soutenance-du-2901)
2. [Pour mettre l'outil en service à Polytech](#2-pour-mettre-loutil-en-service-à-polytech)
3. [Pour le faire vivre ensuite](#3-pour-le-faire-vivre-ensuite)
4. [Modèles de messages](#4-modèles-de-messages)
5. [Historique des actions réglées](#5-historique-des-actions-réglées)

## 1. Avant le rendu du 27/01 et la soutenance du 29/01

Dans l'ordre où il faut les lancer : les premières demandent une réponse de quelqu'un d'autre.

| | Action | Qui contacter, où | Échéance | Ce qui se passe sinon | Issue |
|---|---|---|---|---|---|
| 🔴 | **Fournir le modèle LaTeX** de l'école (le .zip), les **noms** pour les fichiers rendus et la composition des binômes | encadrants, page du module | 08/01 | rapport rédigé dans un modèle générique, noms à remplir à la main dans `make zip` | [#6](https://github.com/grenzo/tai11-analyse-documents/issues/6) |
| 🟠 | **Collecter au moins 30 vraies questions** que se posent les encadrants et les collègues du réseau (voir le [modèle de message](#demander-des-questions-réelles)) | S. Ayache, J.-M. Latarjet, 3 à 5 collègues | 08/01 | le banc d'évaluation ne contient que des questions écrites par l'équipe : résultat moins crédible devant le jury | [#7](https://github.com/grenzo/tai11-analyse-documents/issues/7) |
| 🟠 | **Demander l'accès au serveur du département** : processeurs, mémoire, disque, nom DNS, certificat HTTPS, ports 80/443, accès Internet sortant, accès SSH ou VPN pour l'équipe (voir le [modèle](#demander-le-serveur)) | responsable informatique du département | 08/01 | démonstration sur un poste personnel ; le rapport dit « déployable » au lieu de « déployé » | [#4](https://github.com/grenzo/tai11-analyse-documents/issues/4), [#24](https://github.com/grenzo/tai11-analyse-documents/issues/24) |
| 🟢 | Demander une **machine avec GPU** (≥ 16 Go de mémoire vidéo, quelques nuits) | mésocentre AMU, laboratoire | 08/01 | défaut pris : matrice du banc réduite sur CPU, à écrire dans le protocole | [#5](https://github.com/grenzo/tai11-analyse-documents/issues/5) |
| 🟠 | **Activer *Zero Data Retention*** sur le compte Groq (Settings → Data Controls) ; si un compte Mistral sert, y **désactiver l'entraînement** sur les données | console.groq.com, console.mistral.ai, par le titulaire du compte | 08/01 | les questions peuvent rester 30 jours dans les journaux de Groq ; à signaler comme limite dans le rapport | [#10](https://github.com/grenzo/tai11-analyse-documents/issues/10) |
| 🟠 | **Relire la notation de la mesure « avant »** : pour chacune des 20 questions, dire si la réponse du prototype est correcte, partielle, fausse ou en échec (une pré-notation est préparée) | à deux, 30 min | 15/01 | le comparatif avant/après repose sur une seule notation | [#2](https://github.com/grenzo/tai11-analyse-documents/issues/2) |
| 🟢 | Valider les **défauts pris sur les données** : fiches « 2025 » de Clermont et Dijon qui sont des campagnes 2026, nom des directeurs (`I.10`) gardé en base mais jamais envoyé au modèle | équipe | 15/01 | les défauts restent | [#9](https://github.com/grenzo/tai11-analyse-documents/issues/9) |
| 🟢 | Envoyer **un seul message** groupé à l'auteur du prototype (questions prêtes dans l'issue) | A. Roullet | 15/01 | rien de bloquant : l'audit dit ce qu'on n'a pas pu vérifier | [#8](https://github.com/grenzo/tai11-analyse-documents/issues/8) |
| 🟠 | **Recette avec 3 à 5 collègues** : 20 minutes chacun, scénarios écrits fournis, questionnaire SUS à remplir à la fin | collègues du réseau | 22/01 | pas de note SUS ni de retours d'usage dans le rapport | [#25](https://github.com/grenzo/tai11-analyse-documents/issues/25) |
| 🔴 | **Lancer `make bench-test` une seule fois** au gel du code (le jeu de test ne sert qu'une fois, c'est la règle du protocole) | un membre de l'équipe, sur la machine du banc | 24/01 | résultats finaux absents | [#17](https://github.com/grenzo/tai11-analyse-documents/issues/17) |
| 🔴 | **Enregistrer la vidéo** (≈ 3 min, voix de l'équipe ; script et jeu de démonstration fournis) | équipe | 26/01 | pas de vidéo | [#23](https://github.com/grenzo/tai11-analyse-documents/issues/23) |
| 🔴 | **Déposer les 3 fichiers** `TAI_11_rapport_…pdf`, `TAI_11_code_…zip`, `TAI_11_video_…mp4` | plateforme de rendu | 27/01, 23 h 59 | — | [#23](https://github.com/grenzo/tai11-analyse-documents/issues/23) |
| 🔴 | **Faire imprimer le poster** (fichier fourni) | reprographie | 28/01 | — | [#23](https://github.com/grenzo/tai11-analyse-documents/issues/23) |
| 🔴 | **Répéter la soutenance** (30 min, format poster) et préparer les réponses aux questions probables (liste fournie avec le poster) | équipe | 29/01 | — | [#23](https://github.com/grenzo/tai11-analyse-documents/issues/23) |
| 🟢 | Sur GitHub : ajouter les coéquipiers comme collaborateurs ; activer les alertes Dependabot et le *secret scanning*. Protéger `main` **après** le rendu (une relecture obligatoire empêcherait Claude de fusionner seul) | github.com/grenzo/tai11-analyse-documents → Settings | quand vous voulez | rien de bloquant | [#3](https://github.com/grenzo/tai11-analyse-documents/issues/3) |

## 2. Pour mettre l'outil en service à Polytech

Ce qu'il faudra le jour où le département veut s'en servir pour de vrai, au-delà de la démonstration. Le guide pas à pas est le [guide administrateur](guide-administrateur.md) ; ici, seulement les décisions et les gestes humains.

### 2.1 Décisions à faire prendre

| | Décision | Qui décide | Pourquoi c'est à un humain |
|---|---|---|---|
| 🔴 | **Qui héberge et qui administre** : serveur du département, machine virtuelle de la DOSI AMU, autre | direction du département | engage un service et une personne responsable |
| 🔴 | **Fournisseur de modèle de langage** : gratuit (Groq), payant (voir [2.2](#22-passer-à-une-api-payante)) ou local (Ollama sur le serveur, aucune donnée ne sort) | direction, avec le DPO | engage de l'argent ou des données |
| 🔴 | **Validation RGPD** : déclarer le traitement au registre, faire relire la [section données personnelles](guide-administrateur.md#données-personnelles) (questions pseudonymisées 12 mois, IP 1 jour, textes envoyés au fournisseur 30 jours) | délégué à la protection des données (DPO) d’AMU | obligation légale de l'établissement |
| 🟠 | **Qui a un compte, avec quel rôle** : lecteur (pose des questions), éditeur (tableaux de bord, import de fiches), administrateur (comptes, exemples, consommation) | responsable du projet côté Polytech | décision d'organisation |
| 🟢 | **Connexion par le CAS d'AMU** au lieu de comptes locaux (prévu comme branchable, non développé) | DOSI AMU | il faut un enregistrement du service auprès du CAS |
| 🟢 | **Où vit le code** : transférer le dépôt GitHub vers une organisation de l'école, ou en garder une copie | encadrants | le dépôt est aujourd'hui sur un compte personnel |

### 2.2 Passer à une API payante

Le quota gratuit de Groq (200 000 tokens par jour et par modèle) suffit à une démonstration et à un usage léger, pas à des dizaines de collègues chaque jour. Le code est prêt pour un fournisseur payant : il n'y a **aucune ligne de code à écrire**.

À faire par la personne qui paie :

1. **Choisir le fournisseur** et relever ses prix du moment (ils changent souvent). Les candidats et leurs règles sur les données sont dans l'[ADR 0002](adr/0002-fournisseurs-llm-gratuits.md). Préférer une offre sans entraînement sur les données et avec hébergement en Europe.
2. **Estimer le budget** : tokens par question × questions par mois × prix par million de tokens. Le nombre de tokens par question sera mesuré par le banc d'évaluation (#17) et reporté ici ; la page Administration affiche ensuite la consommation réelle.
3. **Créer le compte, rattacher le moyen de paiement, fixer une limite de dépense côté fournisseur** (garde-fou indépendant du nôtre).
4. **Créer la clé** et l'écrire dans `deploy/.env` sur le serveur, jamais ailleurs.
5. **Dans `llm/src/tai_llm/models.toml`** : renseigner les prix réels du modèle (`price_in_per_mtok`, `price_out_per_mtok`) et relever `daily_budget_usd` (0 par défaut : tout appel payant est refusé). Voir le [README de `llm/`](../llm/README.md).
6. Relancer `deploy/installer.sh`, puis suivre la consommation dans la page Administration la première semaine.

### 2.3 Gestes sur le serveur

| | Geste | Détail |
|---|---|---|
| 🔴 | Obtenir le nom DNS et ouvrir les ports 80 et 443 | demande à la DOSI ; un certificat fourni par l'établissement se dépose dans `deploy/certs/` |
| 🔴 | Lancer l'installation | `deploy/installer.sh --site <nom> --admin <adresse> --corpus <dossier des PDF>` (≈ 10 min) |
| 🔴 | **Garder une copie de `deploy/.env` en lieu sûr** | sans `TAI_PSEUDONYM_SECRET`, l'historique des questions ne se relie plus à ses auteurs |
| 🔴 | **Mettre en place une copie des sauvegardes hors du serveur** | par exemple un `rsync` quotidien vers un partage à accès restreint ; aujourd'hui elles sont sur le même disque que la base |
| 🟠 | Créer les comptes des collègues | page Administration |
| 🟠 | Prévenir les utilisateurs de ce qui est conservé | texte court à reprendre du guide administrateur, à valider avec le DPO |

### 2.4 Données

| | Action | Détail |
|---|---|---|
| 🔴 | **Fournir les fiches PDF** à jour (CTI et DEFI de chaque école du réseau) | elles ne sont pas dans l'archive de rendu car elles citent des personnes ; un éditeur les dépose depuis la page Documents |
| 🟠 | **Chaque année**, importer la nouvelle campagne | page Documents ; l'outil signale les fiches mal nommées ou en double |
| 🟠 | **Alimenter les exemples** : quand un utilisateur signale une bonne réponse, l'administrateur la relit et la promeut en exemple ([ADR 0010](adr/0010-curation-des-exemples-few-shot.md)) | c'est ce qui améliore le plus les réponses aux questions fréquentes ; retirer toute donnée personnelle de la question avant |

## 3. Pour le faire vivre ensuite

| | Action | Fréquence |
|---|---|---|
| 🟠 | Accepter les mises à jour de sécurité proposées par Dependabot sur GitHub, puis `git pull && deploy/installer.sh` sur le serveur | mensuelle |
| 🟠 | Vérifier `docker compose -f deploy/compose.yaml ps` : tout doit être `healthy` | hebdomadaire |
| 🟢 | Relire les retours négatifs de la page Administration et corriger les exemples | mensuelle |
| 🟢 | Revérifier les quotas et conditions des fournisseurs gratuits (ils changent) | à chaque rentrée |
| 🟢 | Désigner un successeur à l'administrateur quand il part | à chaque départ |

## 4. Modèles de messages

Prêts à copier ; remplacer ce qui est entre crochets.

### Demander des questions réelles

> Bonjour,
>
> Dans le cadre de notre projet de 5ᵉ année, nous construisons un outil qui répond en français aux questions sur les fiches CTI et DEFI des écoles du réseau Polytech (« Quel est le taux d'insertion à 6 mois des diplômés de Polytech Lyon en 2024 ? », « Quelles écoles ont le plus d'apprentis ? »).
>
> Pour le tester sur de vrais besoins, pourriez-vous nous envoyer **les 5 à 10 questions que vous vous posez le plus souvent** sur ces données, telles qu'elles vous viennent, sans les reformuler ? Une ligne par question suffit, d'ici le [date].
>
> Merci beaucoup,
> [noms]

### Demander le serveur

> Bonjour,
>
> Notre projet TAI 11 doit être déployé sur le serveur du département. Pourriez-vous nous confirmer :
> 1. le nombre de processeurs, la mémoire et le disque disponibles (il nous faut 4 processeurs, 8 Go de mémoire, 20 Go de disque) ;
> 2. la présence de Docker et Docker Compose, et si un compte de l'équipe peut s'en servir ;
> 3. un nom DNS pour le service, l'ouverture des ports 80 et 443, et si un certificat HTTPS est fourni par l'établissement ;
> 4. l'accès Internet sortant (ou le proxy à utiliser) ;
> 5. comment l'équipe peut s'y connecter (SSH, VPN) et à partir de quelle date.
>
> L'installation tient en une commande et est décrite ici : [lien vers docs/guide-administrateur.md].
>
> Merci,
> [noms]

## 5. Historique des actions réglées

| Date | Action | Comment |
|---|---|---|
| 26/11/2026 | Clé Groq déposée pour la mesure « avant » | dans `.streamlit/secrets.toml`, hors git |
| 26/11/2026 | Serveur : Linux, Docker, sans GPU | confirmé par l'équipe |
| 26/11/2026 | Authentification par comptes locaux, CAS plus tard | confirmé par l'équipe |
