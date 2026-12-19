# Test de charge (NF1, NF3)

20 personnes utilisent la pile de production en même temps : connexion, questions, pages, par HTTPS.

```bash
deploy/recette.sh --machine-jetable
deploy/installer.sh --corpus documents_brut
deploy/charge/charge.sh --machine-jetable        # délai médian du modèle : 1,5 s par appel
deploy/charge/charge.sh --machine-jetable 3      # modèle deux fois plus lent
```

**Ce qui est réel** : Caddy, l'API, le moteur (stratégie S4, validation, SQL sur les 44 fiches, journal), PostgreSQL.
**Ce qui est simulé** : le modèle de langage ([`modele_simule.py`](modele_simule.py)). Les quotas gratuits s'arrêtent à quelques questions par minute : avec un vrai fournisseur gratuit, c'est lui qui limiterait, avec une erreur `quota_exceeded`. Le test mesure donc l'application, pas le fournisseur.

Deux phases : une rafale (20 connexions, puis 20 questions à la même seconde), puis cinq minutes d'usage (`DUREE`), avec 5 à 15 s de lecture entre deux questions. Chaque question est unique, donc jamais servie par le cache.

L'essai laisse 20 comptes `charge…@example.org` et des questions au journal.

## Résultats du 19/12/2026

Machine d'essai : 8 processeurs, 8 Go alloués à Docker, sous Windows (Docker Desktop). Le serveur du département aura sans doute 4 processeurs : le test est à y rejouer. Critères : p95 < 8 s et aucune erreur 5xx.

| Modèle simulé (délai médian par appel) | Durée d'usage | Questions | Erreurs 5xx | p95 en rafale | p95 en usage | p95 des pages | Verdict |
|---|---|---|---|---|---|---|---|
| 1,5 s, soit 3 s par question | 5 min | 476 | 0 | 5,6 s | 5,0 s | 16 ms | critères tenus |
| 3 s, soit 6 s par question | 3 min | 246 | 0 | 10,2 s | 10,2 s | 15 ms | aucune erreur, mais p95 dépassé |

L'application ajoute environ 0,4 s par question : le temps de réponse est celui du modèle. Pour tenir NF1 avec la stratégie S4, un appel au modèle doit rester autour de 2 s. Le processeur n'est jamais saturé et l'API occupe environ 220 Mo.

## Ce que le test a fait corriger

| Constat | Correction |
|---|---|
| Au-delà de 8 questions simultanées, l'API répondait `503 busy` : 20 personnes ne pouvaient pas demander en même temps | 20 questions à la fois ; leurs requêtes SQL attendent leur tour, 8 à la fois |
| Par moments, les questions simultanées attendaient jusqu'à 12 s le journal d'usage du client LLM, écrit sur disque à chaque appel | Mode WAL de SQLite : 80 appels simultanés passent de 1,3 à 3,2 s, selon le disque, à 0,2 s |
| Après deux essais, l'API occupait 518 Mo sur 1 Go, en réserves de mémoire gardées par chaque fil | `MALLOC_ARENA_MAX=2` : 232 Mo après deux essais |
