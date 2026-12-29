# TAI 11 — Analyse de documents complexes assistée par IA

[![CI](https://github.com/grenzo/tai11-analyse-documents/actions/workflows/ci.yml/badge.svg)](https://github.com/grenzo/tai11-analyse-documents/actions/workflows/ci.yml)

Poser une question en français sur les fiches officielles des écoles d'ingénieurs, et obtenir une réponse **vérifiable** : le tableau et le graphique, ce que le système a compris, son niveau de confiance, la requête SQL exécutée, et un lien vers **la page du PDF** d'où vient chaque chiffre.

<p align="center">
  <img src="docs/captures/page-question/graphique.png" width="600" alt="Page Question : la réponse, un graphique en barres, la confiance expliquée et les pages sources">
</p>
<p align="center"><em>Page Question, avec le moteur simulé fourni pour la démonstration.</em></p>

Projet de Travaux d'Application Industrielle (TAI n° 11) de 5e année d'informatique à Polytech Marseille, encadré par S. Ayache et J.-M. Latarjet (Aix-Marseille Université). Rendu le 27/01/2027, soutenance le 29/01/2027.

## Par où commencer

| Vous voulez… | Allez à |
|---|---|
| comprendre le projet en cinq minutes | [Le projet](#le-projet), puis [Où en est le projet](#où-en-est-le-projet) |
| l'essayer sur votre poste, sans clé ni compte | [Essayer en local](#essayer-en-local) |
| utiliser l'application | [Guide utilisateur](docs/guide-utilisateur.md) |
| l'installer et l'administrer sur un serveur | [Guide administrateur](docs/guide-administrateur.md) |
| décider de la suite à Polytech | [Ce qui reste à faire, pour les encadrants](docs/reste-a-faire.md) |
| modifier le code | [Développer](#développer), puis le README du paquet concerné |

## Le projet

**Le problème.** Chaque année, les écoles d'ingénieurs publient des fiches normalisées : les fiches **CTI**, certifiées pour la Commission des titres d'ingénieur (environ 84 pages), et les fiches **DEFI**, Données des écoles françaises d'ingénieurs (environ 45 pages). Effectifs, recrutement, insertion, salaires : tout y est, mais en PDF. Comparer dix écoles sur trois campagnes, c'est ouvrir trente fichiers et recopier des cases à la main.

**Le point de départ.** Un [prototype](legacy/) issu d'un stage montrait qu'un modèle de langage peut écrire le SQL à partir d'une question. Son [audit](docs/audit.md) a montré ses limites : 7 réponses justes sur 20, un garde-fou SQL contournable, aucun test. Ce projet le reprend en profondeur pour en faire un outil installable, mesuré et sûr.

**Ce que fait l'outil.**

| Bloc | Rôle |
|---|---|
| **Ingestion** | Lit les PDF et range chaque valeur dans PostgreSQL avec son document et sa page |
| **Moteur** | Transforme la question en requête SQL, la contrôle, l'exécute en lecture seule, puis dit à quel point il est sûr ; il demande une précision ou s'abstient quand il ne sait pas |
| **Application web** | Questions, tableaux de bord partageables, import de fiches, administration |
| **Déploiement** | Installation en une commande, HTTPS, sauvegardes |

**Deux choix de fond.**

- **Budget nul** : le système fonctionne avec les offres gratuites des fournisseurs ou un modèle local. Seuls le schéma, la question et des exemples partent vers une API externe, **jamais les lignes de résultat** ([ADR 0002](docs/adr/0002-fournisseurs-llm-gratuits.md)).
- **Rien n'est affirmé sans mesure** : un banc d'évaluation compare les stratégies du moteur, avec intervalles de confiance.

## Où en est le projet

| Partie | État | Pour en savoir plus |
|---|---|---|
| Ingestion des 44 PDF | ✅ faite | [README](ingestion/README.md) |
| Moteur, stratégies S0 à S6 | ✅ fait ; confiance provisoire, à calibrer avec le banc | [README](nl2sql/README.md) |
| Application web | ✅ faite | [captures](docs/captures/) |
| Installation, sauvegarde, restauration | ✅ rejouées sur une machine vierge en CI ; reste le serveur du département | [guide administrateur](docs/guide-administrateur.md) |
| Banc d'évaluation | ⏳ outil prêt, 167 questions en brouillon à relire, mesures en cours | [protocole](docs/benchmark/protocol.md) |
| Rapport, vidéo, poster | à venir | [plan](PLAN.md) |

**Ce qui est déjà mesuré**

| Mesure | Résultat | À savoir |
|---|---|---|
| Réponses justes du prototype (« avant ») | 7 sur 20, soit 35 % [18 ; 57] | une seule notation, sans second annotateur ([audit](docs/audit.md)) |
| Lecture des PDF, F1 par champ | 1,000 sur 11 pages de contrôle (prototype : 0,978) | score indicatif : pages annotées par un assistant IA, non relues ([rapport](docs/ingestion/qualite.md)) |
| Requêtes hostiles bloquées | 77 sur 77 | rejoué à chaque modification ([menaces](docs/threat-model.md)) |
| Charge de 20 utilisateurs | aucune erreur ; en usage courant, 95 % des réponses en 5 s au plus | avec un modèle simulé à 1,5 s par appel ; à 3 s par appel, 10 s : l'objectif de 8 s n'est plus tenu ([test](deploy/charge/README.md)) |

La fiabilité du **nouveau** moteur n'est pas encore publiée. Suivi : [feuille de route](https://github.com/grenzo/tai11-analyse-documents/issues/26) et [jalons](https://github.com/grenzo/tai11-analyse-documents/milestones).

## Essayer en local

Il faut [Git](https://git-scm.com/) et [Docker](https://docs.docker.com/get-docker/). Python, Node et make vivent dans le conteneur de développement.

```powershell
git clone https://github.com/grenzo/tai11-analyse-documents.git
cd tai11-analyse-documents
copy .env.example .env            # Linux / macOS : cp .env.example .env
.\scripts\dev.ps1 dev             # Linux / macOS : scripts/dev.sh dev
```

Le premier lancement prend quelques minutes : il construit l'image et télécharge les dépendances. Ouvrir ensuite http://localhost:5173 (documentation de l'API : http://localhost:8000/docs) ; Ctrl+C arrête l'application.

Par défaut, l'application répond avec un **moteur simulé** : des réponses enregistrées, faites de vraies valeurs des fiches, sans clé, sans base et sans compte.

<details>
<summary>Questions à essayer avec le moteur simulé</summary>

| La question contient… | Réponse simulée |
|---|---|
| (rien de particulier) | une valeur (indicateur chiffré) |
| « évolution », « trois » | plusieurs lignes, en graphique |
| « 2019 », « aucun » | résultat vide, avec avertissement |
| « meilleure » | demande de précision, à choix |
| « météo », « Geipi » | abstention motivée (hors périmètre) |
| « panne », « quota » | erreurs 503 et 429 |

</details>

<details>
<summary>Passer au vrai moteur</summary>

Il faut une base remplie et la clé d'un fournisseur (ou un modèle local) :

1. `.\scripts\dev.ps1 up` démarre PostgreSQL sur `127.0.0.1:5433` ;
2. `.\scripts\dev.ps1 ingest` importe les PDF de `documents_brut/` ;
3. dans `.env`, mettre `TAI_ENGINE=pipeline`, `GROQ_API_KEY=…` et, sur un poste de développement seulement, `TAI_ALLOW_ANONYMOUS_PIPELINE=true` pour se passer de comptes ([créer des comptes](backend/README.md)) ;
4. relancer `.\scripts\dev.ps1 dev`.

Détail des variables : [README du moteur](nl2sql/README.md#utilisation). Une question se pose aussi depuis un terminal : `uv run nl2sql ask "…" --strategy s4`. Cette commande ne lit pas `.env` : définir `NL2SQL_DATABASE_URL` et la clé dans le terminal.

</details>

## Architecture

```mermaid
flowchart LR
  PDF[(PDF CTI / DEFI)] --> ING[ingestion/<br/>extracteurs en plugins]
  subgraph PG[PostgreSQL 16]
    RAW[(raw<br/>documents, cellules lues)]
    CORE[(core<br/>valeurs et dimensions)]
    ANA[(analytics<br/>vues commentées)]
    APP[(app<br/>comptes, tableaux de bord,<br/>journal, exemples)]
  end
  ING --> RAW --> CORE --> ANA
  UI[frontend/<br/>React + ECharts] -->|HTTPS| API[backend/<br/>FastAPI]
  API --> ENG[nl2sql/<br/>moteur S0–S6]
  ENG -->|schéma + question| LLM[llm/<br/>fournisseurs gratuits<br/>ou modèle local]
  ENG -->|SELECT validé,<br/>lecture seule| ANA
  API --> APP
  EVAL[eval/<br/>banc d'évaluation] --> ENG
```

- Le modèle de langage ne voit que le schéma `analytics` : une douzaine de vues commentées, au lieu des 681 tables du prototype.
- Une requête générée passe **deux barrières indépendantes** : un validateur (`sqlglot`), puis un rôle PostgreSQL en lecture seule avec délai maximal.
- Chaque composant a **son propre rôle** dans la base : `app_rw` pour l'API, `ingest_rw` pour l'ingestion, `nl2sql_reader` pour le moteur.
- L'interface et l'API suivent un [contrat versionné](SPEC.md#81-contrat-de-réponse-de-lapi-v100-figé-le-03122026).

```text
backend/          API : questions, comptes, tableaux de bord, documents, administration
nl2sql/           moteur : question → SQL contrôlé → réponse, confiance et sources
llm/              fournisseurs de modèles : cache, quotas, plafond de dépense
ingestion/        PDF → PostgreSQL : extracteurs, migrations, catalogue d'indicateurs
eval/             banc d'évaluation : questions, mesures, rapport
frontend/         interface React et TypeScript
deploy/           production : installation, sauvegarde, restauration, test de charge
docs/             guides, décisions, modèle de données, menaces, audit, captures
documents_brut/   les 44 PDF publics du corpus (19 écoles, campagnes 2024 à 2026)
legacy/           prototype d'origine, figé pour comparaison
scripts/          relais vers le conteneur de développement, vérification rapide
```

## Développer

En plus de Git et Docker, installer [uv](https://docs.astral.sh/uv/), qui fournit Python.

```powershell
uv sync --all-packages            # environnement Python local, pour l'éditeur et les tests rapides
uv run pre-commit install         # contrôles au moment du commit
.\scripts\dev.ps1 check           # vérification complète, à lancer avant chaque PR
```

Sous Windows, remplacer `make <cible>` par `.\scripts\dev.ps1 <cible>` ; `make help` liste toutes les cibles. Avec VS Code, « Reopen in Container » ouvre le projet dans le conteneur.

| Au quotidien | Effet |
|---|---|
| `make dev` | API (port 8000) et interface (port 5173) |
| `make check` | Lint, format, typage, tests unitaires et frontend |
| `make up` / `make down` | Démarre / arrête PostgreSQL |
| `make ingest` | Importe les PDF de `documents_brut/` ; relançable sans risque |

<details>
<summary>Toutes les autres commandes</summary>

| Tests | Effet |
|---|---|
| `bash scripts/check-fast.sh` | Vérification rapide sur l'hôte (quelques secondes) |
| `make test` | Tous les tests Python avec couverture (seuil global de 80 %) |
| `make test-integration` | Tests qui ont besoin de PostgreSQL (après `make up`) |
| `make test-adversarial` | 77 requêtes hostiles contre le validateur, le rôle du moteur et le bac à sable (après `make up`) |
| `make e2e` | Parcours Playwright et audit d'accessibilité, sur une base jetable (après `make up`). Image de développement ancienne : `docker compose -f compose.dev.yaml build dev` |

| Données | Effet |
|---|---|
| `make ingest-reload` | Recharge les valeurs après une modification du catalogue d'indicateurs |
| `make ingest-reextract` | Relit les fiches du corpus déjà importées, après une correction de l'extracteur |
| `make worker` | Traite les imports demandés par l'interface |
| `make oracle` | Compare l'extraction au prototype ([résultats](docs/ingestion/oracle.md)) |
| `make qualite` | Mesure la qualité de l'extraction ([résultats](docs/ingestion/qualite.md)) |

| Moteur et banc | Effet |
|---|---|
| `uv run nl2sql ask "…" --strategy s4` | Pose une question depuis le terminal (`--json`, `--trace`, `--model`) |
| `make bench MODELS=… STRATEGIES=…` | Mesure sur le jeu de développement, puis rapport ([mode d'emploi](eval/README.md)) |
| `make bench-report` | Régénère le rapport et les figures |
| `make bench-test` | Jeu de test, **une seule fois**, au gel du 24/01 |

| API et comptes | Effet |
|---|---|
| `make api` | API seule sur le port 8000 |
| `make openapi`, puis `make api-types` | Régénère le contrat, puis les types TypeScript du client |
| `uv run tai-api-admin create-user --email … --role admin` | Crée un compte (`lecteur`, `editeur` ou `admin`) |
| `uv run tai-api-admin purge` | Applique la conservation de 12 mois au journal |

| Production et rendu | Effet |
|---|---|
| `make deploy ARGS="--site … --admin …"` | Installe ou met à jour le serveur où on la lance (pas depuis le conteneur) |
| `deploy/recette.sh --machine-jetable` | Recette du déploiement. **Efface** l'installation présente |
| `deploy/charge/charge.sh --machine-jetable` | Test de charge à 20 utilisateurs |
| `make zip NOMS=NOM1_NOM2` | Archive de rendu, contrôlée (secrets, artefacts, contacts) |

</details>

**Règles de contribution**

- Une branche par sujet, jamais de travail direct sur `main` ; la PR est fusionnée quand la CI est verte.
- Commits et PR en français, courts, à l'impératif ou au nom (« Ajout de… », « Corrige… »).
- Une fonctionnalité absente de [SPEC.md](SPEC.md) y est d'abord ajoutée. Une décision structurante donne lieu à un [ADR](docs/adr/README.md).
- Aucun secret dans le dépôt : ils restent dans `.env`, et la CI cherche les fuites dans tout l'historique.

## Documentation

| Sujet | Documents |
|---|---|
| **Utiliser et administrer** | [Guide utilisateur](docs/guide-utilisateur.md) · [Guide administrateur](docs/guide-administrateur.md) · [Reste à faire](docs/reste-a-faire.md) |
| **Cadrage** | [Spécification](SPEC.md) · [Plan et avancement](PLAN.md) · [Audit du prototype](docs/audit.md) |
| **Conception** | [Décisions (ADR)](docs/adr/README.md) · [Modèle de données](docs/data-model.md) · [Modèle de menace](docs/threat-model.md) · [Contrat de l'API](docs/api/openapi-v1.json) |
| **Mesures** | [Protocole du banc](docs/benchmark/protocol.md) · [Qualité d'extraction](docs/ingestion/qualite.md) · [Comparaison au prototype](docs/ingestion/oracle.md) · [Comparaison à Docling](docs/ingestion/docling.md) · [Test de charge](deploy/charge/README.md) |
| **Paquets** | [backend](backend/README.md) · [nl2sql](nl2sql/README.md) · [llm](llm/README.md) · [ingestion](ingestion/README.md) · [eval](eval/README.md) · [legacy](legacy/README.md) |
| **Outils** | [Consignes pour Claude Code](CLAUDE.md) |

## Crédits

Le corpus est constitué de documents publics. Le prototype d'origine est l'œuvre d'Alexandre Roullet ([`Lex0os/RAG_Polytech`](https://github.com/Lex0os/RAG_Polytech)).
