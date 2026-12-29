# Comparaison avec Docling (F11)

> Généré par `ingestion/scripts/docling_comparer.py` ; ne pas modifier à la main.

Mêmes 47 pages, mêmes 1294 valeurs annotées et même comparateur que [qualite.md](qualite.md).
Les annotations sont un brouillon rédigé par un assistant IA, non relu : scores indicatifs.

| Lecture | Valeurs retrouvées | … avec leurs libellés | F1 par champ |
|---|---|---|---|
| Extracteur du projet | 100% | 100% | **0.999** |
| Docling | 71% | 43% | **0.424** |
| Docling, sans exiger la rubrique | 86% | 48% | 0.478 |

## Par type de section

| Section | Valeurs | F1 projet | F1 Docling | Valeurs retrouvées par Docling | Retenu |
|---|---|---|---|---|---|
| CTI I | 12 | 1.000 | 0.880 | 92% | projet |
| CTI II | 189 | 1.000 | 0.383 | 71% | projet |
| CTI IV | 83 | 1.000 | 0.222 | 34% | projet |
| CTI VII | 49 | 1.000 | 0.214 | 41% | projet |
| CTI VIII | 315 | 1.000 | 0.641 | 89% | projet |
| DEFI I | 132 | 0.996 | 0.000 | 48% | projet |
| DEFI V | 37 | 0.973 | 0.056 | 43% | projet |
| DEFI VI | 27 | 1.000 | 0.071 | 63% | projet |
| DEFI VII | 202 | 1.000 | 0.049 | 49% | projet |
| DEFI annexe | 248 | 1.000 | 0.880 | 100% | projet |

**Conclusion** : l'extracteur du projet est gardé pour toutes les sections. Même sans regarder ni libellés ni rubrique, Docling ne retrouve que 86% des valeurs.

## Lire ces chiffres

- Docling 2.159.2 : sans OCR, tableaux en mode précis, réglages d'origine ; 1055 s pour 47 pages sur une machine GitHub sans GPU.
- Il ne connaît pas le formulaire. Ses tableaux sont traduits par des règles simples (texte avant les nombres = ligne, en-têtes = colonne, dernier code lu = rubrique) ; une traduction plus poussée ferait sans doute mieux.
- Ses erreurs propres : tableaux non reconnus, dont les valeurs deviennent des textes sans libellé ; valeurs de colonnes voisines fusionnées (« 9 1 ») ; codes coupés en deux.
- Choix en sa faveur : un texte hors tableau ne compte que s'il est égal à une valeur attendue.
- Choix en faveur du projet : 36 de ces pages ont servi à corriger son extracteur (les 11 pages de contrôle sont notées à part dans [qualite.md](qualite.md)).
