# Non-régression *oracle* de l'extraction (F10)

> Généré par `uv run python ingestion/scripts/oracle.py` : ne pas modifier à la main.

- Cellules du prototype : **56973** ; identiques dans le portage : **56973** (**100.000%**, objectif ≥ 99.5% : atteint).
- Cellules ajoutées par les plugins (intitulés de formation reconstitués, rubrique II.1-Dn-1) : **195**. Elles s'ajoutent aux fragments du prototype, qui restent dans `raw.cellules` ; seule la version reconstituée alimente `core.fait_valeur`.
- Une cellule est identique si tous ses champs coïncident (page, code, libellés, valeur, type, méthode, confiance, contexte).

| Fichier | Source | Cellules prototype | Identiques | Taux | En plus (portage) | Intitulés ajoutés | Durée |
|---|---|---|---|---|---|---|---|
| ANGERS-cti-2025.pdf | CTI | 1223 | 1223 | 100.00% | 0 | 4 | 33 s |
| ANGERS-cti-2026.pdf | CTI | 1036 | 1036 | 100.00% | 0 | 4 | 46 s |
| ANGERS-defi-2025.pdf | DEFI | 847 | 847 | 100.00% | 0 | 0 | 96 s |
| ANNECY-CHAMBERY-cti-2026.pdf | CTI | 1527 | 1527 | 100.00% | 0 | 7 | 68 s |
| CLERMONT-cti-2025.pdf | CTI | 1307 | 1307 | 100.00% | 0 | 6 | 41 s |
| CLERMONT-cti-2026.pdf | CTI | 1307 | 1307 | 100.00% | 0 | 6 | 42 s |
| CLERMONT-defi-2025.pdf | DEFI | 785 | 785 | 100.00% | 0 | 0 | 66 s |
| DIJON-cti-2025.pdf | CTI | 1157 | 1157 | 100.00% | 0 | 5 | 43 s |
| DIJON-cti-2026.pdf | CTI | 1157 | 1157 | 100.00% | 0 | 5 | 47 s |
| DIJON-defi-2025.pdf | DEFI | 693 | 693 | 100.00% | 0 | 0 | 68 s |
| ENSIBS-cti-2025.pdf | CTI | 1421 | 1421 | 100.00% | 0 | 6 | 47 s |
| ENSIBS-defi-2025.pdf | DEFI | 938 | 938 | 100.00% | 0 | 0 | 56 s |
| ENSIM-cti-2025.pdf | CTI | 530 | 530 | 100.00% | 0 | 2 | 21 s |
| ENSIM-defi-2025.pdf | DEFI | 743 | 743 | 100.00% | 0 | 0 | 45 s |
| ESIROI-cti-2025.pdf | CTI | 629 | 629 | 100.00% | 0 | 3 | 23 s |
| ESIROI-cti-2026.pdf | CTI | 598 | 598 | 100.00% | 0 | 3 | 25 s |
| ESIROI-defi-2025.pdf | DEFI | 664 | 664 | 100.00% | 0 | 0 | 44 s |
| GRENOBLE-cti-2026.pdf | CTI | 1671 | 1671 | 100.00% | 0 | 8 | 46 s |
| GRENOBLE-defi-2026.pdf | DEFI | 854 | 854 | 100.00% | 0 | 0 | 55 s |
| LILLE-cti-2026.pdf | CTI | 2552 | 2552 | 100.00% | 0 | 11 | 58 s |
| LILLE-defi-2026.pdf | DEFI | 942 | 942 | 100.00% | 0 | 0 | 44 s |
| LYON-cti-2025.pdf | CTI | 1749 | 1749 | 100.00% | 0 | 8 | 41 s |
| LYON-cti-2026.pdf | CTI | 1787 | 1787 | 100.00% | 0 | 8 | 37 s |
| LYON-defi-2024.pdf | DEFI | 886 | 886 | 100.00% | 0 | 0 | 40 s |
| MARSEILLE-cti-2025.pdf | CTI | 2052 | 2052 | 100.00% | 0 | 10 | 46 s |
| MARSEILLE-cti-2026.pdf | CTI | 2087 | 2087 | 100.00% | 0 | 10 | 52 s |
| MARSEILLE-defi-2025.pdf | DEFI | 944 | 944 | 100.00% | 0 | 0 | 46 s |
| MONTPELLIER-cti-2025.pdf | CTI | 1551 | 1551 | 100.00% | 0 | 7 | 33 s |
| MONTPELLIER-cti-2026.pdf | CTI | 1548 | 1548 | 100.00% | 0 | 7 | 32 s |
| NANCY-cti-2026.pdf | CTI | 1163 | 1163 | 100.00% | 0 | 4 | 21 s |
| NANCY-defi-2026.pdf | DEFI | 829 | 829 | 100.00% | 0 | 0 | 39 s |
| NANTES-cti-2026.pdf | CTI | 1687 | 1687 | 100.00% | 0 | 8 | 38 s |
| NICE-cti-2025.pdf | CTI | 2277 | 2277 | 100.00% | 0 | 11 | 50 s |
| NICE-cti-2026.pdf | CTI | 2321 | 2321 | 100.00% | 0 | 11 | 43 s |
| ORLEANS-cti-2025.pdf | CTI | 1519 | 1519 | 100.00% | 0 | 7 | 31 s |
| ORLEANS-cti-2026.pdf | CTI | 1523 | 1523 | 100.00% | 0 | 7 | 29 s |
| SACLAY-cti-2025.pdf | CTI | 1007 | 1007 | 100.00% | 0 | 4 | 23 s |
| SACLAY-cti-2026.pdf | CTI | 1046 | 1046 | 100.00% | 0 | 4 | 21 s |
| SACLAY-defi-2025.pdf | DEFI | 2710 | 2710 | 100.00% | 0 | 0 | 37 s |
| SORBONNE-cti-2025.pdf | CTI | 1430 | 1430 | 100.00% | 0 | 7 | 29 s |
| SORBONNE-cti-2026.pdf | CTI | 1438 | 1438 | 100.00% | 0 | 7 | 27 s |
| SORBONNE-defi-2025.pdf | DEFI | 869 | 869 | 100.00% | 0 | 0 | 34 s |
| TOURS-cti-2026.pdf | CTI | 1215 | 1215 | 100.00% | 0 | 5 | 22 s |
| TOURS-defi-2026.pdf | DEFI | 754 | 754 | 100.00% | 0 | 0 | 35 s |
