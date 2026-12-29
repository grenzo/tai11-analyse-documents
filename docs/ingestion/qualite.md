# Qualité de l'extraction (F10, NF13)

> Généré par `uv run python ingestion/scripts/qualite.py` : ne pas modifier à la main.

> **Scores indicatifs.** Les annotations sont un brouillon rédigé par un assistant IA qui a lu l'image des pages sans voir la sortie de l'extracteur. Personne ne les a encore relues.

**F1 par champ sur l'échantillon de contrôle : 1.000** (objectif NF13 ≥ 0.98 : atteint).

| Échantillon | Pages | Fiches | Valeurs annotées | F1 champ, prototype | F1 champ, actuel | F1 valeur, actuel | Valeurs calculées | F1 champ si elles comptent comme des erreurs |
|---|---|---|---|---|---|---|---|---|
| Contrôle | 11 | 11 | 247 | 0.976 | **1.000** | 1.000 | 0 | 1.000 |
| Mise au point 1 | 24 | 12 | 721 | 0.954 | **0.997** | 0.999 | 18 | 0.984 |
| Mise au point 2 | 12 | 12 | 313 | 0.852 | **1.000** | 1.000 | 2 | 0.997 |

- **Contrôle** ([annotations](../../ingestion/tests/annotations/controle.txt)) : pages tirées au sort après les corrections, dans d'autres fiches. C'est le score à retenir.
- **Mise au point** ([1](../../ingestion/tests/annotations/pages.txt), [2](../../ingestion/tests/annotations/pages-2.txt)) : ces pages ont servi à trouver les défauts corrigés, leur score est donc optimiste. L'échantillon 2 était d'abord un contrôle : il donnait 0,886 après la première série de corrections, et a révélé la seconde.
- *F1 champ* : page, rubrique, valeur et libellés de ligne et de colonne concordent. *F1 valeur* : page, rubrique et valeur seulement.
- *Prototype* : même fiche lue sans aucune des corrections listées dans [oracle.md](oracle.md).
- Sont comparées les valeurs que le chargement garde : ni case vide, ni titre de sous-section.
- *Valeurs calculées* : totaux de répondants H + F et années d'une chaire, déduits par l'extracteur et absents de la page. Elles ne sont pas notées ; la dernière colonne donne le score si on les compte comme des erreurs.

**Limites.** Ces scores ne prouvent pas une lecture sans erreur :

- l'échantillon de contrôle est petit et plutôt facile : surtout des tableaux de nombres, que le prototype lisait déjà bien (voir sa colonne). Les sections absentes du tableau « Contrôle » n'y sont pas vérifiées ;
- le tirage ne retient que les pages d'au moins 25 nombres : les pages surtout textuelles, où l'extraction est la plus fragile, sont peu représentées ;
- le comparateur a été ajusté sur le premier échantillon (cases fusionnées, colonne unique).

## Contrôle

| Section | Annotées | Extraites | Précision | Rappel | F1 champ | F1 valeur |
|---|---|---|---|---|---|---|
| CTI II | 56 | 56 | 100.0% | 100.0% | **1.000** | 1.000 |
| CTI VII | 22 | 22 | 100.0% | 100.0% | **1.000** | 1.000 |
| CTI VIII | 70 | 70 | 100.0% | 100.0% | **1.000** | 1.000 |
| DEFI I | 36 | 36 | 100.0% | 100.0% | **1.000** | 1.000 |
| DEFI VII | 23 | 23 | 100.0% | 100.0% | **1.000** | 1.000 |
| DEFI annexe | 40 | 40 | 100.0% | 100.0% | **1.000** | 1.000 |
| **Total** | 247 | 247 | 100.0% | 100.0% | **1.000** | 1.000 |

### Contrôle : valeurs manquées (0)

| Page | Rubrique | Libellés | Valeur attendue |
|---|---|---|---|

### Contrôle : valeurs en trop (0)

| Page | Rubrique | Libellés | Valeur extraite |
|---|---|---|---|

### Contrôle : valeur juste, libellés différents (0)

| Page | Rubrique | Libellés attendus | Valeur | Libellés extraits |
|---|---|---|---|---|

## Mise au point 1

| Section | Annotées | Extraites | Précision | Rappel | F1 champ | F1 valeur |
|---|---|---|---|---|---|---|
| CTI I | 12 | 12 | 91.7% | 91.7% | **0.917** | 1.000 |
| CTI II | 67 | 67 | 100.0% | 100.0% | **1.000** | 1.000 |
| CTI IV | 60 | 60 | 100.0% | 100.0% | **1.000** | 1.000 |
| CTI VII | 27 | 27 | 100.0% | 100.0% | **1.000** | 1.000 |
| CTI VIII | 199 | 199 | 100.0% | 100.0% | **1.000** | 1.000 |
| DEFI I | 58 | 59 | 98.3% | 100.0% | **0.991** | 0.991 |
| DEFI V | 20 | 20 | 95.0% | 95.0% | **0.950** | 1.000 |
| DEFI VII | 136 | 136 | 100.0% | 100.0% | **1.000** | 1.000 |
| DEFI annexe | 142 | 142 | 100.0% | 100.0% | **1.000** | 1.000 |
| **Total** | 721 | 722 | 99.6% | 99.7% | **0.997** | 0.999 |

### Mise au point 1 : valeurs manquées (0)

| Page | Rubrique | Libellés | Valeur attendue |
|---|---|---|---|

### Mise au point 1 : valeurs en trop (1)

| Page | Rubrique | Libellés | Valeur extraite |
|---|---|---|---|
| ENSIM-defi-2025 p. 5 | I.1 | Total / dont VAE | / |

### Mise au point 1 : valeur juste, libellés différents (2)

| Page | Rubrique | Libellés attendus | Valeur | Libellés extraits |
|---|---|---|---|---|
| GRENOBLE-defi-2026 p. 15 | V.1 | Métier de l'électronique / Années de début et de fin de la chaire | 2025 - 2028 | Métier de l'électronique / Période de la chaire - texte brut |
| SACLAY-cti-2025 p. 3 | I.14.b | Communauté(s) d'appartenance (COMUEs, Etablissements Publics Expérimentaux (EPE) ou autres types de regroupements) | EPE Universite Paris Saclay | / Valeur |

## Mise au point 2

| Section | Annotées | Extraites | Précision | Rappel | F1 champ | F1 valeur |
|---|---|---|---|---|---|---|
| CTI II | 53 | 53 | 100.0% | 100.0% | **1.000** | 1.000 |
| CTI IV | 23 | 23 | 100.0% | 100.0% | **1.000** | 1.000 |
| CTI VIII | 46 | 46 | 100.0% | 100.0% | **1.000** | 1.000 |
| DEFI I | 38 | 38 | 100.0% | 100.0% | **1.000** | 1.000 |
| DEFI V | 17 | 17 | 100.0% | 100.0% | **1.000** | 1.000 |
| DEFI VI | 27 | 27 | 100.0% | 100.0% | **1.000** | 1.000 |
| DEFI VII | 43 | 43 | 100.0% | 100.0% | **1.000** | 1.000 |
| DEFI annexe | 66 | 66 | 100.0% | 100.0% | **1.000** | 1.000 |
| **Total** | 313 | 313 | 100.0% | 100.0% | **1.000** | 1.000 |

### Mise au point 2 : valeurs manquées (0)

| Page | Rubrique | Libellés | Valeur attendue |
|---|---|---|---|

### Mise au point 2 : valeurs en trop (0)

| Page | Rubrique | Libellés | Valeur extraite |
|---|---|---|---|

### Mise au point 2 : valeur juste, libellés différents (0)

| Page | Rubrique | Libellés attendus | Valeur | Libellés extraits |
|---|---|---|---|---|
