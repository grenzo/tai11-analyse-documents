# ADR 0005 : client LLM maison sur la bibliothèque standard, plutôt que LiteLLM ou les SDK

- Statut : **accepté le 04/12/2026** (autonomie déléguée par l'équipe, consignée dans la PR)
- Décideurs : équipe TAI 11
- Lié à : [ADR 0002](0002-fournisseurs-llm-gratuits.md) (fournisseurs et garde-fous de coût), SPEC F21, F22, NF5, [modèle de menace](../threat-model.md) (T7, T11, T13, T14), issue #14

## Contexte

Le moteur doit appeler des modèles de plusieurs fournisseurs, interchangeables par configuration (F21), avec :

- un cache disque ;
- un limiteur par modèle (requêtes et tokens, par minute et par jour) ;
- le coût de chaque appel et un plafond journalier, fixé à 0 $ par défaut (F22, NF5) ;
- l'identifiant exact du modèle à chaque appel ;
- une sortie structurée validée (T14).

L'issue #14 propose LiteLLM, à condition qu'un ADR le justifie.

Deux formats d'API suffisent pour tous les fournisseurs retenus par l'ADR 0002 :

- **« Chat Completions » d'OpenAI**, que parlent aussi Groq, Mistral, Google (point d'accès compatible), OpenRouter, Ollama et llama.cpp ;
- **l'API Messages d'Anthropic**, gardée pour le cas où un budget serait obtenu.

## Options

| | LiteLLM | SDK officiels (`openai`, `anthropic`, `groq`, `mistralai`) | **Client maison sur `urllib`** (retenu) |
|---|---|---|---|
| Fournisseurs | plus de 100 | un SDK par fournisseur | les deux formats ci-dessus ; un adaptateur d'environ 40 lignes par format supplémentaire |
| Dépendances | des dizaines de paquets transitifs (SDK, `tiktoken`, `aiohttp`, `jinja2`…) | 4 SDK, chacun avec son client HTTP | **aucune** (Pydantic est déjà là) |
| Limiteur, quotas journaliers, plafond | surtout dans le serveur mandataire (*proxy*), pas dans la bibliothèque | à écrire | écrits et testés, persistants (SQLite) |
| Comportements implicites | reprises, conversion des paramètres, table de prix embarquée qui évolue | reprises propres à chaque SDK | aucun : tout ce qui part et revient est visible et testé |
| Surface d'attaque (T13) | large | moyenne | minimale |

## Décision

Le paquet `llm/` (`tai_llm`) implémente lui-même les deux formats, sur `urllib` de la bibliothèque standard :

- **Configuration TOML** livrée avec le paquet (`models.toml`), remplaçable par `TAI_LLM_CONFIG`.
  - Elle ne contient aucun secret, seulement le nom de la variable d'environnement de chaque clé.
  - Un modèle de plus = une table `[models.<clé>]`.
  - Un fournisseur compatible OpenAI de plus = une table `[providers.<nom>]` et sa clé dans `.env`.
- **Cache disque** indexé par le SHA-256 du corps exact envoyé et de l'URL. La clé d'API n'entre ni dans le cache ni dans son index.
- **Journal d'usage SQLite**, qui sert à la fois au limiteur, aux quotas journaliers et au plafond de dépense. La réservation est atomique (`BEGIN IMMEDIATE`), même entre plusieurs processus de l'API, et le journal survit aux redémarrages.
- **Refus explicites** (`QuotaExceededError`) : journalisés au niveau WARNING, inscrits au journal, et émis avant tout envoi quand le coût estimé dépasse le plafond.
- **Comptage prudent** :
  - le coût réservé est une borne haute (un token d'entrée couvre au moins un octet, la sortie est bornée par `max_tokens`) ;
  - chaque envoi qui a pu être facturé sans réponse exploitable (délai dépassé, 5xx, réponse illisible) reste compté ;
  - un usage absent ou aberrant est remplacé par la borne haute ;
  - les prix sont obligatoires dans la configuration.
- **Conservation bornée** (NF9) : le cache est purgé après 30 jours, le journal après 365 jours.
- **Reprise** des erreurs passagères (408, 429, 5xx, réseau) avec attente exponentielle ; l'en-tête `Retry-After` est respecté. *Complété le 29/12/2026 (issue #33) :*
  - tous les envois d'un appel tiennent dans `timeout_s` + `max_wait_s`, et l'échéance s'applique à chaque réception du socket (en-têtes compris) ;
  - un 429 dont le `Retry-After` dépasse `max_wait_s` est retenu dans le journal, pour tous les processus, 24 h au plus ;
  - `extra_body` suit une liste blanche (échantillonnage et raisonnement).
- **Sécurité des clés (T11)** :
  - clé limitée aux caractères ASCII imprimables ;
  - toute exception de la pile HTTP convertie en erreur générique, sans contexte : une clé mal encodée apparaissait en entier dans une `UnicodeEncodeError` ;
  - message d'erreur du fournisseur expurgé ;
  - http seulement pour un serveur local, sur la machine ou un réseau privé, jamais avec une clé hors de la machine ; proxy de l'environnement ignoré pour ce serveur ;
  - https obligatoire pour tout fournisseur externe ;
  - redirections jamais suivies, sinon urllib renverrait l'en-tête d'authentification ailleurs ;
  - clé jamais affichée, jamais écrite dans le cache, le journal ou les traces.
- **Sortie structurée** selon le modèle : schéma transmis au fournisseur (`json_schema`), ou JSON imposé avec le schéma décrit dans le prompt. Elle est toujours validée par Pydantic, et une sortie non conforme n'est jamais mise en cache.

## Conséquences

- Pas de diffusion en continu (*streaming*) ni d'appels asynchrones : le pipeline est synchrone, et l'API appellera le moteur dans un fil d'exécution séparé.
- Pas de comptage exact des tokens avant l'appel. Le limiteur réserve une estimation prudente (4 caractères par token, plus `max_tokens`), puis la remplace par l'usage réel déclaré par le fournisseur.
- Avec l'API Anthropic, la sortie structurée passe seulement par le prompt : l'appel natif pourra être ajouté si un budget est obtenu.
- À réexaminer s'il faut plus de deux formats d'API, des appels asynchrones ou des fonctions propres à un fournisseur, comme les outils ou la vision.
