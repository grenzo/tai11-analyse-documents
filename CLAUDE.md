# TAI 11 — consignes pour Claude Code

Définition de « fini » : `SPEC.md` (exigences F1–F53, NF1–NF17). Plan et jalons : `PLAN.md`. Décisions : `docs/adr/`.

## Commandes

- Installer : `uv sync --all-packages` (hôte Windows) ; tout l'outillage : `scripts\dev.ps1 setup` (conteneur).
- Vérification rapide (hôte, aussi lancée par le hook Stop) : `bash scripts/check-fast.sh`
- Vérification complète avant PR : `scripts\dev.ps1 check` (Windows) ou `make check` (Linux, conteneur).
- Un seul test : `uv run pytest nl2sql/tests/test_fake.py::test_forced_scenario_overrides_keywords -q`
- Tests d'intégration : `scripts\dev.ps1 up` puis `uv run pytest -m integration`
- Instantané OpenAPI après un changement voulu du contrat : `uv run tai-api-openapi`
- API de dev : `uv run uvicorn tai_api.app:create_app --factory --reload` → http://localhost:8000/docs
- Banc d'évaluation (jeu de dev) : skill `bench`, commande `tai-eval` ([eval/README.md](eval/README.md)) ; jeu de test : uniquement `make bench-test`, une fois, au gel du 24/01.

## Conventions

- Une branche par sujet (`feat/`, `fix/`, `docs/`, `bench/`), jamais de travail sur `main` ; PR ouverte avec `gh` vers `grenzo/tai11-analyse-documents`.
- Commits et PR en français, courts, à l'impératif ou au nom (« Ajout de… », « Corrige… »).
- Interface, docs, messages d'erreur et docstrings en français ; identifiants en anglais.
- Toute décision structurante : un ADR court dans `docs/adr/NNNN-titre.md` + ligne dans `docs/adr/README.md`.
- Toute affirmation de fiabilité s'appuie sur le banc, avec IC 95 %.
- `docs/reste-a-faire.md` (destiné aux encadrants) : ce qui n'a pas pu être fait et ce que demande une mise en service réelle ; le mettre à jour dans la PR qui règle un point ou en fait apparaître un.
- Avant une PR : subagent `spec-reviewer` ; pour SQL, prompts, auth, secrets : `security-reviewer`.
- Le contrat `nl2sql/src/nl2sql/contract.py` est l'interface entre binômes : tout changement met à jour `docs/api/openapi-v1.json` et SPEC §8.1.

## Pièges

- Ne jamais écrire sur `Lex0os/RAG_Polytech` (remote `upstream`, dépôt de l'auteur du prototype) : ni push, ni PR, ni issue.
- Ne jamais lire ni afficher `.env`, `**/.streamlit/secrets.toml` ou `eval/dataset/test/**` (règles `deny`).
- `legacy/` est le prototype figé (mesure « avant », oracle d'extraction) : ne pas le modifier ; ses scripts tournent avec `.venv-legacy` depuis `legacy/`.
- Node n'existe que dans le conteneur : `npm` et les vérifications frontend passent par `scripts\dev.ps1`.
- PowerShell 5.1 retire les guillemets doubles des arguments passés aux exécutables : pour du Python ou du SQL en ligne, écrire un fichier ou utiliser Git Bash.
- Le port 8081 de l'hôte peut être pris par un autre projet Docker : lancer llama.cpp sur un autre port et passer `--embedding-url` aux scripts d'audit.
- PostgreSQL de dev écoute sur `127.0.0.1:5433` (5432 souvent pris).
- Quota gratuit Groq : ≈ 200 000 tokens/jour ; le cache disque et `--limit` évitent de le brûler.
- Fins de ligne : LF partout (`.gitattributes`), sauf `*.ps1` ; les scripts Python qui écrivent des fichiers doivent passer `newline="\n"`.
