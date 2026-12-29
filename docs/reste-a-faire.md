# Ce qui reste à faire pour une mise en service réelle à Polytech

Document destiné aux encadrants. Il dit honnêtement **ce que le projet livre, ce qu'il n'a pas pu faire dans le temps imparti, et ce qu'il faudra faire, et décider, pour que l'outil serve vraiment** aux collègues du réseau Polytech. Le détail technique de chaque point est dans les issues citées et dans le [guide administrateur](guide-administrateur.md).

État au **29/12/2026**. Il est mis à jour jusqu'au rendu, à chaque PR qui règle un point ou en ajoute un.

Légende : 🔴 indispensable avant un usage réel · 🟠 améliore nettement le résultat · 🟢 utile, peut attendre.

## Sommaire

1. [En bref](#1-en-bref)
2. [Ce que le projet n'a pas pu faire](#2-ce-que-le-projet-na-pas-pu-faire)
3. [Mettre l'outil en service](#3-mettre-loutil-en-service)
4. [Le faire vivre](#4-le-faire-vivre)
5. [Annexe : recueillir les questions des utilisateurs](#5-annexe--recueillir-les-questions-des-utilisateurs)

## 1. En bref

- **Livré et vérifié** : ingestion des fiches CTI et DEFI, moteur question → SQL sécurisé avec confiance et sources, application web complète (questions, tableaux de bord, documents, administration), installation en une commande avec HTTPS, sauvegardes et restauration, tests automatisés à chaque modification (voir l'[état d'avancement](../README.md#où-en-est-le-projet)).
- **Pas fait, faute de temps, d'accès ou de personnes à solliciter** : la validation par de vrais utilisateurs, le déploiement sur le serveur du département, une partie des mesures (§2).
- **À décider par l'établissement** : hébergement, fournisseur de modèle de langage et budget, conformité RGPD, comptes (§3). Le code est prêt pour chacun de ces choix : aucun ne demande de développement.

## 2. Ce que le projet n'a pas pu faire

| | Point | Pourquoi ce n'est pas fait | Ce qu'il faudrait | Issue |
|---|---|---|---|---|
| 🔴 | **Déploiement sur le serveur du département** | accès au serveur (DNS, ports, compte) non obtenu dans les délais | un nom DNS, les ports 80/443, un compte avec Docker ; l'installation, déjà rejouée sur une machine vierge à chaque modification, prend ensuite une dizaine de minutes | [#4](https://github.com/grenzo/tai11-analyse-documents/issues/4), [#24](https://github.com/grenzo/tai11-analyse-documents/issues/24) |
| 🟠 | **Questions réelles des utilisateurs** dans le banc d'évaluation | les questions ont été rédigées avec un assistant IA à partir du catalogue d'indicateurs : elles ne reflètent pas forcément ce que demandent les responsables | recueillir 30 questions ou plus auprès des directions d'école et des services ([modèle de message](#5-annexe--recueillir-les-questions-des-utilisateurs)), les ajouter au jeu, relancer `make bench` | [#7](https://github.com/grenzo/tai11-analyse-documents/issues/7) |
| 🔴 | **Relecture humaine des réponses de référence** du banc (167 questions) | le protocole demande deux annotateurs indépendants par question ; à ce jour les questions et leurs requêtes sont un brouillon rédigé avec un assistant IA, contrôlé automatiquement (37 valeurs retrouvées à la page citée du PDF) mais relu par personne | que deux personnes relisent chaque requête de référence et confrontent une valeur au PDF (compter 2 à 3 minutes par question), puis renseignent `annotator_1`, `annotator_2` et `validated_on` ; tant que ce n'est pas fait, les scores du banc sont indicatifs | [#17](https://github.com/grenzo/tai11-analyse-documents/issues/17) |
| 🟠 | **Relecture humaine des annotations d'extraction** (47 pages, 1 294 valeurs) | elles mesurent si l'outil lit bien les PDF ([résultats](ingestion/qualite.md)) ; un assistant IA les a rédigées à partir de l'image des pages, personne ne les a relues | ouvrir chaque page citée dans `ingestion/tests/annotations/`, corriger les valeurs fausses, puis lancer `make qualite` (compter 3 à 5 minutes par page) | [#16](https://github.com/grenzo/tai11-analyse-documents/issues/16) |
| 🟢 | **Comparaison avec un autre extracteur (Docling)** | priorité secondaire, non commencée ; l'extracteur actuel est mesuré et corrigé ([résultats](ingestion/qualite.md)) | lire les mêmes pages avec Docling, les noter avec `make qualite` et garder le meilleur par section | [#16](https://github.com/grenzo/tai11-analyse-documents/issues/16) |
| 🟢 | **Seconde notation de la mesure « avant »** (20 réponses du prototype) | le protocole demande deux annotateurs ; une seule notation est faite (35 % de réponses justes) | relire `docs/audit/data/baseline_grades.json` (30 minutes) et noter les désaccords | [#2](https://github.com/grenzo/tai11-analyse-documents/issues/2) |
| 🟠 | **Recette avec des utilisateurs** (questionnaire SUS) | pas de séance organisée avec des collègues pendant le projet | 3 à 5 collègues, 20 minutes chacun, sur des scénarios tirés de leurs vraies questions | [#25](https://github.com/grenzo/tai11-analyse-documents/issues/25) |
| 🟠 | **Test de charge sur le vrai serveur** | fait seulement sur un poste de développement, avec un modèle simulé (20 utilisateurs, aucune erreur, p95 de 5 s) | le rejouer une fois installé : `deploy/charge/README.md` | [#25](https://github.com/grenzo/tai11-analyse-documents/issues/25) |
| 🟢 | **Banc complet sur modèles locaux** | aucune machine avec GPU disponible : matrice réduite sur processeur | quelques nuits sur un GPU de 16 Go (mésocentre AMU) pour mesurer le mode « 100 % local » à pleine échelle | [#5](https://github.com/grenzo/tai11-analyse-documents/issues/5) |
| 🟢 | **Fiches 2025 de Clermont et Dijon** | les fichiers nommés « 2025 » sont en réalité des campagnes 2026 ; les vraies fiches 2025 n'ont pas été retrouvées | les récupérer auprès des écoles ou de la CTI et les importer depuis la page Documents | [#9](https://github.com/grenzo/tai11-analyse-documents/issues/9) |
| 🟢 | **Connexion par le CAS d'AMU** | hors du temps disponible ; comptes locaux sécurisés à la place | enregistrer le service auprès du CAS, puis brancher l'authentification (prévu dans la conception) | — |
| 🟢 | **Fonctions bonus** : tableaux de bord proposés par l'IA, export PDF | priorité basse, non commencées | à reprendre si le besoin se confirme | [#22](https://github.com/grenzo/tai11-analyse-documents/issues/22) |

## 3. Mettre l'outil en service

### 3.1 Décisions à prendre

| | Décision | Qui décide | Pourquoi c'est à l'établissement |
|---|---|---|---|
| 🔴 | **Qui héberge et qui administre** : serveur du département, machine virtuelle de la DOSI d'AMU, autre | direction du département | engage un service et une personne responsable |
| 🔴 | **Fournisseur de modèle de langage** : gratuit (Groq, quota limité), payant (voir [3.2](#32-passer-à-une-api-payante)) ou local (Ollama sur le serveur, aucune donnée ne sort, mais lent sans GPU) | direction, avec le DPO | engage de l'argent ou des données |
| 🔴 | **Conformité RGPD** : inscrire le traitement au registre, faire relire la [section données personnelles](guide-administrateur.md#données-personnelles) (questions pseudonymisées 12 mois, adresses IP 1 jour, textes envoyés au fournisseur 30 jours) | délégué à la protection des données (DPO) d'AMU | obligation légale de l'établissement |
| 🔴 | **Réglages de confidentialité du compte du fournisseur** : *Zero Data Retention* chez Groq, refus de l'entraînement chez Mistral | titulaire du compte | seul le titulaire peut les activer ([#10](https://github.com/grenzo/tai11-analyse-documents/issues/10)) |
| 🟠 | **Qui a un compte, avec quel rôle** : lecteur (pose des questions), éditeur (tableaux de bord, import de fiches), administrateur (comptes, exemples, consommation) | responsable de l'outil | décision d'organisation |
| 🟢 | **Où vit le code** : transférer le dépôt GitHub vers une organisation de l'école | encadrants | le dépôt est aujourd'hui sur un compte personnel d'étudiant |

### 3.2 Passer à une API payante

Le quota gratuit de Groq (200 000 tokens par jour et par modèle) suffit à une démonstration et à un usage léger, pas à des dizaines de collègues chaque jour. Le code est prêt pour un fournisseur payant : **aucune ligne de code à écrire**.

1. **Choisir le fournisseur** et relever ses prix du moment (ils changent souvent). Les candidats et leurs règles sur les données sont dans l'[ADR 0002](adr/0002-fournisseurs-llm-gratuits.md). Préférer une offre sans entraînement sur les données et hébergée en Europe.
2. **Estimer le budget** : tokens par question × questions par mois × prix par million de tokens. Le nombre de tokens par question est mesuré par le banc d'évaluation ([#17](https://github.com/grenzo/tai11-analyse-documents/issues/17)) ; la page Administration affiche ensuite la consommation réelle.
3. **Créer le compte, rattacher le moyen de paiement, fixer une limite de dépense chez le fournisseur** (garde-fou indépendant de celui de l'outil).
4. **Créer la clé** et l'écrire dans `deploy/.env` sur le serveur, jamais ailleurs.
5. **Dans `llm/src/tai_llm/models.toml`** : renseigner les prix réels du modèle (`price_in_per_mtok`, `price_out_per_mtok`) et relever `daily_budget_usd` (0 par défaut : tout appel payant est refusé). Voir le [README de `llm/`](../llm/README.md).
6. Relancer `deploy/installer.sh`, puis suivre la consommation dans la page Administration la première semaine.

### 3.3 Gestes sur le serveur

| | Geste | Détail |
|---|---|---|
| 🔴 | Obtenir le nom DNS et ouvrir les ports 80 et 443 | auprès de la DOSI ; un certificat fourni par l'établissement se dépose dans `deploy/certs/` |
| 🔴 | Lancer l'installation | `deploy/installer.sh --site <nom> --admin <adresse> --corpus <dossier des PDF>` (une dizaine de minutes) |
| 🔴 | **Garder une copie de `deploy/.env` en lieu sûr** | sans `TAI_PSEUDONYM_SECRET`, l'historique des questions ne se relie plus à ses auteurs |
| 🔴 | **Copier les sauvegardes hors du serveur** | par exemple un `rsync` quotidien vers un partage à accès restreint ; elles sont aujourd'hui sur le même disque que la base |
| 🟠 | Créer les comptes des collègues | page Administration |
| 🟠 | Informer les utilisateurs de ce qui est conservé | texte court à reprendre du guide administrateur, validé par le DPO |

### 3.4 Données

| | Action | Détail |
|---|---|---|
| 🔴 | **Fournir les fiches PDF** à jour (CTI et DEFI de chaque école du réseau) | elles ne sont pas dans l'archive de rendu car elles citent des personnes ; un éditeur les dépose depuis la page Documents |
| 🟠 | **Chaque année**, importer la nouvelle campagne | page Documents ; l'outil signale les fiches mal nommées ou en double |
| 🟠 | **Enrichir les exemples** à partir des questions réellement posées : quand un utilisateur signale une bonne réponse, l'administrateur la relit et la promeut en exemple ([ADR 0010](adr/0010-curation-des-exemples-few-shot.md)) | c'est ce qui améliore le plus les réponses aux questions fréquentes ; retirer toute donnée personnelle de la question avant |

## 4. Le faire vivre

| | Action | Fréquence |
|---|---|---|
| 🟠 | Accepter les mises à jour de sécurité proposées par Dependabot sur GitHub, puis `git pull && deploy/installer.sh` sur le serveur | mensuelle |
| 🟠 | Vérifier `docker compose -f deploy/compose.yaml ps` : tous les services doivent être `healthy` | hebdomadaire |
| 🟢 | Relire les retours négatifs dans la page Administration et corriger les exemples | mensuelle |
| 🟢 | Revérifier les quotas et conditions des fournisseurs gratuits, qui changent souvent | à chaque rentrée |
| 🟢 | Désigner un successeur à l'administrateur quand il part | à chaque départ |

## 5. Annexe : recueillir les questions des utilisateurs

Les questions réelles servent trois fois : enrichir le banc d'évaluation, écrire les scénarios de recette, et alimenter les exemples qui guident le modèle. Message prêt à envoyer aux directions d'école et aux services :

> Bonjour,
>
> Un outil en cours de mise en place permet d'interroger en français les fiches CTI et DEFI des écoles du réseau Polytech (« Quel est le taux d'insertion à 6 mois des diplômés de Polytech Lyon ? », « Quelles écoles ont le plus d'apprentis ? »).
>
> Pour l'ajuster à vos besoins, pourriez-vous nous envoyer **les 5 à 10 questions que vous vous posez le plus souvent** sur ces données, telles qu'elles vous viennent, sans les reformuler ? Une ligne par question suffit.
>
> Merci,
> [signature]

Consigner les réponses telles quelles, avec la personne et la date, dans `eval/dataset/raw_questions.md`.
