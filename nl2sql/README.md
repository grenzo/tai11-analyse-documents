# nl2sql — moteur Text-to-SQL

Le moteur transforme une question en français en requête SQL sur le schéma
`analytics`, l'exécute et renvoie un résultat explicable ([contrat](src/nl2sql/contract.py),
SPEC F13 à F22). Ce paquet ne dépend ni de l'API ni de l'interface.

État au 04/12/2026 : la **chaîne d'exécution sécurisée** et le **pipeline S0 à S6**
sont en place et testés. Le score de confiance est provisoire : sa calibration viendra
avec le banc (phase 5). L'API utilise le vrai moteur avec `TAI_ENGINE=pipeline`, et le
moteur simulé ([`fake.py`](src/nl2sql/fake.py)) par défaut. Le vrai moteur exige des comptes
(`TAI_DATABASE_URL`, `TAI_PSEUDONYM_SECRET` : [README du backend](../backend/README.md)), ou
`TAI_ALLOW_ANONYMOUS_PIPELINE=true` sur un poste de développement.

## Pipeline ([`pipeline.py`](src/nl2sql/pipeline.py), F13 à F20, [ADR 0006](../docs/adr/0006-pipeline-provenance-vote-confiance.md))

```mermaid
flowchart LR
  Q[question] --> I{intention<br/>S6}
  I -- précision --> CL[clarification]
  I -- hors périmètre --> AB[abstention]
  I -- répondre --> L[schema linking<br/>S3+]
  L --> G[génération<br/>schéma, few-shot S2+, plan S3+]
  G --> V[validate_sql + bac à sable]
  V -- erreur ou vide --> C[auto-correction<br/>S4+, au plus 2]
  C --> V
  V --> VO[vote entre N candidates<br/>S5+]
  VO --> P[provenance, avertissements,<br/>graphique, confiance]
```

| Stratégie | Étapes ([`strategies/`](src/nl2sql/strategies)) |
|---|---|
| S0 | DDL brut, une requête |
| S1 | + schéma enrichi : commentaires des vues, valeurs d'exemple en liste blanche, glossaire |
| S2 | + 3 exemples few-shot validés, les plus proches de la question |
| S3 | + schema linking (1 à 4 vues utiles entrent dans le prompt, sinon un schéma résumé) et plan en étapes |
| S4 | + auto-correction, au plus 2 tentatives (stratégie de production par défaut) |
| S5 | + 5 candidates (température 0 puis 0,7, graines fixes) et vote sur le résultat |
| S6 | + garde-fou d'intention : clarification ou abstention motivée |

- **Stratégies** : un fichier YAML par stratégie, validé par Pydantic.
  `Strategy.without("vote")` donne les variantes d'ablation du banc.
- **Empreinte** (`meta.strategy_hash`, NF16) : `<empreinte de la stratégie>.<8 caractères>`.
  La première partie est celle qu'affiche `nl2sql strategies` ; la seconde couvre les
  gabarits de prompts, les exemples, le schéma vu par le modèle et le plafond de tokens.
- **Prompts** ([`prompts.py`](src/nl2sql/prompts.py)) :
  - consignes et schéma d'abord, question en dernier ;
  - la question est placée entre balises `<question>` et traitée comme une donnée (T1) ;
  - campagnes et nombre d'écoles viennent du catalogue, pas du code ;
  - chaque sortie est validée par un schéma Pydantic strict (T14).
- **Coût borné** (T7) :
  - par défaut, le champ `strategy` de la requête est ignoré : seule la stratégie du moteur
    s'applique (`NL2SQL_ALLOW_REQUEST_STRATEGY` pour le banc) ;
  - une échéance par question (`NL2SQL_DEADLINE_S`) arrête les corrections et les
    candidates restantes ;
  - le schéma envoyé reste sous 2 500 tokens en moyenne (NF4) : 1 à 4 vues détaillées, ou un
    résumé de toutes les vues si le linking échoue.
- **Aucune ligne de résultat n'est envoyée au LLM** (T6). L'auto-correction ne transmet que
  le code et le message d'erreur, et un résultat vide déclenche une vérification des
  filtres, sans donnée.
- **Provenance** ([`provenance.py`](src/nl2sql/provenance.py)) : des requêtes dérivées de l'arbre sqlglot
  rendent le `document_id` et la page de chaque valeur, et repassent par le validateur
  et le bac à sable. Sans source vérifiable, le pipeline s'abstient. Au-delà de 20 pages,
  la liste est coupée et l'avertissement `sources_truncated` le dit.
- **Avertissements** (F29) : troncature, résultat vide, valeurs manquantes, école ou
  campagne demandée sans aucune ligne, campagnes mélangées, confiance faible.
- **Confiance** ([`confidence.py`](src/nl2sql/confidence.py)) : signaux du contrat et score provisoire.
  Sans vote ni linking, le score ne dépasse pas « moyenne ».
- **Exemples** ([`examples/seed.jsonl`](src/nl2sql/examples/seed.jsonl)) :
  - 21 exemples vérifiés sur la base, sans recouvrement avec les questions de référence ;
  - `NL2SQL_EXAMPLES` ajoute un fichier JSONL ;
  - `exclude_examples` écarte les questions évaluées ; `ExampleStore.overlapping` fait le
    contrôle de recouvrement du protocole (cosinus < 0,9 et SQL différent).
- **Erreurs** :
  - quota ou fournisseur indisponible : `429 quota_exceeded` ou `503 llm_unavailable` ;
  - base injoignable : `503 database_unavailable` ;
  - stratégie non livrée, quand celle de l'appelant est acceptée : `400 strategy_unavailable` ;
  - URL de base mal formée ou mauvais rôle : `CatalogError` au démarrage, sans citer l'URL ;
  - requête impossible à écrire : abstention motivée, sans SQL (le SQL tenté reste dans la trace).

## Défense en profondeur

Toute requête proposée par un LLM traverse deux barrières indépendantes ; chacune
suffit à empêcher une écriture (menaces T3 à T5 du [modèle de menace](../docs/threat-model.md)).

```mermaid
flowchart LR
  LLM[SQL proposé] --> V[validate_sql<br/>AST sqlglot]
  V -- refus : code stable --> C[auto-correction ou abstention]
  V -- ValidatedSQL --> S[execute<br/>bac à sable]
  S --> PG[(PostgreSQL<br/>rôle nl2sql_reader)]
```

### 1. Validateur ([`validator.py`](src/nl2sql/validator.py), F16)

- une seule instruction, dont la racine est `SELECT` ou une opération ensembliste (`WITH … SELECT` compris) ;
- aucun nœud d'écriture, de définition ou de commande (`INSERT`, `COPY`, `SET`, `SELECT … INTO`, `FOR UPDATE`…), pas de `WITH RECURSIVE` ;
- tables du schéma `analytics` uniquement, vérifiées portée par portée : une CTE
  ne masque une table que là où elle est visible ;
- fonctions en **liste blanche stricte** : classes sqlglot connues (agrégats,
  fenêtres, calcul, texte, dates), et noms pour les fonctions que sqlglot ne connaît
  pas. Tout le reste est refusé. Une liste noire, vérifiée sur le nom réellement
  émis (`CurrentVersion` s'écrit `VERSION()`), journalise les tentatives (`pg_*`,
  `lo_*`, `dblink`, `current_setting`, `version`, `current_user`, `repeat`, `lpad`,
  `rpad`, `format`, `replace`…). Pas de fonction dans le `FROM`, pas d'appel
  qualifié (`pg_catalog.f()`), pas d'`OPERATOR(…)` ;
- conversions vers des types simples seulement (pas de `regclass`, `xml`, `jsonb`…),
  tailles bornées à 1 000 (`CHAR(10485760)` fabriquerait une valeur géante) ;
- complexité bornée : 8 portées au plus (requête, CTE, sous-requêtes ; les questions
  de référence en utilisent 3) et 16 opérandes de concaténation (`||`, `concat`,
  `ARRAY[…]`), sans quoi une chaîne de CTE `v || v` double la valeur et le plan à
  chaque niveau ; imbrication extrême refusée proprement (`RecursionError` convertie) ;
- `LIMIT` ajouté ou ramené à `max_rows + 1` (1 001 par défaut) : la ligne en trop signale la troncature ;
- SQL **régénéré** par sqlglot sans les commentaires, puis revalidé : c'est ce texte-là, et lui seul, qui est exécuté ;
- résultat **scellé** (HMAC, clé tirée au démarrage) : le bac à sable refuse une
  `ValidatedSQL` fabriquée ailleurs ou modifiée après coup (`dataclasses.replace`).

Chaque refus lève `SQLRejectedError` avec un `code` stable (`table_inconnue`,
`fonction_interdite`, `cte_recursive`…) et un `detail` destiné à l'auto-correction.

### 2. Bac à sable ([`sandbox.py`](src/nl2sql/sandbox.py), F17, NF7)

- requête refusée sans sceau valide, avant toute connexion ;
- connexion par `NL2SQL_DATABASE_URL`, refusée si la session n'est pas, à tous égards,
  celle du rôle `nl2sql_reader` (utilisateur courant et de session, pas de
  superutilisateur : `options=-c role=…` ne suffit pas), ou si l'encodage n'est pas UTF8 ;
- transaction `READ ONLY`, toujours annulée, connexion toujours fermée ; délais
  (5 s au plus), `work_mem`, `search_path` et `standard_conforming_strings`
  réimposés pour la transaction, car un rôle ordinaire peut lever ses propres réglages ;
- requête enveloppée dans `SELECT r.* FROM (…) AS r … LIMIT 1001` : tout ce qui
  n'est pas une requête de lecture devient une erreur de syntaxe, le plafond de
  lignes ne dépend pas du validateur, et une ligne de plus de 64 Kio est refusée
  par PostgreSQL avant d'être envoyée. L'enveloppe suppose un texte bien formé, ce
  que garantissent la régénération par sqlglot et le sceau ;
- envoi par le protocole étendu, qui n'accepte qu'une instruction ;
- erreurs traduites en codes stables (`delai_depasse`, `droits_insuffisants`,
  `resultat_trop_volumineux`…) ; le message de PostgreSQL n'est repris que s'il ne
  peut pas citer de valeur (syntaxe, droits, délai), sinon un message générique avec
  le SQLSTATE (NF9). Une erreur de connexion ne reprend jamais le message de libpq.

### 3. Rôle `nl2sql_reader` (migrations [`0003`](../ingestion/src/ingestion/migrations/versions/0003_role_nl2sql_reader.py) et [`0004`](../ingestion/src/ingestion/migrations/versions/0004_vues_security_barrier.py))

`SELECT` sur les vues `analytics` et rien d'autre, lecture seule par défaut,
délais, mémoire et fichiers temporaires bornés, 10 connexions au plus (détail
dans le [modèle de données](../docs/data-model.md#4-rôles-postgresql)). Même passé en
lecture-écriture, il n'a rien à écrire : ni tables temporaires, ni objets
volumineux. Les vues sont en `security_barrier` : aucun prédicat ne peut sonder les
valeurs personnelles qu'elles écartent (F9). La migration crée le rôle sans droit
de connexion ; `tai-ingest` lui donne ensuite son mot de passe, lu dans
`NL2SQL_READER_PASSWORD`, sous forme de vérificateur SCRAM.

Risques résiduels (modèle de menace, R4 et R5) : mémoire du serveur face aux
agrégats sur produits cartésiens, et usage direct des identifiants du rôle.

### 4. Rejeu et filtres des widgets ([`replay.py`](src/nl2sql/replay.py), [`filters.py`](src/nl2sql/filters.py), F35, F36)

`Engine.replay(sql, question, filters)` rafraîchit un widget de tableau de bord : la requête enregistrée repasse par les
couches ci-dessus, sans appel au LLM, et ses sources sont recalculées. Les filtres globaux (école, campagne, source, réseau
Polytech) ne s'appliquent qu'aux requêtes qui exposent la dimension, d'après l'**origine** de la colonne et non son nom : dans le
`WHERE` externe, donc avant le tri et la limite, quand c'est exact ; autour de la requête sinon ; jamais en silence
(`filters_ignored`, avertissements). Voir l'[ADR 0008](../docs/adr/0008-tableaux-de-bord.md), [`test_replay.py`](tests/test_replay.py) et
[`test_replay_db.py`](tests/test_replay_db.py), qui compare chaque requête filtrée à une requête de référence sur de vraies fiches.

## Utilisation

```bash
export NL2SQL_DATABASE_URL=postgresql://nl2sql_reader:…@127.0.0.1:5433/tai11
export GROQ_API_KEY=…                       # ou un modèle local : --model local-qwen3-4b
uv run nl2sql ask "Combien d'enseignants-chercheurs à Polytech Lyon en 2026 ?" --strategy s4 --trace
uv run nl2sql ask "…" --json                # réponse complète au format du contrat
uv run nl2sql strategies                    # stratégies, étapes et empreintes
uv run nl2sql schema --views effectifs      # schéma tel que le voit le modèle, avec son poids en tokens
```

| Variable | Rôle | Défaut |
|---|---|---|
| `NL2SQL_DATABASE_URL` | connexion du rôle `nl2sql_reader` | (requise) |
| `NL2SQL_STRATEGY` | stratégie de production | `s4` |
| `NL2SQL_MODEL` | modèle imposé (clé de la configuration `tai_llm`) | celui de la stratégie |
| `NL2SQL_EXAMPLES` | fichier JSONL d'exemples few-shot supplémentaires | aucun |
| `NL2SQL_ALLOW_REQUEST_STRATEGY` | `1` : suivre le champ `strategy` de la requête (banc) | ignoré |
| `NL2SQL_DEADLINE_S` | échéance par question, en secondes (1 à 600) ; `off` : aucune (banc) | `90` |
| `NL2SQL_SCHEMA_SAMPLES` | `off` : aucune valeur d'exemple dans les prompts | `on` |

La commande `nl2sql ask` suit toujours `--strategy` : c'est un outil de diagnostic local.

```python
from nl2sql.contract import QuestionRequest
from nl2sql.pipeline import PipelineEngine
from nl2sql.strategy import load_strategy

engine = PipelineEngine.from_env()
run = engine.run(QuestionRequest(question="…"), strategy=load_strategy("s5"))
run.response  # QuestionResponse (contrat v1)
run.trace  # étapes, tokens, latences, températures, graines, issues : pour le banc
run.fingerprint  # empreinte de la configuration effective
```

Exécuter une requête validée, sans LLM :

```python
from nl2sql.sandbox import execute
from nl2sql.validator import validate_sql

views = ["effectifs", "personnels", ...]  # vues du schéma analytics
result = execute(validate_sql("SELECT ecole, effectif FROM effectifs", views))
result.columns, result.rows, result.truncated
```

## Tests

| Fichier | Contenu | Commande |
|---|---|---|
| [`test_validator.py`](tests/test_validator.py) | requêtes légitimes, codes de refus, plafond de lignes, propriétés (hypothesis) : toute requête acceptée est sûre au regard d'un contrôle indépendant, et la validation est idempotente | `make test-unit` |
| [`adversarial_corpus.py`](tests/adversarial_corpus.py), [`test_adversarial.py`](tests/test_adversarial.py) | 77 requêtes hostiles (T3 à T5) toutes refusées par le validateur ; puis, validateur contourné, arrêtées par le rôle seul (connexion directe, plusieurs instructions possibles, passage en lecture-écriture compris) ou par le bac à sable ; base, rôles et droits inchangés après coup ; droits exacts du rôle ; requêtes non scellées refusées ; requêtes coûteuses mais acceptées interrompues en moins de 6,5 s | `make test-adversarial` (job CI `adversarial`) |
| [`test_pipeline.py`](tests/test_pipeline.py) | chaque stratégie avec un LLM scripté et une base simulée : prompts, auto-correction, vérification d'un résultat vide, vote, intention, erreurs du fournisseur et de la base, abstention sans source ; chaque étape retirée seule de S6 (ablations) ; budget de tokens NF4 ; échéance et stratégie de l'appelant (T7) ; avertissements F29 ; aucune ligne de résultat dans un prompt, sur chacun des chemins d'auto-correction (sonde canari) | `make test-unit` |
| [`test_strategy.py`](tests/test_strategy.py), [`test_fewshot.py`](tests/test_fewshot.py), [`test_schema_catalog.py`](tests/test_schema_catalog.py), [`test_provenance.py`](tests/test_provenance.py), [`test_answer_format.py`](tests/test_answer_format.py), [`test_confidence.py`](tests/test_confidence.py), [`test_cli_nl2sql.py`](tests/test_cli_nl2sql.py) | étapes isolées : stratégies et ablations, exemples (valides, sans recouvrement), rendus du schéma et filtre des valeurs d'exemple, requêtes de provenance, mise en forme, confiance, commande | `make test-unit` |
| `test_catalogue_lu_en_base…`, `test_requetes_de_provenance_executables_en_base` | catalogue lu avec le rôle de lecture ; exemples et requêtes de provenance exécutables | `make test-integration` |
| [`ingestion/tests/test_analytics.py`](../ingestion/tests/test_analytics.py) | les 19 questions de référence de l'audit (B01 à B19) donnent la réponse attendue en passant par le validateur et le bac à sable ; aucun oracle sur les valeurs personnelles (F9) ; aucune valeur citée dans les erreurs (NF9) | `make test-integration` |

Les tests d'intégration utilisent la base `<base>_test` du serveur de `DATABASE_URL`, jamais la base de développement.
