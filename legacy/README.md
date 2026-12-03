# Prototype d'origine (`legacy/`)

Ce dossier contient le prototype [`Lex0os/RAG_Polytech`](https://github.com/Lex0os/RAG_Polytech) (stage de 4e année, commit `ccc6a9a`), rangé ici sans modification lors de la phase 2, conformément à l'[ADR 0001](../docs/adr/0001-refonte-ou-reprise.md). Il n'est plus développé. Il sert à deux choses :

1. la **mesure « avant »** : les 20 questions de référence passées au prototype ([`docs/audit/scripts/run_baseline.py`](../docs/audit/scripts/run_baseline.py)) ;
2. l'**oracle d'extraction** : le nouveau pipeline (`ingestion/`) doit reproduire ses cellules à 99,5 % au moins (SPEC F10).

L'état des lieux complet est dans [`docs/audit.md`](../docs/audit.md).

## Le faire tourner

Toutes les commandes se lancent **depuis ce dossier** : le prototype lit ses artefacts dans le répertoire courant.

```powershell
cd legacy
uv venv --python 3.12 ..\.venv-legacy
uv pip install --python ..\.venv-legacy -r requirements-dedup.txt   # requirements.txt d'origine : insoluble (doublons)
..\.venv-legacy\Scripts\python extracteur_sections_cti_defi.py ..\documents_brut --sqlite cti_defi_sections.sqlite --replace --review-csv review_extraction.csv
..\.venv-legacy\Scripts\python generate_semantic_schema.py
# serveur d'embeddings llama.cpp (port 8081 attendu par le prototype)
llama-server -m Qwen3-Embedding-0.6B-Q8_0.gguf --embedding --pooling last --port 8081 -c 8192 -ub 8192
..\.venv-legacy\Scripts\python embedding.py
```

- `requirements.txt` est le fichier d'origine, gardé tel quel comme pièce de l'audit (4 paquets en double, résolution impossible). `requirements-dedup.txt` est l'environnement réellement installé pour l'audit (version la plus récente de chaque doublon).
- Les artefacts générés (`cti_defi_sections.sqlite`, `semantic_schema.txt`, `table_embeddings.npy`, `table_entries.json`, `review_extraction.csv`) sont ignorés par git.
- La clé Groq se place dans `legacy/.streamlit/secrets.toml` (ou à la racine du dépôt pour les scripts d'audit), jamais dans git.
- `app.py` plante au démarrage avec le fournisseur local (`TypeError` sur `timeout`, voir l'audit §3.4) : la mesure « avant » passe donc par le script d'audit, pas par l'interface.

## README d'origine

> Ce repo contient d'abord le resultat de mon stage de 4A. Il contiendra ensuite le TAI de 5eme année.
> Il faut un fournisseur d'API pour faire fonctionner la partie LLM. Il faut aussi un modèle d'embedding qui tourne en local.
> Dans le dossier LLM il existe deux possiblités Groq qui fournit plein de modèles différents ou OpenAI que j'ai utilisé.
> Pour le modèle d'embedding j'utilise personellement : Qwen3-Embedding-0.6B-Q8_0.gguf.
> Pour faire fonctionner l'API il faut créer un dossier .streamlit et mettre les clé dans un fichier secrets.toml
>
> Après mise à jour d'une installation existante, exécuter
> `python generate_semantic_schema.py`, puis redémarrer Streamlit pour recharger
> le moteur mis en cache.
