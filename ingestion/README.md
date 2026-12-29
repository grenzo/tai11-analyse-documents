# `ingestion/` — des PDF à PostgreSQL

Paquet `tai11-ingestion` (module `ingestion`). Décisions : [ADR 0004](../docs/adr/0004-modele-de-donnees.md) ;
schéma : [modèle de données](../docs/data-model.md) ; exigences : SPEC F1–F10.

```powershell
.\scripts\dev.ps1 up            # PostgreSQL
make ingest                     # (dans le conteneur) migrations puis import de documents_brut/
uv run tai-ingest a.pdf b.pdf   # sur l'hôte, avec DATABASE_URL
uv run tai-ingest --processus 4 documents_brut   # extractions en parallèle (défaut : min(4, cœurs))
make ingest-reload              # recharge les faits après une modification du catalogue
make ingest-reextract           # relit les fiches importées par une version plus ancienne de l'extracteur
```

## Chaîne de traitement

```mermaid
flowchart LR
  PDF --> SHA[sha256<br/>déjà vu ?] --> PLG[plugin qui<br/>reconnaît le PDF] --> META[école et campagne<br/>lues dans le PDF]
  META --> RAW[(raw.cellules<br/>raw.extraction_issues)] --> UNI{autre document actif<br/>même école, source, campagne ?}
  UNI -- non --> FACTS[(core.fait_valeur)]
  UNI -- oui --> DEC[statut « a_decider »<br/>aucune valeur chargée]
```

| Module | Rôle |
|---|---|
| `plugins/` | Contrat `ExtractorPlugin`, découverte par le point d'entrée `tai11.extractors`, plugins `cti` et `defi` |
| `extractors/_cti.py`, `_defi.py` | Cœurs d'extraction portés du prototype ; comportement figé par le test oracle, corrections désactivables (voir plus bas) |
| `pipeline.py` | Import idempotent : empreinte, doublons, reprise sur erreur, unicité (école, source, campagne) |
| `facts.py` | Cellules d'un document actif → faits (indicateur, formation, voie, sexe) ; catalogue |
| `normalize.py` | Règles déterministes : code normalisé, voie et sexe tirés des libellés, spécialité des formations |
| `db.py`, `migrations/` | Schéma `raw`/`core` (SQLAlchemy Core) et migrations Alembic ; un test vérifie qu'ils concordent |
| `migrations/versions/0002_vues_analytics.py` | Vues `analytics` commentées, seule surface du LLM (SPEC §8.2) |
| `migrations/versions/0003_…`, `0005_schema_app.py`, `0006_tableaux_de_bord.py`, `0007_file_de_depot.py` | Rôles de connexion `nl2sql_reader`, `app_rw`, `ingest_rw` ; schéma `app` du backend et extension pgvector ; tableaux de bord, widgets, partages ; file d'attente des imports |
| `worker.py` | Worker des imports demandés par l'interface (voir plus bas) |
| `data/ecoles.csv` | Référentiel des écoles et motifs de reconnaissance |
| `data/indicateurs.csv` | Catalogue relu : libellé, thème, unité, type, rubriques personnelles (F8, F9) |
| `data/correspondances.csv` | Codes renumérotés d'une campagne à l'autre (DEFI) |

## Migrations et rôles PostgreSQL

`tai-ingest` applique les migrations avant tout import (`--migrer-seulement` pour s'arrêter là), avec le compte
propriétaire de `DATABASE_URL`. La chaîne Alembic est commune à tout le projet : elle crée aussi le schéma `app`
du backend, dont le modèle de référence est `backend/src/tai_api/db.py` ([ADR 0007](../docs/adr/0007-comptes-sessions-journal.md)).

Les migrations créent trois rôles de connexion, sans droit de connexion ni mot de passe. À chaque migration,
`tai-ingest` donne à chacun le mot de passe de sa variable, si elle est définie (seul un vérificateur SCRAM part au serveur) :

| Rôle | Variable | Droits |
|---|---|---|
| `nl2sql_reader` | `NL2SQL_READER_PASSWORD` | lecture des vues `analytics` (moteur) |
| `app_rw` | `APP_RW_PASSWORD` | lecture-écriture sur `app` (API) |
| `ingest_rw` | `INGEST_RW_PASSWORD` | lecture-écriture sur `raw` et `core` et suivi de `depot.demandes` (worker d'import) |

Détail des droits : [modèle de données §4](../docs/data-model.md#4-rôles-postgresql). Les rôles sont communs à
tout le serveur : un retour arrière retire leurs droits sur la base sans les supprimer.

## Worker d'import ([ADR 0009](../docs/adr/0009-import-par-l-interface.md))

L'API dépose un PDF et ajoute une demande ; `tai-ingest-worker` la traite, une à la fois, sous le rôle `ingest_rw` :

```bash
make worker                          # dans le conteneur de développement
uv run tai-ingest-worker --une-fois  # traite ce qui attend, puis s'arrête
```

| Variable | Rôle |
|---|---|
| `INGEST_DATABASE_URL` | Connexion sous `ingest_rw` ; un rôle plus puissant est refusé |
| `TAI_DEPOSIT_DIR` | Dossier où l'API dépose les PDF (`<sha256>.pdf`), vidé au fur et à mesure |
| `TAI_STORAGE_DIR` | Dossier des PDF importés, d'où l'API les sert ; aussi utilisé par `tai-ingest` |
| `TAI_IMPORT_TIMEOUT_S` | Délai d'une extraction (300 s par défaut), faite dans un processus à part ; 200 pages au plus |

Pour que l'interface ouvre les PDF d'un corpus importé avant ce réglage, relancer `tai-ingest` avec `TAI_STORAGE_DIR` :
les documents déjà extraits ne sont pas retraités, leurs PDF sont seulement rangés.

## Ajouter un type de document

1. Écrire une classe avec `name`, `version`, `detect(first)`, `read_meta(first)` et `extract(path)` (voir `plugins/cti.py`).
2. La déclarer dans `pyproject.toml` : `[project.entry-points."tai11.extractors"]`.
3. Ajouter ses rubriques à `data/indicateurs.csv` (le brouillon `scripts/draft_catalogue.py` aide), puis `make ingest-reload`.

## Corriger l'extraction sans perdre l'oracle

Le prototype reste la référence de non-régression. Toute correction du cœur
d'extraction est donc **désactivable** : désactivée, le portage reproduit le
prototype cellule pour cellule (fidélité mesurée par l'oracle) ; activée, son
effet est listé cellule par cellule dans le rapport, avec la raison.

| Correction | Option | Défaut corrigé |
|---|---|---|
| DT14 (audit §3.3) | `extract_pdf(..., ruled_rows=False)` pour la désactiver | Cellule sur plusieurs lignes (« 5 ans » / « (Maximale) ») coupée entre deux rubriques : les valeurs des rubriques à colonnes de voies sont lues entre les filets du formulaire |
| En-têtes de voies (CTI, II.1) | même option | L'en-tête d'un diplôme servait aussi au suivant, dont l'intitulé anglais était découpé ; celui d'une formation à voie unique ou FISEA n'était pas reconnu ; celui d'un diplôme coupé par un saut de page n'était pas repris |
| Lignes sur plusieurs hauteurs de texte (CTI, II.1) | même option | Libellés et valeurs d'une ligne de formulaire sont lus d'un bloc entre deux filets (`banded_rows`) : une phrase sur cinq lignes donnait cinq valeurs |
| Textes longs (CTI, I.5, I.7, I.11…) | même option | Un nombre ou une date en fin de ligne passait pour le début de la valeur, qui était tronquée |
| Doctorants (DEFI, I.2) | `extract_pdf(..., fixes=False)` | Leurs effectifs et le total général étaient rangés dans « Autres diplômes nationaux » |
| Lignes de texte (DEFI, V.4, VI.5, VII.8) | même option | Une ligne sans nombre était ignorée dans un tableau de nombres ; l'en-tête « Semaines de stages obligatoires » manquait ; « 1ère année… : » passait pour une valeur |

Le chargement écarte aussi les colonnes où l'extracteur note comment il a lu une
période (`TRACE_COLUMNS`, `facts.py`) : elles restent dans `raw.cellules`.

Une base existante ne profite d'une correction qu'après `make ingest-reextract` (corpus local) ou
`tai-ingest-worker --reextraire` (PDF déposés, lus dans un processus isolé) : les fiches
dont `version_extracteur` a changé sont relues, une transaction par fiche ; en cas d'échec,
les anciennes valeurs restent.

Pour une nouvelle correction : une nouvelle `version` du plugin, un paramètre désactivable, un test dans
`tests/test_extractors.py`, une entrée dans `EXPLANATIONS` (`scripts/oracle.py`),
puis `make oracle` et `make qualite`.

## Vérifications

- `uv run pytest ingestion/tests -m "not integration"` : règles, plugins et corrections d'extraction (quelques secondes).
- `uv run pytest ingestion/tests -m integration` : base dédiée `<base>_test` (jamais la base de développement), idempotence, doublons, unicité, reprise, provenance, et oracle sur deux fiches.
- `test_roles.py` (intégration) : schéma `app`, extension pgvector rangée dans `app`, droits exacts des trois rôles de connexion, retour arrière.
- `test_analytics.py` (intégration) : importe 27 fiches et vérifie les réponses aux questions de référence B01–B19 sur les vues `analytics`, les commentaires de toutes les colonnes et l'absence de données personnelles.
- `make oracle` : rapport complet sur les 44 PDF, [docs/ingestion/oracle.md](../docs/ingestion/oracle.md) (fidélité du portage, puis effet des corrections ; 3 processus, `ORACLE_PROCESSUS` pour changer).
- `make qualite` : précision, rappel et F1 sur des pages annotées dans `tests/annotations/`, [docs/ingestion/qualite.md](../docs/ingestion/qualite.md). Trois échantillons : `pages.txt` et `pages-2.txt` (mise au point des corrections), `controle.txt` (autres fiches, tiré après). Annotations en texte (plus simples à relire que du JSON), rédigées par un assistant IA. Une correction trouvée sur `controle.txt` impose d'en tirer un nouveau.
