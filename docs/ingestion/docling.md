# Comparaison avec Docling (F11)

> Généré par `ingestion/scripts/docling_comparer.py` ; ne pas modifier à la main.

Mêmes 47 pages, mêmes 1294 valeurs annotées et même comparateur que [qualite.md](qualite.md).
Les annotations sont un brouillon rédigé par un assistant IA, non relu : scores indicatifs.

**Conclusion** : l'extracteur du projet est gardé, pour toutes les sections. Le score de Docling est un **minimum** : il mesure aussi notre traduction de ses tableaux, qui est simple.

| Lecture | Valeurs retrouvées | … avec leurs libellés | F1 par champ |
|---|---|---|---|
| Extracteur du projet | 100% | 100% | 0.999 |
| Docling, traduit | 72% | 42% | 0.428 |
| Docling, traduit, sans exiger la rubrique | 86% | 47% | 0.480 |
| Projet, 11 pages de contrôle | 100% | 100% | 1.000 |
| Docling, 11 pages de contrôle | 77% | 41% | 0.407 |

Les 11 pages de contrôle n'ont pas servi à corriger l'extracteur du projet, contrairement aux 36 autres : c'est la comparaison la plus équitable.

## Par type de section

| Section | Valeurs | F1 projet | F1 Docling | Valeurs retrouvées par Docling | Retenu |
|---|---|---|---|---|---|
| CTI I | 12 | 1.000 | 0.957 | 92% | projet |
| CTI II | 189 | 1.000 | 0.374 | 71% | projet |
| CTI IV | 83 | 1.000 | 0.222 | 34% | projet |
| CTI VII | 49 | 1.000 | 0.224 | 41% | projet |
| CTI VIII | 315 | 1.000 | 0.645 | 89% | projet |
| DEFI I | 132 | 0.996 | 0.000 | 48% | projet |
| DEFI V | 37 | 0.973 | 0.056 | 43% | projet |
| DEFI VI | 27 | 1.000 | 0.061 | 100% | projet |
| DEFI VII | 202 | 1.000 | 0.052 | 49% | projet |
| DEFI annexe | 248 | 1.000 | 0.880 | 100% | projet |

## Lire ces chiffres

- Docling 2.159.2 : sans OCR, tableaux en mode précis, réglages d'origine ; 483 s pour 47 pages sur une machine GitHub sans GPU.
- Dans ces réglages, il abandonne la structure des grands tableaux (limite de 1 024 étapes) : 6 pages, qui portent 204 valeurs. Il fusionne aussi des colonnes voisines (« 9 1 ») et coupe des codes en deux.
- Il ne connaît pas le formulaire. Notre traduction suit des règles simples : texte avant les nombres = ligne, en-têtes = colonne, dernier code lu = rubrique. Au milieu d'un tableau, elle ne reconnaît comme en-têtes que « H, F, Total » : une partie des erreurs de libellés vient de là.
- En faveur de Docling : un texte isolé ne compte que s'il est égal à une valeur attendue.
- En faveur du projet : 20 valeurs calculées, et non lues, sont mises à part.
