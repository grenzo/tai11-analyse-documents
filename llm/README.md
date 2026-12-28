# `llm/` : fournisseurs LLM interchangeables (paquet `tai_llm`)

Un seul client pour tous les modèles, avec :

- un cache disque ;
- un limiteur de débit ;
- le coût de chaque appel et un plafond de dépense journalier (0 $ par défaut).

Exigences couvertes : SPEC F21, F22 et NF5. Choix techniques : [ADR 0005](../docs/adr/0005-client-llm-maison.md) ; choix des fournisseurs : [ADR 0002](../docs/adr/0002-fournisseurs-llm-gratuits.md).

## Utilisation

```python
from pydantic import BaseModel
from tai_llm import LLMClient, Message


class Plan(BaseModel):
    tables: list[str]


client = LLMClient.from_env()
réponse = client.structured(
    "groq-gpt-oss-20b",
    [Message(role="system", content="…"), Message(role="user", content="…")],
    Plan,
    max_tokens=512,
)
réponse.value  # Plan validé par Pydantic
réponse.completion.model  # identifiant exact renvoyé par le fournisseur
réponse.completion.cost_usd, réponse.completion.cached
```

`client.complete(...)` renvoie du texte libre. `use_cache=False` ignore le cache, en lecture comme en écriture : à utiliser pour mesurer la stabilité d'un modèle.

## Configuration

Le fichier [`src/tai_llm/models.toml`](src/tai_llm/models.toml) décrit les fournisseurs et les modèles. Il ne contient aucun secret : seulement le **nom** de la variable qui porte chaque clé.

- **Ajouter un modèle** chez un fournisseur déjà décrit : une table `[models.<clé>]` avec `provider`, `model`, les limites et les prix. Les prix sont **obligatoires** : une offre gratuite écrit `0`. Sans cela, un modèle payant passerait sous un plafond à 0 $.
- **Ajouter un fournisseur** compatible OpenAI : une table `[providers.<nom>]` (`base_url`, `api_key_env`), puis la clé dans `.env`.
- **Régler un modèle** : `extra_body` n'admet que des paramètres d'échantillonnage et de raisonnement (liste blanche dans `config.py`).

| Variable | Rôle | Défaut |
|---|---|---|
| `GROQ_API_KEY`, `MISTRAL_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` | Clés, lues à chaque appel | nécessaires seulement pour les modèles utilisés |
| `TAI_LLM_CONFIG` | Autre fichier de configuration | `models.toml` du paquet |
| `TAI_LLM_STATE_DIR` | Dossier du cache (`responses/`) et du journal d'usage (`usage.sqlite3`) | `~/.cache/tai11/llm` (ou `$XDG_CACHE_HOME/tai11/llm`) : un seul journal, donc un seul plafond, pour tous les processus de l'utilisateur, hors du dépôt |
| `TAI_LLM_CACHE` | `off` désactive le cache | activé |
| `TAI_LLM_LOCAL_URL` | URL du serveur local (Ollama, llama.cpp) | `http://localhost:11434/v1` |

Règles appliquées aux URL :

- https est obligatoire vers un fournisseur externe ;
- http n'est admis que pour un serveur local (`external = false`) joint sur la machine, depuis le conteneur, ou sur une adresse privée ;
- une clé ne circule jamais en clair hors de la machine ;
- un modèle local ne passe jamais par le proxy de l'environnement.

## Limites, coût et plafond

Avant chaque appel non servi par le cache, le client réserve une ligne dans le journal d'usage, puis la remplace par l'usage réel après la réponse. La vérification des limites et la réservation sont atomiques, même entre plusieurs processus.

- **Quotas de tokens** : la réservation est une estimation, la taille du corps divisée par 4 plus `max_tokens`.
- **Coût** : la réservation est une **borne haute**. Un token d'entrée couvre au moins un octet, et la sortie est bornée par `max_tokens`.
- **Envois sans réponse exploitable** (délai dépassé, 5xx, réponse illisible) : chacun reste compté à ce montant, car le fournisseur a pu générer et facturer.
- **Usage absent ou aberrant** (négatif, géant) : la borne haute le remplace.

Le plafond n'est donc pas dépassé tant que le fournisseur respecte `max_tokens`.

| Limite | Fenêtre | Si elle est atteinte |
|---|---|---|
| `requests_per_day`, `tokens_per_day` | 24 h glissantes | refus immédiat (`QuotaExceededError`) |
| `daily_budget_usd` du fournisseur, puis plafond global | 24 h glissantes | refus immédiat, **avant tout envoi** |
| `requests_per_minute`, `tokens_per_minute` | 60 s glissantes | attente, puis refus si elle dépasse `max_wait_s` |
| HTTP 429 du fournisseur | — | reprise si `Retry-After` ≤ `max_wait_s`, sinon refus, retenu dans le journal : aucun processus ne réinterroge ce modèle avant l'échéance (24 h au plus). Sans délai en secondes dans la réponse, rien n'est retenu. Le refus vaut même après un changement de clé ; pour le lever : `DELETE FROM blocks` dans `usage.sqlite3` |

**Durée d'un appel** : tous les envois tiennent dans `timeout_s` + `max_wait_s` (90 s par défaut, 330 s pour le modèle local), réception entière comprise (en-têtes, corps). La résolution DNS et l'ouverture de la connexion (un délai par adresse IP) peuvent s'y ajouter. L'attente du limiteur avant le premier envoi (`max_wait_s` au plus) s'y ajoute.

**Un journal par système** : ne pas partager `usage.sqlite3` entre l'hôte Windows et un conteneur (montage `.:/workspace`), car le verrouillage de SQLite n'y est pas fiable et le plafond pourrait être dépassé. Garder `TAI_LLM_STATE_DIR` hors du dépôt, ce que fait la valeur par défaut (et non `.cache/llm`, qui est dans le montage) ; chaque côté a alors son propre journal, donc son propre plafond.

Comment le plafond s'applique :

- les prix (`price_in_per_mtok`, `price_out_per_mtok`) sont ceux réellement payés, donc **0 sur les offres gratuites** ;
- un modèle payant est donc refusé tant que les plafonds restent à 0 $ ;
- chaque refus est journalisé au niveau WARNING (`tai_llm`) et inscrit au journal ;
- `UsageLedger.summary(depuis)` donne les appels, les tokens et le coût par modèle et par statut (`ok`, `cache`, `refused`, `error`) ;
- `LLMClient.from_env()` purge au démarrage les réponses en cache de plus de 30 jours et le journal de plus de 365 jours (NF9 ; réglable : `cache_retention_days`, `usage_retention_days`).

**Clé et variables locales** : le client l'enveloppe (`SecretStr`), mais l'environnement complet reste une variable locale de quelques fonctions (`load_config`, `resolved_base_url`, commande du banc). Ne pas activer l'affichage des variables locales dans les traces du serveur.

Dans une erreur, `code` peut être montré à l'usager. `detail` reste dans les journaux du serveur : il peut citer le message du fournisseur, expurgé (caractères de contrôle retirés, mots qui ressemblent à une clé masqués).

## Garanties testées

| Garantie | Test |
|---|---|
| Un second appel identique ne touche pas le réseau, même après un redémarrage | `test_second_identical_call_does_not_touch_the_network` |
| Au-delà du plafond, refus explicite, journalisé, sans appel | `test_paid_model_is_refused_before_any_call_with_the_default_zero_budget`, `test_budget_is_never_exceeded` |
| Envois en échec, usage absent ou négatif : le plafond tient | `test_failed_sends_still_count_against_quotas_and_budget`, `test_negative_usage_cannot_inflate_the_budget` |
| Les quotas journaliers survivent à un redémarrage | `test_daily_token_quota_refuses_and_survives_a_restart` |
| La clé ne part que vers le fournisseur : jamais sur le disque, dans les traces ou dans les erreurs, même mal encodée | `test_key_goes_only_to_the_provider_and_never_to_disk_or_logs`, `test_badly_encoded_header_never_exposes_the_key` |
| Redirections jamais suivies ; https obligatoire hors du serveur | `test_redirections_are_never_followed`, `test_invalid_configurations_are_refused` |
| Une sortie non conforme au schéma (validation stricte) n'est jamais écrite dans le cache | `test_invalid_structured_output_is_never_written_to_the_cache`, `test_structured_validation_is_strict` |
| Un JSON refusé par le fournisseur (Groq, HTTP 400 `json_validate_failed`) est une faute du modèle, pas une panne | `test_json_rejected_by_the_provider_is_a_model_error`, `test_other_bad_requests_stay_unavailable` |

Pour un JSON refusé par le fournisseur, l'usage réel n'est pas communiqué : tokens et coût prennent la borne réservée (`max_tokens` en sortie), donc majorée. Si le texte refusé contient tout de même un objet conforme au schéma, il est accepté.

```bash
uv run pytest llm/tests -q
```

Les tests n'appellent aucun fournisseur : le transport est simulé, et celui de la bibliothèque standard est testé contre un serveur HTTP local.
