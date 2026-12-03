# `ingestion/` — des PDF à PostgreSQL

Paquet `tai11-ingestion` (module `ingestion`). Décisions : [ADR 0004](../docs/adr/0004-modele-de-donnees.md) ;
schéma : [modèle de données](../docs/data-model.md) ; exigences : SPEC F1–F10.

```powershell
.\scripts\dev.ps1 up            # PostgreSQL
make ingest                     # (dans le conteneur) migrations puis import de documents_brut/
uv run tai-ingest a.pdf b.pdf   # sur l'hôte, avec DATABASE_URL
uv run tai-ingest --processus 4 documents_brut   # extractions en parallèle (défaut : min(4, cœurs))
make ingest-reload              # recharge les faits après une modification du catalogue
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
| `extractors/_cti.py`, `_defi.py` | Cœurs d'extraction portés du prototype ; comportement figé par le test oracle |
| `pipeline.py` | Import idempotent : empreinte, doublons, reprise sur erreur, unicité (école, source, campagne) |
| `facts.py` | Cellules d'un document actif → faits (indicateur, formation, voie, sexe) ; catalogue |
| `normalize.py` | Règles déterministes : code normalisé, voie et sexe tirés des libellés, spécialité des formations |
| `db.py`, `migrations/` | Schéma `raw`/`core` (SQLAlchemy Core) et migrations Alembic ; un test vérifie qu'ils concordent |
| `migrations/versions/0002_vues_analytics.py` | Vues `analytics` commentées, seule surface du LLM (SPEC §8.2) |
| `data/ecoles.csv` | Référentiel des écoles et motifs de reconnaissance |
| `data/indicateurs.csv` | Catalogue relu : libellé, thème, unité, type, rubriques personnelles (F8, F9) |
| `data/correspondances.csv` | Codes renumérotés d'une campagne à l'autre (DEFI) |

## Ajouter un type de document

1. Écrire une classe avec `name`, `version`, `detect(first)`, `read_meta(first)` et `extract(path)` (voir `plugins/cti.py`).
2. La déclarer dans `pyproject.toml` : `[project.entry-points."tai11.extractors"]`.
3. Ajouter ses rubriques à `data/indicateurs.csv` (le brouillon `scripts/draft_catalogue.py` aide), puis `make ingest-reload`.

## Vérifications

- `uv run pytest ingestion/tests -m "not integration"` : règles et plugins (quelques secondes).
- `uv run pytest ingestion/tests -m integration` : base dédiée `<base>_test` (jamais la base de développement), idempotence, doublons, unicité, reprise, provenance, et oracle sur deux fiches.
- `test_analytics.py` (intégration) : importe 27 fiches et vérifie les réponses aux questions de référence B01–B19 sur les vues `analytics`, les commentaires de toutes les colonnes et l'absence de données personnelles.
- `make oracle` : rapport complet sur les 44 PDF, [docs/ingestion/oracle.md](../docs/ingestion/oracle.md).
