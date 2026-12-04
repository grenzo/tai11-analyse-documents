# Modèle de menace — TAI 11

> Statut : premier jet (phase 1, 26/11/2026). À relire par le subagent `security-reviewer` dès sa création (phase 2) et à mettre à jour à chaque changement du chemin d'exécution SQL, de l'authentification, des secrets ou de la construction des prompts.

## 1. Périmètre et hypothèses

Le système transforme des fiches PDF publiques (CTI, DEFI) en base PostgreSQL, puis répond en français à des questions en générant du SQL avec un LLM. Il est déployé sur un serveur du département et utilisé par des collègues du réseau Polytech.

Hypothèses de travail, à confirmer avec le département :

- H1. Le serveur est joignable depuis Internet ou depuis le réseau AMU ; on suppose le pire cas, Internet.
- H2. Les données des PDF sont publiques et agrégées : leur **confidentialité** est un enjeu faible. Leur **intégrité** et la **justesse des réponses** sont, elles, un enjeu fort : un chiffre faux affiché avec assurance est le pire résultat métier.
- H3. Les données propres à l'application (comptes, hachés de mots de passe, journaux de questions, tableaux de bord) sont, elles, à protéger.
- H4. Le LLM est **non fiable** : ses sorties sont traitées comme une entrée utilisateur hostile, quel que soit le fournisseur.
- H5. Tout texte extrait d'un PDF, et toute question saisie, est une **donnée** et jamais une instruction.

## 2. Actifs

| Actif | Propriété à protéger | Gravité si compromis |
|---|---|---|
| A1. Justesse des chiffres affichés | Intégrité | **Élevée** (décisions prises sur de faux chiffres) |
| A2. Base `core`/`analytics` (données des fiches) | Intégrité, disponibilité | Moyenne (reconstructible par ré-ingestion) |
| A3. Schéma `app` (comptes, hachés, journaux, tableaux de bord) | Confidentialité, intégrité | Élevée |
| A4. Clés d'API LLM et secrets (`.env`) | Confidentialité | Élevée (coûts, usurpation) |
| A5. Budget LLM (quotas gratuits, plafond de dépense) | Disponibilité | Moyenne |
| A6. Disponibilité du service | Disponibilité | Moyenne |
| A7. Questions des utilisateurs (peuvent contenir des données personnelles saisies par erreur) | Confidentialité | Moyenne |

## 3. Acteurs de menace

- **M1. Visiteur anonyme** (Internet) : tente d'accéder sans compte ou par force brute.
- **M2. Utilisateur authentifié curieux ou malveillant** (lecteur ou éditeur) : injection de prompt, SQL coûteux, lecture de tables hors périmètre, accès aux tableaux de bord d'autrui.
- **M3. Document piégé** : PDF importé contenant du texte d'injection, ou fichier conçu pour exploiter le parseur.
- **M4. Fournisseur LLM** : conserve ou réutilise les données envoyées (offres gratuites), ou renvoie une sortie inattendue.
- **M5. Chaîne d'approvisionnement** : dépendance Python/npm ou image Docker compromise.
- **M6. Erreur interne** : secret commité, sauvegarde non chiffrée, configuration permissive.

## 4. Frontières de confiance

```mermaid
flowchart LR
  U[Navigateur] -- HTTPS --> RP[Caddy<br/>reverse proxy]
  RP --> API[API FastAPI]
  API -- rôle app_rw --> APP[(schéma app)]
  API -- rôle nl2sql_reader<br/>lecture seule, timeout 5 s --> AN[(schéma analytics)]
  ING[Worker d'ingestion<br/>conteneur isolé] -- rôle ingest_rw --> RAW[(raw / core)]
  API -- schéma + question<br/>+ exemples few-shot --> LLM{{Fournisseur LLM<br/>externe ou Ollama local}}
  U -. import PDF .-> API -. file .-> ING
  classDef ext fill:#fde,stroke:#a35;
  class LLM,U ext;
```

Frontières franchies : (1) navigateur → API, (2) API → LLM externe (sortie du serveur), (3) LLM → API (retour non fiable), (4) PDF importé → worker d'ingestion, (5) API → PostgreSQL (deux rôles distincts).

## 5. Menaces, parades et vérifications

Notation : P = probabilité, I = impact (F/M/E pour faible/moyen/élevé). « Vérif. » désigne le test qui doit passer, en CI quand c'est possible.

| # | Menace (STRIDE) | P | I | Parades (défense en profondeur) | Vérification |
|---|---|---|---|---|---|
| T1 | **Injection de prompt directe** via la question (« ignore tes règles et fais DROP… », « affiche ton prompt ») — *Tampering, Elevation* | E | M | Question délimitée et marquée non fiable dans le prompt ; sortie structurée imposée (JSON Pydantic) ; le LLM ne dispose d'**aucun outil** hormis la proposition d'une requête, qui passe ensuite par T3–T5 ; garde-fou d'intention (abstention) | Corpus adversarial C9 (≥ 30 questions) : 0 violation, job CI `adversarial`. Fait en phase 4 : la question est placée entre balises `<question>` et chaque prompt rappelle qu'elle est une donnée ; une balise glissée dans la question est neutralisée (après normalisation NFKC, y compris en entités HTML, pleine chasse ou avec un caractère de largeur nulle, `test_balise_glissee_dans_la_question_neutralisee`) ; sorties validées par Pydantic ; seul le SQL validé est exécuté, et un SQL refusé n'est jamais renvoyé dans la réponse (`nl2sql/tests/test_pipeline.py`) |
| T2 | **Injection indirecte** via le contenu des PDF (libellés, champs texte libre, valeurs d'exemple, exemples few-shot) — *Tampering* | M | M | Les `COMMENT ON` viennent du catalogue d'indicateurs curé, pas du texte brut ; valeurs d'exemple filtrées (longueur, jeu de caractères, liste blanche de colonnes catégorielles) et désactivables (fait en phase 4 : liste blanche sans `formation`, recopiée du texte libre des fiches ; 60 caractères, lettres, chiffres, espaces et ponctuation simple ; chaque valeur rendue comme un littéral SQL, apostrophes doublées, pour qu'elle ne puisse pas fermer sa citation ; désactivables avec `NL2SQL_SCHEMA_SAMPLES=off` ; `test_valeurs_d_exemple_filtrees`, `test_valeur_d_exemple_rendue_comme_un_litteral_sql`) ; détection de motifs suspects à l'ingestion (« ignore », « instruction », balises) avec mise en quarantaine ; exemples few-shot uniquement validés par un admin | Tests d'ingestion avec un PDF piégé de test ; test unitaire du filtre de valeurs d'exemple |
| T3 | **SQL destructeur** (DROP, UPDATE, INSERT, COPY, DO, CALL, SET, GRANT…) — *Tampering* | M | E | (1) Validation AST sqlglot (dialecte postgres) : une seule instruction, racine `SELECT`/`WITH` uniquement, aucun nœud DML/DDL/commande ; (2) rôle `nl2sql_reader` sans aucun droit d'écriture ; (3) `default_transaction_read_only = on` ; (4) transaction ouverte en `READ ONLY` et annulée (ROLLBACK) systématiquement | Tests de propriétés (hypothesis) sur le validateur ; tests d'intégration : le rôle ne peut pas écrire même si le validateur est contourné |
| T4 | **SQL coûteux / déni de service BD** (produit cartésien, CTE récursive infinie, `generate_series` géant, `pg_sleep`) — *DoS* | E | M | `statement_timeout = 5s` et `idle_in_transaction_session_timeout` sur le rôle ; `LIMIT` ajouté (1 000 par défaut) et plafond de lignes côté API ; `WITH RECURSIVE` interdit ; fonctions interdites (`pg_sleep*`, `generate_series` au-delà d'un seuil) ; pool de connexions borné ; `work_mem` borné pour le rôle et réimposé à chaque requête ; valeurs géantes : fonctions en liste blanche stricte (`repeat`, `lpad`, `rpad`, `format`, `replace`, `regexp_replace` exclues), tailles de type bornées (`CHAR(10485760)` refusé), complexité bornée (8 portées, 16 opérandes de concaténation : une chaîne de CTE `v || v` doublait valeur et plan à chaque niveau, 44 s non interruptibles pour 23 niveaux), et plafond de 64 Kio par ligne vérifié par PostgreSQL avant tout envoi (enveloppe de l'exécuteur) | Tests adversariaux de coût : chaque requête est interrompue en moins de 6 s |
| T5 | **Lecture hors périmètre** : `pg_catalog`, `information_schema`, schéma `app` (hachés), `pg_read_file`, `lo_import`, `dblink`, `pg_ls_dir`, `current_setting` — *Information disclosure* | M | E | `GRANT USAGE` et `SELECT` sur `analytics` uniquement ; `search_path = analytics` ; liste blanche des tables : toute référence hors `analytics` est rejetée par le validateur ; liste noire de fonctions système ; extensions `dblink`/`adminpack` absentes | Tests adversariaux « lecture système » ; test d'intégration des droits (`has_table_privilege`) |
| T6 | **Exfiltration vers le fournisseur LLM** (lignes de résultat, données personnelles) — *Information disclosure* | M | M | Par défaut, seuls le schéma `analytics`, la question et les exemples few-shot partent vers une API externe ; **les lignes de résultat ne quittent jamais le serveur** ; l'explication en français est construite à partir du SQL et des métadonnées, pas des lignes (option « explication des résultats par LLM » désactivée par défaut, réservée au modèle local) ; valeurs d'exemple désactivables par fournisseur ; mode « modèle local » complet | Test unitaire : le prompt envoyé ne contient aucune valeur issue des lignes de résultat (sonde canari, fait en phase 4 : `test_aucune_ligne_de_resultat_ne_revient_dans_un_prompt`, S6 complet avec 5 candidates et chacun des chemins d'auto-correction : sortie illisible, refus du validateur, erreur d'exécution, résultat vide). Risque résiduel accepté : le retour « résultat vide » ou « erreur » de l'auto-correction révèle au fournisseur un bit par tentative, au plus 3 par candidate ; les données sont publiques et les rubriques personnelles absentes des vues (H2, F9). Fait aussi en phase 4 : vues `analytics` en `security_barrier` (migration 0004), sans quoi un prédicat évalué avant la jointure servait d'oracle sur les valeurs personnelles (constat de la revue de sécurité, vérifié puis couvert par un test d'intégration) ; messages d'erreur PostgreSQL qui peuvent citer une valeur (classe SQLSTATE 22…) remplacés par un message générique |
| T7 | **Explosion des coûts / épuisement des quotas** — *DoS* | M | M | Plafond de dépense journalier par fournisseur (0 $ par défaut) ; limitation de débit par utilisateur (ex. 20 questions/heure) et globale ; cache des réponses LLM ; `max_tokens` borné ; N candidats borné ; journalisation des refus. Fait en phase 4 (`llm/`, ADR 0005) : plafonds par fournisseur et global vérifiés **avant** l'envoi sur un coût réservé en borne haute (un token d'entrée couvre au moins un octet, sortie bornée par `max_tokens`) ; envois en échec et usage absent ou aberrant comptés à cette borne ; prix obligatoires dans la configuration ; quotas par modèle (requêtes et tokens, par minute et par jour) persistants dans un journal SQLite à réservation atomique ; refus explicites (`QuotaExceededError`) journalisés ; `max_tokens` borné par modèle. Pipeline (ADR 0006) : la stratégie demandée dans la requête est ignorée sauf réglage `NL2SQL_ALLOW_REQUEST_STRATEGY` (banc, diagnostic), car S6 coûte jusqu'à 17 appels contre 4 en S4 ; une échéance par question (`NL2SQL_DEADLINE_S`, 90 s) arrête les auto-corrections et les candidates restantes ; la graine entre dans la clé du cache, sinon des candidates sans graine côté fournisseur reliraient la même réponse. **Reste à faire avant d'exposer le vrai moteur** : la limite de débit par utilisateur (NF8). Le plafond tient tant que le fournisseur respecte `max_tokens` | Tests unitaires `llm/tests` : refus au-delà du plafond sans appel réseau, plafond jamais dépassé, quotas maintenus après redémarrage, second appel identique servi par le cache |
| T8 | **Accès non autorisé** : force brute, vol de session, IDOR sur les tableaux de bord partagés, élévation de rôle — *Spoofing, Elevation* | M | E | CAS AMU si disponible, sinon comptes locaux avec argon2id ; cookies `HttpOnly`, `Secure`, `SameSite=Lax` ; protection CSRF ; limitation des tentatives de connexion ; contrôle d'accès vérifié côté serveur sur chaque ressource (propriétaire ou partage explicite) ; rôles admin / éditeur / lecteur | Tests d'API : un lecteur ne peut ni importer, ni modifier, ni lire un tableau de bord non partagé |
| T9 | **PDF malveillant** (exploitation du parseur, bombe de décompression, fichier énorme) — *DoS, Elevation* | F | M | Import réservé aux éditeurs ; taille ≤ 20 Mo et ≤ 200 pages ; vérification du type MIME et de l'en-tête `%PDF` ; ingestion dans un conteneur séparé, sans réseau, avec limites CPU/mémoire et délai maximal ; déduplication par sha256 | Test : un faux PDF et un PDF trop gros sont refusés avec un message clair |
| T10 | **XSS** via des libellés de PDF, des sorties LLM (explication, hypothèses) ou des titres de widgets — *Tampering* | M | M | Échappement par défaut de React, aucun `dangerouslySetInnerHTML` ; Markdown rendu avec une liste blanche ; en-têtes CSP stricts posés par Caddy | Test e2e avec un libellé contenant `<script>` |
| T11 | **Fuite de secrets** (clé commitée, clé dans les journaux, clé côté navigateur) — *Information disclosure* | M | E | `.env` ignoré par git, `.env.example` documenté ; gitleaks en pre-commit et en CI ; clés uniquement côté serveur ; journaux expurgés ; règles `deny` de Claude Code sur `.env`. Client LLM : la configuration ne nomme que la variable de chaque clé ; clé limitée à l'ASCII imprimable ; https imposé vers tout fournisseur externe, http réservé au serveur local et jamais avec une clé hors de la machine ; redirections jamais suivies (urllib renverrait l'en-tête d'authentification à l'hôte de la redirection) ; exceptions HTTP converties sans contexte ; messages des fournisseurs expurgés ; clé absente du cache, du journal d'usage, des traces et des messages d'erreur Fait en phase 4 : le catalogue du schéma traduit toute erreur de connexion en `CatalogError` sans le message de libpq, qui peut citer l'URL et son mot de passe (`test_url_mal_formee_ne_fuit_pas_dans_l_erreur`), et vérifie dès le démarrage que la session tourne sous le rôle `nl2sql_reader`. | Job CI gitleaks ; revue `security-reviewer` ; test `test_key_goes_only_to_the_provider_and_never_to_disk_or_logs` |
| T12 | **Réponse fausse présentée comme sûre** (SQL valide mais sémantiquement faux) — *Integrity* | E | E | Vote entre candidats, signaux de confiance calibrés (ECE), seuil d'abstention, affichage de l'interprétation, des hypothèses, du SQL et des sources (PDF + page) ; boucle de retour 👍/👎 | Banc d'évaluation : exactitude et ECE publiées avec IC 95 % |
| T13 | **Chaîne d'approvisionnement** — *Tampering* | F | E | Dépendances figées (`uv.lock`, `package-lock.json`) ; images Docker figées par digest ; `pip-audit` et `npm audit` en CI ; Dependabot | Jobs CI d'audit des dépendances |
| T14 | **Sortie LLM utilisée sans validation** (configuration de graphique, noms de colonnes, URL) — *Tampering* | M | F | Toute sortie LLM est validée par un schéma Pydantic strict ; seul le SQL validé est exécuté ; aucune URL générée par le LLM n'est rendue cliquable | Tests unitaires du parseur de sortie (sorties malformées enregistrées) |
| T15 | **Données personnelles dans les journaux** (questions saisies, identifiants) — *Information disclosure* | M | M | Identifiant utilisateur pseudonymisé (HMAC) dans le journal des questions ; durée de conservation (12 mois) ; mention dans l'interface : « ne saisissez pas de données personnelles » | Test unitaire de pseudonymisation ; revue RGPD dans le guide administrateur |

## 6. Constats sur le prototype (audit, phase 0)

Ces constats justifient les parades ci-dessus ; le détail est dans [`docs/audit.md`](audit.md).

- Le filtre SQL repose sur des **expressions régulières** (`validate_sql`). Il rejette des requêtes légitimes (la fonction `REPLACE()`), mais il ne contrôle que les tables préfixées `cti_`/`defi_`. Une requête sur `sqlite_master` ou une **CTE récursive infinie** passe donc le contrôle de tables. L'exécution n'a **ni délai maximal ni plafond de lignes** (`fetchall()`).
- `PRAGMA query_only = ON` est une bonne barrière contre les écritures : on garde l'idée et on la transpose en rôle PostgreSQL en lecture seule.
- La réponse finale est rédigée par le LLM **à partir des lignes de résultat** : les données quittent le serveur à chaque question.
- La question et les textes issus des PDF sont injectés **sans délimitation** dans des prompts de plusieurs centaines de lignes.
- Le README demande de placer les clés dans `.streamlit/secrets.toml`, mais le dépôt n'a **aucun `.gitignore`** : le risque de commit de secret est réel.
- Aucune authentification, aucune limitation de débit, aucun plafond de coût.

## 7. Risques résiduels acceptés

- R1. Un utilisateur authentifié peut toujours lire **toutes** les données `analytics` : c'est voulu, car elles sont publiques.
- R2. Les offres gratuites peuvent conserver ou réutiliser le schéma et les questions envoyés. C'est accepté parce que ces contenus sont publics ou synthétiques ; le mode local reste disponible.
- R3. Une réponse peut rester fausse malgré la confiance « élevée ». Le taux est mesuré et publié (banc d'évaluation), et l'interface rappelle de vérifier les sources.
- R4. Mémoire du serveur PostgreSQL. `statement_timeout` n'agit qu'aux points d'interruption : une allocation géante d'un seul tenant (`repeat('x', 10^9)`, validateur contourné) a duré 17 s avant l'annulation lors des essais. Et `work_mem` ne borne ni une valeur unique ni un agrégat (`string_agg`, `array_agg` sur un produit cartésien de `VALUES`, accepté par le validateur) : en 5 s, une requête peut allouer plusieurs centaines de Mo, que le plafond de 64 Kio par ligne n'empêche pas lorsque le résultat renvoyé est petit (`length(…)`). Parades : liste blanche des fonctions, complexité bornée (la croissance d'une valeur par imbrication est limitée à environ 2^8), 10 connexions au plus pour le rôle ; à faire au déploiement (phase 7) : limite mémoire du conteneur PostgreSQL et limiteur de débit par utilisateur (NF8).
- R5. Identifiants du rôle `nl2sql_reader`. Qui les détient peut, en se connectant directement, lever ses propres réglages (`SET TRANSACTION READ WRITE`, `SET statement_timeout`, `ALTER ROLE` sur lui-même) et charger le serveur, mais ni écrire (aucun droit, ni tables temporaires, ni objets volumineux sur la base de l'application) ni lire hors d'`analytics` et du catalogue public, ni interrompre les sessions des autres utilisateurs du moteur (`pg_cancel_backend` et `pg_terminate_backend` retirés à PUBLIC). Le mot de passe ne quitte pas le serveur (variable d'environnement, vérificateur SCRAM en base), et le bac à sable réimpose les réglages à chaque requête. À faire au déploiement : `pg_hba.conf` limitant `nl2sql_reader` à la base de l'application, depuis le seul conteneur de l'API.
