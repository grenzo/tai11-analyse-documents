# nl2sql — moteur Text-to-SQL

Le moteur transforme une question en français en requête SQL sur le schéma
`analytics`, l'exécute et renvoie un résultat explicable ([contrat](src/nl2sql/contract.py),
SPEC F13 à F22). Ce paquet ne dépend ni de l'API ni de l'interface.

État au 04/12/2026 : la **chaîne d'exécution sécurisée** est en place et testée.
L'abstraction des fournisseurs LLM, le pipeline (S0 à S6) et le calcul de la
confiance viennent ensuite. En attendant, [`fake.py`](src/nl2sql/fake.py) sert de moteur simulé à l'API.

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

## Utilisation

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
| [`ingestion/tests/test_analytics.py`](../ingestion/tests/test_analytics.py) | les 19 questions de référence de l'audit (B01 à B19) donnent la réponse attendue en passant par le validateur et le bac à sable ; aucun oracle sur les valeurs personnelles (F9) ; aucune valeur citée dans les erreurs (NF9) | `make test-integration` |

Les tests d'intégration utilisent la base `<base>_test` du serveur de `DATABASE_URL`, jamais la base de développement.
