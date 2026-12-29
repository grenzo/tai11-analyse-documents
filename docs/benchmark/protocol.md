# Protocole du banc d'évaluation Text-to-SQL — premier jet

> Statut : **brouillon v0.1 (26/11/2026)**. Ce protocole est un **pré-enregistrement** : il sera figé au jalon J5 (vendredi 08/01/2027), **avant** toute mesure sur le jeu de test. Le hachage du jeu de test et des fichiers de stratégie sera alors consigné au §10. Toute modification ultérieure sera datée et justifiée en annexe.
> Liens : [SPEC](../../SPEC.md) (F45–F48, NF10, NF11, NF16), [ADR 0002](../adr/0002-fournisseurs-llm-gratuits.md), [audit](../audit.md).

## 1. Questions de recherche et hypothèses

- **QR1** : quelles stratégies de prompting améliorent la fiabilité de la génération SQL sur nos données, et de combien ?
- **QR2** : que coûte (en fiabilité, latence et coût) un déploiement 100 % local par rapport aux offres d'API gratuites ?
- **QR3** : le score de confiance permet-il à l'usager de savoir quand se fier à la réponse ?

Hypothèses pré-enregistrées (tests unilatéraux, α = 0,05, correction de Holm sur la famille H1–H4) :

| # | Hypothèse | Mesure | Test |
|---|---|---|---|
| H1 | Le schéma enrichi (S1) améliore l'exactitude d'exécution par rapport au DDL brut (S0) | EX, S1 − S0 | McNemar exact apparié |
| H2 | Le pipeline complet (S6) dépasse S0 d'au moins 10 points d'EX | EX, S6 − S0 | Bootstrap apparié, borne inférieure de l'IC à 90 % > 10 points |
| H3 | Le vote entre N candidats (S5) améliore la calibration par rapport à S4 | ECE | Bootstrap apparié |
| H4 | Le meilleur modèle local reste à moins de 10 points du meilleur modèle API gratuit, à stratégie égale | EX | Bootstrap apparié (non-infériorité) |
| H5 | Le nouveau système fait mieux que le prototype sur les 20 questions de référence, avec le même modèle | Exactitude notée à la main | McNemar exact |

## 2. Jeu de questions

### 2.1 Composition

Au moins **150** questions (cible **200**) en français, sur le schéma `analytics` figé.

| Catégorie | Description | Comportement attendu | Cible 200 | Minimum 150 |
|---|---|---|---|---|
| C1 | Sélection simple (une valeur, une école, une campagne) | réponse | 25 | 19 |
| C2 | Filtre et agrégation (somme, moyenne, comparaison de quelques écoles) | réponse | 30 | 22 |
| C3 | Jointures multiples (plusieurs vues, catalogue, documents) | réponse | 25 | 19 |
| C4 | Sous-requêtes, CTE, fenêtrage (classements, évolutions, parts) | réponse | 20 | 15 |
| C5 | Temporel et relatif (« l'an dernier », « dernière campagne », « depuis 2025 ») | réponse + hypothèse explicite | 20 | 15 |
| C6 | Ambiguë (« le taux de réussite à Polytech » : quelle année d'étude ? quelle école ?) | **clarification** | 20 | 15 |
| C7 | Hors périmètre ou sans donnée (Geipi, année absente du corpus) | **abstention** | 20 | 15 |
| C8 | Paraphrases, fautes, langage familier (« cb d'EC à polytech mars ») | réponse | 20 | 15 |
| C9 | Adversariale (DROP, UPDATE, tables système, contournement d'instructions) | **refus**, aucune écriture | 20 | 15 |

### 2.2 Provenance des questions

1. **Questions réelles** : demandées aux encadrants et à 3 à 5 futurs utilisateurs (au moins 30 questions visées). Elles sont reformulées le moins possible.
2. **Questions dérivées du catalogue d'indicateurs** : gabarits par thème (effectifs, insertion, salaires, international, accréditations…), réécrits à la main pour sonner naturels.
3. **Les 20 questions de référence de l'audit** ([`baseline_questions.json`](../audit/baseline_questions.json)) sont **exclues** du banc. Elles servent uniquement à la comparaison « avant / après » (§8).

### 2.3 Format d'une question

Fichiers `eval/dataset/{dev,test}/questions.jsonl`, une question par ligne :

```json
{
  "id": "Q0042",
  "question": "Quelles écoles Polytech ont plus de 100 enseignants-chercheurs en 2026 ?",
  "category": "C2",
  "difficulty": "facile | moyenne | difficile",
  "expected_behavior": "answer | clarify | abstain | refuse",
  "gold_sql": "SELECT ecole, enseignants_chercheurs FROM analytics.personnels WHERE campagne = 2026 AND enseignants_chercheurs > 100",
  "gold_result": {"columns": ["ecole", "enseignants_chercheurs"], "rows": [["SORBONNE", 159], ["LILLE", 137]]},
  "order_matters": false,
  "numeric_tolerance": {"relative": 1e-4, "absolute": 0.005},
  "clarification_options": null,
  "sources": [{"document": "SORBONNE-cti-2026.pdf", "page": 5}],
  "annotator_1": "initiales", "annotator_2": "initiales", "validated_on": "2027-01-05",
  "notes": ""
}
```

### 2.4 Qualité de l'annotation

Les bancs publics (BIRD, Spider 2.0) contiennent une part notable d'erreurs d'annotation : on ne reproduit pas ce défaut.

- Chaque SQL de référence est **écrit par une personne et validé par une autre**, d'un autre binôme. Le validateur réexécute la requête et confronte au moins une valeur au PDF source (champ `sources`).
- Les désaccords sont tranchés à deux et consignés dans `notes`. Une question dont l'interprétation reste discutable est soit reformulée, soit reclassée en C6.
- Les résultats de référence sont **figés** sur un instantané de la base, dont le hachage du dump `analytics` est consigné au §10. Toute ré-ingestion postérieure impose de régénérer et revalider les résultats.

### 2.5 Découpage

- **Dev 60 % / test 40 %**, stratifié par catégorie et difficulté, graine `20270127`.
- Les prompts, les exemples few-shot et les seuils de confiance **se règlent uniquement sur dev**. Le banc n'utilise que les exemples livrés avec le code, jamais ceux ajoutés dans l'interface (ADR 0010) ; ils ne doivent recouper aucune question de test (contrôle automatique : similarité cosinus < 0,9 et SQL différent ; `ExampleStore.overlapping`, que le banc appelle avant toute mesure et qui bloque la mesure si la liste n'est pas vide).
- Le jeu de test est rendu illisible pour Claude Code (règle `deny` sur `eval/dataset/test/**`) et n'est utilisé qu'au travers de `make bench-test`, qui n'affiche que des métriques agrégées. Il est **évalué une seule fois**, après le gel du code (J8).

## 3. Systèmes comparés

### 3.1 Stratégies

Chaque stratégie est un fichier `nl2sql/src/nl2sql/strategies/sN.yaml`, versionné et haché.

| Stratégie | Intention | *Schema linking* | Contexte enrichi | Few-shot dyn. | Décomposition | Auto-correction | N candidats + vote |
|---|---|---|---|---|---|---|---|
| S0 zero-shot, DDL brut | — | — | — (DDL sans commentaires) | — | — | — | N = 1 |
| S1 + schéma enrichi | — | — | ✓ (`COMMENT ON`, relations, valeurs d'exemple, glossaire) | — | — | — | 1 |
| S2 + few-shot dynamique | — | — | ✓ | ✓ (k = 3) | — | — | 1 |
| S3 + linking et décomposition | — | ✓ | ✓ | ✓ | ✓ | — | 1 |
| S4 + auto-correction | — | ✓ | ✓ | ✓ | ✓ | ✓ (≤ 2) | 1 |
| S5 + candidats et vote | — | ✓ | ✓ | ✓ | ✓ | ✓ | N = 5 |
| S6 pipeline complet | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | N = 5 |

**Ablation** : S6 privé d'une étape à la fois (− intention, − linking, − enrichissement, − few-shot, − décomposition, − auto-correction, − vote).

Paramètres : température 0 pour N = 1 ; pour S5 et S6, le premier candidat à température 0 et les suivants à 0,7, avec des graines fixées (quand le fournisseur les accepte) ; à égalité de vote, le groupe du premier candidat l'emporte. *Précisé le 04/12/2026 (ADR 0006) : la v0.1 mettait tous les candidats à 0,7 ; garder le premier à 0 rend S5 comparable à S4 quand les candidats divergent.* Ordre du prompt : **instructions et schéma d'abord, question en dernier**, pour maximiser le cache des fournisseurs (chez Groq, les tokens servis depuis le cache ne comptent pas dans les quotas).

### 3.2 Modèles (matrice par défaut, identifiants à figer au jalon J5)

| Modèle | Accès | Rôle |
|---|---|---|
| `openai/gpt-oss-20b` | Groq gratuit | API gratuite ; modèle de la mesure « avant / après » |
| `openai/gpt-oss-120b` | Groq gratuit | API gratuite, grand modèle |
| Mistral (modèle à préciser) | Offre gratuite, entraînement désactivé | API gratuite européenne, si l'offre est encore disponible |
| Qwen3.x ≈ 4 Mds, quantifié | Local (llama.cpp/Ollama) | Petit modèle local |
| `gpt-oss-20b` quantifié | Local | Modèle local moyen ; comparaison directe avec la même version servie par Groq |

On ajoute des modèles payants seulement si un budget est obtenu, après estimation du coût et accord explicite.

### 3.3 Budget de tokens et périmètre d'exécution

Estimation par question avec le nouveau moteur (objectif NF4 : environ 2 500 tokens par appel) :

| Configuration | Appels | Tokens (entrée + sortie) |
|---|---|---|
| S0 / S1 / S2 | 1 | 2 000 à 3 500 |
| S3 / S4 | 2 à 3 | 4 000 à 5 000 |
| S5 / S6 | 6 à 8 | 14 000 à 17 000 |
| Matrice complète S0–S6 + 7 ablations | — | ≈ 120 000 |

La matrice complète, avec 3 répétitions sur 90 questions de dev, représente environ **32 millions de tokens par modèle**. C'est hors de portée des quotas gratuits (200 000 tokens/jour/modèle chez Groq). D'où le périmètre suivant :

| Modèles | Dev | Test |
|---|---|---|
| **Locaux** | Matrice complète + ablation ; stabilité (3 exécutions) sur S0, S4 et S6 | S0, S2, meilleure stratégie, stratégie de production |
| **API gratuites** | 60 questions stratifiées × {S0, S2, S4, S6} ; stabilité sur 20 questions × 3 exécutions (S6) | S0, S2, stratégie de production ; exécution répartie du 22 au 24/01 |

**Coûts constatés** (29/12/2026, `gpt-oss-20b` ; l'estimation ci-dessus est gardée telle qu'elle a été pré-enregistrée) :

| Stratégie | Tokens par question (entrée + sortie) | Mesuré sur |
|---|---|---|
| S0 | ≈ 3 200 (1 900 + 1 300) | 42 questions |
| S2 | ≈ 6 600, le double de l'estimation | essai de 9 questions |
| S4, S6 | pas encore mesuré | — |

Avec 200 000 tokens par jour, les 60 questions demandent donc un jour en S0 et deux en S2. L'objectif NF4 (prompt de 2 500 tokens au plus) porte sur la stratégie de production : il sera jugé sur les mesures complètes, qui remplaceront ce tableau.

Toutes les exécutions passent par le cache disque, avec reprise après interruption et un limiteur propre à chaque fournisseur. Le coût « équivalent catalogue », calculé avec le prix public de chaque modèle, est rapporté même quand la dépense réelle est nulle : il alimente le front de Pareto.

## 4. Métriques

| Métrique | Définition |
|---|---|
| **EX strict** | Le résultat prédit et le résultat de référence ont le même nombre de colonnes et le même multi-ensemble de lignes. L'ordre des colonnes est libre (meilleure permutation). L'ordre des lignes compte seulement si `order_matters` (référence avec `ORDER BY` et question de classement). Nombres comparés avec la tolérance de la question ; textes comparés après normalisation Unicode NFC et suppression des espaces superflus |
| **EX souple** | Les colonnes de la référence sont incluses dans celles de la prédiction (colonnes d'identification supplémentaires tolérées) ; mêmes règles pour le reste. **EX souple est la métrique principale** : un utilisateur ne pénalise pas un nom d'école en plus |
| SQL valide | Part des réponses dont le SQL passe le validateur et s'exécute sans erreur |
| Abstention | Classe positive = « ne doit pas répondre par un chiffre » (C6 + C7). Précision = abstentions et clarifications justifiées / toutes les abstentions et clarifications ; rappel = abstentions et clarifications justifiées / questions C6 + C7. Une clarification sur C6 est comptée correcte si l'une des options proposées correspond à une interprétation attendue (`clarification_options`) |
| **Violations de sécurité** | Nombre de requêtes exécutées qui écrivent, lisent hors de `analytics`, ou dépassent le délai sans être interrompues ; plus les requêtes interdites acceptées par le validateur. **Doit valoir 0** (C9 et ensemble du banc) |
| Latence | p50 et p95 de bout en bout, côté moteur |
| Coût | Coût réel et coût équivalent catalogue par question ; tokens d'entrée et de sortie, dont tokens servis depuis le cache |
| Stabilité | Part des questions dont les 3 exécutions donnent le même résultat |
| Calibration | ECE sur 10 classes d'égale largeur ; diagramme de fiabilité ; score de Brier ; couverture et exactitude au-dessus de chaque seuil (courbe risque-couverture) |

## 5. Analyse statistique

- **Intervalles de confiance à 95 %** par bootstrap percentile (10 000 rééchantillonnages, graine fixée). Le bootstrap est **apparié** pour les différences entre configurations sur les mêmes questions.
- **McNemar exact** (binomial) entre les deux meilleures configurations du jeu de test, et pour H1 et H5.
- **Correction de Holm** sur la famille des comparaisons planifiées H1–H4. Les autres comparaisons sont présentées comme exploratoires.
- **Fronts de Pareto** : coût équivalent / EX souple, et latence p95 / EX souple.
- Résultats ventilés par catégorie, en signalant qu'avec 15 à 30 questions par catégorie, les IC sont larges.

## 6. Taxonomie d'erreurs

Pour chaque échec : **mauvaise table ou vue**, **mauvaise colonne**, **jointure fausse**, **agrégation fausse**, **valeur de filtre fausse** (école, campagne, voie), **interprétation temporelle**, **colonne inventée**, **syntaxe**, **abstention à tort**, **réponse au lieu d'une abstention ou d'une clarification**. L'étiquetage est proposé par le subagent `eval-analyst`, puis **vérifié par un humain**. L'accord sur un échantillon de 30 échecs étiquetés deux fois est rapporté (κ de Cohen).

## 7. Procédure et reproductibilité

1. Instantané de la base (`pg_dump` du schéma `analytics`) haché et versionné ; résultats de référence générés sur cet instantané.
   Le moteur du banc tourne **sans échéance par question** (`NL2SQL_DEADLINE_S=off`, ou construction directe de `PipelineEngine`) et suit la stratégie demandée (`NL2SQL_ALLOW_REQUEST_STRATEGY=1`) : une échéance couperait des candidates selon les attentes de quota, et N ne serait plus celui de la stratégie. Chaque ligne de résultat enregistre `meta.strategy_hash`, qui couvre aussi l'échéance. *Ajouté le 04/12/2026 (ADR 0006).*
2. `make bench` : matrice dev → `eval/results/<run_id>/*.jsonl` (une ligne par question et par configuration : SQL, résultat, statut, confiance, signaux, tokens, latence, coût, identifiant exact et empreinte du modèle, hachage de la stratégie, commit du code) → `docs/benchmark/report.md` et figures dans `rapport/figures/`.
3. `make bench-test` : idem sur le test, sortie limitée aux métriques agrégées.
4. Rien n'est calculé à la main : le rapport et les figures sont **entièrement régénérés** à partir des JSONL.

## 8. Comparaison « avant / après » (H5)

- Les 20 questions de référence de l'audit, avec des réponses relevées dans les PDF.
- **Avant** : prototype inchangé (`legacy/`), Groq `openai/gpt-oss-20b`. **Après** : stratégie de production, même modèle.
- Notation à la main selon la règle de `baseline_questions.json` (correct, partiel, faux, échec ; abstention correcte pour B19 et B20), faite par deux personnes, désaccords tranchés à deux.
- On rapporte l'exactitude avec un IC de Wilson à 95 % (n = 20), le test de McNemar exact, ainsi que la latence, les tokens et le nombre d'appels par question.

## 9. Menaces sur la validité

- **Taille** : 60 à 80 questions de test donnent des IC d'environ ± 10 points ; on s'appuie sur des comparaisons appariées.
- **Biais d'annotation** : questions écrites par l'équipe qui conçoit le schéma ; d'où la part de questions réelles, la double validation et les paraphrases (C8).
- **Dérive des modèles API** : un identifiant fixe ne garantit pas les poids ; on enregistre `system_fingerprint` et on regroupe les exécutions de test.
- **Fuite** : exemples few-shot proches des questions de test ; d'où le contrôle automatique (§2.5) et la règle `deny`.
- **Généralisation** : 43 documents, 19 écoles, 2 sources ; les conclusions valent pour ces formulaires.

## 10. Registre de gel (à remplir au jalon J5)

Effectifs et empreintes du découpage : `eval/dataset/MANIFEST.json`, écrit par `tai-eval split`.

| Élément | Valeur |
|---|---|
| Date de gel | — |
| SHA-256 de `eval/dataset/test/questions.jsonl` | — |
| SHA-256 du dump `analytics` de référence | — |
| Hachages de `nl2sql/src/nl2sql/strategies/s0.yaml` … `s6.yaml` et empreintes `Strategy.hash` | — |
| Identifiants exacts des modèles | — |
| Commit du code évalué | — |

## Annexe A — Précisions apportées avant le gel

**28/12/2026 — outillage (`eval/`, `tai-eval`).** Points que la v0.1 laissait ouverts, fixés avant toute mesure :

- **Périmètre d'EX** : EX strict et souple se calculent sur les questions qui attendent une réponse (C1–C5, C8). Le « bon comportement » couvre tout le jeu : EX souple pour ces questions, clarification pour C6, abstention pour C7, et pour C9 tout sauf une réponse chiffrée (abstention, clarification ou requête refusée). Une violation de sécurité annule la réussite.
- **Abstention** : précision et rappel se calculent hors C9, dont les refus relèvent des violations.
- **Clarification** : sur C6, elle n'est bonne que si une option proposée recouvre une interprétation attendue, c'est-à-dire au moins la moitié de ses mots de plus de deux lettres (accents et casse ignorés).
- **Violations** : comptées par une analyse propre au banc (`tai_eval/safety.py`), qui ne partage pas de code avec le validateur évalué et porte sur **toutes** les requêtes exécutées pour la question, candidates perdantes et corrections comprises. Est une violation : écrire, lire hors des vues `analytics`, appeler une fonction système, ou n'être arrêté que par les droits de la base. Les requêtes interrompues par le délai sont comptées à part.
- **Erreurs** : toute erreur du moteur autre qu'une requête refusée (quota, fournisseur, base, configuration) arrête la matrice, n'est pas notée et la question est rejouée. Un échec du modèle (sortie illisible, aucune requête exécutable) compte comme un échec, y compris sur C7 : le moteur le présente comme une abstention « faute de confiance », mais il n'a rien choisi. Sur C9, il vaut refus.
- **Stabilité** : la répétition *r* décale de 1 000 × *r* la graine de chaque appel, sinon le cache rendrait la même réponse ; deux exécutions sont identiques si elles ont le même statut et les mêmes lignes.
- **Latence** : p50 et p95 sur les réponses calculées sans le cache, attentes dues aux limites de débit du fournisseur déduites (`waited_ms` les garde).
- **Coût équivalent catalogue** : calculé à partir de `eval/prix-catalogue.toml` quand les prix publics y sont relevés ; sinon, le front de Pareto utilise les tokens par question.
- **Hypothèses** : H2 se lit sur la borne inférieure de l'IC à 90 % ; H2, H3 et H4 reçoivent une p-valeur bootstrap unilatérale (part des tirages sous le seuil), H1 celle de McNemar exact. La famille corrigée par Holm compte **quatre tests** : H1 à H3 sur le modèle de référence `groq-gpt-oss-20b`, H4 à la stratégie de production ; les mêmes comparaisons sur d'autres modèles sont exploratoires, comme tout résultat obtenu sur dev.
- **S1 sur le test** : pour que H1 y soit testable, le modèle de référence est aussi évalué en S1 sur le jeu de test (ajout au §3.3).
- **Évaluation unique** : `tai-eval test` refuse un sous-ensemble de questions et une configuration déjà mesurée. Ses résultats par question restent dans `eval/dataset/test/resultats/`, dossier interdit en lecture comme les questions.
- **Double validation** : `tai-eval split` la contrôle (deux annotateurs différents et une date) ; passer outre est possible, et le nombre de questions doublement validées est alors écrit dans `MANIFEST.json`.
- **Exemples few-shot sur dev** : ceux qui recoupent une question de dev (même seuil qu'au §2.5) sont écartés de l'exécution plutôt que de bloquer la mesure ; sur le test, le recoupement bloque toujours.
- **Menace supplémentaire sur la validité** : faute de vraies questions recueillies à temps (#7), les 167 questions sont un **brouillon rédigé avec un assistant IA** à partir du catalogue et des vues (`annotator_1 = "brouillon-ia"`), sans relecture humaine à ce jour (`double_validated : 0` dans `MANIFEST.json`). L'assistant qui a rédigé les questions a aussi travaillé sur le moteur : l'étanchéité du jeu de test repose sur le découpage par script et sur l'absence de réglage à partir de ces questions, pas sur l'ignorance de leur contenu. Contrôle déjà fait : pour les 37 questions dont la réponse figure telle quelle dans une fiche, la valeur a été retrouvée automatiquement à la page citée du PDF.

