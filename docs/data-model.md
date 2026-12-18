# Modèle de données

> Phase 3 (lot A2, #12). Décision et options écartées : [ADR 0004](adr/0004-modele-de-donnees.md). Exigences couvertes : F2–F9, F35, F42 ; interface entre binômes : [SPEC §8.2](../SPEC.md#82-schéma-analytics-figé-le-03122026-migration-0002_vues_analytics).

## 1. Principes

1. **Pensé pour les questions, pas pour la mise en page.** Une valeur est un *fait* : quelle école, quelle campagne, quel indicateur, pour quelle formation, quelle voie, quel sexe. Le prototype créait une table par section de PDF (681 tables) ; ici, une seule table de faits et des dimensions partagées.
2. **Provenance totale.** Chaque fait référence la cellule extraite, son document et sa page (F6) ; l'interface peut ouvrir le PDF à la bonne page.
3. **La campagne est celle écrite dans le PDF**, jamais celle du nom de fichier ; un écart est signalé (F3).
4. **Un seul document actif par (école, source, campagne)** : un second document pour le même triplet attend une décision et n'alimente pas les faits (F4). Fin du double comptage de Dijon 2026.
5. **Trois couches** : `raw` garde ce que l'extracteur a lu, tel quel ; `core` le structure ; `analytics` le présente. Le LLM ne voit **que** `analytics` (modèle de menace T5).
6. **Le catalogue d'indicateurs est la clé des comparaisons** : un code stable sans indice de diplôme (`II.1-D6-7-1` → `II.1-D*-7-1`), des correspondances explicites quand un code DEFI change de sens d'une campagne à l'autre, et un marquage des rubriques personnelles (F9).

## 2. Modèle conceptuel (MCD)

```mermaid
erDiagram
  DOCUMENT ||--o{ CELLULE : "contient"
  DOCUMENT ||--o{ ANOMALIE : "signale"
  DOCUMENT }o--|| ECOLE : "décrit"
  DOCUMENT }o--|| CAMPAGNE : "porte sur"
  DOCUMENT }o--|| SOURCE : "est de type"
  CELLULE ||--o| FAIT : "devient"
  FAIT }o--|| INDICATEUR : "mesure"
  FAIT }o--o| FORMATION : "concerne"
  FAIT }o--o| VOIE : "concerne"
  FORMATION }o--|| ECOLE : "est délivrée par"
  INDICATEUR }o--|| SOURCE : "appartient à"
  INDICATEUR ||--o{ CORRESPONDANCE : "est désigné par"
  CORRESPONDANCE }o--|| CAMPAGNE : "vaut pour"
```

| Entité | Sens | Identifiant naturel |
|---|---|---|
| Document | Un fichier PDF importé | empreinte sha256 |
| Cellule | Une valeur lue par l'extracteur, avec ses libellés de ligne et de colonne | document + rang |
| Anomalie (`raw.extraction_issues`) | Correction, doute ou incohérence signalés à l'extraction ou au chargement | — |
| École | Établissement (réseau Polytech ou non) | code (`MARSEILLE`) |
| Campagne | Année de collecte inscrite sur la fiche | année |
| Source | CTI ou DEFI | code |
| Indicateur | Rubrique codée et stable du formulaire | source + code normalisé |
| Correspondance | Code brut d'une campagne → indicateur (renumérotations DEFI) | source + campagne + code brut |
| Formation | Diplôme ou spécialité d'une école, reconnu d'une campagne à l'autre par son intitulé | école + intitulé normalisé |
| Voie | FISE, FISA, FISEA, FC, et FISA+FISEA (regroupement des fiches CTI pour l'international et l'insertion) | code |
| Fait | Valeur d'un indicateur pour une école, une campagne et des dimensions | cellule d'origine |

## 3. Modèle logique (MLD) — PostgreSQL 16

### 3.1 Schéma `raw` : ce que l'extracteur a lu

```mermaid
erDiagram
  raw_documents {
    int id PK
    char64 sha256
    text nom_fichier
    int doublon_de FK "copie d'un document déjà importé"
    text source "cti | defi"
    text ecole_code
    int campagne "lue dans le PDF"
    int campagne_nom_fichier
    int nb_pages
    text statut "en_attente | en_cours | extrait | erreur | doublon | a_decider"
    text statut_detail
    bool actif "un seul actif par (ecole, source, campagne)"
    text version_extracteur
    timestamptz importe_le
    float duree_extraction_s
  }
  raw_cellules {
    bigint id PK
    int document_id FK
    int rang
    int page
    text code_brut
    text section_majeure
    text titre_section
    text ligne_groupe
    text ligne
    text colonne_chemin
    text valeur_texte
    numeric valeur_num
    text type_valeur
    text methode
    real confiance
  }
  raw_extraction_issues {
    bigint id PK
    int document_id FK
    int page
    text section_code
    text code
    text gravite "info | avertissement | erreur"
    text message
  }
  raw_documents ||--o{ raw_cellules : ""
  raw_documents ||--o{ raw_extraction_issues : ""
```

- `UNIQUE (sha256, nom_fichier)` : réimporter le même fichier ne crée rien (F2). `UNIQUE (sha256) WHERE statut <> 'doublon'` : un même contenu n'est extrait qu'une fois ; une copie sous un autre nom est enregistrée au statut `doublon` avec `doublon_de` (cas de Clermont CTI).
- `UNIQUE (ecole_code, source, campagne) WHERE actif` : au plus un document actif par triplet (F4) ; un second document reçoit le statut `a_decider` et reste inactif.
- `raw_cellules` reproduit les `Record` du prototype : c'est la base du test oracle (F10) et de la traçabilité.

### 3.2 Schéma `core` : le modèle en étoile

```mermaid
erDiagram
  dim_ecole {
    int id PK
    text code UK
    text nom
    text nom_officiel
    text ville
    bool reseau_polytech
  }
  dim_campagne {
    int annee PK
    text annee_universitaire_mesure
  }
  dim_source {
    text code PK
    text libelle
  }
  dim_indicateur {
    int id PK
    text source FK
    text code UK "code normalisé, sans indice de diplôme"
    text libelle
    text section
    text theme
    text unite
    text type_valeur "numerique | texte | booleen | date"
    text definition
    bool par_formation
    bool personnel "jamais envoyé à une API externe (F9)"
  }
  correspondance_code {
    text source PK
    int campagne PK
    text code_brut_normalise PK
    int indicateur_id FK
  }
  dim_formation {
    int id PK
    int ecole_id FK
    text intitule
    text intitule_normalise
  }
  formation_indice {
    int document_id PK
    text indice PK "D1, D2…"
    int formation_id FK
  }
  dim_voie {
    text code PK "FISE | FISA | FISEA | FC | FISA+FISEA"
    text libelle
  }
  fait_valeur {
    bigint id PK
    bigint cellule_id FK "UK"
    int document_id FK
    int ecole_id FK
    int campagne FK
    text source FK
    int indicateur_id FK
    int formation_id FK "nullable"
    text voie FK "nullable"
    text sexe "H | F | T, nullable"
    text ligne
    text colonne
    numeric valeur_num
    text valeur_texte
    int page
  }
  dim_ecole ||--o{ dim_formation : ""
  dim_indicateur ||--o{ correspondance_code : ""
  dim_formation ||--o{ formation_indice : ""
  dim_ecole ||--o{ fait_valeur : ""
  dim_campagne ||--o{ fait_valeur : ""
  dim_source ||--o{ fait_valeur : ""
  dim_indicateur ||--o{ fait_valeur : ""
  dim_formation ||--o{ fait_valeur : ""
  dim_voie ||--o{ fait_valeur : ""
```

- **Indicateur** : `code` est le code normalisé (indice de diplôme remplacé par `D*`). Une rubrique éclatée en plusieurs cellules (tableau) garde un seul indicateur ; les axes du tableau vont dans les dimensions (`voie`, `sexe`, `formation`) et, à défaut, dans `ligne` et `colonne` (libellés normalisés).
- **Correspondance** : par défaut, l'identité (code normalisé = indicateur). `ingestion/data/correspondances.csv` liste les exceptions relues à la main : renumérotation de la section II de la DEFI entre 2024 et 2025, passage des durées minimales à l'étranger (VI.1, VI.2) des mois aux semaines en 2026. Les rubriques propres à une campagne ont un code suffixé (`II.5@2024`). Un code brut sans indicateur reste dans `raw` et est signalé (`indicateur_inconnu`), jamais rattaché au hasard.
- **Formation** : l'indice `D6` n'a de sens que dans une fiche. `formation_indice` le relie, document par document, à une formation identifiée par sa spécialité (« informatique ») : les comparaisons entre campagnes suivent le diplôme, pas son numéro. Le cœur d'extraction découpant l'intitulé (cellule fusionnée sur plusieurs lignes), le plugin CTI le relit dans la ligne du tableau bornée par ses bordures (méthode `pdfplumber_intitule_formation`).
- **Dimensions tirées des libellés** : règles déterministes et testées (`FISE`, « sous statut d'étudiant » → `FISE` ; « sous statut d'apprenti » → `FISA` ; `H`, « Hommes » → `H`…). Ce qui ne correspond à aucune règle reste dans `ligne` ou `colonne`, sans perte.
- **Faits** : seules les cellules non vides des documents **actifs** sont chargées. `UNIQUE (cellule_id)` rend le chargement rejouable.

### 3.3 Schéma `analytics` : la seule surface vue par le LLM

Vues lisibles, une par thème, créées par la migration `0002_vues_analytics`, avec un `COMMENT ON` sur chaque vue et chaque colonne (sens, unité, exemples). La liste des vues et de leurs colonnes fait partie du contrat entre binômes : [SPEC §8.2](../SPEC.md#82-schéma-analytics-figé-le-03122026-migration-0002_vues_analytics).

Principes de construction :

- tout part de `analytics.indicateurs`, une ligne par fait, rubriques personnelles exclues ; les vues thématiques en sont des pivots (`max(valeur_num) FILTER (WHERE indicateur_code = …)`), une ligne par fiche au grain indiqué ;
- seules les fiches **actives** sont visibles : un doublon ou une fiche à départager ne compte jamais deux fois ;
- `est_derniere_campagne` désigne la campagne la plus récente pour l'école et la source ;
- `document_id` et `page` sont repris partout (provenance) ;
- quand CTI et DEFI ne comptent pas la même chose (effectifs), une colonne le dit (`perimetre`) plutôt que de mélanger.

Le test `ingestion/tests/test_analytics.py` importe les 27 fiches utiles et vérifie que les questions de référence de l'audit (B01–B19) trouvent leur réponse attendue par une requête simple sur ces vues.

### 3.4 Schéma `app` (lot B1)

Le schéma appartient au backend : son modèle de référence est [`backend/src/tai_api/db.py`](../backend/src/tai_api/db.py), les migrations `0005` et `0006` le créent dans la chaîne Alembic commune, et un test d'intégration du backend vérifie qu'ils concordent ([ADR 0007](adr/0007-comptes-sessions-journal.md), [ADR 0008](adr/0008-tableaux-de-bord.md)).

```mermaid
erDiagram
  roles ||--o{ utilisateurs : "role"
  utilisateurs ||--o{ sessions : "ouvre"
  journal_questions ||--o| retours : "reçoit"
  utilisateurs ||--o{ tableaux_de_bord : "possède"
  tableaux_de_bord ||--o{ widgets : "contient"
  tableaux_de_bord ||--o{ partages : "partagé par"
  utilisateurs ||--o{ partages : "lit"
  roles { text code PK "admin, editeur, lecteur" }
  utilisateurs { bigint id PK
    text email UK "minuscules"
    text mot_de_passe "empreinte argon2id"
    bool actif }
  sessions { text id PK "SHA-256 du jeton du cookie"
    text csrf
    timestamptz expire_le }
  tentatives_connexion { text email
    text ip
    bool succes }
  journal_questions { uuid request_id UK "meta.request_id"
    text utilisateur "pseudonyme HMAC"
    text statut "réponse, erreur ou en_cours"
    text sql
    int latence_ms
    numeric cout_usd }
  retours { uuid request_id FK
    smallint note "-1 ou 1"
    bool traite }
  tableaux_de_bord { uuid id PK
    bigint proprietaire_id FK
    text titre }
  widgets { uuid id PK
    uuid tableau_id FK
    text question
    text sql "requête validée, pas le résultat"
    jsonb graphique
    smallint x_y_largeur_hauteur "grille de 12 colonnes" }
  partages { uuid tableau_id PK
    bigint utilisateur_id PK }
```

| Table | Contenu | Exigences |
|---|---|---|
| `roles` | liste fixe des rôles, en lecture seule pour l'API | F41 |
| `utilisateurs` | adresse (unique, en minuscules), nom, rôle, empreinte argon2id, état | F41, NF8 |
| `sessions` | SHA-256 du jeton du cookie (le jeton n'est jamais stocké), jeton CSRF, expiration ; 10 au plus par compte | T8 |
| `tentatives_connexion` | adresse, IP, succès : limite de 10 échecs par 15 minutes ; purgées après un jour | NF8 |
| `journal_questions` | une ligne par question : pseudonyme HMAC de l'utilisateur, question, statut ou code d'erreur, stratégie, empreinte, modèle, SQL, confiance, latence, tokens, coût ; sert aussi de compteur pour la limite de 30 questions par heure ; purgé après 12 mois | F42, F43, NF8, NF9 |
| `retours` | un 👍/👎 par question, commentaire, traité ou non ; supprimé avec sa question | F42, F43 |
| `tableaux_de_bord` | titre et propriétaire ; supprimé avec le compte | F33, F34 |
| `widgets` | question, requête SQL validée (jamais le résultat), type de graphique, confiance à l'épinglage, position et taille ; aucun lien vers le journal (il lèverait la pseudonymisation) | F33 à F36 |
| `partages` | comptes qui lisent un tableau de bord sans pouvoir le modifier | F37 |

`exemples_few_shot` (F31, F44, migration `0008`) : question, SQL validé et exécuté, nombre de lignes à la dernière vérification, actif ou mis de côté. Sans lien vers la question du journal dont il vient, et sans vecteur : la sélection est lexicale ([ADR 0010](adr/0010-curation-des-exemples-few-shot.md)). L'extension `vector` reste installée, dans le schéma `app`, que `nl2sql_reader` ne voit pas.

### 3.5 Schéma `depot` : la file d'attente des imports (lot B1)

Seul point de rencontre de l'API et du worker d'import, dont les droits sont disjoints ([ADR 0009](adr/0009-import-par-l-interface.md), migration `0007`).

| Objet | Contenu | Exigences |
|---|---|---|
| `demandes` | import (empreinte, nom du fichier) ou activation (document) ; statut `en_attente`, `en_cours`, `terminee`, `echec` ; issue, message, nombre de tentatives, compte demandeur | F1, F2, F4 |
| `documents` (vue) | état de chaque document de `raw.documents`, avec son nombre de valeurs et d'anomalies | F5 |
| `anomalies` (vue) | `raw.extraction_issues` | F5 |

## 4. Rôles PostgreSQL

Les rôles sont communs à tout le serveur (bases de développement et de test) : les migrations `0003` et `0005` créent les rôles de connexion s'ils n'existent pas, et leur retour arrière retire les droits sans supprimer les rôles. Le propriétaire des schémas est le compte de `DATABASE_URL`, qui lance les migrations ; les composants se connectent chacun avec leur rôle ([ADR 0007](adr/0007-comptes-sessions-journal.md)). Les trois rôles de connexion sont créés sans droit de connexion ; `tai-ingest`, à chaque migration, leur donne leur mot de passe depuis `NL2SQL_READER_PASSWORD`, `APP_RW_PASSWORD` et `INGEST_RW_PASSWORD` (vérificateur SCRAM calculé côté client) : aucun secret dans les migrations.

Sur la base de l'application, la migration `0003` retire aussi à PUBLIC la connexion (accordée ensuite rôle par rôle), les tables temporaires et l'exécution des fonctions qui écrivent des objets volumineux (`lo_create`, `lo_from_bytea`…) : un rôle sans droit qui passerait en lecture-écriture (`SET TRANSACTION READ WRITE`) n'a ainsi plus rien à écrire. La migration `0004` place toutes les vues `analytics` en `security_barrier` : leurs conditions, dont l'exclusion des rubriques personnelles (F9), passent avant tout prédicat de la requête appelante.

Pour les migrations suivantes :

- une vue créée ou recréée dans `analytics` doit l'être avec `WITH (security_barrier = true)`, car `CREATE OR REPLACE VIEW` remplace les options ; le test des droits du rôle échoue sinon ;
- `ALTER ROLE … SET temp_file_limit` et le retrait d'exécution sur les fonctions de `pg_catalog` exigent un superutilisateur : quand le propriétaire cessera de l'être (issue #12), ces instructions devront passer par un script d'administration.

| Rôle | Droits | Usage |
|---|---|---|
| propriétaire (`DATABASE_URL`) | propriétaire des schémas ; superutilisateur en développement (création de l'extension `vector`) | migrations Alembic, commande `tai-ingest` |
| `app_rw` | `USAGE` sur `app` ; `SELECT`, `INSERT`, `UPDATE`, `DELETE` sur ses tables et ses séquences (tables futures comprises), `SELECT` seul sur `app.roles` ; sur `depot`, lecture et ajout de demandes (colonnes descriptives seulement) ; rien sur `raw`, `core`, `analytics` ; `NOINHERIT`, 20 connexions au plus ; `search_path = app`, `statement_timeout = 10s`, `idle_in_transaction_session_timeout = 60s`, `lock_timeout = 10s` | API (`TAI_DATABASE_URL`) |
| `ingest_rw` | `USAGE` sur `raw` et `core` ; `SELECT`, `INSERT`, `UPDATE`, `DELETE` sur leurs tables et séquences (tables futures comprises) ; lecture et suivi (colonnes d'issue) de `depot.demandes` ; rien sur `app` ni `analytics` ; `NOINHERIT`, 5 connexions au plus ; `search_path = core, raw`, `statement_timeout = 5min`, `idle_in_transaction_session_timeout = 60s`, `lock_timeout = 10s` | worker d'import `tai-ingest-worker` (UC1) |
| `nl2sql_reader` | `USAGE` + `SELECT` sur `analytics` seulement, vues futures comprises (droits par défaut) ; aucun attribut privilégié, `NOINHERIT`, 10 connexions au plus ; `default_transaction_read_only = on`, `statement_timeout = 5s`, `idle_in_transaction_session_timeout = 10s`, `lock_timeout = 1s`, `work_mem = 16MB`, `temp_file_limit = 64MB`, `search_path = analytics` | exécution des requêtes générées (F17) ; créé par la migration `0003` |

## 5. Cycle de vie d'un document

```mermaid
stateDiagram-v2
  [*] --> en_attente : import (sha256 nouveau)
  [*] --> doublon : sha256 déjà connu
  en_attente --> en_cours : extraction
  en_cours --> erreur : exception (détail conservé, reprise possible)
  en_cours --> extrait : cellules chargées, document actif
  en_cours --> a_decider : (école, source, campagne) déjà couvert par un document actif
  a_decider --> extrait : un éditeur l'active (l'autre devient inactif)
  extrait --> a_decider : écarté au profit d'un autre
  erreur --> en_cours : nouvel import, même sous un autre nom
```
