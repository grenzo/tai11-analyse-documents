# Non-régression *oracle* de l'extraction (F10)

> Généré par `uv run python ingestion/scripts/oracle.py` : ne pas modifier à la main.

## Fidélité du portage

- Cellules du prototype : **56973** ; identiques dans le portage, corrections désactivées : **56973** (**100.000%**, objectif ≥ 99.5% : atteint).
- Une cellule est identique si tous ses champs coïncident (page, code, libellés, valeur, type, méthode, confiance, contexte).
- Corrections actives : **6874** cellules du portage fidèle remplacées par **5032** cellules corrigées (détail ci-dessous).
- Cellules ajoutées par les plugins (intitulés de formation reconstitués, rubrique II.1-Dn-1) : **195**. Elles s'ajoutent aux fragments du prototype, qui restent dans `raw.cellules` ; seule la version reconstituée alimente `core.fait_valeur`.

| Fichier | Source | Cellules prototype | Identiques | Taux | En plus (portage) | Corrigées (− / +) | Intitulés ajoutés | Durée |
|---|---|---|---|---|---|---|---|---|
| ANGERS-cti-2025.pdf | CTI | 1223 | 1223 | 100.00% | 0 | 165 / 109 | 4 | 42 s |
| ANGERS-cti-2026.pdf | CTI | 1036 | 1036 | 100.00% | 0 | 126 / 99 | 4 | 42 s |
| ANGERS-defi-2025.pdf | DEFI | 847 | 847 | 100.00% | 0 | 14 / 11 | 0 | 97 s |
| ANNECY-CHAMBERY-cti-2026.pdf | CTI | 1527 | 1527 | 100.00% | 0 | 254 / 217 | 7 | 78 s |
| CLERMONT-cti-2025.pdf | CTI | 1307 | 1307 | 100.00% | 0 | 205 / 157 | 6 | 69 s |
| CLERMONT-cti-2026.pdf | CTI | 1307 | 1307 | 100.00% | 0 | 205 / 157 | 6 | 69 s |
| CLERMONT-defi-2025.pdf | DEFI | 785 | 785 | 100.00% | 0 | 10 / 7 | 0 | 72 s |
| DIJON-cti-2025.pdf | CTI | 1157 | 1157 | 100.00% | 0 | 228 / 150 | 5 | 44 s |
| DIJON-cti-2026.pdf | CTI | 1157 | 1157 | 100.00% | 0 | 228 / 150 | 5 | 37 s |
| DIJON-defi-2025.pdf | DEFI | 693 | 693 | 100.00% | 0 | 10 / 7 | 0 | 59 s |
| ENSIBS-cti-2025.pdf | CTI | 1421 | 1421 | 100.00% | 0 | 291 / 166 | 6 | 43 s |
| ENSIBS-defi-2025.pdf | DEFI | 938 | 938 | 100.00% | 0 | 10 / 11 | 0 | 62 s |
| ENSIM-cti-2025.pdf | CTI | 530 | 530 | 100.00% | 0 | 64 / 46 | 2 | 23 s |
| ENSIM-defi-2025.pdf | DEFI | 743 | 743 | 100.00% | 0 | 6 / 7 | 0 | 60 s |
| ESIROI-cti-2025.pdf | CTI | 629 | 629 | 100.00% | 0 | 25 / 34 | 3 | 27 s |
| ESIROI-cti-2026.pdf | CTI | 598 | 598 | 100.00% | 0 | 25 / 34 | 3 | 21 s |
| ESIROI-defi-2025.pdf | DEFI | 664 | 664 | 100.00% | 0 | 10 / 7 | 0 | 46 s |
| GRENOBLE-cti-2026.pdf | CTI | 1671 | 1671 | 100.00% | 0 | 273 / 192 | 8 | 43 s |
| GRENOBLE-defi-2026.pdf | DEFI | 854 | 854 | 100.00% | 0 | 12 / 11 | 0 | 58 s |
| LILLE-cti-2026.pdf | CTI | 2552 | 2552 | 100.00% | 0 | 494 / 321 | 11 | 59 s |
| LILLE-defi-2026.pdf | DEFI | 942 | 942 | 100.00% | 0 | 23 / 22 | 0 | 49 s |
| LYON-cti-2025.pdf | CTI | 1749 | 1749 | 100.00% | 0 | 265 / 212 | 8 | 43 s |
| LYON-cti-2026.pdf | CTI | 1787 | 1787 | 100.00% | 0 | 269 / 210 | 8 | 44 s |
| LYON-defi-2024.pdf | DEFI | 886 | 886 | 100.00% | 0 | 17 / 14 | 0 | 49 s |
| MARSEILLE-cti-2025.pdf | CTI | 2052 | 2052 | 100.00% | 0 | 331 / 250 | 10 | 52 s |
| MARSEILLE-cti-2026.pdf | CTI | 2087 | 2087 | 100.00% | 0 | 334 / 258 | 10 | 52 s |
| MARSEILLE-defi-2025.pdf | DEFI | 944 | 944 | 100.00% | 0 | 17 / 14 | 0 | 48 s |
| MONTPELLIER-cti-2025.pdf | CTI | 1551 | 1551 | 100.00% | 0 | 250 / 184 | 7 | 40 s |
| MONTPELLIER-cti-2026.pdf | CTI | 1548 | 1548 | 100.00% | 0 | 230 / 188 | 7 | 40 s |
| NANCY-cti-2026.pdf | CTI | 1163 | 1163 | 100.00% | 0 | 140 / 107 | 4 | 26 s |
| NANCY-defi-2026.pdf | DEFI | 829 | 829 | 100.00% | 0 | 7 / 4 | 0 | 52 s |
| NANTES-cti-2026.pdf | CTI | 1687 | 1687 | 100.00% | 0 | 226 / 170 | 8 | 43 s |
| NICE-cti-2025.pdf | CTI | 2277 | 2277 | 100.00% | 0 | 387 / 240 | 11 | 55 s |
| NICE-cti-2026.pdf | CTI | 2321 | 2321 | 100.00% | 0 | 392 / 238 | 11 | 53 s |
| ORLEANS-cti-2025.pdf | CTI | 1519 | 1519 | 100.00% | 0 | 264 / 187 | 7 | 39 s |
| ORLEANS-cti-2026.pdf | CTI | 1523 | 1523 | 100.00% | 0 | 226 / 178 | 7 | 38 s |
| SACLAY-cti-2025.pdf | CTI | 1007 | 1007 | 100.00% | 0 | 158 / 127 | 4 | 27 s |
| SACLAY-cti-2026.pdf | CTI | 1046 | 1046 | 100.00% | 0 | 213 / 141 | 4 | 27 s |
| SACLAY-defi-2025.pdf | DEFI | 2710 | 2710 | 100.00% | 0 | 7 / 4 | 0 | 53 s |
| SORBONNE-cti-2025.pdf | CTI | 1430 | 1430 | 100.00% | 0 | 105 / 110 | 7 | 40 s |
| SORBONNE-cti-2026.pdf | CTI | 1438 | 1438 | 100.00% | 0 | 108 / 111 | 7 | 38 s |
| SORBONNE-defi-2025.pdf | DEFI | 869 | 869 | 100.00% | 0 | 11 / 8 | 0 | 48 s |
| TOURS-cti-2026.pdf | CTI | 1215 | 1215 | 100.00% | 0 | 220 / 146 | 5 | 30 s |
| TOURS-defi-2026.pdf | DEFI | 754 | 754 | 100.00% | 0 | 19 / 16 | 0 | 38 s |

## Effet des corrections

- **DT14** (audit §3.3), fiches CTI : une cellule écrite sur plusieurs lignes et centrée verticalement (« 5 ans » / « (Maximale) ») était coupée : le haut tombait dans la rubrique précédente, le bas formait une ligne sans libellé, et une fin de texte pouvait glisser dans la rubrique suivante. Les valeurs des rubriques à colonnes de voies sont désormais lues entre les filets du formulaire (`ruled_region`, `merge_ruled_rows` dans `extractors/_cti.py`) : les fragments sont réunis dans la cellule de leur libellé. L'intitulé du diplôme (II.1-Dn-1), reconstitué à part par le plugin, n'est pas concerné.
- **En-têtes de voies** (qualité mesurée, `docs/ingestion/qualite.md`), fiches CTI, rubriques II.1 : l'en-tête d'un diplôme s'appliquait aussi au diplôme suivant, dont l'intitulé anglais était découpé entre les colonnes ; celui d'une formation à voie unique n'était pas vu, et des valeurs étaient perdues ; celui d'un diplôme coupé par un saut de page n'était pas repris.
- **Textes longs**, fiches CTI, rubriques I.5, I.7, I.11, II.1-Dn-5, III.7, IX.5 : un nombre ou une date en fin de ligne passait pour le début de la valeur, qui était tronquée.
- **Doctorants**, fiches DEFI, rubrique I.2 : leurs effectifs et le total général étaient rangés dans « Autres diplômes nationaux ».
- **Lignes de texte des tableaux**, fiches DEFI, rubriques V.4 et VI.5 surtout : une ligne sans nombre (commentaire, partenaire sans effectif) était ignorée dans un tableau de nombres ; l'en-tête « Semaines de stages obligatoires » manquait ; en VII.8, l'année était prise pour une valeur.

Cellules du portage fidèle retirées (−) et cellules corrigées (+), fiche par fiche. Ne sont pas listées les cellules vides ni celles dont seul le contexte technique (région lue) change :

### ANGERS-cti-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 9 | II.1.D3 |  | Formation continue | spécialité Génie |
| − | 8 | II.1.D2 |  | Formation continue | spécialité Génie |
| − | 10 | II.1.D4 |  | Formation continue | spécialité |
| − | 10 | II.1-D3-7-1 |  | Formation continue | (Maximale) |
| − | 9 | II.1-D3-1 | Ingénieur | Formation continue | universitaire |
| − | 9 | II.1-D3-1 | d'Angers de | Formation continue | industriel |
| − | 8 | II.1-D2-1 | Ingénieur | Formation continue | universitaire |
| − | 8 | II.1-D2-1 | d'Angers de Santé | Formation continue | biologique et |
| − | 10 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | et |
| − | 9 | II.1-D3-3 | Qualité , | Formation continue | Sûreté de |
| − | 9 | II.1-D3-3 | d'ingénieur fonctionnement | Formation continue | performance , |
| − | 9 | II.1-D3-3 | Ingénierie industriel | Formation continue | de projet |
| − | 8 | II.1-D2-3 | Santé , Qualité | Formation continue | production , |
| − | 8 | II.1-D2-3 | d'ingénieur Risques - | Formation continue | et gestion , |
| − | 8 | II.1-D2-3 | Logistique , | Formation continue | médico-social , |
| − | 10 | II.1-D4-3 |  | Formation continue | , |
| − | 10 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur | Formation continue | , |
| − | 10 | II.1-D4-3 | (Mots clés) | Formation continue | logiciel , |
| − | 10 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 10 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 ou B2 |
| − | 10 | II.1.D4 |  | Formation initiale sous statut d'apprenti | de l'université d'Angers, |
| − | 10 | II.1-D4-1 |  | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 10 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | d'Angers, spécialité Automatique |
| − | 10 | II.1-D4-2 |  | Formation initiale sous statut d'apprenti | Control Engineering |
| − | 10 | II.1-D4-3 |  | Formation initiale sous statut d'apprenti | Génie Informatique , Robotique |
| − | 10 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | , Systèmes cyberphysiques |
| − | 10 | II.1-D4-3 | (Mots clés) | Formation initiale sous statut d'apprenti | virtuelle , Supervision , Génie |
| − | 10 | II.1-D4-4 |  | Formation initiale sous statut d'apprenti | http://www.certificationprofessionnelle.fr/recherche/rncp/35702 |
| − | 10 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 10 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 ou B2 |
| − | 9 | II.1.D3 |  | Formation initiale sous statut d'étudiant | d'Angers de l'université d'Angers, |
| − | 8 | II.1.D2 |  | Formation initiale sous statut d'étudiant | d'Angers de l'université d'Angers, |
| − | 10 | II.1.D4 |  | Formation initiale sous statut d'étudiant | universitaire d'Angers |
| − | 9 | II.1-D3-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'école polytechnique |
| − | 9 | II.1-D3-1 | d'Angers de | Formation initiale sous statut d'étudiant | l'université d'Angers, spécialité Génie |
| − | 8 | II.1-D2-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'école polytechnique |
| − | 8 | II.1-D2-1 | d'Angers de Santé | Formation initiale sous statut d'étudiant | l'université d'Angers, spécialité Génie |
| − | 10 | II.1-D4-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'école |
| − | 10 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | d'Angers de l'université |
| − | 10 | II.1-D4-1 |  | Formation initiale sous statut d'étudiant | Informatique |
| − | 9 | II.1-D3-2 |  | Formation initiale sous statut d'étudiant | Engineering |
| − | 8 | II.1-D2-2 |  | Formation initiale sous statut d'étudiant | engineering and health systems |
| − | 9 | II.1-D3-3 | Qualité , | Formation initiale sous statut d'étudiant | Innovation , Fiablilité , Mécatronique , |
| − | 9 | II.1-D3-3 | d'ingénieur fonctionnement | Formation initiale sous statut d'étudiant | , Conception , Management de la |
| − | 9 | II.1-D3-3 | Ingénierie industriel | Formation initiale sous statut d'étudiant | système , Lean management , Gestion |
| − | 10 | II.1-D4-2 |  | Formation initiale sous statut d'étudiant | Computer Engineering and |
| − | 8 | II.1-D2-3 | Santé , Qualité | Formation initiale sous statut d'étudiant | , Innovation - conception , R&D - |
| − | 8 | II.1-D2-3 | d'ingénieur Risques - | Formation initiale sous statut d'étudiant | Sécurité - Environnement , Management |
| − | 8 | II.1-D2-3 | Logistique , | Formation initiale sous statut d'étudiant | Recherche clinique , Sanitaire et |
| − | 8 | II.1-D2-3 | Industries des | Formation initiale sous statut d'étudiant | produits de santé |
| − | 10 | II.1-D4-3 |  | Formation initiale sous statut d'étudiant | Systèmes Automatisés , |
| − | 10 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Interface homme marchine |
| − | 10 | II.1-D4-3 | (Mots clés) | Formation initiale sous statut d'étudiant | Cybersécurité , Réalité |
| − | 10 | II.1-D4-3 |  | Formation initiale sous statut d'étudiant | Administration de serveurs |
| − | 9 | II.1-D3-4 |  | Formation initiale sous statut d'étudiant | http://www.certificationprofessionnelle.fr/recherche/rncp/35704 |
| − | 8 | II.1-D2-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/35705/ |
| − | 11 | II.1-D4-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 9 | II.1-D2-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D1-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation continue | 6 ans (Maximale) |
| + | 10 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 10 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 ou B2 |
| + | 11 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 ou B2 |
| + | 9 | II.1-D3-1 |  | Valeur | universitaire d'Angers de l'université d'Angers, spécialité Génie Ingénieur diplômé de l'école polytechnique universitaire d'Angers de l'université d'Angers, spécialité Génie industriel |
| + | 9 | II.1.D3 |  | Valeur | universitaire d'Angers de l'université d'Angers, spécialité Génie Ingénieur diplômé de l'école polytechnique universitaire d'Angers de l'université d'Angers, spécialité Génie industriel |
| + | 8 | II.1-D2-1 |  | Valeur | universitaire d'Angers de l'université d'Angers, spécialité Génie Ingénieur diplômé de l'école polytechnique universitaire d'Angers de l'université d'Angers, spécialité Génie biologique et Santé |
| + | 8 | II.1.D2 |  | Valeur | universitaire d'Angers de l'université d'Angers, spécialité Génie Ingénieur diplômé de l'école polytechnique universitaire d'Angers de l'université d'Angers, spécialité Génie biologique et Santé |
| + | 10 | II.1-D4-1 |  | Valeur | universitaire d'Angers de l'université d'Angers, spécialité Ingénieur diplômé de l'école polytechnique universitaire d'Angers de l'université d'Angers, spécialité Automatique et Informatique |
| + | 10 | II.1.D4 |  | Valeur | universitaire d'Angers de l'université d'Angers, spécialité Ingénieur diplômé de l'école polytechnique universitaire d'Angers de l'université d'Angers, spécialité Automatique et Informatique |
| + | 9 | II.1-D3-2 |  | Valeur | Industrial Engineering |
| + | 8 | II.1-D2-2 |  | Valeur | Biological engineering and health systems |
| + | 9 | II.1-D3-3 |  | Valeur | Qualité , Innovation , Fiablilité , Mécatronique , Sûreté de fonctionnement , Conception , Management de la performance , Ingénierie système , Lean management , Gestion de projet industriel |
| + | 8 | II.1-D2-3 |  | Valeur | Santé , Qualité , Innovation - conception , R&D - production , Risques - Sécurité - Environnement , Management et gestion , Logistique , Recherche clinique , Sanitaire et médico-social , Industries des produits de santé |
| + | 10 | II.1-D4-2 |  | Valeur | Computer Engineering and Control Engineering |
| + | 10 | II.1-D4-3 |  | Valeur | Systèmes Automatisés , Génie Informatique , Robotique , Interface homme marchine , Systèmes cyberphysiques , Cybersécurité , Réalité virtuelle , Supervision , Génie logiciel , Administration de serveurs |
| + | 9 | II.1-D3-4 |  | Valeur | http://www.certificationprofessionnelle.fr/recherche/rncp/35704 |
| + | 8 | II.1-D2-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/35705/ |
| + | 10 | II.1-D4-4 |  | Valeur | http://www.certificationprofessionnelle.fr/recherche/rncp/35702 |

### ANGERS-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 8 | II.1-D3-7-1 |  | Formation continue | (Maximale) |
| − | 8 | II.1.D4 |  | Formation continue | spécialité |
| − | 8 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | et |
| − | 7 | II.1.D3 |  | Formation continue | spécialité Génie |
| − | 8 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur | Formation continue | , |
| − | 7 | II.1-D3-1 | Ingénieur | Formation continue | universitaire |
| − | 7 | II.1-D3-1 | d'Angers de | Formation continue | industriel |
| − | 8 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 8 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 ou B2 |
| − | 8 | II.1.D4 |  | Formation initiale sous statut d'apprenti | de l'université d'Angers, |
| − | 8 | II.1-D4-1 |  | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 8 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | d'Angers, spécialité Automatique |
| − | 8 | II.1-D4-2 |  | Formation initiale sous statut d'apprenti | Control Engineering |
| − | 8 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Génie Informatique , Robotique |
| − | 8 | II.1-D4-3 | (Mots clés) | Formation initiale sous statut d'apprenti | , Systèmes cyberphysiques |
| − | 8 | II.1-D4-4 |  | Formation initiale sous statut d'apprenti | http://www.certificationprofessionnelle.fr/recherche/rncp/35702 |
| − | 9 | II.1-D4-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 ou B2 |
| − | 7 | II.1-D2-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1.D4 |  | Formation initiale sous statut d'étudiant | universitaire d'Angers |
| − | 8 | II.1-D4-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'école |
| − | 8 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | d'Angers de l'université |
| − | 8 | II.1-D4-1 |  | Formation initiale sous statut d'étudiant | Informatique |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'étudiant | d'Angers de l'université d'Angers, |
| − | 8 | II.1-D4-2 |  | Formation initiale sous statut d'étudiant | Computer Engineering and |
| − | 8 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Systèmes Automatisés , |
| − | 8 | II.1-D4-3 | (Mots clés) | Formation initiale sous statut d'étudiant | Interface homme marchine |
| − | 7 | II.1-D3-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'école polytechnique |
| − | 7 | II.1-D3-1 | d'Angers de | Formation initiale sous statut d'étudiant | l'université d'Angers, spécialité Génie |
| − | 7 | II.1-D3-2 |  | Formation initiale sous statut d'étudiant | Engineering |
| − | 6 | II.1-D1-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation continue | 6 ans (Maximale) |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 8 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 ou B2 |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 ou B2 |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 6 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D4-1 |  | Valeur | universitaire d'Angers de l'université d'Angers, spécialité Ingénieur diplômé de l'école polytechnique universitaire d'Angers de l'université d'Angers, spécialité Automatique et Informatique |
| + | 8 | II.1.D4 |  | Valeur | universitaire d'Angers de l'université d'Angers, spécialité Ingénieur diplômé de l'école polytechnique universitaire d'Angers de l'université d'Angers, spécialité Automatique et Informatique |
| + | 7 | II.1-D3-1 |  | Valeur | universitaire d'Angers de l'université d'Angers, spécialité Génie Ingénieur diplômé de l'école polytechnique universitaire d'Angers de l'université d'Angers, spécialité Génie industriel |
| + | 7 | II.1.D3 |  | Valeur | universitaire d'Angers de l'université d'Angers, spécialité Génie Ingénieur diplômé de l'école polytechnique universitaire d'Angers de l'université d'Angers, spécialité Génie industriel |
| + | 8 | II.1-D4-2 |  | Valeur | Computer Engineering and Control Engineering |
| + | 8 | II.1-D4-3 |  | Valeur | Systèmes Automatisés , Génie Informatique , Robotique , Interface homme marchine , Systèmes cyberphysiques |
| + | 8 | II.1-D4-4 |  | Valeur | http://www.certificationprofessionnelle.fr/recherche/rncp/35702 |
| + | 7 | II.1-D3-2 |  | Valeur | Industrial Engineering |

### ANGERS-defi-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 21 | VII.8 |  | Valeur | 1ère année du cycle ingénieur (L3) : |
| − | 21 | VII.8 |  | Valeur | 2ème année du cycle ingénieur (M1) : |
| − | 21 | VII.8 |  | Valeur | 3ème année du cycle ingénieur (M2) : |

### ANNECY-CHAMBERY-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 12 | II.1-D7-8.a | Nom du(des) test(s) Exigence en anglais pour l'obtention | Formation continue | TOEIC/Linguaskill |
| − | 12 | II.1-D7-8.a | du diplôme Niveau requis | Formation continue | B1 (TOEIC>=600 ou |
| − | 12 | II.1-D7-8.a |  | Formation continue | Linguaskill>=145) |
| − | 11 | II.1-D6-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation continue | TOEIC/Linguaskill |
| − | 11 | II.1-D6-8.a | Niveau l'obtention du diplôme | Formation continue | B1 (TOEIC>=600 ou |
| − | 11 | II.1-D6-8.a | requis | Formation continue | Linguaskill>=145) |
| − | 10 | II.1-D5-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation continue | TOEIC/Linguaskill |
| − | 10 | II.1-D5-8.a | Niveau l'obtention du diplôme | Formation continue | B1 (TOEIC>=600 ou |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour l'obtention | Formation continue | TOEIC/Linguaskill |
| − | 7 | II.1-D2-8.a | du diplôme Niveau requis | Formation continue | B1 (TOEIC>=600 ou |
| − | 7 | II.1-D2-8.a |  | Formation continue | Linguaskill >=145) |
| − | 8 | II.1-D3-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation continue | TOEIC/Linguaskill |
| − | 8 | II.1-D3-8.a | Niveau l'obtention du diplôme | Formation continue | B1 (TOEIC>=600 ou |
| − | 8 | II.1-D3-8.a | requis | Formation continue | Linguaskill >=145) |
| − | 10 | II.1-D5-8.b | requis | Formation continue | Linguaskill >=145) |
| − | 10 | II.1-D5-8.b | 2ème langue obligatoire | Formation continue | Oui |
| − | 9 | II.1-D4-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation continue | TOEIC/Linguaskill |
| − | 9 | II.1-D4-8.a | Niveau l'obtention du diplôme | Formation continue | B1 (TOEIC>=600 ou |
| − | 9 | II.1-D4-8.b | requis | Formation continue | Linguaskill>=145) |
| − | 11 | II.1.D7 |  | Formation continue | Chambéry, spécialité |
| − | 7 | II.1.D3 |  | Formation continue | de Chambéry, spécialité |
| − | 8 | II.1-D3-11 | Formation labellisée EUR-ACE® | Formation continue | Oui |
| − | 8 | II.1-D3-11 | 'É | Formation continue | C |
| − | 10 | II.1.D6 |  | Formation continue | Chambéry, spécialité |
| − | 11 | II.1-D7-1 |  | Formation continue | universitaire de |
| − | 11 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | Écologie |
| − | 7 | II.1-D3-1 | Ingénieur Intitulé exact du diplôme d'ingénieur | Formation continue | universitaire de |
| − | 7 | II.1-D3-1 | Savoie | Formation continue | spécialité informatique |
| − | 10 | II.1-D6-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | universitaire de |
| − | 10 | II.1-D6-1 |  | Formation continue | Bâtiment |
| − | 7 | II.1-D3-2 |  | Formation continue | science, Data, Usage |
| − | 11 | II.1-D6-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation initiale sous statut d'apprenti | TOEIC/Linguaskill |
| − | 11 | II.1-D6-8.a | Niveau l'obtention du diplôme | Formation initiale sous statut d'apprenti | B2 (TOEIC>=785 ou |
| − | 11 | II.1-D6-8.a | requis | Formation initiale sous statut d'apprenti | Linguaskill >=160) |
| − | 10 | II.1-D5-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation initiale sous statut d'apprenti | TOEIC/Linguaskill |
| − | 10 | II.1-D5-8.a | Niveau l'obtention du diplôme | Formation initiale sous statut d'apprenti | B2 (TOEIC>=785 ou |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour l'obtention | Formation initiale sous statut d'apprenti | TOEIC/Linguaskill |
| − | 7 | II.1-D2-8.a | du diplôme Niveau requis | Formation initiale sous statut d'apprenti | B2 (TOEIC>=785 ou |
| − | 7 | II.1-D2-8.a |  | Formation initiale sous statut d'apprenti | Linguaskill >=160) |
| − | 10 | II.1-D5-8.b | requis | Formation initiale sous statut d'apprenti | Linguaskill >=160) |
| − | 10 | II.1-D5-8.b | 2ème langue obligatoire | Formation initiale sous statut d'apprenti | Oui |
| − | 11 | II.1.D7 |  | Formation initiale sous statut d'apprenti | Savoie de l'Université de |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'apprenti | universitaire de Savoie de l'Université |
| − | 8 | II.1-D3-11 | Formation labellisée EUR-ACE® | Formation initiale sous statut d'apprenti | Oui |
| − | 8 | II.1-D3-11 | 'É | Formation initiale sous statut d'apprenti | S ' |
| − | 10 | II.1.D6 |  | Formation initiale sous statut d'apprenti | Savoie de l'Université de |
| − | 11 | II.1-D7-1 |  | Formation initiale sous statut d'apprenti | de l'École polytechnique |
| − | 11 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | de Chambéry, spécialité |
| − | 7 | II.1-D3-1 | Ingénieur Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | diplômé de l'Ecole polytechnique |
| − | 7 | II.1-D3-1 | Savoie | Formation initiale sous statut d'apprenti | de l'Université de Chambéry, |
| − | 10 | II.1-D6-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | de l'École polytechnique |
| − | 10 | II.1-D6-1 |  | Formation initiale sous statut d'apprenti | de Chambéry, spécialité |
| − | 7 | II.1-D3-2 |  | Formation initiale sous statut d'apprenti | Master Degree in Computer |
| − | 12 | II.1-D7-8.a | Nom du(des) test(s) Exigence en anglais pour l'obtention | Formation initiale sous statut d'étudiant | TOEIC/Linguaskill |
| − | 12 | II.1-D7-8.a | du diplôme Niveau requis | Formation initiale sous statut d'étudiant | B2 (TOEIC>=785 ou |
| − | 12 | II.1-D7-8.a |  | Formation initiale sous statut d'étudiant | Linguaskill >=160) |
| − | 11 | II.1-D6-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | TOEIC/Linguaskill |
| − | 11 | II.1-D6-8.a | Niveau l'obtention du diplôme | Formation initiale sous statut d'étudiant | B2 (TOEIC>=785 ou |
| − | 11 | II.1-D6-8.a | requis | Formation initiale sous statut d'étudiant | Linguaskill >=160) |
| − | 10 | II.1-D5-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | TOEIC/Linguaskill |
| − | 10 | II.1-D5-8.a | Niveau l'obtention du diplôme | Formation initiale sous statut d'étudiant | B2 (TOEIC>=785 ou |
| − | 8 | II.1-D3-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | TOEIC/Linguaskill |
| − | 8 | II.1-D3-8.a | Niveau l'obtention du diplôme | Formation initiale sous statut d'étudiant | B2 (TOEIC>=785 ou |
| − | 8 | II.1-D3-8.a | requis | Formation initiale sous statut d'étudiant | Linguaskill >=160) |
| − | 10 | II.1-D5-8.b | requis | Formation initiale sous statut d'étudiant | Linguaskill >=160) |
| − | 10 | II.1-D5-8.b | 2ème langue obligatoire | Formation initiale sous statut d'étudiant | Oui |
| − | 9 | II.1-D4-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | TOEIC/Linguaskill |
| − | 9 | II.1-D4-8.a | Niveau l'obtention du diplôme | Formation initiale sous statut d'étudiant | B2 (TOEIC>=785 ou |
| − | 9 | II.1-D4-8.b | requis | Formation initiale sous statut d'étudiant | Linguaskill >=160) |
| − | 9 | II.1-D4-8.b | 2ème langue obligatoire | Formation initiale sous statut d'étudiant | Oui |
| − | 11 | II.1.D7 |  | Formation initiale sous statut d'étudiant | universitaire de |
| − | 8 | II.1-D3-11 | Formation labellisée EUR-ACE® | Formation initiale sous statut d'étudiant | Oui |
| − | 10 | II.1.D6 |  | Formation initiale sous statut d'étudiant | universitaire de |
| − | 11 | II.1-D7-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé |
| − | 11 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Savoie de l'Université |
| − | 11 | II.1-D7-1 |  | Formation initiale sous statut d'étudiant | industrielle |
| − | 11 | II.1-D7-2 |  | Formation initiale sous statut d'étudiant | Industrial Ecology |
| − | 10 | II.1-D6-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé |
| − | 10 | II.1-D6-1 |  | Formation initiale sous statut d'étudiant | Savoie de l'Université |
| − | 3 | I.5 |  | Valeur | créée en 1993 |
| − | 63 | X.2 |  | Les activités de formation professionnelle et d'apprentissage bénéficient de la certification Qualiopi à travers le CFAI Formavenir et l'ITII 2 Savoies | Act (PDCA). |
| − | 63 | X.2 |  | Les activités de formation professionnelle et d'apprentissage bénéficient de la certification Qualiopi à travers le CFAI Formavenir et l'ITII 2 Savoies | Certification ISO 9001:2015 pour le système de management de |
| − | 63 | X.2 |  | Les activités de formation professionnelle et d'apprentissage bénéficient de la certification Qualiopi à travers le CFAI Formavenir et l'ITII 2 Savoies | la qualité (certification obtenue en 2018, élargie en 2021 à |
| − | 63 | X.2 |  | Les activités de formation professionnelle et d'apprentissage bénéficient de la certification Qualiopi à travers le CFAI Formavenir et l'ITII 2 Savoies | l’ensemble des formations d’ingénieur et renouvelée en 2024) |
| − | 63 | X.2 | Des labels et/ou certifications ont-ils été obtenus au niveau de l'école / | Les activités de formation professionnelle et d'apprentissage bénéficient de la certification Qualiopi à travers le CFAI Formavenir et l'ITII 2 Savoies | Labellisation EUR-ACE, label européen attestant de la qualité |
| − | 63 | X.2 | établissement ? | Les activités de formation professionnelle et d'apprentissage bénéficient de la certification Qualiopi à travers le CFAI Formavenir et l'ITII 2 Savoies | des formations d’ingénieur |
| − | 63 | X.2 |  | Les activités de formation professionnelle et d'apprentissage bénéficient de la certification Qualiopi à travers le CFAI Formavenir et l'ITII 2 Savoies | Les activités de formation professionnelle et d'apprentissage |
| − | 63 | X.2 |  | Les activités de formation professionnelle et d'apprentissage bénéficient de la certification Qualiopi à travers le CFAI Formavenir et l'ITII 2 Savoies | bénéficient de la certification Qualiopi à travers le CFAI |
| − | 63 | X.2 |  | Les activités de formation professionnelle et d'apprentissage bénéficient de la certification Qualiopi à travers le CFAI Formavenir et l'ITII 2 Savoies | Formavenir et l'ITII 2 Savoies |
| + | 8 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 11 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 12 | II.1-D7-8.a | Nom du(des) test(s) | Formation continue | TOEIC/Linguaskill |
| + | 12 | II.1-D7-8.a | Niveau requis | Formation continue | B1 (TOEIC>=600 ou Linguaskill>=145) |
| + | 10 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation continue | TOEIC/Linguaskill |
| + | 11 | II.1-D6-8.a | Niveau requis | Formation continue | B1 (TOEIC>=600 ou Linguaskill>=145) |
| + | 9 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | TOEIC/Linguaskill |
| + | 10 | II.1-D5-8.a | Niveau requis | Formation continue | B1 (TOEIC>=600 ou Linguaskill >=145) |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC/Linguaskill |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation continue | B1 (TOEIC>=600 ou Linguaskill >=145) |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC/Linguaskill |
| + | 8 | II.1-D3-8.a | Niveau requis | Formation continue | B1 (TOEIC>=600 ou Linguaskill >=145) |
| + | 10 | II.1-D5-8.b |  | Formation continue | Oui |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | TOEIC/Linguaskill |
| + | 9 | II.1-D4-8.a | Niveau requis | Formation continue | B1 (TOEIC>=600 ou Linguaskill>=145) |
| + | 8 | II.1-D3-11 |  | Formation continue | Oui |
| + | 8 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 3 ans (Restreinte) |
| + | 11 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 5 ans (Maximale) |
| + | 10 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 5 ans (Maximale) |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC/Linguaskill |
| + | 11 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'apprenti | B2 (TOEIC>=785 ou Linguaskill >=160) |
| + | 9 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 3 ans (Restreinte) |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC/Linguaskill |
| + | 10 | II.1-D5-8.a | Niveau requis | Formation initiale sous statut d'apprenti | B2 (TOEIC>=785 ou Linguaskill >=160) |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC/Linguaskill |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | B2 (TOEIC>=785 ou Linguaskill >=160) |
| + | 10 | II.1-D5-8.b |  | Formation initiale sous statut d'apprenti | Oui |
| + | 8 | II.1-D3-11 |  | Formation initiale sous statut d'apprenti | Oui |
| + | 8 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 11 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 12 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC/Linguaskill |
| + | 12 | II.1-D7-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 (TOEIC>=785 ou Linguaskill >=160) |
| + | 10 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC/Linguaskill |
| + | 11 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 (TOEIC>=785 ou Linguaskill >=160) |
| + | 9 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC/Linguaskill |
| + | 10 | II.1-D5-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 (TOEIC>=785 ou Linguaskill >=160) |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC/Linguaskill |
| + | 8 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 (TOEIC>=785 ou Linguaskill >=160) |
| + | 10 | II.1-D5-8.b |  | Formation initiale sous statut d'étudiant | Oui |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC/Linguaskill |
| + | 9 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 (TOEIC>=785 ou Linguaskill >=160) |
| + | 9 | II.1-D4-8.b |  | Formation initiale sous statut d'étudiant | Oui |
| + | 8 | II.1-D3-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 11 | II.1-D7-1 |  | Valeur | universitaire de Savoie de l'Université de Chambéry, spécialité Ingénieur diplômé de l'École polytechnique universitaire de Savoie de l'Université de Chambéry, spécialité Écologie industrielle |
| + | 11 | II.1.D7 |  | Valeur | universitaire de Savoie de l'Université de Chambéry, spécialité Ingénieur diplômé de l'École polytechnique universitaire de Savoie de l'Université de Chambéry, spécialité Écologie industrielle |
| + | 7 | II.1-D3-1 |  | Valeur | universitaire de Savoie de l'Université de Chambéry, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de Savoie de l'Université de Chambéry, spécialité informatique |
| + | 7 | II.1.D3 |  | Valeur | universitaire de Savoie de l'Université de Chambéry, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de Savoie de l'Université de Chambéry, spécialité informatique |
| + | 10 | II.1-D6-1 |  | Valeur | universitaire de Savoie de l'Université de Chambéry, spécialité Ingénieur diplômé de l'École polytechnique universitaire de Savoie de l'Université de Chambéry, spécialité Bâtiment |
| + | 10 | II.1.D6 |  | Valeur | universitaire de Savoie de l'Université de Chambéry, spécialité Ingénieur diplômé de l'École polytechnique universitaire de Savoie de l'Université de Chambéry, spécialité Bâtiment |
| + | 11 | II.1-D7-2 |  | Valeur | Industrial Ecology |
| + | 7 | II.1-D3-2 |  | Valeur | Engineering Master Degree in Computer science, Data, Usage |
| + | 3 | I.5 |  | Valeur | École Supérieure d'Ingénieurs de Chambéry (ESIGEC) créée en 1988 École Supérieure d'Ingénieurs d'Annecy (ESIA) créée en 1993 |
| + | 63 | X.2 |  | Les activités de formation professionnelle et d'apprentissage bénéficient de la certification Qualiopi à travers le CFAI Formavenir et l'ITII 2 Savoies | Certification ISO 9001:2015 pour le système de management de la qualité (certification obtenue en 2018, élargie en 2021 à l’ensemble des formations d’ingénieur et renouvelée en 2024) |
| + | 63 | X.2 | Des labels et/ou certifications ont-ils été obtenus au niveau de l'école / | Les activités de formation professionnelle et d'apprentissage bénéficient de la certification Qualiopi à travers le CFAI Formavenir et l'ITII 2 Savoies | Labellisation EUR-ACE, label européen attestant de la qualité des formations d’ingénieur |
| + | 63 | X.2 | établissement ? | Les activités de formation professionnelle et d'apprentissage bénéficient de la certification Qualiopi à travers le CFAI Formavenir et l'ITII 2 Savoies | Les activités de formation professionnelle et d'apprentissage bénéficient de la certification Qualiopi à travers le CFAI Formavenir et l'ITII 2 Savoies |

### CLERMONT-cti-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 9 | II.1-D4-7-1 |  | Formation continue | (Maximale) |
| − | 9 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | tous |
| − | 9 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation continue | B2 |
| − | 8 | II.1-D3-8.a | Nom du(des) du test(s) | Formation continue | tous |
| − | 7 | II.1-D2-7-1 |  | Formation continue | (Maximale) |
| − | 10 | II.1.D6 |  | Formation continue | Clermont |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | tous |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation continue | B2 |
| − | 10 | II.1-D6-1 | Ingénieur | Formation continue | universitaire de |
| − | 10 | II.1-D6-1 | l'Institut national génie industriel | Formation continue | spécialité |
| − | 9 | II.1.D5 |  | Formation continue | Clermont |
| − | 10 | II.1-D6-3 | d'ingénieur gestion de | Formation continue | , |
| − | 8 | II.1.D4 | polytechnique universitaire | Formation continue | Clermont |
| − | 9 | II.1-D5-1 |  | Formation continue | de |
| − | 9 | II.1-D5-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | spécialité |
| − | 8 | II.1-D4-1 | Ingénieur | Formation continue | universitaire de |
| − | 8 | II.1-D4-1 | l'Institut national | Formation continue | spécialité |
| − | 8 | II.1-D4-1 | génie électrique électrique) | Formation continue | intitulé : génie |
| − | 9 | II.1-D5-3 |  | Formation continue | interfaces |
| − | 7 | II.1.D3 |  | Formation continue | Clermont |
| − | 8 | II.1-D4-3 | d'ingénieur électronique , | Formation continue | embarquée , |
| − | 10 | II.1-D5-8.a | Nom du(des) du test(s) | Formation continue | tous |
| − | 11 | II.1-D6-8.a | Nom du(des) du test(s) | Formation continue | tous |
| − | 6 | II.1-D1-8.a | Nom du(des) du test(s) | Formation continue | tous |
| − | 9 | II.1.D5 |  | Formation initiale sous statut d'apprenti | national polytechnique |
| − | 9 | II.1-D5-1 |  | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 9 | II.1-D5-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Clermont Auvergne, |
| − | 9 | II.1-D5-3 |  | Formation initiale sous statut d'apprenti | nanoscience , physique des |
| − | 9 | II.1-D5-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/42293 |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'apprenti | national polytechnique |
| − | 9 | II.1-D5-5 |  | Formation initiale sous statut d'apprenti | Qualiopi jusqu'en 05/2028 |
| − | 11 | II.1-D6-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 9 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 9 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| − | 8 | II.1-D3-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 10 | II.1.D6 |  | Formation initiale sous statut d'étudiant | de l'Institut national polytechnique |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| − | 10 | II.1-D6-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 10 | II.1-D6-1 | l'Institut national génie industriel | Formation initiale sous statut d'étudiant | polytechnique Clermont Auvergne, |
| − | 10 | II.1-D6-2 |  | Formation initiale sous statut d'étudiant | engineering |
| − | 9 | II.1.D5 |  | Formation initiale sous statut d'étudiant | universitaire de l'Institut |
| − | 10 | II.1-D6-3 | d'ingénieur gestion de | Formation initiale sous statut d'étudiant | production , automatique , electrotechnique |
| − | 10 | II.1-D6-3 | informatique | Formation initiale sous statut d'étudiant | industrielle , maintenance |
| − | 10 | II.1-D6-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/42380 |
| − | 8 | II.1.D4 | polytechnique universitaire | Formation initiale sous statut d'étudiant | de l'Institut national polytechnique |
| − | 8 | II.1.D4 | et systèmes embarqués | Formation initiale sous statut d'étudiant | (ancien intitulé : génie électrique) |
| − | 9 | II.1-D5-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 9 | II.1-D5-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | l'Institut national polytechnique |
| − | 9 | II.1-D5-1 |  | Formation initiale sous statut d'étudiant | génie physique |
| − | 10 | II.1-D6-5 |  | Formation initiale sous statut d'étudiant | jusqu'en 02/2029 |
| − | 9 | II.1-D5-2 |  | Formation initiale sous statut d'étudiant | Physical engineering |
| − | 8 | II.1-D4-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 8 | II.1-D4-1 | l'Institut national | Formation initiale sous statut d'étudiant | polytechnique Clermont Auvergne, |
| − | 8 | II.1-D4-1 | génie électrique électrique) | Formation initiale sous statut d'étudiant | et systèmes embarqués (ancien |
| − | 9 | II.1-D5-3 |  | Formation initiale sous statut d'étudiant | matériaux , énergie , |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'étudiant | universitaire de l'Institut |
| − | 8 | II.1-D4-2 |  | Formation initiale sous statut d'étudiant | engineering and embedded system |
| − | 8 | II.1-D4-3 | d'ingénieur électronique , | Formation initiale sous statut d'étudiant | systèmes numériques , informatique |
| − | 8 | II.1-D4-3 | robotique , | Formation initiale sous statut d'étudiant | véhicules intelligents |
| − | 9 | II.1-D5-5 |  | Formation initiale sous statut d'étudiant | ISO 9001 jusqu'en 02/2029, |
| − | 10 | II.1-D5-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 6 | II.1-D1-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | tous |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation continue | tous |
| + | 9 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | tous |
| + | 9 | II.1-D4-8.a | Niveau requis | Formation continue | B2 |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | tous |
| + | 7 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | tous |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation continue | B2 |
| + | 6 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | tous |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| + | 6 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D6-1 |  | Valeur | universitaire de l'Institut national polytechnique Clermont Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut national polytechnique Clermont Auvergne, spécialité génie industriel |
| + | 10 | II.1.D6 |  | Valeur | universitaire de l'Institut national polytechnique Clermont Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut national polytechnique Clermont Auvergne, spécialité génie industriel |
| + | 10 | II.1-D6-2 |  | Valeur | Industrial engineering |
| + | 9 | II.1-D5-1 |  | Valeur | universitaire de l'Institut national polytechnique Clermont Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut national polytechnique Clermont Auvergne, spécialité génie physique |
| + | 9 | II.1.D5 |  | Valeur | universitaire de l'Institut national polytechnique Clermont Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut national polytechnique Clermont Auvergne, spécialité génie physique |
| + | 10 | II.1-D6-3 |  | Valeur | gestion de production , automatique , electrotechnique , informatique industrielle , maintenance |
| + | 10 | II.1-D6-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/42380 |
| + | 8 | II.1-D4-1 |  | Valeur | universitaire de l'Institut national polytechnique Clermont embarqués (ancien intitulé : génie électrique) Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut national polytechnique Clermont Auvergne, spécialité génie électrique et systèmes embarqués (ancien intitulé : génie électrique) |
| + | 8 | II.1.D4 |  | Valeur | universitaire de l'Institut national polytechnique Clermont embarqués (ancien intitulé : génie électrique) Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut national polytechnique Clermont Auvergne, spécialité génie électrique et systèmes embarqués (ancien intitulé : génie électrique) |
| + | 10 | II.1-D6-5 |  | Valeur | ISO 9001 jusqu'en 02/2029 |
| + | 9 | II.1-D5-2 |  | Valeur | Physical engineering |
| + | 9 | II.1-D5-3 |  | Valeur | matériaux , énergie , nanoscience , physique des interfaces |
| + | 9 | II.1-D5-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/42293 |
| + | 7 | II.1.D3 |  | Valeur | universitaire de l'Institut national polytechnique Clermont |
| + | 8 | II.1-D4-2 |  | Valeur | Electrical engineering and embedded system |
| + | 8 | II.1-D4-3 |  | Valeur | électronique , systèmes numériques , informatique embarquée , robotique , véhicules intelligents |
| + | 9 | II.1-D5-5 |  | Valeur | ISO 9001 jusqu'en 02/2029, Qualiopi jusqu'en 05/2028 |

### CLERMONT-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 9 | II.1-D4-7-1 |  | Formation continue | (Maximale) |
| − | 9 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | tous |
| − | 9 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation continue | B2 |
| − | 8 | II.1-D3-8.a | Nom du(des) du test(s) | Formation continue | tous |
| − | 7 | II.1-D2-7-1 |  | Formation continue | (Maximale) |
| − | 10 | II.1.D6 |  | Formation continue | Clermont |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | tous |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation continue | B2 |
| − | 10 | II.1-D6-1 | Ingénieur | Formation continue | universitaire de |
| − | 10 | II.1-D6-1 | l'Institut national génie industriel | Formation continue | spécialité |
| − | 9 | II.1.D5 |  | Formation continue | Clermont |
| − | 10 | II.1-D6-3 | d'ingénieur gestion de | Formation continue | , |
| − | 8 | II.1.D4 | polytechnique universitaire | Formation continue | Clermont |
| − | 9 | II.1-D5-1 |  | Formation continue | de |
| − | 9 | II.1-D5-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | spécialité |
| − | 8 | II.1-D4-1 | Ingénieur | Formation continue | universitaire de |
| − | 8 | II.1-D4-1 | l'Institut national | Formation continue | spécialité |
| − | 8 | II.1-D4-1 | génie électrique électrique) | Formation continue | intitulé : génie |
| − | 9 | II.1-D5-3 |  | Formation continue | interfaces |
| − | 7 | II.1.D3 |  | Formation continue | Clermont |
| − | 8 | II.1-D4-3 | d'ingénieur électronique , | Formation continue | embarquée , |
| − | 10 | II.1-D5-8.a | Nom du(des) du test(s) | Formation continue | tous |
| − | 11 | II.1-D6-8.a | Nom du(des) du test(s) | Formation continue | tous |
| − | 6 | II.1-D1-8.a | Nom du(des) du test(s) | Formation continue | tous |
| − | 9 | II.1.D5 |  | Formation initiale sous statut d'apprenti | national polytechnique |
| − | 9 | II.1-D5-1 |  | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 9 | II.1-D5-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Clermont Auvergne, |
| − | 9 | II.1-D5-3 |  | Formation initiale sous statut d'apprenti | nanoscience , physique des |
| − | 9 | II.1-D5-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/42293 |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'apprenti | national polytechnique |
| − | 9 | II.1-D5-5 |  | Formation initiale sous statut d'apprenti | Qualiopi jusqu'en 05/2028 |
| − | 11 | II.1-D6-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 9 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 9 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| − | 8 | II.1-D3-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 10 | II.1.D6 |  | Formation initiale sous statut d'étudiant | de l'Institut national polytechnique |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| − | 10 | II.1-D6-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 10 | II.1-D6-1 | l'Institut national génie industriel | Formation initiale sous statut d'étudiant | polytechnique Clermont Auvergne, |
| − | 10 | II.1-D6-2 |  | Formation initiale sous statut d'étudiant | engineering |
| − | 9 | II.1.D5 |  | Formation initiale sous statut d'étudiant | universitaire de l'Institut |
| − | 10 | II.1-D6-3 | d'ingénieur gestion de | Formation initiale sous statut d'étudiant | production , automatique , electrotechnique |
| − | 10 | II.1-D6-3 | informatique | Formation initiale sous statut d'étudiant | industrielle , maintenance |
| − | 10 | II.1-D6-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/42380 |
| − | 8 | II.1.D4 | polytechnique universitaire | Formation initiale sous statut d'étudiant | de l'Institut national polytechnique |
| − | 8 | II.1.D4 | et systèmes embarqués | Formation initiale sous statut d'étudiant | (ancien intitulé : génie électrique) |
| − | 9 | II.1-D5-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 9 | II.1-D5-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | l'Institut national polytechnique |
| − | 9 | II.1-D5-1 |  | Formation initiale sous statut d'étudiant | génie physique |
| − | 10 | II.1-D6-5 |  | Formation initiale sous statut d'étudiant | jusqu'en 02/2029 |
| − | 9 | II.1-D5-2 |  | Formation initiale sous statut d'étudiant | Physical engineering |
| − | 8 | II.1-D4-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 8 | II.1-D4-1 | l'Institut national | Formation initiale sous statut d'étudiant | polytechnique Clermont Auvergne, |
| − | 8 | II.1-D4-1 | génie électrique électrique) | Formation initiale sous statut d'étudiant | et systèmes embarqués (ancien |
| − | 9 | II.1-D5-3 |  | Formation initiale sous statut d'étudiant | matériaux , énergie , |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'étudiant | universitaire de l'Institut |
| − | 8 | II.1-D4-2 |  | Formation initiale sous statut d'étudiant | engineering and embedded system |
| − | 8 | II.1-D4-3 | d'ingénieur électronique , | Formation initiale sous statut d'étudiant | systèmes numériques , informatique |
| − | 8 | II.1-D4-3 | robotique , | Formation initiale sous statut d'étudiant | véhicules intelligents |
| − | 9 | II.1-D5-5 |  | Formation initiale sous statut d'étudiant | ISO 9001 jusqu'en 02/2029, |
| − | 10 | II.1-D5-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 6 | II.1-D1-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | tous |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation continue | tous |
| + | 9 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | tous |
| + | 9 | II.1-D4-8.a | Niveau requis | Formation continue | B2 |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | tous |
| + | 7 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | tous |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation continue | B2 |
| + | 6 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | tous |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| + | 6 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D6-1 |  | Valeur | universitaire de l'Institut national polytechnique Clermont Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut national polytechnique Clermont Auvergne, spécialité génie industriel |
| + | 10 | II.1.D6 |  | Valeur | universitaire de l'Institut national polytechnique Clermont Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut national polytechnique Clermont Auvergne, spécialité génie industriel |
| + | 10 | II.1-D6-2 |  | Valeur | Industrial engineering |
| + | 9 | II.1-D5-1 |  | Valeur | universitaire de l'Institut national polytechnique Clermont Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut national polytechnique Clermont Auvergne, spécialité génie physique |
| + | 9 | II.1.D5 |  | Valeur | universitaire de l'Institut national polytechnique Clermont Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut national polytechnique Clermont Auvergne, spécialité génie physique |
| + | 10 | II.1-D6-3 |  | Valeur | gestion de production , automatique , electrotechnique , informatique industrielle , maintenance |
| + | 10 | II.1-D6-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/42380 |
| + | 8 | II.1-D4-1 |  | Valeur | universitaire de l'Institut national polytechnique Clermont embarqués (ancien intitulé : génie électrique) Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut national polytechnique Clermont Auvergne, spécialité génie électrique et systèmes embarqués (ancien intitulé : génie électrique) |
| + | 8 | II.1.D4 |  | Valeur | universitaire de l'Institut national polytechnique Clermont embarqués (ancien intitulé : génie électrique) Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut national polytechnique Clermont Auvergne, spécialité génie électrique et systèmes embarqués (ancien intitulé : génie électrique) |
| + | 10 | II.1-D6-5 |  | Valeur | ISO 9001 jusqu'en 02/2029 |
| + | 9 | II.1-D5-2 |  | Valeur | Physical engineering |
| + | 9 | II.1-D5-3 |  | Valeur | matériaux , énergie , nanoscience , physique des interfaces |
| + | 9 | II.1-D5-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/42293 |
| + | 7 | II.1.D3 |  | Valeur | universitaire de l'Institut national polytechnique Clermont |
| + | 8 | II.1-D4-2 |  | Valeur | Electrical engineering and embedded system |
| + | 8 | II.1-D4-3 |  | Valeur | électronique , systèmes numériques , informatique embarquée , robotique , véhicules intelligents |
| + | 9 | II.1-D5-5 |  | Valeur | ISO 9001 jusqu'en 02/2029, Qualiopi jusqu'en 05/2028 |

### CLERMONT-defi-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 20 | VII.8 |  | Valeur | 1ère année du cycle ingénieur (L3) : |
| − | 20 | VII.8 |  | Valeur | 2ème année du cycle ingénieur (M1) : |
| − | 20 | VII.8 |  | Valeur | 3ème année du cycle ingénieur (M2) : |

### DIJON-cti-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 10 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 10 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation continue | 785 |
| − | 11 | II.1-D5-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 11 | II.1-D5-8.a | l'obtention du diplôme Niveau requis | Formation continue | 785 |
| − | 9 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 9 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation continue | 785 |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation continue | 785 |
| − | 10 | II.1.D5 |  | Formation continue | Bourgogne |
| − | 9 | II.1.D4 |  | Formation continue | Bourgogne |
| − | 7 | II.1.D2 |  | Formation continue | Bourgogne |
| − | 10 | II.1-D4-7-1 |  | Formation continue | (Restreinte) |
| − | 11 | II.1-D5-7-1 |  | Formation continue | (Restreinte) |
| − | 9 | II.1-D3-7-1 |  | Formation continue | (Restreinte) |
| − | 7 | II.1-D1-7-1 |  | Formation continue | (Maximale) |
| − | 10 | II.1-D5-1 |  | Formation continue | de |
| − | 10 | II.1-D5-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | spécialité |
| − | 9 | II.1-D4-1 |  | Formation continue | de |
| − | 9 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | électronique et |
| − | 7 | II.1-D2-1 |  | Formation continue | de |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | spécialité |
| − | 10 | II.1-D5-3 | Caractéristiques du diplôme d'ingénieur | Formation continue | Intelligence |
| − | 9 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur | Formation continue | pour |
| − | 9 | II.1-D4-3 | (Mots clés) | Formation continue | matérielles |
| − | 7 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur | Formation continue | et qualité des |
| − | 7 | II.1-D2-3 | (Mots clés) | Formation continue | Big data |
| − | 10 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 10 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 11 | II.1-D5-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 11 | II.1-D5-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 9 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 9 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 10 | II.1.D5 |  | Formation initiale sous statut d'apprenti | de l'Université de |
| − | 9 | II.1.D4 |  | Formation initiale sous statut d'apprenti | de l'Université de |
| − | 7 | II.1.D2 |  | Formation initiale sous statut d'apprenti | de l'Université de |
| − | 10 | II.1-D5-1 |  | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 10 | II.1-D5-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | de Bourgogne Europe, |
| − | 9 | II.1-D4-1 |  | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 9 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | de Bourgogne Europe, |
| − | 7 | II.1-D2-1 |  | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | de Bourgogne Europe, |
| − | 10 | II.1-D5-2 |  | Formation initiale sous statut d'apprenti | in Robotics |
| − | 7 | II.1-D2-2 |  | Formation initiale sous statut d'apprenti | in Computer and Electronics |
| − | 10 | II.1-D5-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Instrumentation , Capteurs , |
| − | 9 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Objets intelligents , Programmation |
| − | 9 | II.1-D4-3 | (Mots clés) | Formation initiale sous statut d'apprenti | logicielles , Implantations |
| − | 7 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | embarqués , Sécurité |
| − | 7 | II.1-D2-3 | (Mots clés) | Formation initiale sous statut d'apprenti | , ntelligence Artificielle , |
| − | 10 | II.1-D5-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/37944/ |
| − | 9 | II.1-D4-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/37870/ |
| − | 7 | II.1-D2-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/4152/ |
| − | 10 | II.1-D5-5 |  | Formation initiale sous statut d'apprenti | Certification FANUC |
| − | 7 | II.1-D2-5 | Accréditations ou labels de qualité | Formation initiale sous statut d'apprenti | CISCO) |
| − | 7 | II.1-D2-5 | obtenus et date de fin (autres | Formation initiale sous statut d'apprenti | (CISCO) |
| − | 10 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 10 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 11 | II.1-D5-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 11 | II.1-D5-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 9 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 9 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 10 | II.1.D5 |  | Formation initiale sous statut d'étudiant | universitaire de Bourgogne |
| − | 9 | II.1.D4 |  | Formation initiale sous statut d'étudiant | universitaire de Bourgogne |
| − | 7 | II.1.D2 |  | Formation initiale sous statut d'étudiant | universitaire de Bourgogne |
| − | 10 | II.1-D5-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'École |
| − | 10 | II.1-D5-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Bourgogne de l'Université |
| − | 10 | II.1-D5-1 |  | Formation initiale sous statut d'étudiant | Robotique |
| − | 9 | II.1-D4-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'École |
| − | 9 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Bourgogne de l'Université |
| − | 9 | II.1-D4-1 |  | Formation initiale sous statut d'étudiant | systèmes numériques |
| − | 7 | II.1-D2-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'École |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Bourgogne de l'Université |
| − | 7 | II.1-D2-1 |  | Formation initiale sous statut d'étudiant | informatique et électronique |
| − | 10 | II.1-D5-2 |  | Formation initiale sous statut d'étudiant | Engineering Master Degree |
| − | 7 | II.1-D2-2 |  | Formation initiale sous statut d'étudiant | Engineering Master degree |
| − | 10 | II.1-D5-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Robotique , Cobotique , |
| − | 10 | II.1-D5-3 | (Mots clés) | Formation initiale sous statut d'étudiant | artifielle |
| − | 9 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Systèmes embarqués , |
| − | 9 | II.1-D4-3 | (Mots clés) | Formation initiale sous statut d'étudiant | l'embarqué , Implantations |
| − | 7 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Systèmes et programmations |
| − | 7 | II.1-D2-3 | (Mots clés) | Formation initiale sous statut d'étudiant | réseaux , Objets connectés |
| − | 10 | II.1-D5-5 |  | Formation initiale sous statut d'étudiant | Certification STAUBLI et |
| − | 9 | II.1-D4-5 |  | Formation initiale sous statut d'étudiant | Certification Radio Amateur |
| − | 7 | II.1-D2-5 | Accréditations ou labels de qualité | Formation initiale sous statut d'étudiant | Certification CISCO (Académie |
| − | 7 | II.1-D2-5 | obtenus et date de fin (autres | Formation initiale sous statut d'étudiant | Certification CyberOps |
| − | 7 | II.1-D2-5 | qu'accréditation CTI, label Eur-Ace et labels Développement Durable) | Formation initiale sous statut d'étudiant | Certification Radio Amateur |
| − | 8 | II.1-D2-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 8 | II.1-D2-8.b |  | Valeur | Oui |
| − | 8 | II.1-D2-9 |  | Valeur | effectuant une césure, quelle |
| − | 8 | II.1-D2-10.a |  | Valeur | 628 |
| − | 8 | II.1-D2-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 8 | II.1-D2-11 |  | Valeur | Non |
| − | 8 | II.1-D2-7-1 |  | Valeur | 2022 |
| − | 8 | II.1-D2-8.a |  | Valeur | TOEIC 785 |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 10 | II.1-D4-8.a | Niveau requis | Formation continue | 785 |
| + | 11 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 11 | II.1-D5-8.a | Niveau requis | Formation continue | 785 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation continue | 785 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation continue | 785 |
| + | 10 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation continue | 3 ans (Restreinte) |
| + | 11 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation continue | 3 ans (Restreinte) |
| + | 9 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation continue | 3 ans (Restreinte) |
| + | 7 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 10 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 11 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 11 | II.1-D5-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 11 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 11 | II.1-D5-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 8 | II.1-D2-8.b |  | Formation initiale sous statut d'étudiant | Oui |
| + | 8 | II.1-D2-10.a |  | Formation initiale sous statut d'étudiant | 628 |
| + | 8 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 7 ans (Maximale) |
| + | 8 | II.1-D2-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2022 |
| + | 8 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Dijon |
| + | 8 | II.1-D2-11 |  | Formation initiale sous statut d'étudiant | Non |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D2-1 |  | Valeur | universitaire de Bourgogne de l'Université de Bourgogne Ingénieur diplômé de l'École polytechnique universitaire de Bourgogne de l'Université de Bourgogne Europe, spécialité informatique et électronique |
| + | 9 | II.1-D4-1 |  | Valeur | universitaire de Bourgogne de l'Université de Bourgogne Ingénieur diplômé de l'École polytechnique universitaire de Bourgogne de l'Université de Bourgogne Europe, électronique et systèmes numériques |
| + | 10 | II.1-D5-1 |  | Valeur | universitaire de Bourgogne de l'Université de Bourgogne Ingénieur diplômé de l'École polytechnique universitaire de Bourgogne de l'Université de Bourgogne Europe, spécialité Robotique |
| + | 7 | II.1.D2 |  | Valeur | universitaire de Bourgogne de l'Université de Bourgogne Ingénieur diplômé de l'École polytechnique universitaire de Bourgogne de l'Université de Bourgogne Europe, spécialité informatique et électronique |
| + | 9 | II.1.D4 |  | Valeur | universitaire de Bourgogne de l'Université de Bourgogne Ingénieur diplômé de l'École polytechnique universitaire de Bourgogne de l'Université de Bourgogne Europe, électronique et systèmes numériques |
| + | 10 | II.1.D5 |  | Valeur | universitaire de Bourgogne de l'Université de Bourgogne Ingénieur diplômé de l'École polytechnique universitaire de Bourgogne de l'Université de Bourgogne Europe, spécialité Robotique |
| + | 7 | II.1-D2-2 |  | Valeur | Engineering Master degree in Computer and Electronics |
| + | 10 | II.1-D5-2 |  | Valeur | Engineering Master Degree in Robotics |
| + | 7 | II.1-D2-3 |  | Valeur | Systèmes et programmations embarqués , Sécurité et qualité des réseaux , Objets connectés , ntelligence Artificielle , Big data |
| + | 9 | II.1-D4-3 |  | Valeur | Systèmes embarqués , Objets intelligents , Programmation pour l'embarqué , Implantations logicielles , Implantations matérielles |
| + | 10 | II.1-D5-3 |  | Valeur | Robotique , Cobotique , Instrumentation , Capteurs , Intelligence artifielle |
| + | 7 | II.1-D2-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/4152/ |
| + | 9 | II.1-D4-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37870/ |
| + | 10 | II.1-D5-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37944/ |
| + | 7 | II.1-D2-5 |  | Valeur | Certification CISCO (Académie CISCO) Certification CyberOps (CISCO) Certification Radio Amateur |
| + | 9 | II.1-D4-5 |  | Valeur | Certification Radio Amateur |
| + | 10 | II.1-D5-5 |  | Valeur | Certification STAUBLI et Certification FANUC |
| + | 8 | II.1-D2-6 | 1 | Voie | Formation initiale sous statut d'étudiant |

### DIJON-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 10 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 10 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation continue | 785 |
| − | 11 | II.1-D5-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 11 | II.1-D5-8.a | l'obtention du diplôme Niveau requis | Formation continue | 785 |
| − | 9 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 9 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation continue | 785 |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation continue | 785 |
| − | 10 | II.1.D5 |  | Formation continue | Europe, |
| − | 9 | II.1.D4 |  | Formation continue | Europe, |
| − | 7 | II.1.D2 |  | Formation continue | Europe, |
| − | 10 | II.1-D4-7-1 |  | Formation continue | (Restreinte) |
| − | 11 | II.1-D5-7-1 |  | Formation continue | (Restreinte) |
| − | 9 | II.1-D3-7-1 |  | Formation continue | (Restreinte) |
| − | 7 | II.1-D1-7-1 |  | Formation continue | (Maximale) |
| − | 10 | II.1-D5-1 |  | Formation continue | de |
| − | 9 | II.1-D4-1 |  | Formation continue | de |
| − | 9 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | électronique et |
| − | 7 | II.1-D2-1 |  | Formation continue | de |
| − | 10 | II.1-D5-3 | Caractéristiques du diplôme d'ingénieur | Formation continue | Intelligence |
| − | 9 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur | Formation continue | pour |
| − | 9 | II.1-D4-3 | (Mots clés) | Formation continue | matérielles |
| − | 7 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur | Formation continue | et qualité des |
| − | 7 | II.1-D2-3 | (Mots clés) | Formation continue | Big data |
| − | 10 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 10 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 11 | II.1-D5-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 11 | II.1-D5-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 9 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 9 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 10 | II.1.D5 |  | Formation initiale sous statut d'apprenti | de l'Université Bourgogne |
| − | 9 | II.1.D4 |  | Formation initiale sous statut d'apprenti | de l'Université Bourgogne |
| − | 7 | II.1.D2 |  | Formation initiale sous statut d'apprenti | de l'Université Bourgogne |
| − | 10 | II.1-D5-1 |  | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 10 | II.1-D5-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Bourgogne Europe, spécialité |
| − | 9 | II.1-D4-1 |  | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 9 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Bourgogne Europe, |
| − | 7 | II.1-D2-1 |  | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Bourgogne Europe, spécialité |
| − | 10 | II.1-D5-2 |  | Formation initiale sous statut d'apprenti | in Robotics |
| − | 7 | II.1-D2-2 |  | Formation initiale sous statut d'apprenti | in Computer and Electronics |
| − | 10 | II.1-D5-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Instrumentation , Capteurs , |
| − | 9 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Objets intelligents , Programmation |
| − | 9 | II.1-D4-3 | (Mots clés) | Formation initiale sous statut d'apprenti | logicielles , Implantations |
| − | 7 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | embarqués , Sécurité |
| − | 7 | II.1-D2-3 | (Mots clés) | Formation initiale sous statut d'apprenti | , ntelligence Artificielle , |
| − | 10 | II.1-D5-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/37944/ |
| − | 9 | II.1-D4-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/37870/ |
| − | 7 | II.1-D2-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/4152/ |
| − | 10 | II.1-D5-5 |  | Formation initiale sous statut d'apprenti | Certification FANUC |
| − | 7 | II.1-D2-5 | Accréditations ou labels de qualité | Formation initiale sous statut d'apprenti | CISCO) |
| − | 7 | II.1-D2-5 | obtenus et date de fin (autres | Formation initiale sous statut d'apprenti | (CISCO) |
| − | 10 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 10 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 11 | II.1-D5-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 11 | II.1-D5-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 9 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 9 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 10 | II.1.D5 |  | Formation initiale sous statut d'étudiant | universitaire de Bourgogne |
| − | 9 | II.1.D4 |  | Formation initiale sous statut d'étudiant | universitaire de Bourgogne |
| − | 7 | II.1.D2 |  | Formation initiale sous statut d'étudiant | universitaire de Bourgogne |
| − | 10 | II.1-D5-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'École |
| − | 10 | II.1-D5-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Bourgogne de l'Université |
| − | 10 | II.1-D5-1 |  | Formation initiale sous statut d'étudiant | Robotique |
| − | 9 | II.1-D4-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'École |
| − | 9 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Bourgogne de l'Université |
| − | 9 | II.1-D4-1 |  | Formation initiale sous statut d'étudiant | systèmes numériques |
| − | 7 | II.1-D2-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'École |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Bourgogne de l'Université |
| − | 7 | II.1-D2-1 |  | Formation initiale sous statut d'étudiant | informatique et électronique |
| − | 10 | II.1-D5-2 |  | Formation initiale sous statut d'étudiant | Engineering Master Degree |
| − | 7 | II.1-D2-2 |  | Formation initiale sous statut d'étudiant | Engineering Master degree |
| − | 10 | II.1-D5-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Robotique , Cobotique , |
| − | 10 | II.1-D5-3 | (Mots clés) | Formation initiale sous statut d'étudiant | artifielle |
| − | 9 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Systèmes embarqués , |
| − | 9 | II.1-D4-3 | (Mots clés) | Formation initiale sous statut d'étudiant | l'embarqué , Implantations |
| − | 7 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Systèmes et programmations |
| − | 7 | II.1-D2-3 | (Mots clés) | Formation initiale sous statut d'étudiant | réseaux , Objets connectés |
| − | 10 | II.1-D5-5 |  | Formation initiale sous statut d'étudiant | Certification STAUBLI et |
| − | 9 | II.1-D4-5 |  | Formation initiale sous statut d'étudiant | Certification Radio Amateur |
| − | 7 | II.1-D2-5 | Accréditations ou labels de qualité | Formation initiale sous statut d'étudiant | Certification CISCO (Académie |
| − | 7 | II.1-D2-5 | obtenus et date de fin (autres | Formation initiale sous statut d'étudiant | Certification CyberOps |
| − | 7 | II.1-D2-5 | qu'accréditation CTI, label Eur-Ace et labels Développement Durable) | Formation initiale sous statut d'étudiant | Certification Radio Amateur |
| − | 8 | II.1-D2-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 8 | II.1-D2-8.b |  | Valeur | Oui |
| − | 8 | II.1-D2-9 |  | Valeur | effectuant une césure, quelle |
| − | 8 | II.1-D2-10.a |  | Valeur | 628 |
| − | 8 | II.1-D2-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 8 | II.1-D2-11 |  | Valeur | Non |
| − | 8 | II.1-D2-7-1 |  | Valeur | 2022 |
| − | 8 | II.1-D2-8.a |  | Valeur | TOEIC 785 |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 10 | II.1-D4-8.a | Niveau requis | Formation continue | 785 |
| + | 11 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 11 | II.1-D5-8.a | Niveau requis | Formation continue | 785 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation continue | 785 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation continue | 785 |
| + | 10 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation continue | 3 ans (Restreinte) |
| + | 11 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation continue | 3 ans (Restreinte) |
| + | 9 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation continue | 3 ans (Restreinte) |
| + | 7 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 10 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 11 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 11 | II.1-D5-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 11 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 11 | II.1-D5-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 8 | II.1-D2-8.b |  | Formation initiale sous statut d'étudiant | Oui |
| + | 8 | II.1-D2-10.a |  | Formation initiale sous statut d'étudiant | 628 |
| + | 8 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 7 ans (Maximale) |
| + | 8 | II.1-D2-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2022 |
| + | 8 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Dijon |
| + | 8 | II.1-D2-11 |  | Formation initiale sous statut d'étudiant | Non |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D2-1 |  | Valeur | universitaire de Bourgogne de l'Université Bourgogne Europe, Ingénieur diplômé de l'École polytechnique universitaire de Bourgogne de l'Université Bourgogne Europe, spécialité informatique et électronique |
| + | 9 | II.1-D4-1 |  | Valeur | universitaire de Bourgogne de l'Université Bourgogne Europe, Ingénieur diplômé de l'École polytechnique universitaire de Bourgogne de l'Université Bourgogne Europe, électronique et systèmes numériques |
| + | 10 | II.1-D5-1 |  | Valeur | universitaire de Bourgogne de l'Université Bourgogne Europe, Ingénieur diplômé de l'École polytechnique universitaire de Bourgogne de l'Université Bourgogne Europe, spécialité Robotique |
| + | 7 | II.1.D2 |  | Valeur | universitaire de Bourgogne de l'Université Bourgogne Europe, Ingénieur diplômé de l'École polytechnique universitaire de Bourgogne de l'Université Bourgogne Europe, spécialité informatique et électronique |
| + | 9 | II.1.D4 |  | Valeur | universitaire de Bourgogne de l'Université Bourgogne Europe, Ingénieur diplômé de l'École polytechnique universitaire de Bourgogne de l'Université Bourgogne Europe, électronique et systèmes numériques |
| + | 10 | II.1.D5 |  | Valeur | universitaire de Bourgogne de l'Université Bourgogne Europe, Ingénieur diplômé de l'École polytechnique universitaire de Bourgogne de l'Université Bourgogne Europe, spécialité Robotique |
| + | 7 | II.1-D2-2 |  | Valeur | Engineering Master degree in Computer and Electronics |
| + | 10 | II.1-D5-2 |  | Valeur | Engineering Master Degree in Robotics |
| + | 7 | II.1-D2-3 |  | Valeur | Systèmes et programmations embarqués , Sécurité et qualité des réseaux , Objets connectés , ntelligence Artificielle , Big data |
| + | 9 | II.1-D4-3 |  | Valeur | Systèmes embarqués , Objets intelligents , Programmation pour l'embarqué , Implantations logicielles , Implantations matérielles |
| + | 10 | II.1-D5-3 |  | Valeur | Robotique , Cobotique , Instrumentation , Capteurs , Intelligence artifielle |
| + | 7 | II.1-D2-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/4152/ |
| + | 9 | II.1-D4-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37870/ |
| + | 10 | II.1-D5-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37944/ |
| + | 7 | II.1-D2-5 |  | Valeur | Certification CISCO (Académie CISCO) Certification CyberOps (CISCO) Certification Radio Amateur |
| + | 9 | II.1-D4-5 |  | Valeur | Certification Radio Amateur |
| + | 10 | II.1-D5-5 |  | Valeur | Certification STAUBLI et Certification FANUC |
| + | 8 | II.1-D2-6 | 1 | Voie | Formation initiale sous statut d'étudiant |

### DIJON-defi-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 20 | VII.8 |  | Valeur | 1ère année du cycle ingénieur (L3) : |
| − | 20 | VII.8 |  | Valeur | 2ème année du cycle ingénieur (M1) : |
| − | 20 | VII.8 |  | Valeur | 3ème année du cycle ingénieur (M2) : |

### ENSIBS-cti-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 9 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 9 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation continue | 550 |
| − | 12 | II.1-D5-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 12 | II.1-D5-8.a | l'obtention du diplôme Niveau requis | Formation continue | 550 |
| − | 8 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 8 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation continue | 550 |
| − | 10 | II.1.D4 |  | Formation continue | de |
| − | 9 | II.1.D3 |  | Formation continue | de |
| − | 12 | II.1.D6 | Ingénieur diplômé de l'Ecole nationale | Formation continue | de |
| − | 8 | II.1.D2 |  | Formation continue | de |
| − | 9 | II.1-D2-7-1 |  | Formation continue | (Maximale) |
| − | 12 | II.1-D5-7-1 |  | Formation continue | (Maximale) |
| − | 8 | II.1-D1-7-1 |  | Formation continue | (Maximale) |
| − | 10 | II.1-D4-1 | Ingénieur | Formation continue | d'ingénieurs |
| − | 10 | II.1-D4-1 | de Bretagne-Sud | Formation continue | spécialité |
| − | 9 | II.1-D3-1 |  | Formation continue | d’ingénieurs |
| − | 9 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | spécialité |
| − | 12 | II.1-D6-1 |  | Formation continue | d'ingénieurs |
| − | 12 | II.1-D6-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | spécialité |
| − | 8 | II.1-D2-1 |  | Formation continue | d’ingénieurs |
| − | 8 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | spécialité |
| − | 10 | II.1-D4-2 | Master of | Formation continue | Electrical |
| − | 10 | II.1-D4-2 | Engineering | Formation continue | of Engineering of |
| − | 10 | II.1-D4-2 | Southern | Formation continue | Brittany |
| − | 9 | II.1-D3-2 |  | Formation continue | from the |
| − | 9 | II.1-D3-2 | Intitulé de ce diplôme en anglais | Formation continue | Brittany at |
| − | 8 | II.1-D2-2 |  | Formation continue | the National |
| − | 8 | II.1-D2-2 | Intitulé de ce diplôme en anglais | Formation continue | at the |
| − | 12 | II.1-D6-2 |  | Formation continue | Security |
| − | 12 | II.1-D6-2 | Intitulé de ce diplôme en anglais | Formation continue | of |
| − | 12 | II.1-D6-2 |  | Formation continue | Southern |
| − | 10 | II.1-D4-3 | Énergies , | Formation continue | Électrotechnique |
| − | 10 | II.1-D4-3 | d'ingénieur , Procédés , | Formation continue | risques , Chaîne |
| − | 10 | II.1-D4-3 | de valeur de | Formation continue | stockage de |
| − | 9 | II.1-D3-3 | Caractéristiques du diplôme d'ingénieur | Formation continue | travaux |
| − | 8 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur | Formation continue | Commande |
| − | 8 | II.1-D2-3 | (Mots clés) | Formation continue | rapide , |
| − | 12 | II.1-D6-3 |  | Formation continue | , |
| − | 12 | II.1-D6-3 | Caractéristiques du diplôme d'ingénieur | Formation continue | Opérateurs |
| − | 12 | II.1-D6-3 | (Mots clés) | Formation continue | de risque , |
| − | 10 | II.1-D3-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 13 | II.1-D6-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 9 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 9 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 12 | II.1-D5-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 12 | II.1-D5-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 8 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 8 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 10 | II.1.D4 |  | Formation initiale sous statut d'apprenti | d'ingénieurs de Bretagne-Sud de l'université |
| − | 9 | II.1.D3 |  | Formation initiale sous statut d'apprenti | Bretagne-Sud de l’Université |
| − | 12 | II.1.D6 | Ingénieur diplômé de l'Ecole nationale | Formation initiale sous statut d'apprenti | Bretagne Sud de l'Université |
| − | 8 | II.1.D2 |  | Formation initiale sous statut d'apprenti | Bretagne Sud de l’Université |
| − | 10 | II.1-D4-1 | Ingénieur | Formation initiale sous statut d'apprenti | diplômé de l'Ecole nationale supérieure |
| − | 10 | II.1-D4-1 | de Bretagne-Sud | Formation initiale sous statut d'apprenti | de l'université de Bretagne-Sud, |
| − | 10 | II.1-D4-1 | Génie énergétique | Formation initiale sous statut d'apprenti | et Génie électrique |
| − | 9 | II.1-D3-1 |  | Formation initiale sous statut d'apprenti | nationale supérieure |
| − | 9 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | de Bretagne-Sud, |
| − | 12 | II.1-D6-1 |  | Formation initiale sous statut d'apprenti | nationale supérieure |
| − | 12 | II.1-D6-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | de Bretagne-Sud, |
| − | 12 | II.1-D6-1 |  | Formation initiale sous statut d'apprenti | d'information |
| − | 8 | II.1-D2-1 |  | Formation initiale sous statut d'apprenti | nationale supérieure |
| − | 8 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | de Bretagne-Sud, |
| − | 10 | II.1-D4-2 | Master of | Formation initiale sous statut d'apprenti | Engineering degree in Energetics and |
| − | 10 | II.1-D4-2 | Engineering | Formation initiale sous statut d'apprenti | from the National Graduate School |
| − | 10 | II.1-D4-2 | Southern | Formation initiale sous statut d'apprenti | Brittany at the University of Southern |
| − | 9 | II.1-D3-2 |  | Formation initiale sous statut d'apprenti | in Civil Engineering |
| − | 9 | II.1-D3-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'apprenti | of Engineering of Southern |
| − | 9 | II.1-D3-2 |  | Formation initiale sous statut d'apprenti | Brittany |
| − | 8 | II.1-D2-2 |  | Formation initiale sous statut d'apprenti | in Mechatronics from |
| − | 8 | II.1-D2-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'apprenti | of Southern Brittany |
| − | 8 | II.1-D2-2 |  | Formation initiale sous statut d'apprenti | Brittany |
| − | 12 | II.1-D6-2 |  | Formation initiale sous statut d'apprenti | in Information Systems |
| − | 12 | II.1-D6-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'apprenti | National Graduate School |
| − | 12 | II.1-D6-2 |  | Formation initiale sous statut d'apprenti | Brittany at the University of |
| − | 10 | II.1-D4-3 | Énergies , | Formation initiale sous statut d'apprenti | Hydrogène , Énergies renouvelables , |
| − | 10 | II.1-D4-3 | d'ingénieur , Procédés , | Formation initiale sous statut d'apprenti | Marchés de l'énergie , Gestion des |
| − | 10 | II.1-D4-3 | de valeur de | Formation initiale sous statut d'apprenti | l'énergie , Production, distribution et |
| − | 10 | II.1-D4-3 | l'énergie , | Formation initiale sous statut d'apprenti | Impacts environnementaux |
| − | 9 | II.1-D3-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | alternance , BIM , bâtiment , |
| − | 9 | II.1-D3-3 | (Mots clés) | Formation initiale sous statut d'apprenti | , gestion de bâti |
| − | 8 | II.1-D2-3 |  | Formation initiale sous statut d'apprenti | de systèmes complexes , |
| − | 8 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Électronique embarquée , |
| − | 8 | II.1-D2-3 | (Mots clés) | Formation initiale sous statut d'apprenti | IA embarquée , Prototypage |
| − | 8 | II.1-D2-3 |  | Formation initiale sous statut d'apprenti | Innovation |
| − | 12 | II.1-D6-3 |  | Formation initiale sous statut d'apprenti | des systèmes d'information |
| − | 12 | II.1-D6-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | , Défense opérationnelle , |
| − | 12 | II.1-D6-3 | (Mots clés) | Formation initiale sous statut d'apprenti | de la menace , Analyse |
| − | 12 | II.1-D6-3 |  | Formation initiale sous statut d'apprenti | de crise cyber |
| − | 10 | II.1-D4-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/37702/ |
| − | 9 | II.1-D3-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/39911/ |
| − | 8 | II.1-D2-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/40133/ |
| − | 12 | II.1-D6-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/35799/ |
| − | 10 | II.1-D3-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 13 | II.1-D6-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 9 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 9 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 12 | II.1-D5-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 12 | II.1-D5-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 8 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 9 | II.1.D3 |  | Formation initiale sous statut d'étudiant | supérieure d’ingénieurs de |
| − | 12 | II.1.D6 | Ingénieur diplômé de l'Ecole nationale | Formation initiale sous statut d'étudiant | supérieure d'ingénieurs de |
| − | 12 | II.1.D6 | spécialité sécurité des systèmes | Formation initiale sous statut d'étudiant | d'information |
| − | 8 | II.1.D2 |  | Formation initiale sous statut d'étudiant | supérieure d’ingénieurs de |
| − | 9 | II.1-D3-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'École |
| − | 9 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | de Bretagne-Sud de l’Université |
| − | 9 | II.1-D3-1 |  | Formation initiale sous statut d'étudiant | génie civil |
| − | 12 | II.1-D6-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 12 | II.1-D6-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | de Bretagne Sud de l'Université |
| − | 12 | II.1-D6-1 |  | Formation initiale sous statut d'étudiant | sécurité des systèmes |
| − | 8 | II.1-D2-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 8 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | de Bretagne Sud de l’Université |
| − | 8 | II.1-D2-1 |  | Formation initiale sous statut d'étudiant | mécatronique |
| − | 9 | II.1-D3-2 |  | Formation initiale sous statut d'étudiant | Master of Engineering degree |
| − | 9 | II.1-D3-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'étudiant | National Graduate School |
| − | 9 | II.1-D3-2 |  | Formation initiale sous statut d'étudiant | the University of Southern |
| − | 8 | II.1-D2-2 |  | Formation initiale sous statut d'étudiant | Master of Engineering degree |
| − | 8 | II.1-D2-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'étudiant | Graduate School of Engineering |
| − | 8 | II.1-D2-2 |  | Formation initiale sous statut d'étudiant | University of Southern |
| − | 12 | II.1-D6-2 |  | Formation initiale sous statut d'étudiant | Master of Engineering degree |
| − | 12 | II.1-D6-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'étudiant | and Cybersecurity from the |
| − | 12 | II.1-D6-2 |  | Formation initiale sous statut d'étudiant | Engineering of Southern |
| − | 12 | II.1-D6-2 |  | Formation initiale sous statut d'étudiant | Brittany |
| − | 9 | II.1-D3-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Maquette numérique , |
| − | 9 | II.1-D3-3 | (Mots clés) | Formation initiale sous statut d'étudiant | publics , gestion de projet |
| − | 8 | II.1-D2-3 |  | Formation initiale sous statut d'étudiant | Mécatronique , Conception |
| − | 8 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Informatique embarquée , |
| − | 8 | II.1-D2-3 | (Mots clés) | Formation initiale sous statut d'étudiant | automatique , Robotique , |
| − | 8 | II.1-D2-3 |  | Formation initiale sous statut d'étudiant | Architecture système , |
| − | 12 | II.1-D6-3 |  | Formation initiale sous statut d'étudiant | Cyberdéfense , Sécurité |
| − | 12 | II.1-D6-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Supervision , Gouvernance |
| − | 12 | II.1-D6-3 | (Mots clés) | Formation initiale sous statut d'étudiant | d'importance vitale , Analyse |
| − | 12 | II.1-D6-3 |  | Formation initiale sous statut d'étudiant | Analyse de malware , Gestion |
| − | 12 | II.1-D6-5 |  | Formation initiale sous statut d'étudiant | SecNumedu |
| − | 11 | II.1-D4-6 |  | Valeur | Formation initiale sous statut d'apprenti |
| − | 11 | II.1-D4-9 |  | Valeur | 0 |
| − | 11 | II.1-D4-10.a |  | Valeur | préparation du diplôme - euros) |
| − | 11 | II.1-D4-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 11 | II.1-D4-11 |  | Valeur | Oui |
| − | 11 | II.1-D4-7-1 |  | Valeur | 2026 |
| − | 11 | II.1-D4-8.a |  | Valeur | TOEIC 785 |
| − | 23 | V.5 |  | Valeur | le cadre du Plan Climat-Biodiversité et transition écologique du MESR, l’Etablissement s’engage à développer une politique DD-RS ambitieuse dans les 5 axes du référentiel DD-RS l’enseignement supérieur. En particulier : être labélisé DD-RS 2025 |
| + | 10 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 13 | II.1-D6-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 9 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 9 | II.1-D2-8.a | Niveau requis | Formation continue | 550 |
| + | 12 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 12 | II.1-D5-8.a | Niveau requis | Formation continue | 550 |
| + | 8 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 8 | II.1-D1-8.a | Niveau requis | Formation continue | 550 |
| + | 9 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 6 ans (Maximale) |
| + | 12 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation continue | 6 ans (Maximale) |
| + | 8 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation continue | 6 ans (Maximale) |
| + | 10 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 13 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 9 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 9 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 12 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 12 | II.1-D5-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 8 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 8 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 11 | II.1-D4-9 |  | Formation initiale sous statut d'apprenti | 0 |
| + | 11 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 4 ans (Restreinte) |
| + | 11 | II.1-D4-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'apprenti | 2026 |
| + | 11 | II.1-D4-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'apprenti | Lorient |
| + | 11 | II.1-D4-11 |  | Formation initiale sous statut d'apprenti | Oui |
| + | 11 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 11 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 9 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 12 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 12 | II.1-D5-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 8 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 10 | II.1-D4-1 |  | Valeur | supérieure d'ingénieurs de Bretagne-Sud de l'université de Génie électrique Ingénieur diplômé de l'Ecole nationale supérieure d'ingénieurs de Bretagne-Sud de l'université de Bretagne-Sud, spécialité Génie énergétique et Génie électrique |
| + | 10 | II.1.D4 |  | Valeur | supérieure d'ingénieurs de Bretagne-Sud de l'université de Génie électrique Ingénieur diplômé de l'Ecole nationale supérieure d'ingénieurs de Bretagne-Sud de l'université de Bretagne-Sud, spécialité Génie énergétique et Génie électrique |
| + | 8 | II.1-D2-1 |  | Valeur | supérieure d’ingénieurs de Bretagne Sud de l’Université de Ingénieur diplômé de l'Ecole nationale supérieure d’ingénieurs de Bretagne Sud de l’Université de Bretagne-Sud, spécialité mécatronique |
| + | 9 | II.1-D3-1 |  | Valeur | supérieure d’ingénieurs de Bretagne-Sud de l’Université de Ingénieur diplômé de l'École nationale supérieure d’ingénieurs de Bretagne-Sud de l’Université de Bretagne-Sud, spécialité génie civil |
| + | 12 | II.1-D6-1 |  | Valeur | supérieure d'ingénieurs de Bretagne Sud de l'Université de d'information Ingénieur diplômé de l'Ecole nationale supérieure d'ingénieurs de Bretagne Sud de l'Université de Bretagne-Sud, spécialité sécurité des systèmes d'information |
| + | 8 | II.1.D2 |  | Valeur | supérieure d’ingénieurs de Bretagne Sud de l’Université de Ingénieur diplômé de l'Ecole nationale supérieure d’ingénieurs de Bretagne Sud de l’Université de Bretagne-Sud, spécialité mécatronique |
| + | 9 | II.1.D3 |  | Valeur | supérieure d’ingénieurs de Bretagne-Sud de l’Université de Ingénieur diplômé de l'École nationale supérieure d’ingénieurs de Bretagne-Sud de l’Université de Bretagne-Sud, spécialité génie civil |
| + | 12 | II.1.D6 |  | Valeur | supérieure d'ingénieurs de Bretagne Sud de l'Université de d'information Ingénieur diplômé de l'Ecole nationale supérieure d'ingénieurs de Bretagne Sud de l'Université de Bretagne-Sud, spécialité sécurité des systèmes d'information |
| + | 10 | II.1-D4-2 |  | Valeur | Master of Engineering degree in Energetics and Electrical Engineering from the National Graduate School of Engineering of Southern Brittany at the University of Southern Brittany |
| + | 8 | II.1-D2-2 |  | Valeur | Master of Engineering degree in Mechatronics from the National Graduate School of Engineering of Southern Brittany at the University of Southern Brittany |
| + | 9 | II.1-D3-2 |  | Valeur | Master of Engineering degree in Civil Engineering from the National Graduate School of Engineering of Southern Brittany at the University of Southern Brittany |
| + | 12 | II.1-D6-2 |  | Valeur | Master of Engineering degree in Information Systems Security and Cybersecurity from the National Graduate School of Engineering of Southern Brittany at the University of Southern Brittany |
| + | 10 | II.1-D4-3 |  | Valeur | Énergies , Hydrogène , Énergies renouvelables , Électrotechnique , Procédés , Marchés de l'énergie , Gestion des risques , Chaîne de valeur de l'énergie , Production, distribution et stockage de l'énergie , Impacts environnementaux |
| + | 9 | II.1-D3-3 |  | Valeur | Maquette numérique , alternance , BIM , bâtiment , travaux publics , gestion de projet , gestion de bâti |
| + | 8 | II.1-D2-3 |  | Valeur | Mécatronique , Conception de systèmes complexes , Informatique embarquée , Électronique embarquée , Commande automatique , Robotique , IA embarquée , Prototypage rapide , Architecture système , Innovation |
| + | 12 | II.1-D6-3 |  | Valeur | Cyberdéfense , Sécurité des systèmes d'information , Supervision , Gouvernance , Défense opérationnelle , Opérateurs d'importance vitale , Analyse de la menace , Analyse de risque , Analyse de malware , Gestion de crise cyber |
| + | 10 | II.1-D4-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37702/ |
| + | 9 | II.1-D3-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/39911/ |
| + | 8 | II.1-D2-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40133/ |
| + | 12 | II.1-D6-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/35799/ |
| + | 12 | II.1-D6-5 |  | Valeur | SecNumedu |
| + | 23 | V.5 |  | Valeur | Dans le cadre du Plan Climat-Biodiversité et transition écologique du MESR, l’Etablissement s’engage à développer une politique DD-RS ambitieuse dans les 5 axes du référentiel DD-RS de l’enseignement supérieur. En particulier : être labélisé DD-RS en 2025 |
| + | 11 | II.1-D4-6 | 1 | Voie | Formation initiale sous statut d'apprenti |

### ENSIBS-defi-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 21 | VII.8 |  | Valeur | 1ère année du cycle ingénieur (L3) : |
| − | 21 | VII.8 |  | Valeur | 2ème année du cycle ingénieur (M1) : |
| − | 21 | VII.8 |  | Valeur | 3ème année du cycle ingénieur (M2) : |
| + | 17 | VI.5 | UQO | Nature de l'établissement (École, université, etc.) | UNIVERSITE |
| + | 17 | VI.5 | IST ANTANANARIVO | Nature de l'établissement (École, université, etc.) | INSTITUT de TECHNOLOGIE |
| + | 17 | VI.5 | UQO | Pays | CANADA |
| + | 17 | VI.5 | IST ANTANANARIVO | Pays | MADAGASCAR |

### ENSIM-cti-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 8 | II.1.D2 |  | Formation initiale sous statut d'apprenti | l'Université du Mans, |
| − | 8 | II.1-D2-1 | Ingénieur | Formation initiale sous statut d'apprenti | supérieure d'ingénieurs |
| − | 8 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur du | Formation initiale sous statut d'apprenti | spécialité Acoustique et |
| − | 8 | II.1-D2-2 |  | Formation initiale sous statut d'apprenti | vibrations,acoustics and sensors - |
| − | 8 | II.1-D2-2 | Intitulé de ce diplôme en anglais Ecole | Formation initiale sous statut d'apprenti | du Mans de l'Université |
| − | 8 | II.1-D2-3 |  | Formation initiale sous statut d'apprenti | Vibrations , Métrologie , Capteurs , |
| − | 8 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'apprenti | , Mesures physiques , |
| − | 9 | II.1-D2-8.a | Nom du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'apprenti | TOEIC, Linguaskill |
| − | 9 | II.1-D2-8.a | Niveau requis l'obtention du diplôme | Formation initiale sous statut d'apprenti | B2 minimum, C1 visé |
| − | 8 | II.1-D1-8.a | Nom du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'apprenti | TOEIC, Linguaskill |
| − | 8 | II.1-D1-8.a | Niveau requis l'obtention du diplôme | Formation initiale sous statut d'apprenti | B2 minimum, C1 visé |
| − | 8 | II.1.D2 |  | Formation initiale sous statut d'étudiant | d'ingénieurs du Mans de |
| − | 8 | II.1-D2-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole nationale |
| − | 8 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur du | Formation initiale sous statut d'étudiant | Mans de l'Université du Mans, |
| − | 8 | II.1-D2-1 |  | Formation initiale sous statut d'étudiant | Instrumentation |
| − | 8 | II.1-D2-2 |  | Formation initiale sous statut d'étudiant | Engineering Master degree in |
| − | 8 | II.1-D2-2 | Intitulé de ce diplôme en anglais Ecole | Formation initiale sous statut d'étudiant | nationale supérieure d'ingénieurs |
| − | 8 | II.1-D2-2 | du | Formation initiale sous statut d'étudiant | Mans |
| − | 8 | II.1-D2-3 |  | Formation initiale sous statut d'étudiant | Acoustique , Instrumentation , |
| − | 8 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'étudiant | Micro-technologies , Ingénierie optique |
| − | 8 | II.1-D2-3 | Traitement | Formation initiale sous statut d'étudiant | du signal , Mécanique |
| − | 8 | II.1-D2-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/37393/ |
| − | 9 | II.1-D2-8.a | Nom du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | TOEIC, Linguaskill |
| − | 9 | II.1-D2-8.a | Niveau requis l'obtention du diplôme | Formation initiale sous statut d'étudiant | B2 minimum, C1 visé |
| − | 8 | II.1-D1-8.a | Nom du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | TOEIC, Linguaskill |
| − | 8 | II.1-D1-8.a | Niveau requis l'obtention du diplôme | Formation initiale sous statut d'étudiant | B2 minimum, C1 visé |
| + | 9 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC, Linguaskill |
| + | 9 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | B2 minimum, C1 visé |
| + | 8 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC, Linguaskill |
| + | 8 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'apprenti | B2 minimum, C1 visé |
| + | 9 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC, Linguaskill |
| + | 9 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 minimum, C1 visé |
| + | 8 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC, Linguaskill |
| + | 8 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 minimum, C1 visé |
| + | 8 | II.1-D2-1 |  | Valeur | supérieure d'ingénieurs du Mans de l'Université du Mans, Ingénieur diplômé de l'Ecole nationale supérieure d'ingénieurs du Mans de l'Université du Mans, spécialité Acoustique et Instrumentation |
| + | 8 | II.1.D2 |  | Valeur | supérieure d'ingénieurs du Mans de l'Université du Mans, Ingénieur diplômé de l'Ecole nationale supérieure d'ingénieurs du Mans de l'Université du Mans, spécialité Acoustique et Instrumentation |
| + | 8 | II.1-D2-2 |  | Valeur | Engineering Master degree in vibrations,acoustics and sensors - Ecole nationale supérieure d'ingénieurs du Mans de l'Université du Mans |
| + | 8 | II.1-D2-3 |  | Valeur | Acoustique , Instrumentation , Vibrations , Métrologie , Capteurs , Micro-technologies , Ingénierie optique , Mesures physiques , Traitement du signal , Mécanique |
| + | 8 | II.1-D2-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37393/ |
| + | 8 | II.1-D2-5 |  | Valeur | néant |

### ENSIM-defi-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 19 | VII.8 |  | Valeur | 1ère année du cycle ingénieur (L3) : |
| − | 19 | VII.8 |  | Valeur | 2ème année du cycle ingénieur (M1) : |
| − | 19 | VII.8 |  | Valeur | 3ème année du cycle ingénieur (M2) : |
| + | 15 | VI.5 | Universidade Federal de Uberlandia (UFU) | Nature de l'établissement (École, université, etc.) | Université |
| + | 15 | VI.5 | Université Fédérale de Rio de Janeiro (UFRJ) | Nature de l'établissement (École, université, etc.) | Université |
| + | 15 | VI.5 | Universidade Federal de Uberlandia (UFU) | Pays | Brésil |
| + | 15 | VI.5 | Université Fédérale de Rio de Janeiro (UFRJ) | Pays | Brésil |

### ESIROI-cti-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 9 | II.1-D3-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 9 | II.1-D3-7-1 |  | Valeur | 2024 |
| − | 9 | II.1-D3-8.a |  | Valeur | Nom du(des) test(s) TOEIC diplôme Niveau requis B2 |
| − | 9 | II.1-D3-8.b |  | Valeur | Oui |
| − | 8 | II.1-D2-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 9 | II.1-D3-9 |  | Valeur | effectuant une césure, quelle |
| − | 8 | II.1-D2-7-1 |  | Valeur | 2024 |
| − | 9 | II.1-D3-10.a |  | Valeur | 601 |
| − | 8 | II.1-D2-8.a |  | Valeur | Nom du(des) test(s) TOEIC diplôme Niveau requis B2 |
| − | 9 | II.1-D3-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 9 | II.1-D3-11 |  | Valeur | Oui |
| − | 8 | II.1-D2-8.b |  | Valeur | Oui |
| − | 8 | II.1-D2-9 |  | Valeur | effectuant une césure, quelle |
| − | 8 | II.1-D2-10.a |  | Valeur | 601 |
| − | 8 | II.1-D2-10.b |  | Valeur | 0 |
| − | 8 | II.1-D2-11 |  | Valeur | Oui |
| − | 7 | II.1-D1-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 7 | II.1-D1-7-1 |  | Valeur | 2024 |
| − | 7 | II.1-D1-8.a |  | Valeur | Nom du(des) test(s) TOEIC diplôme Niveau requis B2 |
| − | 7 | II.1-D1-8.b |  | Valeur | Oui |
| − | 7 | II.1-D1-9 |  | Valeur | effectuant une césure, quelle |
| − | 7 | II.1-D1-10.a |  | Valeur | 601 |
| − | 7 | II.1-D1-10.b |  | Valeur | 0 |
| − | 7 | II.1-D1-11 |  | Valeur | Oui |
| + | 9 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 2 ans (Maximale) |
| + | 9 | II.1-D3-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2024 |
| + | 9 | II.1-D3-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Saint-Pierre |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| + | 9 | II.1-D3-8.b |  | Formation initiale sous statut d'étudiant | Oui |
| + | 8 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 8 | II.1-D2-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2024 |
| + | 8 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Saint-Pierre |
| + | 9 | II.1-D3-10.a |  | Formation initiale sous statut d'étudiant | 601 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| + | 9 | II.1-D3-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 8 | II.1-D2-8.b |  | Formation initiale sous statut d'étudiant | Oui |
| + | 8 | II.1-D2-10.a |  | Formation initiale sous statut d'étudiant | 601 |
| + | 8 | II.1-D2-10.b |  | Formation initiale sous statut d'étudiant | 0 |
| + | 8 | II.1-D2-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 7 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 7 | II.1-D1-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2024 |
| + | 7 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Saint-Pierre |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| + | 7 | II.1-D1-8.b |  | Formation initiale sous statut d'étudiant | Oui |
| + | 7 | II.1-D1-10.a |  | Formation initiale sous statut d'étudiant | 601 |
| + | 7 | II.1-D1-10.b |  | Formation initiale sous statut d'étudiant | 0 |
| + | 7 | II.1-D1-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 8 | II.1-D2-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 9 | II.1-D3-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 7 | II.1-D1-6 | 1 | Voie | Formation initiale sous statut d'étudiant |

### ESIROI-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 8 | II.1-D3-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 8 | II.1-D3-7-1 |  | Valeur | 2029 |
| − | 8 | II.1-D3-8.a |  | Valeur | Nom du(des) test(s) TOEIC diplôme Niveau requis B2 |
| − | 7 | II.1-D2-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 7 | II.1-D2-7-1 |  | Valeur | 2029 |
| − | 8 | II.1-D3-9 |  | Valeur | effectuant une césure, quelle |
| − | 7 | II.1-D2-8.a |  | Valeur | Nom du(des) test(s) TOEIC diplôme Niveau requis B2 |
| − | 8 | II.1-D3-10.a |  | Valeur | 628 |
| − | 8 | II.1-D3-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 7 | II.1-D2-9 |  | Valeur | 0 |
| − | 8 | II.1-D3-11 |  | Valeur | Oui |
| − | 7 | II.1-D2-10.a |  | Valeur | 628 |
| − | 7 | II.1-D2-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 7 | II.1-D2-11 |  | Valeur | Oui |
| − | 6 | II.1-D1-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 6 | II.1-D1-7-1 |  | Valeur | 2029 |
| − | 6 | II.1-D1-8.a |  | Valeur | Nom du(des) test(s) TOEIC diplôme Niveau requis B2 |
| − | 6 | II.1-D1-9 |  | Valeur | 6 |
| − | 6 | II.1-D1-10.a |  | Valeur | 628 |
| − | 6 | II.1-D1-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 6 | II.1-D1-11 |  | Valeur | Oui |
| + | 8 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 8 | II.1-D3-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2029 |
| + | 8 | II.1-D3-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Saint-Pierre |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| + | 7 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 7 | II.1-D2-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2029 |
| + | 7 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Saint-Pierre |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| + | 8 | II.1-D3-10.a |  | Formation initiale sous statut d'étudiant | 628 |
| + | 7 | II.1-D2-9 |  | Formation initiale sous statut d'étudiant | 0 |
| + | 8 | II.1-D3-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 7 | II.1-D2-10.a |  | Formation initiale sous statut d'étudiant | 628 |
| + | 7 | II.1-D2-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 6 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 6 | II.1-D1-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2029 |
| + | 6 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Saint-Pierre |
| + | 6 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 6 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| + | 6 | II.1-D1-9 |  | Formation initiale sous statut d'étudiant | 6 |
| + | 6 | II.1-D1-10.a |  | Formation initiale sous statut d'étudiant | 628 |
| + | 6 | II.1-D1-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 7 | II.1-D2-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 8 | II.1-D3-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 6 | II.1-D1-6 | 1 | Voie | Formation initiale sous statut d'étudiant |

### ESIROI-defi-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 18 | VII.8 | 2 | Valeur | 0 |
| − | 18 | VII.8 | 4 | Valeur | 0 |
| − | 18 | VII.8 | 6 | Valeur | 0 |
| − | 18 | VII.8 | 1 | Valeur | 1ère année du cycle ingénieur (L3) : |
| − | 18 | VII.8 | 3 | Valeur | 2ème année du cycle ingénieur (M1) : |
| − | 18 | VII.8 | 5 | Valeur | 3ème année du cycle ingénieur (M2) : |
| + | 18 | VII.8 | 1ère année du cycle ingénieur (L3) | Valeur | 0 |
| + | 18 | VII.8 | 2ème année du cycle ingénieur (M1) | Valeur | 0 |
| + | 18 | VII.8 | 3ème année du cycle ingénieur (M2) | Valeur | 0 |

### GRENOBLE-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 10 | II.1.D5 |  | Formation continue | Grenoble, spécialité |
| − | 11 | II.1.D6 |  | Formation continue | Grenoble, spécialité |
| − | 13 | II.1.D8 |  | Formation continue | spécialité |
| − | 9 | II.1.D4 |  | Formation continue | Grenoble, spécialité |
| − | 12 | II.1.D7 |  | Formation continue | Grenoble, spécialité |
| − | 8 | II.1.D3 |  | Formation continue | Grenoble, spécialité |
| − | 7 | II.1.D2 |  | Formation continue | Grenoble, spécialité |
| − | 10 | II.1-D4-7-1 |  | Formation continue | d'Hères |
| − | 10 | II.1-D4-7-1 |  | Formation continue | Saint-Martin- |
| − | 11 | II.1-D5-7-1 |  | Formation continue | d'Hères |
| − | 11 | II.1-D5-7-1 |  | Formation continue | Saint-Martin- |
| − | 13 | II.1-D7-7-1 |  | Formation continue | d'Hères |
| − | 13 | II.1-D7-7-1 |  | Formation continue | Saint-Martin- |
| − | 9 | II.1-D3-7-1 |  | Formation continue | d'Hères |
| − | 9 | II.1-D3-7-1 |  | Formation continue | Saint-Martin- |
| − | 12 | II.1-D6-7-1 |  | Formation continue | d'Hères |
| − | 12 | II.1-D6-7-1 |  | Formation continue | Saint-Martin- |
| − | 8 | II.1-D2-7-1 |  | Formation continue | d'Hères |
| − | 8 | II.1-D2-7-1 |  | Formation continue | Saint-Martin- |
| − | 12 | II.1-D7-1 | Ingénieur | Formation continue | universitaire de |
| − | 12 | II.1-D7-1 | l'Institut | Formation continue | Informatique |
| − | 8 | II.1-D3-1 | Ingénieur | Formation continue | universitaire de |
| − | 8 | II.1-D3-1 | l'Institut | Formation continue | matériaux |
| − | 10 | II.1-D5-1 | Ingénieur | Formation continue | universitaire de |
| − | 10 | II.1-D5-1 | l'Institut électronique | Formation continue | informatique et |
| − | 11 | II.1-D6-1 | Ingénieur | Formation continue | universitaire de |
| − | 11 | II.1-D6-1 | l'Institut Risques | Formation continue | Gestion des |
| − | 13 | II.1-D8-1 | Ingénieur | Formation continue | universitaire de |
| − | 13 | II.1-D8-1 | l'Université Électronique | Formation continue | et |
| − | 9 | II.1-D4-1 | Ingénieur | Formation continue | universitaire de |
| − | 9 | II.1-D4-1 | l'Institut | Formation continue | technologies de |
| − | 8 | II.1-D3-2 |  | Formation continue | Engineering |
| − | 9 | II.1-D4-2 |  | Formation continue | Technology |
| − | 13 | II.1-D8-2 |  | Formation continue | and |
| − | 7 | II.1-D2-1 | Ingénieur | Formation continue | universitaire de |
| − | 7 | II.1-D2-1 | l'Institut géosciences | Formation continue | génie civil et |
| − | 8 | II.1-D3-3 |  | Formation continue | , Durabilité |
| − | 12 | II.1-D7-3 | Informatique | Formation continue | (DevOps) , |
| − | 12 | II.1-D7-3 | Architecture d'ingénieur | Formation continue | d'information , |
| − | 11 | II.1-D6-3 |  | Formation continue | , Qualité , |
| − | 9 | II.1-D4-3 | Informatique | Formation continue | , Système |
| − | 9 | II.1-D4-3 | d'information d'ingénieur | Formation continue | , Intelligence |
| − | 10 | II.1-D5-3 | d'ingénieur Informatique | Formation continue | Traitement du signal , |
| − | 13 | II.1-D8-3 | d'ingénieur Informatique | Formation continue | Traitement du signal , |
| − | 7 | II.1-D2-2 |  | Formation continue | civil engineering |
| − | 7 | II.1-D2-3 | d'ingénieur Géotechnique | Formation continue | des sols et |
| − | 10 | II.1-D4-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | LINGUASKILL BUSINESS |
| − | 11 | II.1-D5-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | LINGUASKILL BUSINESS |
| − | 13 | II.1-D7-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | LINGUASKILL BUSINESS |
| − | 9 | II.1-D3-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | LINGUASKILL BUSINESS |
| − | 12 | II.1-D6-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | LINGUASKILL BUSINESS |
| − | 8 | II.1-D2-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | LINGUASKILL BUSINESS |
| − | 10 | II.1.D5 |  | Formation initiale sous statut d'étudiant | de l'Institut Polytechnique de |
| − | 11 | II.1.D6 |  | Formation initiale sous statut d'étudiant | de l'Institut Polytechnique de |
| − | 13 | II.1.D8 |  | Formation initiale sous statut d'étudiant | de l'Université Grenoble Alpes, |
| − | 9 | II.1.D4 |  | Formation initiale sous statut d'étudiant | de l'Institut Polytechnique de |
| − | 12 | II.1.D7 |  | Formation initiale sous statut d'étudiant | de l'Institut Polytechnique de |
| − | 8 | II.1.D3 |  | Formation initiale sous statut d'étudiant | de l'Institut Polytechnique de |
| − | 7 | II.1.D2 |  | Formation initiale sous statut d'étudiant | de l'Institut Polytechnique de |
| − | 12 | II.1-D7-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'École Polytechnique |
| − | 12 | II.1-D7-1 | l'Institut | Formation initiale sous statut d'étudiant | Polytechnique de Grenoble, spécialité |
| − | 8 | II.1-D3-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 8 | II.1-D3-1 | l'Institut | Formation initiale sous statut d'étudiant | Polytechnique de Grenoble, spécialité |
| − | 10 | II.1-D5-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 10 | II.1-D5-1 | l'Institut électronique | Formation initiale sous statut d'étudiant | Polytechnique de Grenoble, spécialité |
| − | 11 | II.1-D6-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole Polytechnique |
| − | 11 | II.1-D6-1 | l'Institut Risques | Formation initiale sous statut d'étudiant | Polytechnique de Grenoble, spécialité |
| − | 13 | II.1-D8-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'École Polytechnique |
| − | 13 | II.1-D8-1 | l'Université Électronique | Formation initiale sous statut d'étudiant | Grenoble Alpes, spécialité Informatique |
| − | 9 | II.1-D4-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 9 | II.1-D4-1 | l'Institut | Formation initiale sous statut d'étudiant | Polytechnique de Grenoble, spécialité |
| − | 9 | II.1-D4-1 | l'information | Formation initiale sous statut d'étudiant | pour la santé |
| − | 12 | II.1-D7-2 |  | Formation initiale sous statut d'étudiant | Master's degree in Computer science |
| − | 8 | II.1-D3-2 |  | Formation initiale sous statut d'étudiant | speciality : Materials Science |
| − | 9 | II.1-D4-2 |  | Formation initiale sous statut d'étudiant | Master Degree in Health Information |
| − | 10 | II.1-D5-2 |  | Formation initiale sous statut d'étudiant | speciality : Electrical and Electronics |
| − | 13 | II.1-D8-2 |  | Formation initiale sous statut d'étudiant | Master's degree in Computer science |
| − | 7 | II.1-D2-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 7 | II.1-D2-1 | l'Institut géosciences | Formation initiale sous statut d'étudiant | Polytechnique de Grenoble, spécialité |
| − | 8 | II.1-D3-3 |  | Formation initiale sous statut d'étudiant | Caractérisation , Qualité , Innovation |
| − | 12 | II.1-D7-3 | Informatique | Formation initiale sous statut d'étudiant | , Intégration et déploiement continu |
| − | 12 | II.1-D7-3 | Architecture d'ingénieur | Formation initiale sous statut d'étudiant | logicielle et matérielle , Systèmes |
| − | 12 | II.1-D7-3 | Apprentissage | Formation initiale sous statut d'étudiant | Machine |
| − | 11 | II.1-D6-3 |  | Formation initiale sous statut d'étudiant | , Santé au travail , Environnement |
| − | 9 | II.1-D4-3 | Informatique | Formation initiale sous statut d'étudiant | , Traitement du signal et des images |
| − | 9 | II.1-D4-3 | d'information d'ingénieur | Formation initiale sous statut d'étudiant | santé , Dispositif médical numérique |
| − | 9 | II.1-D4-3 | artificielle et | Formation initiale sous statut d'étudiant | données de santé |
| − | 10 | II.1-D5-3 | d'ingénieur Informatique | Formation initiale sous statut d'étudiant | , Electronique , Automatique , |
| − | 10 | II.1-D5-3 | Systèmes | Formation initiale sous statut d'étudiant | embarqués |
| − | 13 | II.1-D8-3 | d'ingénieur Informatique | Formation initiale sous statut d'étudiant | , Electronique , Automatique , |
| − | 13 | II.1-D8-3 | Systèmes | Formation initiale sous statut d'étudiant | embarqués |
| − | 8 | II.1-D3-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/40961/ |
| − | 7 | II.1-D2-2 |  | Formation initiale sous statut d'étudiant | in Engineer degree specialty : |
| − | 12 | II.1-D7-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/41528/ |
| − | 11 | II.1-D6-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/40015/ |
| − | 9 | II.1-D4-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/37880/ |
| − | 10 | II.1-D5-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/40962/ |
| − | 13 | II.1-D8-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/40962/ |
| − | 8 | II.1-D3-5 |  | Formation initiale sous statut d'étudiant | valable jusqu'au 23/05/2029 |
| − | 7 | II.1-D2-3 | d'ingénieur Géotechnique | Formation initiale sous statut d'étudiant | , Génie Civil , Géosciences , Mécanique |
| − | 7 | II.1-D2-3 | des roches , | Formation initiale sous statut d'étudiant | Géophysique |
| − | 11 | II.1-D6-5 |  | Formation initiale sous statut d'étudiant | valable jusqu'au 23/05/2029 |
| − | 12 | II.1-D7-5 |  | Formation initiale sous statut d'étudiant | valable jusqu'au 23/05/2029 |
| − | 10 | II.1-D5-5 |  | Formation initiale sous statut d'étudiant | valable jusqu'au 23/05/2029 |
| − | 13 | II.1-D8-5 |  | Formation initiale sous statut d'étudiant | valable jusqu'au 23/05/2029 |
| − | 9 | II.1-D4-5 |  | Formation initiale sous statut d'étudiant | valable jusqu'au 23/05/2029 |
| − | 7 | II.1-D2-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/40960/ |
| − | 7 | II.1-D2-5 |  | Formation initiale sous statut d'étudiant | valable jusqu'au 23/05/2029 |
| − | 14 | II.1-D8-6 |  | Valeur | Formation initiale sous statut d'apprenti |
| − | 14 | II.1-D8-9 |  | Valeur | 0 |
| − | 14 | II.1-D8-10.a |  | Valeur | à l'école par l'apprenant diplôme (hors CVEC) - |
| − | 14 | II.1-D8-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 14 | II.1-D8-11 |  | Valeur | Oui |
| − | 14 | II.1-D8-7-1 |  | Valeur | 2030 |
| − | 14 | II.1-D8-8.a |  | Valeur | LINGUASKILL BUSINESS 160 |
| − | 3 | I.5 |  | Valeur | Grenoble - 1993 / EPU 2016 |
| − | 3 | I.7 |  | Valeur | 38400 |
| + | 10 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 10 | II.1-D4-7-1 | Site(s) où s'effectue la formation | Formation continue | Saint-Martin- d'Hères |
| + | 11 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 11 | II.1-D5-7-1 | Site(s) où s'effectue la formation | Formation continue | Saint-Martin- d'Hères |
| + | 13 | II.1-D7-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 13 | II.1-D7-7-1 | Site(s) où s'effectue la formation | Formation continue | Saint-Martin- d'Hères |
| + | 9 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 9 | II.1-D3-7-1 | Site(s) où s'effectue la formation | Formation continue | Saint-Martin- d'Hères |
| + | 12 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 12 | II.1-D6-7-1 | Site(s) où s'effectue la formation | Formation continue | Saint-Martin- d'Hères |
| + | 8 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 8 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation continue | Saint-Martin- d'Hères |
| + | 14 | II.1-D8-9 |  | Formation initiale sous statut d'apprenti | 0 |
| + | 14 | II.1-D8-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 5 ans (Maximale) |
| + | 14 | II.1-D8-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'apprenti | 2030 |
| + | 14 | II.1-D8-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'apprenti | Saint-Martin-d'Hères |
| + | 14 | II.1-D8-11 |  | Formation initiale sous statut d'apprenti | Oui |
| + | 14 | II.1-D8-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 160 |
| + | 14 | II.1-D8-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | LINGUASKILL BUSINESS |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | LINGUASKILL BUSINESS |
| + | 11 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | LINGUASKILL BUSINESS |
| + | 13 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | LINGUASKILL BUSINESS |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | LINGUASKILL BUSINESS |
| + | 12 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | LINGUASKILL BUSINESS |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | LINGUASKILL BUSINESS |
| + | 10 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 11 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 13 | II.1-D7-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 9 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 12 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 8 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 8 | II.1-D3-1 |  | Valeur | universitaire de l'Institut Polytechnique de Grenoble, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut Polytechnique de Grenoble, spécialité matériaux |
| + | 12 | II.1-D7-1 |  | Valeur | universitaire de l'Institut Polytechnique de Grenoble, spécialité Ingénieur diplômé de l'École Polytechnique universitaire de l'Institut Polytechnique de Grenoble, spécialité Informatique |
| + | 8 | II.1.D3 |  | Valeur | universitaire de l'Institut Polytechnique de Grenoble, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut Polytechnique de Grenoble, spécialité matériaux |
| + | 12 | II.1.D7 |  | Valeur | universitaire de l'Institut Polytechnique de Grenoble, spécialité Ingénieur diplômé de l'École Polytechnique universitaire de l'Institut Polytechnique de Grenoble, spécialité Informatique |
| + | 9 | II.1-D4-1 |  | Valeur | universitaire de l'Institut Polytechnique de Grenoble, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut Polytechnique de Grenoble, spécialité technologies de l'information pour la santé |
| + | 10 | II.1-D5-1 |  | Valeur | universitaire de l'Institut Polytechnique de Grenoble, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut Polytechnique de Grenoble, spécialité informatique et électronique |
| + | 11 | II.1-D6-1 |  | Valeur | universitaire de l'Institut Polytechnique de Grenoble, spécialité Ingénieur diplômé de l'Ecole Polytechnique universitaire de l'Institut Polytechnique de Grenoble, spécialité Gestion des Risques |
| + | 13 | II.1-D8-1 |  | Valeur | universitaire de l'Université Grenoble Alpes, spécialité Ingénieur diplômé de l'École Polytechnique universitaire de l'Université Grenoble Alpes, spécialité Informatique et Électronique |
| + | 9 | II.1.D4 |  | Valeur | universitaire de l'Institut Polytechnique de Grenoble, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut Polytechnique de Grenoble, spécialité technologies de l'information pour la santé |
| + | 10 | II.1.D5 |  | Valeur | universitaire de l'Institut Polytechnique de Grenoble, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut Polytechnique de Grenoble, spécialité informatique et électronique |
| + | 11 | II.1.D6 |  | Valeur | universitaire de l'Institut Polytechnique de Grenoble, spécialité Ingénieur diplômé de l'Ecole Polytechnique universitaire de l'Institut Polytechnique de Grenoble, spécialité Gestion des Risques |
| + | 13 | II.1.D8 |  | Valeur | universitaire de l'Université Grenoble Alpes, spécialité Ingénieur diplômé de l'École Polytechnique universitaire de l'Université Grenoble Alpes, spécialité Informatique et Électronique |
| + | 7 | II.1-D2-1 |  | Valeur | universitaire de l'Institut Polytechnique de Grenoble, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut Polytechnique de Grenoble, spécialité génie civil et géosciences |
| + | 7 | II.1.D2 |  | Valeur | universitaire de l'Institut Polytechnique de Grenoble, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut Polytechnique de Grenoble, spécialité génie civil et géosciences |
| + | 8 | II.1-D3-2 |  | Valeur | Engineer degree speciality : Materials Science Engineering |
| + | 12 | II.1-D7-2 |  | Valeur | Engineering Master's degree in Computer science |
| + | 9 | II.1-D4-2 |  | Valeur | Engineering Master Degree in Health Information Technology |
| + | 11 | II.1-D6-2 |  | Valeur | Risk management |
| + | 10 | II.1-D5-2 |  | Valeur | Engineer degree speciality : Electrical and Electronics Engineering |
| + | 13 | II.1-D8-2 |  | Valeur | Engineering Master's degree in Computer science and Electronics |
| + | 8 | II.1-D3-3 |  | Valeur | Elaboration , Caractérisation , Qualité , Innovation , Durabilité |
| + | 12 | II.1-D7-3 |  | Valeur | Informatique , Intégration et déploiement continu (DevOps) , Architecture logicielle et matérielle , Systèmes d'information , Apprentissage Machine |
| + | 11 | II.1-D6-3 |  | Valeur | Risque industriel , Santé au travail , Environnement , Qualité , Management |
| + | 9 | II.1-D4-3 |  | Valeur | Informatique , Traitement du signal et des images , Système d'information santé , Dispositif médical numérique , Intelligence artificielle et données de santé |
| + | 10 | II.1-D5-3 |  | Valeur | Informatique , Electronique , Automatique , Traitement du signal , Systèmes embarqués |
| + | 13 | II.1-D8-3 |  | Valeur | Informatique , Electronique , Automatique , Traitement du signal , Systèmes embarqués |
| + | 8 | II.1-D3-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40961/ |
| + | 7 | II.1-D2-2 |  | Valeur | Engineer Master in Engineer degree specialty : civil engineering and geosciences |
| + | 11 | II.1-D6-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40015/ |
| + | 12 | II.1-D7-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/41528/ |
| + | 10 | II.1-D5-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40962/ |
| + | 13 | II.1-D8-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40962/ |
| + | 9 | II.1-D4-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37880/ |
| + | 8 | II.1-D3-5 |  | Valeur | ISO 9001 : 2015 valable jusqu'au 23/05/2029 |
| + | 7 | II.1-D2-3 |  | Valeur | Géotechnique , Génie Civil , Géosciences , Mécanique des sols et des roches , Géophysique |
| + | 11 | II.1-D6-5 |  | Valeur | ISO 9001 : 2015 valable jusqu'au 23/05/2029 |
| + | 12 | II.1-D7-5 |  | Valeur | ISO 9001 : 2015 valable jusqu'au 23/05/2029 |
| + | 10 | II.1-D5-5 |  | Valeur | ISO 9001 : 2015 valable jusqu'au 23/05/2029 |
| + | 13 | II.1-D8-5 |  | Valeur | ISO 9001 : 2015 valable jusqu'au 23/05/2029 |
| + | 9 | II.1-D4-5 |  | Valeur | ISO 9001 : 2015 valable jusqu'au 23/05/2029 |
| + | 7 | II.1-D2-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40960/ |
| + | 7 | II.1-D2-5 |  | Valeur | ISO 9001 : 2015 valable jusqu'au 23/05/2029 |
| + | 3 | I.5 |  | Valeur | Institut des Sciences et Techniques de Grenoble - 1993 / EPU Grenoble-1 - 2002 / EPU Grenoble Alpes - 2016 |
| + | 3 | I.7 |  | Valeur | 14 Place du Conseil National de la Résistance 38400 Saint Martin d'Hères |
| + | 14 | II.1-D8-6 | 1 | Voie | Formation initiale sous statut d'apprenti |

### GRENOBLE-defi-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 23 | VII.8 |  | Valeur | 1ère année du cycle ingénieur (L3) : |
| − | 23 | VII.8 |  | Valeur | 2ème année du cycle ingénieur (M1) : |
| − | 23 | VII.8 |  | Valeur | 3ème année du cycle ingénieur (M2) : |
| + | 15 | V.4 | Si grandes disparités dans les formations, veuillez les détailler | En entreprise | Seuls les spécialités GGC et GeRi ont 6 semaines de stages obligatoire en 1ère année. Pour l’année 4 et 5 la durée de stage est imposée indifféremment entreprise ou labo |
| + | 15 | V.4 | Si grandes disparités dans les formations, veuillez les détailler | En laboratoire public bac+2 | Seuls les spécialités GGC et GeRi ont 6 semaines de stages obligatoire en 1ère année. Pour l’année 4 et 5 la durée de stage est imposée indifféremment entreprise ou labo |

### LILLE-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 13 | II.1-D7-8.a | Nom du(des) Exigence en anglais pour l'obtention test(s) | FISEA | TOEIC |
| − | 13 | II.1-D7-8.a | Niveau requis du diplôme | FISEA | 785 |
| − | 13 | II.1.D8 |  | FISEA | génie |
| − | 13 | II.1-D8-1 | Ingénieur Intitulé exact du diplôme d'ingénieur | FISEA | de Lille |
| − | 13 | II.1-D7-7-1 |  | FISEA | Villeneuve |
| − | 13 | II.1-D7-7-1 |  | FISEA | d'Ascq |
| − | 13 | II.1-D7-7-1 |  | FISEA | (Maximale) |
| − | 13 | II.1-D8-3 |  | FISEA | amélioration |
| − | 13 | II.1-D7-8.a | Nom du(des) Exigence en anglais pour l'obtention test(s) | Formation continue | TOEIC |
| − | 13 | II.1-D7-8.a | Niveau requis du diplôme | Formation continue | 550 |
| − | 9 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 9 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation continue | 550 |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation continue | 550 |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation continue | 550 |
| − | 15 | II.1.D10 |  | Formation continue | cybersécurité |
| − | 10 | II.1.D5 |  | Formation continue | spécialité mécanique |
| − | 11 | II.1.D6 |  | Formation continue | spécialité matériaux |
| − | 12 | II.1.D7 |  | Formation continue | spécialité génie |
| − | 14 | II.1.D9 |  | Formation continue | spécialité |
| − | 13 | II.1.D8 |  | Formation continue | Lille, spécialité |
| − | 7 | II.1.D2 |  | Formation continue | génie civil |
| − | 8 | II.1.D3 |  | Formation continue | systèmes |
| − | 10 | II.1-D5-1 | Ingénieur | Formation continue | universitaire de Lille |
| − | 11 | II.1-D6-1 | Ingénieur | Formation continue | universitaire de Lille |
| − | 14 | II.1-D9-1 | Ingénieur | Formation continue | universitaire de Lille |
| − | 14 | II.1-D9-1 | de l'Université | Formation continue | urbain |
| − | 15 | II.1-D10-1 | Ingénieur | Formation continue | universitaire de |
| − | 15 | II.1-D10-1 | l'université de embarqués | Formation continue | systèmes |
| − | 12 | II.1-D7-1 | Ingénieur | Formation continue | universitaire de Lille |
| − | 12 | II.1-D7-1 | de l'Université agroalimentaire | Formation continue | et |
| − | 13 | II.1-D8-1 | Ingénieur Intitulé exact du diplôme d'ingénieur | Formation continue | universitaire |
| − | 13 | II.1-D8-1 | de | Formation continue | industriel |
| − | 13 | II.1-D7-7-1 |  | Formation continue | Villeneuve |
| − | 13 | II.1-D7-7-1 |  | Formation continue | d'Ascq |
| − | 13 | II.1-D7-7-1 |  | Formation continue | (Maximale) |
| − | 9 | II.1-D3-7-1 |  | Formation continue | Villeneuve |
| − | 9 | II.1-D3-7-1 |  | Formation continue | d'Ascq |
| − | 9 | II.1-D3-7-1 |  | Formation continue | (Restreinte) |
| − | 7 | II.1-D1-7-1 |  | Formation continue | Villeneuve |
| − | 7 | II.1-D1-7-1 |  | Formation continue | d'Ascq |
| − | 7 | II.1-D1-7-1 |  | Formation continue | (Maximale) |
| − | 8 | II.1-D2-7-1 |  | Formation continue | Villeneuve |
| − | 8 | II.1-D2-7-1 |  | Formation continue | d'Ascq |
| − | 8 | II.1-D2-7-1 |  | Formation continue | (Maximale) |
| − | 14 | II.1-D9-2 |  | Formation continue | urban planning |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de Lille |
| − | 10 | II.1-D5-3 | d'ingénieur Conception , | Formation continue | numériques , |
| − | 11 | II.1-D6-3 |  | Formation continue | , |
| − | 9 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de Lille |
| − | 8 | II.1-D3-1 |  | Formation continue | de Lille |
| − | 8 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | et génie |
| − | 13 | II.1-D8-2 |  | Formation continue | Engineering |
| − | 14 | II.1-D9-3 | d'ingénieur géomatique , | Formation continue | réprésentation |
| − | 12 | II.1-D7-3 |  | Formation continue | , Bioéconomie |
| − | 15 | II.1-D10-3 | d'ingénieur SYSTEMES | Formation continue | RESEAUX |
| − | 15 | II.1-D10-3 | INFORMATIQUES | Formation continue | CONNECTES |
| − | 13 | II.1-D8-3 |  | Formation continue | supply chain , |
| − | 7 | II.1-D2-3 |  | Formation continue | génie civil , |
| − | 7 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur | Formation continue | , Matériaux |
| − | 7 | II.1-D2-3 | (Mots clés) | Formation continue | , |
| − | 9 | II.1-D4-3 |  | Formation continue | optique , |
| − | 9 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation continue | Commerce B to |
| − | 8 | II.1-D3-3 | Caractéristiques du diplôme d'ingénieur | Formation continue | Automatique |
| − | 15 | II.1-D9-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 10 | II.1-D4-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 11 | II.1-D5-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 12 | II.1-D6-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 14 | II.1-D8-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 9 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 9 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 15 | II.1.D10 |  | Formation initiale sous statut d'apprenti | de l'université de Lille, spécialité |
| − | 14 | II.1.D9 |  | Formation initiale sous statut d'apprenti | de Lille de l'Université Lille, |
| − | 16 | II.1.D11 |  | Formation initiale sous statut d'apprenti | Lille, spécialité génie électrique |
| − | 9 | II.1.D4 |  | Formation initiale sous statut d'apprenti | l'Université Lille, spécialité |
| − | 7 | II.1.D2 |  | Formation initiale sous statut d'apprenti | l'Université Lille, spécialité |
| − | 8 | II.1.D3 |  | Formation initiale sous statut d'apprenti | l'Université Lille, spécialité |
| − | 14 | II.1-D9-1 | Ingénieur | Formation initiale sous statut d'apprenti | diplômé de l'Ecole polytechnique |
| − | 14 | II.1-D9-1 | de l'Université | Formation initiale sous statut d'apprenti | Lille, spécialité géomatique et génie |
| − | 15 | II.1-D10-1 | Ingénieur | Formation initiale sous statut d'apprenti | diplômé de l'école polytechnique |
| − | 15 | II.1-D10-1 | l'université de embarqués | Formation initiale sous statut d'apprenti | Lille, spécialité cybersécurité et |
| − | 16 | II.1-D11-1 | Ingénieur Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire de |
| − | 16 | II.1-D11-1 |  | Formation initiale sous statut d'apprenti | électrique et mécatronique |
| − | 14 | II.1-D9-2 |  | Formation initiale sous statut d'apprenti | Master Degree in Geomatics and |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 7 | II.1-D2-1 |  | Formation initiale sous statut d'apprenti | génie civil |
| − | 15 | II.1-D10-2 |  | Formation initiale sous statut d'apprenti | Things and Cybersecurity |
| − | 9 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 9 | II.1-D4-1 |  | Formation initiale sous statut d'apprenti | instrumentation |
| − | 8 | II.1-D3-1 |  | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 8 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | systèmes embarqués |
| − | 14 | II.1-D9-3 | d'ingénieur géomatique , | Formation initiale sous statut d'apprenti | ingénierie urbaine , aménagement , |
| − | 14 | II.1-D9-3 | spatiale , | Formation initiale sous statut d'apprenti | Modélisation 3D |
| − | 15 | II.1-D10-3 | d'ingénieur SYSTEMES | Formation initiale sous statut d'apprenti | EMBARQUES , COMMUNICATIONS , |
| − | 15 | II.1-D10-3 | INFORMATIQUES | Formation initiale sous statut d'apprenti | , CYBERSECURITE , OBJETS |
| − | 16 | II.1-D11-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | , ROBOTIQUE , |
| − | 14 | II.1-D9-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/40519 |
| − | 7 | II.1-D2-3 |  | Formation initiale sous statut d'apprenti | des ouvrages du |
| − | 7 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | d'opérations de construction |
| − | 7 | II.1-D2-3 | (Mots clés) | Formation initiale sous statut d'apprenti | et géologie de l'ingénieur |
| − | 15 | II.1-D10-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/40521 |
| − | 9 | II.1-D4-3 |  | Formation initiale sous statut d'apprenti | / électrique , Mesure |
| − | 9 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'apprenti | , Chaîne de mesures , |
| − | 8 | II.1-D3-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Informatique industrielle , |
| − | 8 | II.1-D3-3 | (Mots clés) | Formation initiale sous statut d'apprenti | , Internet des objets |
| − | 7 | II.1-D2-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/40746 |
| − | 9 | II.1-D4-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/40749 |
| − | 8 | II.1-D3-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/40521/ |
| − | 17 | II.1-D11-Exigence | Nom du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 17 | II.1-D11-Exigence | Niveau requis l'obtention du diplôme | Formation initiale sous statut d'apprenti | 785 |
| − | 15 | II.1-D9-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 14 | II.1-D8-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 13 | II.1-D7-8.a | Nom du(des) Exigence en anglais pour l'obtention test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 13 | II.1-D7-8.a | Niveau requis du diplôme | Formation initiale sous statut d'étudiant | 785 |
| − | 9 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 9 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 10 | II.1.D5 |  | Formation initiale sous statut d'étudiant | de Lille de l'Université Lille, |
| − | 11 | II.1.D6 |  | Formation initiale sous statut d'étudiant | de Lille de l'Université Lille, |
| − | 12 | II.1.D7 |  | Formation initiale sous statut d'étudiant | de Lille de l'Université Lille, |
| − | 16 | II.1.D11 |  | Formation initiale sous statut d'étudiant | universitaire de l'université de |
| − | 13 | II.1.D8 |  | Formation initiale sous statut d'étudiant | universitaire de Lille de l'Université |
| − | 9 | II.1.D4 |  | Formation initiale sous statut d'étudiant | universitaire de Lille de |
| − | 7 | II.1.D2 |  | Formation initiale sous statut d'étudiant | universitaire de Lille de |
| − | 8 | II.1.D3 |  | Formation initiale sous statut d'étudiant | universitaire de Lille de |
| − | 10 | II.1-D5-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 10 | II.1-D5-1 | de l'Université | Formation initiale sous statut d'étudiant | Lille, spécialité mécanique |
| − | 11 | II.1-D6-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 11 | II.1-D6-1 | de l'Université | Formation initiale sous statut d'étudiant | Lille, spécialité matériaux |
| − | 12 | II.1-D7-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 12 | II.1-D7-1 | de l'Université agroalimentaire | Formation initiale sous statut d'étudiant | Lille, spécialité génie biologique |
| − | 16 | II.1-D11-1 | Ingénieur Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'école |
| − | 16 | II.1-D11-1 |  | Formation initiale sous statut d'étudiant | l'université de Lille, spécialité génie |
| − | 13 | II.1-D8-1 | Ingénieur Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 13 | II.1-D8-1 | de | Formation initiale sous statut d'étudiant | l'Université Lille, spécialité génie |
| − | 10 | II.1-D5-2 |  | Formation initiale sous statut d'étudiant | Aeronautical Engineering |
| − | 11 | II.1-D6-2 |  | Formation initiale sous statut d'étudiant | Metallurgical, Polymer Engineering |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 7 | II.1-D2-1 |  | Formation initiale sous statut d'étudiant | de l'Université Lille, spécialité |
| − | 16 | II.1-D11-2 |  | Formation initiale sous statut d'étudiant | AND INDUSTRY 4.0 |
| − | 10 | II.1-D5-3 | d'ingénieur Conception , | Formation initiale sous statut d'étudiant | Dimensionnement , Simulations |
| − | 10 | II.1-D5-3 | Modélisation | Formation initiale sous statut d'étudiant | , Matériaux/Procédés de fabrication |
| − | 11 | II.1-D6-3 |  | Formation initiale sous statut d'étudiant | Polymères , Energie , Environnement |
| − | 9 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 9 | II.1-D4-1 |  | Formation initiale sous statut d'étudiant | de l'Université Lille, spécialité |
| − | 8 | II.1-D3-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 8 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | de l'Université Lille, spécialité |
| − | 8 | II.1-D3-1 |  | Formation initiale sous statut d'étudiant | électrique |
| − | 13 | II.1-D8-2 |  | Formation initiale sous statut d'étudiant | Master Degree in Industrial |
| − | 12 | II.1-D7-3 |  | Formation initiale sous statut d'étudiant | Qualité , Innovation , Biotechnologie |
| − | 7 | II.1-D2-2 |  | Formation initiale sous statut d'étudiant | Civil Engineering |
| − | 10 | II.1-D5-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/40540 |
| − | 11 | II.1-D6-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/40748 |
| − | 16 | II.1-D11-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | INDUSTRIE 4.0 , GENIE ELECTRIQUE |
| − | 16 | II.1-D11-3 | (Mots clés) | Formation initiale sous statut d'étudiant | AUTOMATISME , VEHICULE AUTONOME |
| − | 13 | II.1-D8-3 |  | Formation initiale sous statut d'étudiant | , Maintenance , Qualité , |
| − | 9 | II.1-D4-2 |  | Formation initiale sous statut d'étudiant | Instrumentation |
| − | 8 | II.1-D3-2 |  | Formation initiale sous statut d'étudiant | Computer Engineering |
| − | 12 | II.1-D7-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/40520 |
| − | 7 | II.1-D2-3 |  | Formation initiale sous statut d'étudiant | Conception et dimensionnement |
| − | 7 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Organisation et gestion |
| − | 7 | II.1-D2-3 | (Mots clés) | Formation initiale sous statut d'étudiant | et structures , Géotechnique |
| − | 7 | II.1-D2-3 |  | Formation initiale sous statut d'étudiant | Hydraulique et hydrologie |
| − | 13 | II.1-D8-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/40709 |
| − | 16 | II.1-D11-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/40955 |
| − | 9 | II.1-D4-3 |  | Formation initiale sous statut d'étudiant | Test et mesure électronique |
| − | 9 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'étudiant | Analyse physico-chimique |
| − | 9 | II.1-D4-3 |  | Formation initiale sous statut d'étudiant | B |
| − | 8 | II.1-D3-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Informatique embarquée , |
| − | 8 | II.1-D3-3 | (Mots clés) | Formation initiale sous statut d'étudiant | , Communication et réseaux |
| − | 17 | II.1-D11-Exigence | Nom du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 17 | II.1-D11-Exigence | Niveau requis l'obtention du diplôme | Formation initiale sous statut d'étudiant | 785 |
| − | 16 | II.1-D10-Exigence | Nom du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 16 | II.1-D10-Exigence | Niveau requis l'obtention du diplôme | Formation initiale sous statut d'étudiant | 785 |
| − | 10 | II.1-D4-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 11 | II.1-D5-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 12 | II.1-D6-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 3 | I.5 |  | Valeur | Lille) créée en 1985 des Systèmes de |
| + | 13 | II.1-D7-8.a | Nom du(des) test(s) | FISEA | TOEIC |
| + | 13 | II.1-D7-8.a | Niveau requis | FISEA | 785 |
| + | 13 | II.1-D7-7-1 | Site(s) où s'effectue la formation | FISEA | Villeneuve d'Ascq |
| + | 13 | II.1-D7-7-1 | Durée d'accréditation CTI | FISEA | 4 ans (Maximale) |
| + | 15 | II.1-D9-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 11 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 12 | II.1-D6-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 14 | II.1-D8-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 13 | II.1-D7-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 13 | II.1-D7-8.a | Niveau requis | Formation continue | 550 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation continue | 550 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation continue | 550 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation continue | 550 |
| + | 13 | II.1-D7-7-1 | Site(s) où s'effectue la formation | Formation continue | Villeneuve d'Ascq |
| + | 13 | II.1-D7-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 9 | II.1-D3-7-1 | Site(s) où s'effectue la formation | Formation continue | Villeneuve d'Ascq |
| + | 9 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation continue | 1 an (Restreinte) |
| + | 7 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation continue | Villeneuve d'Ascq |
| + | 7 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 8 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation continue | Villeneuve d'Ascq |
| + | 8 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 15 | II.1-D9-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 17 | II.1-D11-Exigence | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 17 | II.1-D11-Exigence | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 14 | II.1-D8-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 17 | II.1-D11-Exigence | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 17 | II.1-D11-Exigence | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 11 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 16 | II.1-D10-Exigence | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 16 | II.1-D10-Exigence | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 12 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 13 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 13 | II.1-D7-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 10 | II.1-D5-1 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité mécanique Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité mécanique |
| + | 11 | II.1-D6-1 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité matériaux Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité matériaux |
| + | 10 | II.1.D5 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité mécanique Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité mécanique |
| + | 11 | II.1.D6 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité matériaux Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité matériaux |
| + | 14 | II.1-D9-1 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité géomatique et génie urbain |
| + | 14 | II.1.D9 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité géomatique et génie urbain |
| + | 15 | II.1-D10-1 |  | Valeur | universitaire de l'université de Lille, spécialité cybersécurité Ingénieur diplômé de l'école polytechnique universitaire de l'université de Lille, spécialité cybersécurité et systèmes embarqués |
| + | 12 | II.1-D7-1 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité génie biologique et agroalimentaire |
| + | 15 | II.1.D10 |  | Valeur | universitaire de l'université de Lille, spécialité cybersécurité Ingénieur diplômé de l'école polytechnique universitaire de l'université de Lille, spécialité cybersécurité et systèmes embarqués |
| + | 12 | II.1.D7 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité génie biologique et agroalimentaire |
| + | 16 | II.1-D11-1 |  | Valeur | universitaire de l'université de Lille, spécialité génie électrique Ingénieur diplômé de l'école polytechnique universitaire de l'université de Lille, spécialité génie électrique et mécatronique |
| + | 16 | II.1.D11 |  | Valeur | universitaire de l'université de Lille, spécialité génie électrique Ingénieur diplômé de l'école polytechnique universitaire de l'université de Lille, spécialité génie électrique et mécatronique |
| + | 13 | II.1-D8-1 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité génie industriel |
| + | 13 | II.1.D8 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité génie industriel |
| + | 7 | II.1-D2-1 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité génie civil Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité génie civil |
| + | 7 | II.1.D2 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité génie civil Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité génie civil |
| + | 9 | II.1-D4-1 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité instrumentation |
| + | 9 | II.1.D4 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité instrumentation |
| + | 8 | II.1-D3-1 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité systèmes Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité systèmes embarqués et génie électrique |
| + | 8 | II.1.D3 |  | Valeur | universitaire de Lille de l'Université Lille, spécialité systèmes Ingénieur diplômé de l'Ecole polytechnique universitaire de Lille de l'Université Lille, spécialité systèmes embarqués et génie électrique |
| + | 10 | II.1-D5-2 |  | Valeur | Aerospace, Aeronautical Engineering |
| + | 11 | II.1-D6-2 |  | Valeur | Materials, Metallurgical, Polymer Engineering |
| + | 14 | II.1-D9-2 |  | Valeur | Engineering Master Degree in Geomatics and urban planning engineering |
| + | 10 | II.1-D5-3 |  | Valeur | Conception , Dimensionnement , Simulations numériques , Modélisation , Matériaux/Procédés de fabrication |
| + | 11 | II.1-D6-3 |  | Valeur | Métallurgie , Polymères , Energie , Environnement , EnvironnementTransports |
| + | 12 | II.1-D7-2 |  | Valeur | Food engineering |
| + | 15 | II.1-D10-2 |  | Valeur | Internet of Things and Cybersecurity |
| + | 16 | II.1-D11-2 |  | Valeur | ENERGY AND INDUSTRY 4.0 |
| + | 13 | II.1-D8-2 |  | Valeur | Engineering Master Degree in Industrial Engineering |
| + | 12 | II.1-D7-3 |  | Valeur | Production , Qualité , Innovation , Biotechnologie , Bioéconomie |
| + | 14 | II.1-D9-3 |  | Valeur | géomatique , ingénierie urbaine , aménagement , réprésentation spatiale , Modélisation 3D |
| + | 7 | II.1-D2-2 |  | Valeur | Civil Engineering |
| + | 15 | II.1-D10-3 |  | Valeur | SYSTEMES EMBARQUES , COMMUNICATIONS , RESEAUX INFORMATIQUES , CYBERSECURITE , OBJETS CONNECTES |
| + | 16 | II.1-D11-3 |  | Valeur | INDUSTRIE 4.0 , GENIE ELECTRIQUE , ROBOTIQUE , AUTOMATISME , VEHICULE AUTONOME |
| + | 13 | II.1-D8-3 |  | Valeur | Production , Maintenance , Qualité , supply chain , amélioration continue |
| + | 10 | II.1-D5-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40540 |
| + | 11 | II.1-D6-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40748 |
| + | 9 | II.1-D4-2 |  | Valeur | Instrumentation |
| + | 7 | II.1-D2-3 |  | Valeur | Conception et dimensionnement des ouvrages du génie civil , Organisation et gestion d'opérations de construction , Matériaux et structures , Géotechnique et géologie de l'ingénieur , Hydraulique et hydrologie |
| + | 8 | II.1-D3-2 |  | Valeur | Computer Engineering |
| + | 12 | II.1-D7-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40520 |
| + | 14 | II.1-D9-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40519 |
| + | 9 | II.1-D4-3 |  | Valeur | Test et mesure électronique / électrique , Mesure optique , Analyse physico-chimique , Chaîne de mesures , Commerce B to B |
| + | 15 | II.1-D10-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40521 |
| + | 16 | II.1-D11-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40955 |
| + | 13 | II.1-D8-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40709 |
| + | 8 | II.1-D3-3 |  | Valeur | Informatique embarquée , Informatique industrielle , Automatique , Communication et réseaux , Internet des objets |
| + | 8 | II.1-D3-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40521/ |
| + | 7 | II.1-D2-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40746 |
| + | 9 | II.1-D4-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40749 |
| + | 3 | I.5 |  | Valeur | * EUDIL (École Universitaire des Ingénieurs de Lille) créée en 1969 * IAAL (Institut AgroAlimentaire de Lille) créé en 1985 * IESP (Formation d'Ingénieurs d'Exploitation et des Systèmes de Production) créée en 1992 |

### LILLE-defi-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 24 | VII.8 |  | Valeur | 1ère année du cycle ingénieur (L3) : |
| − | 24 | VII.8 |  | Valeur | 2ème année du cycle ingénieur (M1) : |
| − | 24 | VII.8 |  | Valeur | 3ème année du cycle ingénieur (M2) : |
| + | 18 | V.4 | Si grandes disparités dans les formations, veuillez les détailler | En entreprise | M1 : 8 à 12 - M2 : 16 à 24 |
| + | 18 | V.4 | Si grandes disparités dans les formations, veuillez les détailler | En laboratoire public bac+2 | M1 : 8 à 12 - M2 : 16 à 24 |

### LYON-cti-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 12 | II.1-D6-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 12 | II.1-D6-8.a | l'obtention du diplôme Niveau requis | Formation continue | 550 |
| − | 10 | II.1-D4-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 8 | II.1-D2-7-1 |  | Formation continue | (Maximale) |
| − | 9 | II.1-D3-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 11 | II.1.D6 |  | Formation continue | informatique |
| − | 12 | II.1.D7 |  | Formation continue | universitaire de |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation continue | 550 |
| − | 10 | II.1.D5 |  | Formation continue | matériaux |
| − | 11 | II.1-D6-1 | Ingénieur | Formation continue | universitaire de |
| − | 12 | II.1-D6-7-1 |  | Formation continue | (Maximale) |
| − | 12 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | diplômé de |
| − | 12 | II.1-D7-1 |  | Formation continue | Lyon-I |
| − | 10 | II.1-D5-1 | Ingénieur | Formation continue | universitaire de |
| − | 11 | II.1-D6-3 | Conception et | Formation continue | Environnement |
| − | 11 | II.1-D6-3 | Répartis , d'ingénieur | Formation continue | , Systèmes |
| − | 10 | II.1-D5-2 |  | Formation continue | metallurgical, polymer |
| − | 10 | II.1-D5-3 | Caractérisation | Formation continue | surfaces , |
| − | 10 | II.1-D5-3 | d'ingénieur Procédés de | Formation continue | Assemblage de |
| − | 10 | II.1-D5-3 | multilatéraux , Eléments finis | Formation continue | et procédés |
| − | 9 | II.1.D4 |  | Formation continue | mécanique |
| − | 9 | II.1-D4-1 | Ingénieur | Formation continue | universitaire de |
| − | 9 | II.1-D4-3 | d'ingénieur Hydrodynamique | Formation continue | Vibrations , |
| − | 9 | II.1-D4-3 | Méthodes | Formation continue | , Acoustique |
| − | 8 | II.1.D3 |  | Formation continue | biomédical |
| − | 11 | II.1-D5-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 7 | II.1-D1-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 12 | II.1-D6-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 12 | II.1-D6-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 550 |
| − | 12 | II.1.D7 |  | Formation initiale sous statut d'apprenti | l'Ecole polytechnique |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 550 |
| − | 12 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Intrapreneuriat et Innovation, |
| − | 12 | II.1-D7-1 |  | Formation initiale sous statut d'apprenti | universitaire de l'université |
| − | 12 | II.1-D7-3 |  | Formation initiale sous statut d'apprenti | , Design thinking |
| − | 8 | II.1.D3 |  | Formation initiale sous statut d'apprenti | universitaire de l'université |
| − | 12 | II.1-D6-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 12 | II.1-D6-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 10 | II.1-D4-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 9 | II.1-D3-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 11 | II.1.D6 |  | Formation initiale sous statut d'étudiant | de l'université Lyon I, spécialité |
| − | 12 | II.1.D7 |  | Formation initiale sous statut d'étudiant | Innovation, diplômé de |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 10 | II.1.D5 |  | Formation initiale sous statut d'étudiant | de l'université Lyon I, spécialité |
| − | 11 | II.1-D6-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'École polytechnique |
| − | 11 | II.1-D6-1 | l'université | Formation initiale sous statut d'étudiant | Lyon I, spécialité informatique |
| − | 11 | II.1-D6-2 |  | Formation initiale sous statut d'étudiant | science |
| − | 12 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur spécialisé en |
| − | 12 | II.1-D7-1 |  | Formation initiale sous statut d'étudiant | l'Ecole polytechnique |
| − | 10 | II.1-D5-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'École polytechnique |
| − | 10 | II.1-D5-1 | l'université | Formation initiale sous statut d'étudiant | Lyon I, spécialité matériaux |
| − | 11 | II.1-D6-3 | Conception et | Formation initiale sous statut d'étudiant | Développement Informatique , |
| − | 11 | II.1-D6-3 | Répartis , d'ingénieur | Formation initiale sous statut d'étudiant | Logiciels Système , Aide à la décision |
| − | 11 | II.1-D6-3 | d'information | Formation initiale sous statut d'étudiant | , Logiciels réseau |
| − | 10 | II.1-D5-2 |  | Formation initiale sous statut d'étudiant | science and surface engineering, |
| − | 11 | II.1-D6-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/36354/ |
| − | 12 | II.1-D7-3 |  | Formation initiale sous statut d'étudiant | Entrepeneurship , Innovation |
| − | 10 | II.1-D5-3 | Caractérisation | Formation initiale sous statut d'étudiant | des surfaces , Modification des |
| − | 10 | II.1-D5-3 | d'ingénieur Procédés de | Formation initiale sous statut d'étudiant | mise en œuvre des matériaux , |
| − | 10 | II.1-D5-3 | multilatéraux , Eléments finis | Formation initiale sous statut d'étudiant | , Analyse des propriétés des matériaux |
| − | 9 | II.1.D4 |  | Formation initiale sous statut d'étudiant | de l'université Lyon I, spécialité |
| − | 10 | II.1-D5-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/39916/ |
| − | 9 | II.1-D4-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'École polytechnique |
| − | 9 | II.1-D4-1 | l'université | Formation initiale sous statut d'étudiant | Lyon I, spécialité mécanique |
| − | 9 | II.1-D4-2 |  | Formation initiale sous statut d'étudiant | engineering |
| − | 9 | II.1-D4-3 | d'ingénieur Hydrodynamique | Formation initiale sous statut d'étudiant | , Mécanique des Structures , |
| − | 9 | II.1-D4-3 | Méthodes | Formation initiale sous statut d'étudiant | numériques , Eléments finis , Energétique |
| − | 8 | II.1.D3 |  | Formation initiale sous statut d'étudiant | Lyon I, spécialité génie |
| − | 9 | II.1-D4-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/39567/ |
| − | 11 | II.1-D5-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D1-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 13 | II.1-D7-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 13 | II.1-D7-9 |  | Valeur | effectuant une césure, quelle |
| − | 13 | II.1-D7-10.a |  | Valeur | 618 |
| − | 13 | II.1-D7-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 13 | II.1-D7-11 |  | Valeur | Non |
| − | 13 | II.1-D7-7-1 |  | Valeur | 2022 |
| − | 13 | II.1-D7-8.a |  | Valeur | TOEIC 785 |
| − | 3 | I.5 |  | Valeur | !'Ingénieur de Lyon l'université Lyon 1 : 30 juin 2013 depuis le 01/01/2012) |
| − | 3 | I.8 |  | Valeur | 1 |
| − | 62 | IX.5 |  | Valeur | dans dans des ainsi au manifestations. une avec le engagement ce souhait à procédure 7 étudiants par la par la après accord |
| + | 11 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 12 | II.1-D6-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 12 | II.1-D6-8.a | Niveau requis | Formation continue | 550 |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 8 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 12 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation continue | 550 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 12 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 12 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 550 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 550 |
| + | 11 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 12 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 12 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 13 | II.1-D7-10.a |  | Formation initiale sous statut d'étudiant | 618 |
| + | 13 | II.1-D7-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 4 ans (Restreinte) |
| + | 13 | II.1-D7-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2022 |
| + | 13 | II.1-D7-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Villeurbanne |
| + | 13 | II.1-D7-11 |  | Formation initiale sous statut d'étudiant | Non |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 13 | II.1-D7-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 13 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 11 | II.1-D6-1 |  | Valeur | universitaire de l'université Lyon I, spécialité informatique Ingénieur diplômé de l'École polytechnique universitaire de l'université Lyon I, spécialité informatique |
| + | 11 | II.1.D6 |  | Valeur | universitaire de l'université Lyon I, spécialité informatique Ingénieur diplômé de l'École polytechnique universitaire de l'université Lyon I, spécialité informatique |
| + | 12 | II.1-D7-1 |  | Valeur | et Innovation, diplômé de l'Ecole polytechnique universitaire de Ingénieur spécialisé en Intrapreneuriat et Innovation, diplômé de l'Ecole polytechnique universitaire de l'université Lyon-I |
| + | 12 | II.1.D7 |  | Valeur | et Innovation, diplômé de l'Ecole polytechnique universitaire de Ingénieur spécialisé en Intrapreneuriat et Innovation, diplômé de l'Ecole polytechnique universitaire de l'université Lyon-I |
| + | 10 | II.1-D5-1 |  | Valeur | universitaire de l'université Lyon I, spécialité matériaux Ingénieur diplômé de l'École polytechnique universitaire de l'université Lyon I, spécialité matériaux |
| + | 10 | II.1.D5 |  | Valeur | universitaire de l'université Lyon I, spécialité matériaux Ingénieur diplômé de l'École polytechnique universitaire de l'université Lyon I, spécialité matériaux |
| + | 11 | II.1-D6-2 |  | Valeur | Computer science |
| + | 11 | II.1-D6-3 |  | Valeur | Conception et Développement Informatique , Environnement Répartis , Logiciels Système , Aide à la décision , Systèmes d'information , Logiciels réseau |
| + | 10 | II.1-D5-2 |  | Valeur | Materials science and surface engineering, metallurgical, polymer engineering |
| + | 12 | II.1-D7-3 |  | Valeur | Entrepeneurship , Innovation , Design thinking |
| + | 11 | II.1-D6-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/36354/ |
| + | 10 | II.1-D5-3 |  | Valeur | Caractérisation des surfaces , Modification des surfaces , Procédés de mise en œuvre des matériaux , Assemblage de multilatéraux , Analyse des propriétés des matériaux et procédés , Eléments finis |
| + | 9 | II.1-D4-1 |  | Valeur | universitaire de l'université Lyon I, spécialité mécanique Ingénieur diplômé de l'École polytechnique universitaire de l'université Lyon I, spécialité mécanique |
| + | 9 | II.1.D4 |  | Valeur | universitaire de l'université Lyon I, spécialité mécanique Ingénieur diplômé de l'École polytechnique universitaire de l'université Lyon I, spécialité mécanique |
| + | 10 | II.1-D5-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/39916/ |
| + | 9 | II.1-D4-2 |  | Valeur | Mechanical engineering |
| + | 9 | II.1-D4-3 |  | Valeur | Hydrodynamique , Mécanique des Structures , Vibrations , Méthodes numériques , Eléments finis , Energétique , Acoustique |
| + | 8 | II.1.D3 |  | Valeur | universitaire de l'université Lyon I, spécialité génie biomédical |
| + | 9 | II.1-D4-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/39567/ |
| + | 3 | I.5 |  | Valeur | Institut des Sciences et Techniques de !'Ingénieur de Lyon (ISTIL) : 01/09/1992 Ecole Polytechnique Universitaire de l'université Lyon 1 : 30 juin 2009 (repris par l'arrêté du 25 septembre 2013 NOR:ESRS1300301A) Polytech Lyon (membre du réseau Polytech depuis le 01/01/2012) |
| + | 3 | I.8 |  | Valeur | Université Claude Bernard Lyon 1 |
| + | 62 | IX.5 |  | Valeur | Polytech encourage l’engagement des élèves ingénieurs dans des activités bénévoles, au sein ou non d'associations dans des domaines variés. Les élèves ingénieurs participent ainsi au rayonnement de leur école à travers différentes manifestations. Un élève ingénieur est également en droit de demander une valorisation de ses compétences ou aptitudes en lien avec le diplôme préparé et acquises dans le cadre d’un engagement personnel. L’élève ingénieur doit être à l’initiative de ce souhait à bénéficier d’une telle valorisation et doit respecter la procédure arrêtée par l’établissement (circulaire n° 2017-146 du 7 septembre 2017). A Polytech Lyon, l’engagement des étudiants prend la forme de Poly’actions. Ces actions sont validées par la direction des études ; elles peuvent être proposées par la direction de l’école, ou par différentes associations, après accord de la direction. |
| + | 13 | II.1-D7-6 | 1 | Voie | Formation initiale sous statut d'étudiant |

### LYON-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 11 | II.1-D6-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 11 | II.1-D6-8.a | l'obtention du diplôme Niveau requis | Formation continue | 550 |
| − | 9 | II.1-D4-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 7 | II.1-D2-7-1 |  | Formation continue | (Maximale) |
| − | 8 | II.1-D3-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 10 | II.1.D6 |  | Formation continue | informatique |
| − | 11 | II.1.D7 |  | Formation continue | universitaire de |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation continue | 550 |
| − | 9 | II.1.D5 |  | Formation continue | matériaux |
| − | 10 | II.1-D6-1 | Ingénieur | Formation continue | universitaire de |
| − | 11 | II.1-D6-7-1 |  | Formation continue | (Maximale) |
| − | 11 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | diplômé de |
| − | 11 | II.1-D7-1 |  | Formation continue | Lyon-I |
| − | 9 | II.1-D5-1 | Ingénieur | Formation continue | universitaire de |
| − | 10 | II.1-D6-3 | Conception et | Formation continue | Environnement |
| − | 10 | II.1-D6-3 | Répartis , d'ingénieur | Formation continue | , Systèmes |
| − | 9 | II.1-D5-2 |  | Formation continue | metallurgical, polymer |
| − | 9 | II.1-D5-3 | Caractérisation | Formation continue | Procédés de mise |
| − | 9 | II.1-D5-3 | d'ingénieur en œuvre des | Formation continue | finis , |
| − | 9 | II.1-D5-3 | Assemblage | Formation continue | propriétés des |
| − | 8 | II.1.D4 |  | Formation continue | mécanique |
| − | 10 | II.1-D6-5 |  | Formation continue | (2026) |
| − | 8 | II.1-D4-1 | Ingénieur | Formation continue | universitaire de |
| − | 9 | II.1-D5-5 | Bienvenue en qualité | Formation continue | (2026), |
| − | 8 | II.1-D4-3 | Hydrodynamique | Formation continue | Vibrations , |
| − | 8 | II.1-D4-3 | Méthodes d'ingénieur Acoustique | Formation continue | Energétique et |
| − | 7 | II.1.D3 |  | Formation continue | biomédical |
| − | 10 | II.1-D5-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 6 | II.1-D1-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 11 | II.1-D6-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 11 | II.1-D6-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 11 | II.1.D7 |  | Formation initiale sous statut d'apprenti | l'Ecole polytechnique |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 550 |
| − | 11 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Intrapreneuriat et Innovation, |
| − | 11 | II.1-D7-1 |  | Formation initiale sous statut d'apprenti | universitaire de l'université |
| − | 11 | II.1-D7-3 |  | Formation initiale sous statut d'apprenti | , Design thinking |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'apprenti | universitaire de l'université |
| − | 11 | II.1-D6-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 11 | II.1-D6-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 9 | II.1-D4-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D3-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 10 | II.1.D6 |  | Formation initiale sous statut d'étudiant | de l'université Lyon I, spécialité |
| − | 11 | II.1.D7 |  | Formation initiale sous statut d'étudiant | Innovation, diplômé de |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 9 | II.1.D5 |  | Formation initiale sous statut d'étudiant | de l'université Lyon I, spécialité |
| − | 10 | II.1-D6-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'École polytechnique |
| − | 10 | II.1-D6-1 | l'université | Formation initiale sous statut d'étudiant | Lyon I, spécialité informatique |
| − | 10 | II.1-D6-2 |  | Formation initiale sous statut d'étudiant | science |
| − | 11 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur spécialisé en |
| − | 11 | II.1-D7-1 |  | Formation initiale sous statut d'étudiant | l'Ecole polytechnique |
| − | 9 | II.1-D5-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'École polytechnique |
| − | 9 | II.1-D5-1 | l'université | Formation initiale sous statut d'étudiant | Lyon I, spécialité matériaux |
| − | 10 | II.1-D6-3 | Conception et | Formation initiale sous statut d'étudiant | Développement Informatique , |
| − | 10 | II.1-D6-3 | Répartis , d'ingénieur | Formation initiale sous statut d'étudiant | Logiciels Système , Aide à la décision |
| − | 10 | II.1-D6-3 | d'information | Formation initiale sous statut d'étudiant | et logiciels réseau |
| − | 9 | II.1-D5-2 |  | Formation initiale sous statut d'étudiant | science and surface engineering, |
| − | 10 | II.1-D6-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/42231 |
| − | 11 | II.1-D7-3 |  | Formation initiale sous statut d'étudiant | Entrepeneurship , Innovation |
| − | 9 | II.1-D5-3 | Caractérisation | Formation initiale sous statut d'étudiant | et modification des surfaces , |
| − | 9 | II.1-D5-3 | d'ingénieur en œuvre des | Formation initiale sous statut d'étudiant | matériaux , Méthode des éléments |
| − | 9 | II.1-D5-3 | Assemblage | Formation initiale sous statut d'étudiant | de multilatéraux , Analyse des |
| − | 9 | II.1-D5-3 | matériaux et | Formation initiale sous statut d'étudiant | procédés |
| − | 8 | II.1.D4 |  | Formation initiale sous statut d'étudiant | de l'université Lyon I, spécialité |
| − | 10 | II.1-D6-5 |  | Formation initiale sous statut d'étudiant | France, Campus Région du Numérique |
| − | 9 | II.1-D5-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/42232 |
| − | 8 | II.1-D4-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'École polytechnique |
| − | 8 | II.1-D4-1 | l'université | Formation initiale sous statut d'étudiant | Lyon I, spécialité mécanique |
| − | 9 | II.1-D5-5 | Bienvenue en qualité | Formation initiale sous statut d'étudiant | France, Campus Région du Numérique |
| − | 9 | II.1-D5-5 | Eur-Ace et Académie | Formation initiale sous statut d'étudiant | Aéronautique et Spatiale |
| − | 8 | II.1-D4-2 |  | Formation initiale sous statut d'étudiant | engineering |
| − | 8 | II.1-D4-3 | Hydrodynamique | Formation initiale sous statut d'étudiant | , Mécanique des Structures , |
| − | 8 | II.1-D4-3 | Méthodes d'ingénieur Acoustique | Formation initiale sous statut d'étudiant | numériques et des éléments finis , |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'étudiant | Lyon I, spécialité génie |
| − | 8 | II.1-D4-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/42235 |
| − | 10 | II.1-D5-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 6 | II.1-D1-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 12 | II.1-D7-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 12 | II.1-D7-9 |  | Valeur | effectuant une césure, quelle |
| − | 12 | II.1-D7-10.a |  | Valeur | à l'école par l'apprenant diplôme (hors CVEC) - |
| − | 12 | II.1-D7-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 12 | II.1-D7-11 |  | Valeur | Non |
| − | 12 | II.1-D7-7-1 |  | Valeur | 2022 |
| − | 3 | I.5 |  | Valeur | de Lyon Lyon 1 depuis 2013 depuis le |
| − | 67 | IX.5 |  | Valeur | d’élus étudiant non qui un de la pourra |
| − | 12 | II.1-D7-8.a | Nom du(des) test(s) | Valeur | l'obtention du diplôme |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 11 | II.1-D6-8.a | Niveau requis | Formation continue | 550 |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 7 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 11 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation continue | 550 |
| + | 6 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 11 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 550 |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 11 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 12 | II.1-D7-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 4 ans (Restreinte) |
| + | 12 | II.1-D7-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2022 |
| + | 12 | II.1-D7-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Villeurbanne |
| + | 12 | II.1-D7-11 |  | Formation initiale sous statut d'étudiant | Non |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 6 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D6-1 |  | Valeur | universitaire de l'université Lyon I, spécialité informatique Ingénieur diplômé de l'École polytechnique universitaire de l'université Lyon I, spécialité informatique |
| + | 10 | II.1.D6 |  | Valeur | universitaire de l'université Lyon I, spécialité informatique Ingénieur diplômé de l'École polytechnique universitaire de l'université Lyon I, spécialité informatique |
| + | 11 | II.1-D7-1 |  | Valeur | et Innovation, diplômé de l'Ecole polytechnique universitaire de Ingénieur spécialisé en Intrapreneuriat et Innovation, diplômé de l'Ecole polytechnique universitaire de l'université Lyon-I |
| + | 11 | II.1.D7 |  | Valeur | et Innovation, diplômé de l'Ecole polytechnique universitaire de Ingénieur spécialisé en Intrapreneuriat et Innovation, diplômé de l'Ecole polytechnique universitaire de l'université Lyon-I |
| + | 9 | II.1-D5-1 |  | Valeur | universitaire de l'université Lyon I, spécialité matériaux Ingénieur diplômé de l'École polytechnique universitaire de l'université Lyon I, spécialité matériaux |
| + | 9 | II.1.D5 |  | Valeur | universitaire de l'université Lyon I, spécialité matériaux Ingénieur diplômé de l'École polytechnique universitaire de l'université Lyon I, spécialité matériaux |
| + | 10 | II.1-D6-2 |  | Valeur | Computer science |
| + | 10 | II.1-D6-3 |  | Valeur | Conception et Développement Informatique , Environnement Répartis , Logiciels Système , Aide à la décision , Systèmes d'information et logiciels réseau |
| + | 9 | II.1-D5-2 |  | Valeur | Materials science and surface engineering, metallurgical, polymer engineering |
| + | 10 | II.1-D6-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/42231 |
| + | 11 | II.1-D7-3 |  | Valeur | Entrepeneurship , Innovation , Design thinking |
| + | 9 | II.1-D5-3 |  | Valeur | Caractérisation et modification des surfaces , Procédés de mise en œuvre des matériaux , Méthode des éléments finis , Assemblage de multilatéraux , Analyse des propriétés des matériaux et procédés |
| + | 10 | II.1-D6-5 |  | Valeur | Bienvenue en France, Campus Région du Numérique (2026) |
| + | 8 | II.1-D4-1 |  | Valeur | universitaire de l'université Lyon I, spécialité mécanique Ingénieur diplômé de l'École polytechnique universitaire de l'université Lyon I, spécialité mécanique |
| + | 8 | II.1.D4 |  | Valeur | universitaire de l'université Lyon I, spécialité mécanique Ingénieur diplômé de l'École polytechnique universitaire de l'université Lyon I, spécialité mécanique |
| + | 9 | II.1-D5-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/42232 |
| + | 9 | II.1-D5-5 |  | Valeur | Bienvenue en France, Campus Région du Numérique (2026), Académie Aéronautique et Spatiale |
| + | 8 | II.1-D4-2 |  | Valeur | Mechanical engineering |
| + | 8 | II.1-D4-3 |  | Valeur | Hydrodynamique , Mécanique des Structures , Vibrations , Méthodes numériques et des éléments finis , Energétique et Acoustique |
| + | 7 | II.1.D3 |  | Valeur | universitaire de l'université Lyon I, spécialité génie biomédical |
| + | 8 | II.1-D4-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/42235 |
| + | 3 | I.5 |  | Valeur | Institut des Sciences et Techniques de l'Ingénieur de Lyon (ISTIL) : 01/09/1992 Ecole Polytechnique Universitaire de l'université Lyon 1 depuis 30 juin 2009 (repris par l'arrêté du 25 septembre 2013 NOR:ESRS1300301A) Polytech Lyon et membre du réseau Polytech depuis le 01/01/2012 |
| + | 67 | IX.5 |  | Valeur | compétences acquises dans le cadre des activités éligibles suivantes: bénévolat au sein d’une association, activités d’élus étudiants, activité professionnelle salariée ou non, engagement dans la réserve opérationnelle (armée, police nationale), engagement de sapeur-pompier volontaire, volontariat en mission de service civique, volontariat dans les armées, étudiant bénéficiant d’un statut particulier au sein de l’établissement (Sportif de Haut Niveau, Artiste de Haut Niveau, aidants familiaux...). Le dispositif de valorisation de l’engagement étudiant permet d’acquérir des compétences transversales non académiques (conduite de projet, gestion, communication, Economie Sociale et Solidaire, recherche de financements, organisation, management, comptabilité, de savoir-être…) qui favorisent l’insertion professionnelle. C’est aussi un plus sur un CV tout en menant à bien un projet significatif. Selon l’avis de la commission, la reconnaissance de l’engagement étudiant pourra donner lieu à l’inscription des PolyPoints et des compétences |
| + | 12 | II.1-D7-6 | 1 | Voie | Formation initiale sous statut d'étudiant |

### LYON-defi-2024.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 21 | VII.8 | 2 | Valeur | 0 |
| − | 21 | VII.8 | 4 | Valeur | 0 |
| − | 21 | VII.8 | 6 | Valeur | 0 |
| − | 21 | VII.8 | 1 | Valeur | 1ère année du cycle ingénieur (L3) : |
| − | 21 | VII.8 | 3 | Valeur | 2ème année du cycle ingénieur (M1) : |
| − | 21 | VII.8 | 5 | Valeur | 3ème année du cycle ingénieur (M2) : |
| + | 21 | VII.8 | 1ère année du cycle ingénieur (L3) | Valeur | 0 |
| + | 21 | VII.8 | 2ème année du cycle ingénieur (M1) | Valeur | 0 |
| + | 21 | VII.8 | 3ème année du cycle ingénieur (M2) | Valeur | 0 |

### MARSEILLE-cti-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 16 | II.1-D10-7-1 |  | FISEA | (Restreinte) |
| − | 12 | II.1-D6-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 12 | II.1-D6-8.a | l'obtention du diplôme Niveau requis | Formation continue | 785 |
| − | 9 | II.1-D3-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 8 | II.1-D2-7-1 |  | Formation continue | (Maximale) |
| − | 11 | II.1.D6 |  | Formation continue | – Marseille, |
| − | 13 | II.1.D8 |  | Formation continue | – Marseille, |
| − | 14 | II.1.D9 |  | Formation continue | spécialité |
| − | 12 | II.1.D7 |  | Formation continue | Marseille, |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation continue | 785 |
| − | 12 | II.1-D6-7-1 |  | Formation continue | (Maximale) |
| − | 16 | II.1-D10-7-1 |  | Formation continue | (Restreinte) |
| − | 11 | II.1-D6-1 | Ingénieur | Formation continue | universitaire de |
| − | 11 | II.1-D6-1 | Marseille de | Formation continue | informatique |
| − | 14 | II.1-D9-1 | Ingénieur | Formation continue | universitaire de |
| − | 14 | II.1-D9-1 | l'université | Formation continue | numériques |
| − | 13 | II.1-D8-1 | Ingénieur | Formation continue | universitaire de |
| − | 13 | II.1-D8-1 | Marseille de biologique | Formation continue | génie |
| − | 10 | II.1.D5 |  | Formation continue | – Marseille, |
| − | 12 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de |
| − | 12 | II.1-D7-1 |  | Formation continue | matériaux |
| − | 11 | II.1-D6-3 | d'ingénieur Conception | Formation continue | données , |
| − | 14 | II.1-D9-3 | d'ingénieur Systèmes | Formation continue | Electronique |
| − | 13 | II.1-D8-3 | Biotechnologie | Formation continue | protéines , |
| − | 13 | II.1-D8-3 | d'ingénieur Génie tissulaire | Formation continue | , Protéines à |
| − | 13 | II.1-D8-3 | usage | Formation continue | Bioproduits , |
| − | 10 | II.1-D5-1 | Ingénieur | Formation continue | universitaire de |
| − | 10 | II.1-D5-1 | Marseille de biomédical | Formation continue | génie |
| − | 12 | II.1-D7-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation continue | , Chemical |
| − | 9 | II.1.D4 |  | Formation continue | – Marseille, |
| − | 11 | II.1-D6-5 |  | Formation continue | HRS4R |
| − | 14 | II.1-D9-5 |  | Formation continue | HRS4R |
| − | 13 | II.1-D8-5 |  | Formation continue | HRS4R |
| − | 12 | II.1-D7-5 |  | Formation continue | HRS4R |
| − | 9 | II.1-D4-1 | Ingénieur | Formation continue | universitaire de |
| − | 9 | II.1-D4-1 | Marseille de | Formation continue | génie civil |
| − | 10 | II.1-D5-5 |  | Formation continue | HRS4R |
| − | 9 | II.1-D4-3 | Travaux publics | Formation continue | , Bureaux |
| − | 9 | II.1-D4-3 | d'études , d'ingénieur | Formation continue | Thermique , |
| − | 8 | II.1.D3 |  | Formation continue | Marseille, |
| − | 13 | II.1-D7-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 14 | II.1-D8-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 7 | II.1-D1-8.a | Nom du(des) du test(s) | Formation continue | 785 |
| − | 12 | II.1.D7 |  | Formation initiale sous statut d'apprenti | de l'Université d'Aix – |
| − | 12 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 12 | II.1-D7-1 |  | Formation initiale sous statut d'apprenti | d'Aix – Marseille, spécialité |
| − | 12 | II.1-D7-3 |  | Formation initiale sous statut d'apprenti | , , Life Cycle Analysis , |
| − | 12 | II.1-D7-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'apprenti | Materials , Glass/Ceramics |
| − | 12 | II.1-D7-3 |  | Formation initiale sous statut d'apprenti | , Surface / Interface |
| − | 12 | II.1-D7-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/37582/ |
| − | 12 | II.1-D7-5 |  | Formation initiale sous statut d'apprenti | France ***", CGE, Qualiopi, |
| − | 8 | II.1.D3 |  | Formation initiale sous statut d'apprenti | de l’Université d’Aix – |
| − | 12 | II.1-D6-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 12 | II.1-D6-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 9 | II.1-D3-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 11 | II.1.D6 |  | Formation initiale sous statut d'étudiant | de Marseille de l'Université d'Aix |
| − | 13 | II.1.D8 |  | Formation initiale sous statut d'étudiant | de Marseille de l’Université d’Aix |
| − | 14 | II.1.D9 |  | Formation initiale sous statut d'étudiant | de l'université d'Aix-Marseille, |
| − | 12 | II.1.D7 |  | Formation initiale sous statut d'étudiant | universitaire de Marseille |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 11 | II.1-D6-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 11 | II.1-D6-1 | Marseille de | Formation initiale sous statut d'étudiant | l'Université d'Aix – Marseille, spécialité |
| − | 14 | II.1-D9-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'École polytechnique |
| − | 14 | II.1-D9-1 | l'université | Formation initiale sous statut d'étudiant | d'Aix-Marseille, spécialité systèmes |
| − | 13 | II.1-D8-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l’Ecole polytechnique |
| − | 13 | II.1-D8-1 | Marseille de biologique | Formation initiale sous statut d'étudiant | l’Université d’Aix – Marseille, spécialité |
| − | 10 | II.1.D5 |  | Formation initiale sous statut d'étudiant | de Marseille de l'Université d'Aix |
| − | 12 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 12 | II.1-D7-1 |  | Formation initiale sous statut d'étudiant | Marseille de l'Université |
| − | 11 | II.1-D6-2 |  | Formation initiale sous statut d'étudiant | Engineering |
| − | 14 | II.1-D9-2 |  | Formation initiale sous statut d'étudiant | in Digital systems |
| − | 13 | II.1-D8-2 |  | Formation initiale sous statut d'étudiant | Engineering and Biotechnologies |
| − | 11 | II.1-D6-3 | d'ingénieur Conception | Formation initiale sous statut d'étudiant | logicielle , Réalité mixte , Science des |
| − | 11 | II.1-D6-3 | Développement | Formation initiale sous statut d'étudiant | d'applications , Informatique |
| − | 14 | II.1-D9-3 | d'ingénieur Systèmes | Formation initiale sous statut d'étudiant | numériques , Internet des objets , |
| − | 14 | II.1-D9-3 | embarquée , | Formation initiale sous statut d'étudiant | Systèmes embarqués , Big Data |
| − | 12 | II.1-D7-2 |  | Formation initiale sous statut d'étudiant | Materials Engineering |
| − | 13 | II.1-D8-3 | Biotechnologie | Formation initiale sous statut d'étudiant | , Génie biogénétique , Génie des |
| − | 13 | II.1-D8-3 | d'ingénieur Génie tissulaire | Formation initiale sous statut d'étudiant | et cellulaire , Immunotechnologie |
| − | 13 | II.1-D8-3 | usage | Formation initiale sous statut d'étudiant | thérapeutique , Bioprocédés , Qualité des |
| − | 13 | II.1-D8-3 | Conservation | Formation initiale sous statut d'étudiant | de la Biomasse , Génie Génétique |
| − | 10 | II.1-D5-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 10 | II.1-D5-1 | Marseille de biomédical | Formation initiale sous statut d'étudiant | l'Université d'Aix – Marseille, spécialité |
| − | 11 | II.1-D6-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/37579/ |
| − | 14 | II.1-D9-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/37578/ |
| − | 12 | II.1-D7-3 |  | Formation initiale sous statut d'étudiant | Chemical Physics , Mechanics |
| − | 12 | II.1-D7-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'étudiant | Sustainability , Bio-sourced |
| − | 12 | II.1-D7-3 |  | Formation initiale sous statut d'étudiant | Physics , Metals , Polymers |
| − | 9 | II.1.D4 |  | Formation initiale sous statut d'étudiant | de Marseille de l'Université d'Aix |
| − | 13 | II.1-D8-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/37933/ |
| − | 10 | II.1-D5-2 |  | Formation initiale sous statut d'étudiant | and Biomedical Engineering |
| − | 11 | II.1-D6-5 |  | Formation initiale sous statut d'étudiant | "Bienvenue en France ***", CGE, Qualiopi, |
| − | 14 | II.1-D9-5 |  | Formation initiale sous statut d'étudiant | "Bienvenue en France ***", CGE, Qualiopi, |
| − | 10 | II.1-D5-3 |  | Formation initiale sous statut d'étudiant | médicaux , Instrumentation |
| − | 13 | II.1-D8-5 |  | Formation initiale sous statut d'étudiant | "Bienvenue en France ***", CGE, Qualiopi, |
| − | 12 | II.1-D7-5 |  | Formation initiale sous statut d'étudiant | Le label "Bienvenue en |
| − | 9 | II.1-D4-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 9 | II.1-D4-1 | Marseille de | Formation initiale sous statut d'étudiant | l'Université d'Aix – Marseille, spécialité |
| − | 10 | II.1-D5-5 |  | Formation initiale sous statut d'étudiant | "Bienvenue en France ***", CGE, Qualiopi, |
| − | 9 | II.1-D4-3 | Travaux publics | Formation initiale sous statut d'étudiant | , Bâtiment Durable , Conception |
| − | 9 | II.1-D4-3 | d'études , d'ingénieur | Formation initiale sous statut d'étudiant | Structures , Ouvrages , Béton , BIM , |
| − | 9 | II.1-D4-3 | Conduite de | Formation initiale sous statut d'étudiant | Travaux |
| − | 8 | II.1.D3 |  | Formation initiale sous statut d'étudiant | universitaire de Marseille |
| − | 13 | II.1-D7-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 14 | II.1-D8-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D1-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 15 | II.1-D9-6 |  | Valeur | Formation initiale sous statut d'apprenti |
| − | 15 | II.1-D9-9 |  | Valeur | effectuant une césure, |
| − | 15 | II.1-D9-10.a |  | Valeur | préparation du diplôme - euros) |
| − | 15 | II.1-D9-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 15 | II.1-D9-11 |  | Valeur | Non |
| − | 15 | II.1-D9-7-1 |  | Valeur | 2027 |
| − | 15 | II.1-D9-8.a |  | Valeur | TOEIC 785 |
| + | 16 | II.1-D10-7-1 | Durée d'accréditation CTI | FISEA | 3 ans (Restreinte) |
| + | 13 | II.1-D7-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 14 | II.1-D8-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 12 | II.1-D6-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 12 | II.1-D6-8.a | Niveau requis | Formation continue | 785 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 16 | II.1-D10-7-1 | Durée d'accréditation CTI | Formation continue | 3 ans (Restreinte) |
| + | 12 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 8 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation continue | 785 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | 785 |
| + | 15 | II.1-D9-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 5 ans (Maximale) |
| + | 15 | II.1-D9-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'apprenti | 2027 |
| + | 15 | II.1-D9-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'apprenti | Marseille |
| + | 15 | II.1-D9-11 |  | Formation initiale sous statut d'apprenti | Non |
| + | 15 | II.1-D9-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 15 | II.1-D9-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 13 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 14 | II.1-D8-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 12 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 12 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 11 | II.1-D6-1 |  | Valeur | universitaire de Marseille de l'Université d'Aix – Marseille, Ingénieur diplômé de l'Ecole polytechnique universitaire de Marseille de l'Université d'Aix – Marseille, spécialité informatique |
| + | 14 | II.1-D9-1 |  | Valeur | universitaire de l'université d'Aix-Marseille, spécialité Ingénieur diplômé de l'École polytechnique universitaire de l'université d'Aix-Marseille, spécialité systèmes numériques |
| + | 11 | II.1.D6 |  | Valeur | universitaire de Marseille de l'Université d'Aix – Marseille, Ingénieur diplômé de l'Ecole polytechnique universitaire de Marseille de l'Université d'Aix – Marseille, spécialité informatique |
| + | 14 | II.1.D9 |  | Valeur | universitaire de l'université d'Aix-Marseille, spécialité Ingénieur diplômé de l'École polytechnique universitaire de l'université d'Aix-Marseille, spécialité systèmes numériques |
| + | 13 | II.1-D8-1 |  | Valeur | universitaire de Marseille de l’Université d’Aix – Marseille, Ingénieur diplômé de l’Ecole polytechnique universitaire de Marseille de l’Université d’Aix – Marseille, spécialité génie biologique |
| + | 13 | II.1.D8 |  | Valeur | universitaire de Marseille de l’Université d’Aix – Marseille, Ingénieur diplômé de l’Ecole polytechnique universitaire de Marseille de l’Université d’Aix – Marseille, spécialité génie biologique |
| + | 12 | II.1-D7-1 |  | Valeur | universitaire de Marseille de l'Université d'Aix – Marseille, Ingénieur diplômé de l'Ecole polytechnique universitaire de Marseille de l'Université d'Aix – Marseille, spécialité matériaux |
| + | 12 | II.1.D7 |  | Valeur | universitaire de Marseille de l'Université d'Aix – Marseille, Ingénieur diplômé de l'Ecole polytechnique universitaire de Marseille de l'Université d'Aix – Marseille, spécialité matériaux |
| + | 10 | II.1-D5-1 |  | Valeur | universitaire de Marseille de l'Université d'Aix – Marseille, Ingénieur diplômé de l'Ecole polytechnique universitaire de Marseille de l'Université d'Aix – Marseille, spécialité génie biomédical |
| + | 10 | II.1.D5 |  | Valeur | universitaire de Marseille de l'Université d'Aix – Marseille, Ingénieur diplômé de l'Ecole polytechnique universitaire de Marseille de l'Université d'Aix – Marseille, spécialité génie biomédical |
| + | 11 | II.1-D6-2 |  | Valeur | Computer Engineering |
| + | 14 | II.1-D9-2 |  | Valeur | Engineer degree in Digital systems |
| + | 13 | II.1-D8-2 |  | Valeur | Biological Engineering and Biotechnologies |
| + | 11 | II.1-D6-3 |  | Valeur | Conception logicielle , Réalité mixte , Science des données , Développement d'applications , Informatique |
| + | 14 | II.1-D9-3 |  | Valeur | Systèmes numériques , Internet des objets , Electronique embarquée , Systèmes embarqués , Big Data |
| + | 12 | II.1-D7-2 |  | Valeur | Materials Engineering |
| + | 13 | II.1-D8-3 |  | Valeur | Biotechnologie , Génie biogénétique , Génie des protéines , Génie tissulaire et cellulaire , Immunotechnologie , Protéines à usage thérapeutique , Bioprocédés , Qualité des Bioproduits , Conservation de la Biomasse , Génie Génétique |
| + | 12 | II.1-D7-3 |  | Valeur | Chemical Physics , Mechanics , , Life Cycle Analysis , Sustainability , Bio-sourced Materials , Glass/Ceramics , Chemical Physics , Metals , Polymers , Surface / Interface |
| + | 11 | II.1-D6-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37579/ |
| + | 14 | II.1-D9-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37578/ |
| + | 9 | II.1-D4-1 |  | Valeur | universitaire de Marseille de l'Université d'Aix – Marseille, Ingénieur diplômé de l'Ecole polytechnique universitaire de Marseille de l'Université d'Aix – Marseille, spécialité génie civil |
| + | 9 | II.1.D4 |  | Valeur | universitaire de Marseille de l'Université d'Aix – Marseille, Ingénieur diplômé de l'Ecole polytechnique universitaire de Marseille de l'Université d'Aix – Marseille, spécialité génie civil |
| + | 11 | II.1-D6-5 |  | Valeur | Le label "Bienvenue en France ***", CGE, Qualiopi, HRS4R |
| + | 14 | II.1-D9-5 |  | Valeur | Le label "Bienvenue en France ***", CGE, Qualiopi, HRS4R |
| + | 10 | II.1-D5-2 |  | Valeur | Bioengineering and Biomedical Engineering |
| + | 13 | II.1-D8-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37933/ |
| + | 12 | II.1-D7-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37582/ |
| + | 10 | II.1-D5-3 |  | Valeur | Dispositifs médicaux , Instrumentation |
| + | 13 | II.1-D8-5 |  | Valeur | Le label "Bienvenue en France ***", CGE, Qualiopi, HRS4R |
| + | 12 | II.1-D7-5 |  | Valeur | Le label "Bienvenue en France ***", CGE, Qualiopi, HRS4R |
| + | 10 | II.1-D5-5 |  | Valeur | Le label "Bienvenue en France ***", CGE, Qualiopi, HRS4R |
| + | 9 | II.1-D4-2 |  | Valeur | Civil Engineering |
| + | 9 | II.1-D4-3 |  | Valeur | Travaux publics , Bâtiment Durable , Conception , Bureaux d'études , Structures , Ouvrages , Béton , BIM , Thermique , Conduite de Travaux |
| + | 8 | II.1.D3 |  | Valeur | universitaire de Marseille de l’Université d’Aix – Marseille, |
| + | 15 | II.1-D9-6 | 1 | Voie | Formation initiale sous statut d'apprenti |

### MARSEILLE-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 15 | II.1-D10-Exigence | Nom du(des) Exigence en anglais pour l'obtention test(s) | FISEA | TOEIC |
| − | 15 | II.1-D10-Exigence | Niveau requis du diplôme | FISEA | 785 |
| − | 15 | II.1-D10-7-1 |  | FISEA | (Restreinte) |
| − | 15 | II.1-D10-Exigence | Nom du(des) Exigence en anglais pour l'obtention test(s) | Formation continue | TOEIC |
| − | 15 | II.1-D10-Exigence | Niveau requis du diplôme | Formation continue | 785 |
| − | 11 | II.1-D6-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 11 | II.1-D6-8.a | l'obtention du diplôme Niveau requis | Formation continue | 785 |
| − | 9 | II.1-D4-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 8 | II.1-D3-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 7 | II.1-D2-7-1 |  | Formation continue | (Maximale) |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation continue | 785 |
| − | 10 | II.1.D6 |  | Formation continue | spécialité |
| − | 13 | II.1.D9 |  | Formation continue | spécialité |
| − | 12 | II.1.D8 |  | Formation continue | spécialité génie |
| − | 11 | II.1.D7 |  | Formation continue | spécialité |
| − | 9 | II.1.D5 |  | Formation continue | spécialité génie |
| − | 11 | II.1-D6-7-1 |  | Formation continue | (Maximale) |
| − | 15 | II.1-D10-7-1 |  | Formation continue | (Restreinte) |
| − | 10 | II.1-D6-1 | Ingénieur | Formation continue | universitaire de |
| − | 13 | II.1-D9-1 | Ingénieur | Formation continue | universitaire de |
| − | 13 | II.1-D9-1 | l'université | Formation continue | numériques |
| − | 12 | II.1-D8-1 | Ingénieur | Formation continue | universitaire de |
| − | 12 | II.1-D8-1 | l'Université | Formation continue | biologique |
| − | 11 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de |
| − | 9 | II.1-D5-1 | Ingénieur | Formation continue | universitaire de |
| − | 9 | II.1-D5-1 | l'Université | Formation continue | biomédical |
| − | 10 | II.1-D6-3 | d'ingénieur Conception | Formation continue | données , |
| − | 13 | II.1-D9-3 | d'ingénieur Systèmes | Formation continue | Electronique |
| − | 12 | II.1-D8-3 | d'ingénieur Biotechnologie | Formation continue | protéines , |
| − | 8 | II.1.D4 |  | Formation continue | spécialité génie |
| − | 10 | II.1-D6-5 |  | Formation continue | HRS4R, |
| − | 13 | II.1-D9-5 |  | Formation continue | HRS4R, |
| − | 12 | II.1-D8-5 |  | Formation continue | HRS4R, |
| − | 11 | II.1-D7-5 | obtenus et date de fin (autres Accréditations ou labels de qualité | Formation continue | HRS4R, |
| − | 9 | II.1-D5-5 |  | Formation continue | HRS4R, |
| − | 8 | II.1-D4-1 | Ingénieur | Formation continue | universitaire de |
| − | 7 | II.1.D3 |  | Formation continue | spécialité |
| − | 8 | II.1-D4-3 | d'ingénieur Travaux publics | Formation continue | , Bureaux |
| − | 10 | II.1-D5-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 13 | II.1-D8-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 12 | II.1-D7-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 6 | II.1-D1-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 15 | II.1-D10-Exigence | Nom du(des) Exigence en anglais pour l'obtention test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 15 | II.1-D10-Exigence | Niveau requis du diplôme | Formation initiale sous statut d'apprenti | 785 |
| − | 11 | II.1-D6-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 11 | II.1-D6-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 11 | II.1.D7 |  | Formation initiale sous statut d'apprenti | d'Aix – Marseille, |
| − | 11 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 11 | II.1-D7-1 |  | Formation initiale sous statut d'apprenti | spécialité matériaux |
| − | 11 | II.1-D7-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | , , Life Cycle Analysis , |
| − | 11 | II.1-D7-3 | (Mots clés) | Formation initiale sous statut d'apprenti | Materials |
| − | 11 | II.1-D7-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/37582/ |
| − | 11 | II.1-D7-5 | obtenus et date de fin (autres Accréditations ou labels de qualité | Formation initiale sous statut d'apprenti | France ***", CGE, Qualiopi, |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'apprenti | d'Aix – Marseille, |
| − | 11 | II.1-D6-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 11 | II.1-D6-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 9 | II.1-D4-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D3-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 10 | II.1.D6 |  | Formation initiale sous statut d'étudiant | de l'Université d'Aix – Marseille, |
| − | 13 | II.1.D9 |  | Formation initiale sous statut d'étudiant | de l'université d'Aix-Marseille, |
| − | 12 | II.1.D8 |  | Formation initiale sous statut d'étudiant | de l'Université d'Aix – Marseille, |
| − | 11 | II.1.D7 |  | Formation initiale sous statut d'étudiant | universitaire de l'Université |
| − | 9 | II.1.D5 |  | Formation initiale sous statut d'étudiant | de l'Université d'Aix – Marseille, |
| − | 10 | II.1-D6-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 10 | II.1-D6-1 | l'Université | Formation initiale sous statut d'étudiant | d'Aix – Marseille, spécialité informatique |
| − | 13 | II.1-D9-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'École polytechnique |
| − | 13 | II.1-D9-1 | l'université | Formation initiale sous statut d'étudiant | d'Aix-Marseille, spécialité systèmes |
| − | 12 | II.1-D8-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 12 | II.1-D8-1 | l'Université | Formation initiale sous statut d'étudiant | d'Aix – Marseille, spécialité génie |
| − | 10 | II.1-D6-2 |  | Formation initiale sous statut d'étudiant | Engineering |
| − | 13 | II.1-D9-2 |  | Formation initiale sous statut d'étudiant | in Digital systems |
| − | 12 | II.1-D8-2 |  | Formation initiale sous statut d'étudiant | Engineering and Biotechnologies |
| − | 11 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 11 | II.1-D7-1 |  | Formation initiale sous statut d'étudiant | l'Université d'Aix – Marseille, |
| − | 9 | II.1-D5-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 9 | II.1-D5-1 | l'Université | Formation initiale sous statut d'étudiant | d'Aix – Marseille, spécialité génie |
| − | 10 | II.1-D6-3 | d'ingénieur Conception | Formation initiale sous statut d'étudiant | logicielle , Réalité mixte , Science des |
| − | 10 | II.1-D6-3 | Développement | Formation initiale sous statut d'étudiant | d'applications , Informatique |
| − | 13 | II.1-D9-3 | d'ingénieur Systèmes | Formation initiale sous statut d'étudiant | numériques , Internet des objets , |
| − | 13 | II.1-D9-3 | embarquée , | Formation initiale sous statut d'étudiant | Systèmes embarqués , Big Data |
| − | 12 | II.1-D8-3 | d'ingénieur Biotechnologie | Formation initiale sous statut d'étudiant | , Génie biogénétique , Génie des |
| − | 12 | II.1-D8-3 | Génie tissulaire | Formation initiale sous statut d'étudiant | et cellulaire , Immunotechnologie |
| − | 11 | II.1-D7-2 |  | Formation initiale sous statut d'étudiant | Materials Engineering |
| − | 9 | II.1-D5-2 |  | Formation initiale sous statut d'étudiant | and Biomedical Engineering |
| − | 10 | II.1-D6-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/37579/ |
| − | 13 | II.1-D9-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/37578/ |
| − | 12 | II.1-D8-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/37933/ |
| − | 11 | II.1-D7-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Chemical Physics , Mechanics |
| − | 11 | II.1-D7-3 | (Mots clés) | Formation initiale sous statut d'étudiant | Sustainability , Bio-sourced |
| − | 9 | II.1-D5-3 |  | Formation initiale sous statut d'étudiant | médicaux , Instrumentation |
| − | 8 | II.1.D4 |  | Formation initiale sous statut d'étudiant | de l'Université d'Aix – Marseille, |
| − | 10 | II.1-D6-5 |  | Formation initiale sous statut d'étudiant | "Bienvenue en France ***", CGE, Qualiopi, |
| − | 13 | II.1-D9-5 |  | Formation initiale sous statut d'étudiant | "Bienvenue en France ***", CGE, Qualiopi, |
| − | 12 | II.1-D8-5 |  | Formation initiale sous statut d'étudiant | "Bienvenue en France ***", CGE, Qualiopi, |
| − | 9 | II.1-D5-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/37926 |
| − | 11 | II.1-D7-5 | obtenus et date de fin (autres Accréditations ou labels de qualité | Formation initiale sous statut d'étudiant | Le label "Bienvenue en |
| − | 11 | II.1-D7-5 | qu'accréditation CTI, label Eur-Ace et labels Développement Durable) | Formation initiale sous statut d'étudiant | EFQM*** |
| − | 9 | II.1-D5-5 |  | Formation initiale sous statut d'étudiant | "Bienvenue en France ***", CGE, Qualiopi, |
| − | 8 | II.1-D4-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 8 | II.1-D4-1 | l'Université | Formation initiale sous statut d'étudiant | d'Aix – Marseille, spécialité génie civil |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'étudiant | universitaire de l'Université |
| − | 8 | II.1-D4-3 | d'ingénieur Travaux publics | Formation initiale sous statut d'étudiant | , Bâtiment Durable , Conception |
| − | 8 | II.1-D4-3 | d'études , | Formation initiale sous statut d'étudiant | Structures |
| − | 8 | II.1-D4-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/40042/ |
| − | 10 | II.1-D5-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 13 | II.1-D8-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 12 | II.1-D7-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 6 | II.1-D1-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 14 | II.1-D9-6 |  | Valeur | Formation initiale sous statut d'apprenti |
| − | 14 | II.1-D9-9 |  | Valeur | effectuant une césure, |
| − | 14 | II.1-D9-10.a |  | Valeur | à l'école par l'apprenant diplôme (hors CVEC) - |
| − | 14 | II.1-D9-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 14 | II.1-D9-11 |  | Valeur | Non |
| − | 14 | II.1-D9-7-1 |  | Valeur | 2027 |
| − | 14 | II.1-D9-8.a |  | Valeur | TOEIC 785 |
| + | 15 | II.1-D10-Exigence | Nom du(des) test(s) | FISEA | TOEIC |
| + | 15 | II.1-D10-Exigence | Niveau requis | FISEA | 785 |
| + | 15 | II.1-D10-7-1 | Durée d'accréditation CTI | FISEA | 3 ans (Restreinte) |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 13 | II.1-D8-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 12 | II.1-D7-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 15 | II.1-D10-Exigence | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 15 | II.1-D10-Exigence | Niveau requis | Formation continue | 785 |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 11 | II.1-D6-8.a | Niveau requis | Formation continue | 785 |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 7 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 15 | II.1-D10-7-1 | Durée d'accréditation CTI | Formation continue | 3 ans (Restreinte) |
| + | 11 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation continue | 785 |
| + | 6 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 15 | II.1-D10-Exigence | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 15 | II.1-D10-Exigence | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 11 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 14 | II.1-D9-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 5 ans (Maximale) |
| + | 14 | II.1-D9-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'apprenti | 2027 |
| + | 14 | II.1-D9-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'apprenti | Marseille |
| + | 14 | II.1-D9-11 |  | Formation initiale sous statut d'apprenti | Non |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 14 | II.1-D9-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 14 | II.1-D9-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 13 | II.1-D8-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 12 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 11 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 6 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D6-1 |  | Valeur | universitaire de l'Université d'Aix – Marseille, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université d'Aix – Marseille, spécialité informatique |
| + | 12 | II.1-D8-1 |  | Valeur | universitaire de l'Université d'Aix – Marseille, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université d'Aix – Marseille, spécialité génie biologique |
| + | 13 | II.1-D9-1 |  | Valeur | universitaire de l'université d'Aix-Marseille, spécialité Ingénieur diplômé de l'École polytechnique universitaire de l'université d'Aix-Marseille, spécialité systèmes numériques |
| + | 10 | II.1.D6 |  | Valeur | universitaire de l'Université d'Aix – Marseille, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université d'Aix – Marseille, spécialité informatique |
| + | 12 | II.1.D8 |  | Valeur | universitaire de l'Université d'Aix – Marseille, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université d'Aix – Marseille, spécialité génie biologique |
| + | 13 | II.1.D9 |  | Valeur | universitaire de l'université d'Aix-Marseille, spécialité Ingénieur diplômé de l'École polytechnique universitaire de l'université d'Aix-Marseille, spécialité systèmes numériques |
| + | 11 | II.1-D7-1 |  | Valeur | universitaire de l'Université d'Aix – Marseille, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université d'Aix – Marseille, spécialité matériaux |
| + | 11 | II.1.D7 |  | Valeur | universitaire de l'Université d'Aix – Marseille, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université d'Aix – Marseille, spécialité matériaux |
| + | 9 | II.1-D5-1 |  | Valeur | universitaire de l'Université d'Aix – Marseille, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université d'Aix – Marseille, spécialité génie biomédical |
| + | 9 | II.1.D5 |  | Valeur | universitaire de l'Université d'Aix – Marseille, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université d'Aix – Marseille, spécialité génie biomédical |
| + | 10 | II.1-D6-2 |  | Valeur | Computer Engineering |
| + | 12 | II.1-D8-2 |  | Valeur | Biological Engineering and Biotechnologies |
| + | 13 | II.1-D9-2 |  | Valeur | Engineer degree in Digital systems |
| + | 10 | II.1-D6-3 |  | Valeur | Conception logicielle , Réalité mixte , Science des données , Développement d'applications , Informatique |
| + | 12 | II.1-D8-3 |  | Valeur | Biotechnologie , Génie biogénétique , Génie des protéines , Génie tissulaire et cellulaire , Immunotechnologie |
| + | 13 | II.1-D9-3 |  | Valeur | Systèmes numériques , Internet des objets , Electronique embarquée , Systèmes embarqués , Big Data |
| + | 11 | II.1-D7-2 |  | Valeur | Materials Engineering |
| + | 9 | II.1-D5-2 |  | Valeur | Bioengineering and Biomedical Engineering |
| + | 10 | II.1-D6-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37579/ |
| + | 12 | II.1-D8-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37933/ |
| + | 13 | II.1-D9-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37578/ |
| + | 11 | II.1-D7-3 |  | Valeur | Chemical Physics , Mechanics , , Life Cycle Analysis , Sustainability , Bio-sourced Materials |
| + | 9 | II.1-D5-3 |  | Valeur | Dispositifs médicaux , Instrumentation |
| + | 8 | II.1-D4-1 |  | Valeur | universitaire de l'Université d'Aix – Marseille, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université d'Aix – Marseille, spécialité génie civil |
| + | 8 | II.1.D4 |  | Valeur | universitaire de l'Université d'Aix – Marseille, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université d'Aix – Marseille, spécialité génie civil |
| + | 10 | II.1-D6-5 |  | Valeur | Le label "Bienvenue en France ***", CGE, Qualiopi, HRS4R, EFQM*** |
| + | 12 | II.1-D8-5 |  | Valeur | Le label "Bienvenue en France ***", CGE, Qualiopi, HRS4R, EFQM*** |
| + | 13 | II.1-D9-5 |  | Valeur | Le label "Bienvenue en France ***", CGE, Qualiopi, HRS4R, EFQM*** |
| + | 11 | II.1-D7-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37582/ |
| + | 9 | II.1-D5-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37926 |
| + | 11 | II.1-D7-5 |  | Valeur | Le label "Bienvenue en France ***", CGE, Qualiopi, HRS4R, EFQM*** |
| + | 9 | II.1-D5-5 |  | Valeur | Le label "Bienvenue en France ***", CGE, Qualiopi, HRS4R, EFQM*** |
| + | 7 | II.1.D3 |  | Valeur | universitaire de l'Université d'Aix – Marseille, spécialité |
| + | 8 | II.1-D4-2 |  | Valeur | Civil Engineering |
| + | 8 | II.1-D4-3 |  | Valeur | Travaux publics , Bâtiment Durable , Conception , Bureaux d'études , Structures |
| + | 8 | II.1-D4-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40042/ |
| + | 14 | II.1-D9-6 | 1 | Voie | Formation initiale sous statut d'apprenti |

### MARSEILLE-defi-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 21 | VII.8 |  | Valeur | 1ère année du cycle ingénieur (L3) : |
| − | 21 | VII.8 |  | Valeur | 2ème année du cycle ingénieur (M1) : |
| − | 21 | VII.8 |  | Valeur | 3ème année du cycle ingénieur (M2) : |

### MONTPELLIER-cti-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 15 | II.1-D5-8.a | du(des) Nom Exigence en test(s) | Formation continue | TOEIC |
| − | 15 | II.1-D5-8.a | anglais pour l'obtention du diplôme Niveau | Formation continue | Le niveau visé est le niveau C1 défini par |
| − | 15 | II.1-D5-8.a | requis | Formation continue | le "cadre européen" du Conseil de |
| − | 16 | II.1-D6-7-1 | s'effectue la Site(s) où formation | Formation continue | Montpellier |
| − | 10 | II.1-D2-8.a | du(des) Nom Exigence test(s) | Formation continue | TOEIC |
| − | 10 | II.1-D2-8.a | pour en anglais | Formation continue | Le niveau visé est le niveau |
| − | 10 | II.1-D2-8.a | l'obtention Niveau | Formation continue | C1 défini par le "cadre |
| − | 10 | II.1-D2-8.a | du diplôme requis | Formation continue | européen" du Conseil de |
| − | 10 | II.1-D2-8.a |  | Formation continue | l'Europe. le niveau requis est |
| − | 12 | II.1-D3-8.a | du(des) Nom Exigence test(s) | Formation continue | TOEIC |
| − | 12 | II.1-D3-8.a | pour en anglais | Formation continue | Le niveau visé est le niveau |
| − | 12 | II.1-D3-8.a | l'obtention Niveau | Formation continue | C1 défini par le "cadre |
| − | 12 | II.1-D3-8.a | du diplôme requis | Formation continue | européen" du Conseil de |
| − | 12 | II.1-D3-8.a |  | Formation continue | l'Europe. le niveau requis est |
| − | 8 | II.1-D1-8.a | du(des) Nom Exigence test(s) | Formation continue | TOEIC |
| − | 8 | II.1-D1-8.a | pour en anglais | Formation continue | Le niveau visé est le niveau |
| − | 8 | II.1-D1-8.a | l'obtention Niveau | Formation continue | C1 défini par le "cadre |
| − | 8 | II.1-D1-8.a | du diplôme requis | Formation continue | européen" du Conseil de |
| − | 8 | II.1-D1-8.a |  | Formation continue | l'Europe. le niveau requis est |
| − | 15 | II.1-D5-8.b |  | Formation continue | l'Europe. le niveau requis est le niveau B2 |
| − | 15 | II.1-D5-8.b | 2ème langue obligatoire | Formation continue | Oui |
| − | 16 | II.1-D6-8.a | du(des) Nom Exigence test(s) | Formation continue | TOEIC |
| − | 16 | II.1-D6-8.a | pour en anglais | Formation continue | Le niveau visé est le niveau |
| − | 16 | II.1-D6-8.a | l'obtention Niveau | Formation continue | C1 défini par le "cadre |
| − | 16 | II.1-D6-8.a | du diplôme requis | Formation continue | européen" du Conseil de |
| − | 16 | II.1-D6-8.a |  | Formation continue | l'Europe. le niveau requis est |
| − | 13 | II.1-D4-7-1 | universitaire Dernière rentrée accréditée | Formation continue | 2025 |
| − | 10 | II.1-D2-8.b |  | Formation continue | le niveau B2 |
| − | 10 | II.1-D2-8.b | 2ème langue obligatoire | Formation continue | Oui |
| − | 12 | II.1-D3-8.b |  | Formation continue | le niveau B2 |
| − | 12 | II.1-D3-8.b | 2ème langue obligatoire | Formation continue | Oui |
| − | 8 | II.1-D1-8.b |  | Formation continue | le niveau B2 |
| − | 8 | II.1-D1-8.b | 2ème langue obligatoire | Formation continue | Oui |
| − | 13 | II.1-D4-8.a | du(des) Nom Exigence en test(s) | Formation continue | TOEIC |
| − | 13 | II.1-D4-8.a | anglais pour l'obtention du diplôme Niveau | Formation continue | Le niveau visé est le niveau C1 défini par |
| − | 13 | II.1-D4-8.a | requis | Formation continue | le "cadre européen" du Conseil de |
| − | 16 | II.1-D6-8.b |  | Formation continue | le niveau B2 |
| − | 16 | II.1-D6-8.b | 2ème langue obligatoire | Formation continue | Oui |
| − | 13 | II.1-D4-8.b |  | Formation continue | l'Europe. le niveau requis est le niveau B2 |
| − | 13 | II.1-D4-8.b | 2ème langue obligatoire | Formation continue | Oui |
| − | 15 | II.1-D5-7-1 | universitaire Dernière rentrée accréditée | Formation continue | 2025 |
| − | 15 | II.1.D6 |  | Formation continue | Montpellier de l'université de Montpellier, |
| − | 10 | II.1-D2-7-1 | s'effectue la Site(s) où formation | Formation continue | Montpellier |
| − | 12 | II.1-D3-7-1 | s'effectue la Site(s) où formation | Formation continue | Montpellier |
| − | 8 | II.1-D1-7-1 | s'effectue la Site(s) où formation | Formation continue | Montpellier |
| − | 15 | II.1-D6-1 |  | Formation continue | l'Ecole polytechnique universitaire de |
| − | 15 | II.1-D6-1 |  | Formation continue | de Montpellier, spécialité mécanique |
| − | 15 | II.1-D6-2 |  | Formation continue | in Mechanical engineering |
| − | 10 | II.1.D3 |  | Formation continue | l'université de Montpellier, |
| − | 12 | II.1.D4 | Ingénieur diplômé | Formation continue | l'université de Montpellier, |
| − | 8 | II.1.D2 | Ingénieur diplômé | Formation continue | l'université de Montpellier, |
| − | 15 | II.1-D6-3 |  | Formation continue | continus , Comportement des matériaux |
| − | 15 | II.1-D6-3 | Caractéristiques du | Formation continue | en mécanique , Soudage et |
| − | 15 | II.1-D6-3 | (Mots clés) | Formation continue | Maintenance industrielle et nucléaire , |
| − | 15 | II.1-D6-3 |  | Formation continue | couplés |
| − | 16 | II.1-D6-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'apprenti | Nimes |
| − | 10 | II.1-D2-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 10 | II.1-D2-8.a | pour en anglais | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau |
| − | 10 | II.1-D2-8.a | l'obtention Niveau | Formation initiale sous statut d'apprenti | C1 défini par le "cadre |
| − | 10 | II.1-D2-8.a | du diplôme requis | Formation initiale sous statut d'apprenti | européen" du Conseil de |
| − | 10 | II.1-D2-8.a |  | Formation initiale sous statut d'apprenti | l'Europe. le niveau requis est |
| − | 12 | II.1-D3-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 12 | II.1-D3-8.a | pour en anglais | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau |
| − | 12 | II.1-D3-8.a | l'obtention Niveau | Formation initiale sous statut d'apprenti | C1 défini par le "cadre |
| − | 12 | II.1-D3-8.a | du diplôme requis | Formation initiale sous statut d'apprenti | européen" du Conseil de |
| − | 12 | II.1-D3-8.a |  | Formation initiale sous statut d'apprenti | l'Europe. le niveau requis est |
| − | 8 | II.1-D1-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 8 | II.1-D1-8.a | pour en anglais | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau |
| − | 8 | II.1-D1-8.a | l'obtention Niveau | Formation initiale sous statut d'apprenti | C1 défini par le "cadre |
| − | 8 | II.1-D1-8.a | du diplôme requis | Formation initiale sous statut d'apprenti | européen" du Conseil de |
| − | 8 | II.1-D1-8.a |  | Formation initiale sous statut d'apprenti | l'Europe. le niveau requis est |
| − | 16 | II.1-D6-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 16 | II.1-D6-8.a | pour en anglais | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau |
| − | 16 | II.1-D6-8.a | l'obtention Niveau | Formation initiale sous statut d'apprenti | C1 défini par le "cadre |
| − | 16 | II.1-D6-8.a | du diplôme requis | Formation initiale sous statut d'apprenti | européen" du Conseil de |
| − | 16 | II.1-D6-8.a |  | Formation initiale sous statut d'apprenti | l'Europe. le niveau requis est |
| − | 10 | II.1-D2-8.b |  | Formation initiale sous statut d'apprenti | le niveau B2 |
| − | 12 | II.1-D3-8.b |  | Formation initiale sous statut d'apprenti | le niveau B2 |
| − | 8 | II.1-D1-8.b |  | Formation initiale sous statut d'apprenti | le niveau B2 |
| − | 16 | II.1-D6-8.b |  | Formation initiale sous statut d'apprenti | le niveau B2 |
| − | 10 | II.1-D2-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'apprenti | Montpellier |
| − | 12 | II.1-D3-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'apprenti | Montpellier |
| − | 8 | II.1-D1-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'apprenti | Montpellier |
| − | 10 | II.1.D3 |  | Formation initiale sous statut d'apprenti | universitaire de Montpellier de |
| − | 12 | II.1.D4 | Ingénieur diplômé | Formation initiale sous statut d'apprenti | universitaire de Montpellier de |
| − | 8 | II.1.D2 | Ingénieur diplômé | Formation initiale sous statut d'apprenti | universitaire de Montpellier de |
| − | 15 | II.1-D5-8.a | du(des) Nom Exigence en test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 15 | II.1-D5-8.a | anglais pour l'obtention du diplôme Niveau | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par |
| − | 15 | II.1-D5-8.a | requis | Formation initiale sous statut d'étudiant | le "cadre européen" du Conseil de |
| − | 16 | II.1-D6-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'étudiant | Montpellier |
| − | 10 | II.1-D2-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 10 | II.1-D2-8.a | pour en anglais | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau |
| − | 10 | II.1-D2-8.a | l'obtention Niveau | Formation initiale sous statut d'étudiant | C1 défini par le "cadre |
| − | 10 | II.1-D2-8.a | du diplôme requis | Formation initiale sous statut d'étudiant | européen" du Conseil de |
| − | 10 | II.1-D2-8.a |  | Formation initiale sous statut d'étudiant | l'Europe. le niveau requis est |
| − | 12 | II.1-D3-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 12 | II.1-D3-8.a | pour en anglais | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau |
| − | 12 | II.1-D3-8.a | l'obtention Niveau | Formation initiale sous statut d'étudiant | C1 défini par le "cadre |
| − | 12 | II.1-D3-8.a | du diplôme requis | Formation initiale sous statut d'étudiant | européen" du Conseil de |
| − | 12 | II.1-D3-8.a |  | Formation initiale sous statut d'étudiant | l'Europe. le niveau requis est |
| − | 8 | II.1-D1-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D1-8.a | pour en anglais | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau |
| − | 8 | II.1-D1-8.a | l'obtention Niveau | Formation initiale sous statut d'étudiant | C1 défini par le "cadre |
| − | 8 | II.1-D1-8.a | du diplôme requis | Formation initiale sous statut d'étudiant | européen" du Conseil de |
| − | 8 | II.1-D1-8.a |  | Formation initiale sous statut d'étudiant | l'Europe. le niveau requis est |
| − | 15 | II.1-D5-8.b |  | Formation initiale sous statut d'étudiant | l'Europe. le niveau requis est le niveau B2 |
| − | 15 | II.1-D5-8.b | 2ème langue obligatoire | Formation initiale sous statut d'étudiant | Oui |
| − | 16 | II.1-D6-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 16 | II.1-D6-8.a | pour en anglais | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau |
| − | 16 | II.1-D6-8.a | l'obtention Niveau | Formation initiale sous statut d'étudiant | C1 défini par le "cadre |
| − | 16 | II.1-D6-8.a | du diplôme requis | Formation initiale sous statut d'étudiant | européen" du Conseil de |
| − | 16 | II.1-D6-8.a |  | Formation initiale sous statut d'étudiant | l'Europe. le niveau requis est |
| − | 13 | II.1-D4-7-1 | universitaire Dernière rentrée accréditée | Formation initiale sous statut d'étudiant | 2025 |
| − | 10 | II.1-D2-8.b |  | Formation initiale sous statut d'étudiant | le niveau B2 |
| − | 10 | II.1-D2-8.b | 2ème langue obligatoire | Formation initiale sous statut d'étudiant | Oui |
| − | 12 | II.1-D3-8.b |  | Formation initiale sous statut d'étudiant | le niveau B2 |
| − | 12 | II.1-D3-8.b | 2ème langue obligatoire | Formation initiale sous statut d'étudiant | Oui |
| − | 8 | II.1-D1-8.b |  | Formation initiale sous statut d'étudiant | le niveau B2 |
| − | 8 | II.1-D1-8.b | 2ème langue obligatoire | Formation initiale sous statut d'étudiant | Oui |
| − | 13 | II.1-D4-8.a | du(des) Nom Exigence en test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 13 | II.1-D4-8.a | anglais pour l'obtention du diplôme Niveau | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par |
| − | 13 | II.1-D4-8.a | requis | Formation initiale sous statut d'étudiant | le "cadre européen" du Conseil de |
| − | 16 | II.1-D6-8.b |  | Formation initiale sous statut d'étudiant | le niveau B2 |
| − | 16 | II.1-D6-8.b | 2ème langue obligatoire | Formation initiale sous statut d'étudiant | Oui |
| − | 13 | II.1-D4-8.b |  | Formation initiale sous statut d'étudiant | l'Europe. le niveau requis est le niveau B2 |
| − | 13 | II.1-D4-8.b | 2ème langue obligatoire | Formation initiale sous statut d'étudiant | Oui |
| − | 15 | II.1-D5-7-1 | universitaire Dernière rentrée accréditée | Formation initiale sous statut d'étudiant | 2025 |
| − | 15 | II.1.D6 |  | Formation initiale sous statut d'étudiant | l'Ecole polytechnique universitaire de |
| − | 10 | II.1-D2-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'étudiant | Montpellier |
| − | 12 | II.1-D3-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'étudiant | Montpellier |
| − | 8 | II.1-D1-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'étudiant | Montpellier |
| − | 15 | II.1-D6-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de |
| − | 15 | II.1-D6-1 | Intitulé exact du diplôme | Formation initiale sous statut d'étudiant | d'ingénieur |
| − | 15 | II.1-D6-1 |  | Formation initiale sous statut d'étudiant | Montpellier de l'université |
| − | 15 | II.1-D6-2 |  | Formation initiale sous statut d'étudiant | anglais Engineering Master Degree |
| − | 10 | II.1.D3 |  | Formation initiale sous statut d'étudiant | de l'Ecole polytechnique |
| − | 12 | II.1.D4 | Ingénieur diplômé | Formation initiale sous statut d'étudiant | de l'Ecole polytechnique |
| − | 12 | II.1.D4 | Génie biologique | Formation initiale sous statut d'étudiant | et agroalimentaire |
| − | 8 | II.1.D2 | Ingénieur diplômé | Formation initiale sous statut d'étudiant | de l'Ecole polytechnique |
| − | 8 | II.1.D2 | électronique et | Formation initiale sous statut d'étudiant | informatique industrielle |
| − | 15 | II.1-D6-3 |  | Formation initiale sous statut d'étudiant | Mécaniques des milieux |
| − | 15 | II.1-D6-3 | Caractéristiques du | Formation initiale sous statut d'étudiant | diplôme d'ingénieur , Modélisation et simulation |
| − | 15 | II.1-D6-3 | (Mots clés) | Formation initiale sous statut d'étudiant | techniques connexes , |
| − | 15 | II.1-D6-3 |  | Formation initiale sous statut d'étudiant | Systèmes mécaniques |
| − | 3 | I.7 |  | Valeur | 31 Eugène Bataillon 34095 Montpellier |
| + | 16 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation continue | 6 ans (Restreinte) |
| + | 16 | II.1-D6-7-1 | Site(s) où s'effectue la formation | Formation continue | Montpellier |
| + | 15 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 15 | II.1-D5-8.a | Niveau requis | Formation continue | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 10 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 10 | II.1-D2-8.a | Niveau requis | Formation continue | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 12 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 12 | II.1-D3-8.a | Niveau requis | Formation continue | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 8 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 8 | II.1-D1-8.a | Niveau requis | Formation continue | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 15 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation continue | 6 ans (Restreinte) |
| + | 15 | II.1-D5-7-1 | Dernière rentrée universitaire accréditée | Formation continue | 2025 |
| + | 15 | II.1-D5-8.b |  | Formation continue | Oui |
| + | 13 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation continue | 6 ans (Restreinte) |
| + | 13 | II.1-D4-7-1 | Dernière rentrée universitaire accréditée | Formation continue | 2025 |
| + | 16 | II.1-D6-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 16 | II.1-D6-8.a | Niveau requis | Formation continue | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 10 | II.1-D2-8.b |  | Formation continue | Oui |
| + | 12 | II.1-D3-8.b |  | Formation continue | Oui |
| + | 8 | II.1-D1-8.b |  | Formation continue | Oui |
| + | 10 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation continue | Montpellier |
| + | 10 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 6 ans (Restreinte) |
| + | 12 | II.1-D3-7-1 | Site(s) où s'effectue la formation | Formation continue | Montpellier |
| + | 12 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation continue | 6 ans (Restreinte) |
| + | 8 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation continue | Montpellier |
| + | 8 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation continue | 6 ans (Restreinte) |
| + | 13 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 13 | II.1-D4-8.a | Niveau requis | Formation continue | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 16 | II.1-D6-8.b |  | Formation continue | Oui |
| + | 13 | II.1-D4-8.b |  | Formation continue | Oui |
| + | 16 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 6 ans (Restreinte) |
| + | 16 | II.1-D6-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'apprenti | Nimes |
| + | 10 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 10 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 12 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 12 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 8 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 8 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 16 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 16 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 10 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'apprenti | Montpellier |
| + | 10 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 6 ans (Restreinte) |
| + | 12 | II.1-D3-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'apprenti | Montpellier |
| + | 12 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 6 ans (Restreinte) |
| + | 8 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'apprenti | Montpellier |
| + | 8 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 2 ans (Maximale) |
| + | 16 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 6 ans (Restreinte) |
| + | 16 | II.1-D6-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Montpellier |
| + | 15 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 15 | II.1-D5-8.a | Niveau requis | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 10 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 12 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 12 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 8 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 15 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 6 ans (Restreinte) |
| + | 15 | II.1-D5-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2025 |
| + | 15 | II.1-D5-8.b |  | Formation initiale sous statut d'étudiant | Oui |
| + | 13 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 6 ans (Restreinte) |
| + | 13 | II.1-D4-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2025 |
| + | 16 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 16 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 10 | II.1-D2-8.b |  | Formation initiale sous statut d'étudiant | Oui |
| + | 12 | II.1-D3-8.b |  | Formation initiale sous statut d'étudiant | Oui |
| + | 8 | II.1-D1-8.b |  | Formation initiale sous statut d'étudiant | Oui |
| + | 10 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Montpellier |
| + | 10 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 6 ans (Restreinte) |
| + | 12 | II.1-D3-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Montpellier |
| + | 12 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 6 ans (Restreinte) |
| + | 8 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Montpellier |
| + | 8 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 6 ans (Restreinte) |
| + | 13 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 13 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 16 | II.1-D6-8.b |  | Formation initiale sous statut d'étudiant | Oui |
| + | 13 | II.1-D4-8.b |  | Formation initiale sous statut d'étudiant | Oui |
| + | 15 | II.1-D6-1 |  | Valeur | universitaire de Montpellier de l'université de Montpellier, Ingénieur diplômé de l'Ecole polytechnique universitaire de Montpellier de l'université de Montpellier, spécialité mécanique |
| + | 15 | II.1.D6 |  | Valeur | universitaire de Montpellier de l'université de Montpellier, Ingénieur diplômé de l'Ecole polytechnique universitaire de Montpellier de l'université de Montpellier, spécialité mécanique |
| + | 15 | II.1-D6-2 |  | Valeur | Engineering Master Degree in Mechanical engineering |
| + | 15 | II.1-D6-3 |  | Valeur | Mécaniques des milieux continus , Comportement des matériaux , Modélisation et simulation en mécanique , Soudage et techniques connexes , Maintenance industrielle et nucléaire , Systèmes mécaniques couplés |
| + | 10 | II.1.D3 |  | Valeur | universitaire de Montpellier de l'université de Montpellier, |
| + | 12 | II.1.D4 |  | Valeur | universitaire de Montpellier de l'université de Montpellier, |
| + | 8 | II.1.D2 |  | Valeur | universitaire de Montpellier de l'université de Montpellier, |
| + | 3 | I.7 |  | Valeur | Bat 31 Place Eugène Bataillon 34095 Montpellier |

### MONTPELLIER-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 13 | II.1-D4-8.a | du(des) Nom Exigence en test(s) | Formation continue | TOIEC |
| − | 13 | II.1-D4-8.a | anglais pour l'obtention du diplôme Niveau | Formation continue | Le niveau visé est le niveau C1 défini par |
| − | 13 | II.1-D4-8.a | requis | Formation continue | le "cadre européen" du Conseil de |
| − | 14 | II.1-D5-7-1 | universitaire Dernière rentrée accréditée | Formation continue | 2030 |
| − | 11 | II.1-D3-8.a | du(des) Nom Exigence test(s) | Formation continue | TOIEC |
| − | 11 | II.1-D3-8.a | pour en anglais | Formation continue | Le niveau visé est le niveau |
| − | 11 | II.1-D3-8.a | l'obtention Niveau | Formation continue | C1 défini par le "cadre |
| − | 11 | II.1-D3-8.a | du diplôme requis | Formation continue | européen" du Conseil de |
| − | 11 | II.1-D3-8.a |  | Formation continue | l'Europe. le niveau requis est |
| − | 16 | II.1-D6-8.a | du(des) Nom Exigence test(s) | Formation continue | TOIEC |
| − | 16 | II.1-D6-8.a | pour en anglais | Formation continue | Le niveau visé est le niveau |
| − | 16 | II.1-D6-8.a | l'obtention Niveau | Formation continue | C1 défini par le "cadre |
| − | 16 | II.1-D6-8.a | du diplôme requis | Formation continue | européen" du Conseil de |
| − | 16 | II.1-D6-8.a |  | Formation continue | l'Europe. le niveau requis est |
| − | 9 | II.1-D2-8.a | du(des) Nom Exigence test(s) | Formation continue | TOIEC |
| − | 9 | II.1-D2-8.a | pour en anglais | Formation continue | Le niveau visé est le niveau |
| − | 9 | II.1-D2-8.a | l'obtention Niveau | Formation continue | C1 défini par le "cadre |
| − | 9 | II.1-D2-8.a | du diplôme requis | Formation continue | européen" du Conseil de |
| − | 9 | II.1-D2-8.a |  | Formation continue | l'Europe. le niveau requis est |
| − | 7 | II.1-D1-8.a | du(des) Nom Exigence test(s) | Formation continue | TOEIC |
| − | 7 | II.1-D1-8.a | pour en anglais | Formation continue | Le niveau visé est le niveau |
| − | 7 | II.1-D1-8.a | l'obtention Niveau | Formation continue | C1 défini par le "cadre |
| − | 7 | II.1-D1-8.a | du diplôme requis | Formation continue | européen" du Conseil de |
| − | 7 | II.1-D1-8.a |  | Formation continue | l'Europe. le niveau requis est |
| − | 13 | II.1-D4-8.b |  | Formation continue | l'Europe. le niveau requis est le niveau B2 |
| − | 14 | II.1-D5-8.a | du(des) Nom Exigence en test(s) | Formation continue | TOIEC |
| − | 14 | II.1-D5-8.a | anglais pour l'obtention du | Formation continue | Le niveau visé est le niveau C1 défini par |
| − | 14 | II.1-D5-8.a | diplôme Niveau requis | Formation continue | le "cadre européen" du Conseil de |
| − | 11 | II.1-D3-8.b |  | Formation continue | le niveau B2 |
| − | 16 | II.1-D6-8.b |  | Formation continue | le niveau B2 |
| − | 9 | II.1-D2-8.b |  | Formation continue | le niveau B2 |
| − | 7 | II.1-D1-8.b |  | Formation continue | le niveau B2 |
| − | 17 | II.1-D7-7-1 | universitaire Dernière rentrée accréditée | Formation continue | 2028 |
| − | 14 | II.1-D5-8.b |  | Formation continue | l'Europe. le niveau requis est le niveau B2 |
| − | 17 | II.1-D7-8.a | du(des) Nom Exigence en test(s) | Formation continue | TOIEC |
| − | 17 | II.1-D7-8.a | anglais pour l'obtention du | Formation continue | Le niveau visé est le niveau C1 défini par |
| − | 17 | II.1-D7-8.a | diplôme Niveau requis | Formation continue | le "cadre européen" du Conseil de |
| − | 17 | II.1-D7-8.b |  | Formation continue | l'Europe. le niveau requis est le niveau B2 |
| − | 17 | II.1-D7-8.b | 2ème langue obligatoire | Formation continue | Oui |
| − | 13 | II.1-D4-7-1 | universitaire Dernière rentrée accréditée | Formation continue | 2030 |
| − | 13 | II.1.D5 |  | Formation continue | l'université de Montpellier, spécialité |
| − | 11 | II.1-D3-7-1 | s'effectue la Site(s) où formation | Formation continue | Montpellier |
| − | 16 | II.1-D6-7-1 | s'effectue la Site(s) où formation | Formation continue | Montpellier, Nîmes |
| − | 9 | II.1-D2-7-1 | s'effectue la Site(s) où formation | Formation continue | Montpellier |
| − | 7 | II.1-D1-7-1 | s'effectue la Site(s) où formation | Formation continue | Montpellier |
| − | 13 | II.1-D5-1 |  | Formation continue | l'Ecole polytechnique universitaire de |
| − | 13 | II.1-D5-1 |  | Formation continue | spécialité matériaux |
| − | 14 | II.1.D6 |  | Formation continue | l'université de Montpellier, spécialité |
| − | 13 | II.1-D5-2 |  | Formation continue | in Materials science and engineering |
| − | 13 | II.1-D5-3 | Caractéristiques du | Formation continue | physico chimiques , Propriétés |
| − | 13 | II.1-D5-3 | (Mots clés) | Formation continue | , Ecoconception |
| − | 14 | II.1-D6-1 |  | Formation continue | l'Ecole polytechnique universitaire de |
| − | 14 | II.1-D6-1 |  | Formation continue | spécialité mécanique |
| − | 11 | II.1-D3-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'apprenti | TOIEC |
| − | 11 | II.1-D3-8.a | pour en anglais | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau |
| − | 11 | II.1-D3-8.a | l'obtention Niveau | Formation initiale sous statut d'apprenti | C1 défini par le "cadre |
| − | 11 | II.1-D3-8.a | du diplôme requis | Formation initiale sous statut d'apprenti | européen" du Conseil de |
| − | 11 | II.1-D3-8.a |  | Formation initiale sous statut d'apprenti | l'Europe. le niveau requis est |
| − | 16 | II.1-D6-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'apprenti | TOIEC |
| − | 16 | II.1-D6-8.a | pour en anglais | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau |
| − | 16 | II.1-D6-8.a | l'obtention Niveau | Formation initiale sous statut d'apprenti | C1 défini par le "cadre |
| − | 16 | II.1-D6-8.a | du diplôme requis | Formation initiale sous statut d'apprenti | européen" du Conseil de |
| − | 16 | II.1-D6-8.a |  | Formation initiale sous statut d'apprenti | l'Europe. le niveau requis est |
| − | 9 | II.1-D2-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'apprenti | TOIEC |
| − | 9 | II.1-D2-8.a | pour en anglais | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau |
| − | 9 | II.1-D2-8.a | l'obtention Niveau | Formation initiale sous statut d'apprenti | C1 défini par le "cadre |
| − | 9 | II.1-D2-8.a | du diplôme requis | Formation initiale sous statut d'apprenti | européen" du Conseil de |
| − | 9 | II.1-D2-8.a |  | Formation initiale sous statut d'apprenti | l'Europe. le niveau requis est |
| − | 7 | II.1-D1-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'apprenti | TOIEC |
| − | 7 | II.1-D1-8.a | pour en anglais | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau |
| − | 7 | II.1-D1-8.a | l'obtention Niveau | Formation initiale sous statut d'apprenti | C1 défini par le "cadre |
| − | 7 | II.1-D1-8.a | du diplôme requis | Formation initiale sous statut d'apprenti | européen" du Conseil de |
| − | 7 | II.1-D1-8.a |  | Formation initiale sous statut d'apprenti | l'Europe. le niveau requis est |
| − | 11 | II.1-D3-8.b |  | Formation initiale sous statut d'apprenti | le niveau B2 |
| − | 16 | II.1-D6-8.b |  | Formation initiale sous statut d'apprenti | le niveau B2 |
| − | 9 | II.1-D2-8.b |  | Formation initiale sous statut d'apprenti | le niveau B2 |
| − | 7 | II.1-D1-8.b |  | Formation initiale sous statut d'apprenti | le niveau B2 |
| − | 17 | II.1-D7-7-1 | universitaire Dernière rentrée accréditée | Formation initiale sous statut d'apprenti | 2028 |
| − | 17 | II.1-D7-8.a | du(des) Nom Exigence en test(s) | Formation initiale sous statut d'apprenti | TOIEC |
| − | 17 | II.1-D7-8.a | anglais pour l'obtention du | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau C1 défini par |
| − | 17 | II.1-D7-8.a | diplôme Niveau requis | Formation initiale sous statut d'apprenti | le "cadre européen" du Conseil de |
| − | 17 | II.1-D7-8.b |  | Formation initiale sous statut d'apprenti | l'Europe. le niveau requis est le niveau B2 |
| − | 17 | II.1-D7-8.b | 2ème langue obligatoire | Formation initiale sous statut d'apprenti | Oui |
| − | 11 | II.1-D3-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'apprenti | Montpellier |
| − | 16 | II.1-D6-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'apprenti | Nîmes |
| − | 9 | II.1-D2-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'apprenti | Montpellier |
| − | 7 | II.1-D1-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'apprenti | Montpellier |
| − | 13 | II.1-D4-8.a | du(des) Nom Exigence en test(s) | Formation initiale sous statut d'étudiant | TOIEC |
| − | 13 | II.1-D4-8.a | anglais pour l'obtention du diplôme Niveau | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par |
| − | 13 | II.1-D4-8.a | requis | Formation initiale sous statut d'étudiant | le "cadre européen" du Conseil de |
| − | 14 | II.1-D5-7-1 | universitaire Dernière rentrée accréditée | Formation initiale sous statut d'étudiant | 2030 |
| − | 11 | II.1-D3-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'étudiant | TOIEC |
| − | 11 | II.1-D3-8.a | pour en anglais | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau |
| − | 11 | II.1-D3-8.a | l'obtention Niveau | Formation initiale sous statut d'étudiant | C1 défini par le "cadre |
| − | 11 | II.1-D3-8.a | du diplôme requis | Formation initiale sous statut d'étudiant | européen" du Conseil de |
| − | 11 | II.1-D3-8.a |  | Formation initiale sous statut d'étudiant | l'Europe. le niveau requis est |
| − | 16 | II.1-D6-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'étudiant | TOIEC |
| − | 16 | II.1-D6-8.a | pour en anglais | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau |
| − | 16 | II.1-D6-8.a | l'obtention Niveau | Formation initiale sous statut d'étudiant | C1 défini par le "cadre |
| − | 16 | II.1-D6-8.a | du diplôme requis | Formation initiale sous statut d'étudiant | européen" du Conseil de |
| − | 16 | II.1-D6-8.a |  | Formation initiale sous statut d'étudiant | l'Europe. le niveau requis est |
| − | 9 | II.1-D2-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'étudiant | TOIEC |
| − | 9 | II.1-D2-8.a | pour en anglais | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau |
| − | 9 | II.1-D2-8.a | l'obtention Niveau | Formation initiale sous statut d'étudiant | C1 défini par le "cadre |
| − | 9 | II.1-D2-8.a | du diplôme requis | Formation initiale sous statut d'étudiant | européen" du Conseil de |
| − | 9 | II.1-D2-8.a |  | Formation initiale sous statut d'étudiant | l'Europe. le niveau requis est |
| − | 7 | II.1-D1-8.a | du(des) Nom Exigence test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D1-8.a | pour en anglais | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau |
| − | 7 | II.1-D1-8.a | l'obtention Niveau | Formation initiale sous statut d'étudiant | C1 défini par le "cadre |
| − | 7 | II.1-D1-8.a | du diplôme requis | Formation initiale sous statut d'étudiant | européen" du Conseil de |
| − | 7 | II.1-D1-8.a |  | Formation initiale sous statut d'étudiant | l'Europe. le niveau requis est |
| − | 13 | II.1-D4-8.b |  | Formation initiale sous statut d'étudiant | l'Europe. le niveau requis est le niveau B2 |
| − | 14 | II.1-D5-8.a | du(des) Nom Exigence en test(s) | Formation initiale sous statut d'étudiant | TOIEC |
| − | 14 | II.1-D5-8.a | anglais pour l'obtention du | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par |
| − | 14 | II.1-D5-8.a | diplôme Niveau requis | Formation initiale sous statut d'étudiant | le "cadre européen" du Conseil de |
| − | 11 | II.1-D3-8.b |  | Formation initiale sous statut d'étudiant | le niveau B2 |
| − | 16 | II.1-D6-8.b |  | Formation initiale sous statut d'étudiant | le niveau B2 |
| − | 9 | II.1-D2-8.b |  | Formation initiale sous statut d'étudiant | le niveau B2 |
| − | 7 | II.1-D1-8.b |  | Formation initiale sous statut d'étudiant | le niveau B2 |
| − | 14 | II.1-D5-8.b |  | Formation initiale sous statut d'étudiant | l'Europe. le niveau requis est le niveau B2 |
| − | 13 | II.1-D4-7-1 | universitaire Dernière rentrée accréditée | Formation initiale sous statut d'étudiant | 2030 |
| − | 13 | II.1.D5 |  | Formation initiale sous statut d'étudiant | l'Ecole polytechnique universitaire de |
| − | 11 | II.1-D3-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'étudiant | Montpellier |
| − | 16 | II.1-D6-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'étudiant | Montpellier |
| − | 9 | II.1-D2-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'étudiant | Montpellier |
| − | 7 | II.1-D1-7-1 | s'effectue la Site(s) où formation | Formation initiale sous statut d'étudiant | Montpellier |
| − | 13 | II.1-D5-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de |
| − | 13 | II.1-D5-1 | Intitulé exact du diplôme | Formation initiale sous statut d'étudiant | d'ingénieur |
| − | 13 | II.1-D5-1 |  | Formation initiale sous statut d'étudiant | l'université de Montpellier, |
| − | 14 | II.1.D6 |  | Formation initiale sous statut d'étudiant | l'Ecole polytechnique universitaire de |
| − | 13 | II.1-D5-2 |  | Formation initiale sous statut d'étudiant | anglais Engineering Master Degree |
| − | 13 | II.1-D5-3 | Caractéristiques du | Formation initiale sous statut d'étudiant | diplôme d'ingénieur Matériaux , Propriétés |
| − | 13 | II.1-D5-3 | (Mots clés) | Formation initiale sous statut d'étudiant | mécaniques , Durabilité |
| − | 14 | II.1-D6-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de |
| − | 14 | II.1-D6-1 | Intitulé exact du diplôme | Formation initiale sous statut d'étudiant | d'ingénieur |
| − | 14 | II.1-D6-1 |  | Formation initiale sous statut d'étudiant | l'université de Montpellier, |
| − | 17 | II.1-D7-3 |  | Valeur | Production , Industrialisation , Excellence 4.0 |
| − | 3 | I.7 |  | Valeur | 31 Eugène Bataillon 34095 Montpellier |
| + | 14 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 14 | II.1-D5-7-1 | Dernière rentrée universitaire accréditée | Formation continue | 2030 |
| + | 13 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | TOIEC |
| + | 13 | II.1-D4-8.a | Niveau requis | Formation continue | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 11 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOIEC |
| + | 11 | II.1-D3-8.a | Niveau requis | Formation continue | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 16 | II.1-D6-8.a | Nom du(des) test(s) | Formation continue | TOIEC |
| + | 16 | II.1-D6-8.a | Niveau requis | Formation continue | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 9 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOIEC |
| + | 9 | II.1-D2-8.a | Niveau requis | Formation continue | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation continue | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 13 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 13 | II.1-D4-7-1 | Dernière rentrée universitaire accréditée | Formation continue | 2030 |
| + | 14 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | TOIEC |
| + | 14 | II.1-D5-8.a | Niveau requis | Formation continue | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 17 | II.1-D7-7-1 | Durée d'accréditation CTI | Formation continue | 3 ans (Restreinte) |
| + | 17 | II.1-D7-7-1 | Dernière rentrée universitaire accréditée | Formation continue | 2028 |
| + | 11 | II.1-D3-7-1 | Site(s) où s'effectue la formation | Formation continue | Montpellier |
| + | 11 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 16 | II.1-D6-7-1 | Site(s) où s'effectue la formation | Formation continue | Montpellier, Nîmes |
| + | 16 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 9 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation continue | Montpellier |
| + | 9 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 7 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation continue | Montpellier |
| + | 7 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 17 | II.1-D7-8.a | Nom du(des) test(s) | Formation continue | TOIEC |
| + | 17 | II.1-D7-8.a | Niveau requis | Formation continue | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 17 | II.1-D7-8.b |  | Formation continue | Oui |
| + | 11 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOIEC |
| + | 11 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 16 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOIEC |
| + | 16 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 9 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOIEC |
| + | 9 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOIEC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 17 | II.1-D7-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 3 ans (Restreinte) |
| + | 17 | II.1-D7-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'apprenti | 2028 |
| + | 11 | II.1-D3-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'apprenti | Montpellier |
| + | 11 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 5 ans (Restreinte) |
| + | 16 | II.1-D6-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'apprenti | Nîmes |
| + | 16 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 5 ans (Maximale) |
| + | 9 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'apprenti | Montpellier |
| + | 9 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 5 ans (Maximale) |
| + | 7 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'apprenti | Montpellier |
| + | 7 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 5 ans (Maximale) |
| + | 17 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOIEC |
| + | 17 | II.1-D7-8.a | Niveau requis | Formation initiale sous statut d'apprenti | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 17 | II.1-D7-8.b |  | Formation initiale sous statut d'apprenti | Oui |
| + | 14 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 14 | II.1-D5-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2030 |
| + | 13 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOIEC |
| + | 13 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 11 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOIEC |
| + | 11 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 16 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOIEC |
| + | 16 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 9 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOIEC |
| + | 9 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 13 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 13 | II.1-D4-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2030 |
| + | 14 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOIEC |
| + | 14 | II.1-D5-8.a | Niveau requis | Formation initiale sous statut d'étudiant | Le niveau visé est le niveau C1 défini par le "cadre européen" du Conseil de l'Europe. le niveau requis est le niveau B2 |
| + | 11 | II.1-D3-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Montpellier |
| + | 11 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 16 | II.1-D6-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Montpellier |
| + | 16 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 9 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Montpellier |
| + | 9 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 7 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Montpellier |
| + | 7 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 13 | II.1-D5-1 |  | Valeur | universitaire de l'université de Montpellier, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université de Montpellier, spécialité matériaux |
| + | 13 | II.1.D5 |  | Valeur | universitaire de l'université de Montpellier, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université de Montpellier, spécialité matériaux |
| + | 14 | II.1-D6-1 |  | Valeur | universitaire de l'université de Montpellier, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université de Montpellier, spécialité mécanique |
| + | 14 | II.1.D6 |  | Valeur | universitaire de l'université de Montpellier, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université de Montpellier, spécialité mécanique |
| + | 13 | II.1-D5-2 |  | Valeur | Engineering Master Degree in Materials science and engineering |
| + | 13 | II.1-D5-3 |  | Valeur | Matériaux , Propriétés physico chimiques , Propriétés mécaniques , Durabilité , Ecoconception |
| + | 17 | II.1-D7-3 |  | Valeur | Systèmes industriels , Production , Industrialisation , Excellence opérationnelle , Industrie 4.0 |
| + | 3 | I.7 |  | Valeur | Bat 31 Place Eugène Bataillon 34095 Montpellier |

### NANCY-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 9 | II.1-D4-7-1 |  | Formation continue | (Maximale) |
| − | 9 | II.1-D4-7-1 |  | Formation continue | Vandoeuvre- |
| − | 9 | II.1-D4-7-1 |  | Formation continue | les-Nancy |
| − | 8 | II.1-D3-7-1 |  | Formation continue | (Maximale) |
| − | 8 | II.1-D3-7-1 |  | Formation continue | Vandoeuvre- |
| − | 8 | II.1-D3-7-1 |  | Formation continue | les-Nancy |
| − | 9 | II.1-D4-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation continue | TOEIC |
| − | 9 | II.1-D4-8.a | l'obtention du diplôme Niveau | Formation continue | 785 |
| − | 7 | II.1-D2-7-1 |  | Formation continue | (Maximale) |
| − | 7 | II.1-D2-7-1 |  | Formation continue | Vandoeuvre- |
| − | 7 | II.1-D2-7-1 |  | Formation continue | les-Nancy |
| − | 8 | II.1-D3-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation continue | TOEIC |
| − | 8 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation continue | 785 |
| − | 7 | II.1-D2-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation continue | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau | Formation continue | 785 |
| − | 8 | II.1.D4 |  | Formation continue | et |
| − | 7 | II.1.D3 |  | Formation continue | et |
| − | 8 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | l'Université de |
| − | 8 | II.1-D4-1 |  | Formation continue | risques |
| − | 7 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | l'Université de |
| − | 9 | II.1-D4-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 9 | II.1-D4-8.a | l'obtention du diplôme Niveau | Formation initiale sous statut d'apprenti | 785 |
| − | 8 | II.1-D3-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 8 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 7 | II.1-D2-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau | Formation initiale sous statut d'apprenti | 785 |
| − | 8 | II.1.D4 |  | Formation initiale sous statut d'apprenti | spécialité Génie industriel |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'apprenti | spécialité Énergétique |
| − | 8 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique de |
| − | 8 | II.1-D4-1 |  | Formation initiale sous statut d'apprenti | industriel et gestion des |
| − | 8 | II.1-D4-2 |  | Formation initiale sous statut d'apprenti | management |
| − | 7 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique de |
| − | 7 | II.1-D3-1 |  | Formation initiale sous statut d'apprenti | Énergétique et Mécanique |
| − | 9 | II.1-D4-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 9 | II.1-D4-8.a | l'obtention du diplôme Niveau | Formation initiale sous statut d'étudiant | 785 |
| − | 8 | II.1-D3-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 7 | II.1-D2-8.a | du(des) Nom Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau | Formation initiale sous statut d'étudiant | 785 |
| − | 8 | II.1.D4 |  | Formation initiale sous statut d'étudiant | de l'Université de Lorraine, |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'étudiant | de l'Université de Lorraine, |
| − | 8 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 8 | II.1-D4-1 |  | Formation initiale sous statut d'étudiant | Lorraine, spécialité Génie |
| − | 8 | II.1-D4-2 |  | Formation initiale sous statut d'étudiant | Industriel engineering, Risk |
| − | 7 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 7 | II.1-D3-1 |  | Formation initiale sous statut d'étudiant | Lorraine, spécialité |
| − | 3 | I.5 |  | Valeur | 1985 |
| − | 6 | II.1-D1-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 6 | II.1-D1-7-1 |  | Valeur | 2022 |
| − | 6 | II.1-D1-9 |  | Valeur | effectuant une césure, quelle |
| − | 6 | II.1-D1-10.a |  | Valeur | à l'école par l'apprenant diplôme (hors CVEC) - |
| − | 6 | II.1-D1-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 6 | II.1-D1-11 |  | Valeur | Non |
| − | 6 | II.1-D1-8.a | Nom du(des) test(s) | Valeur | l'obtention du diplôme |
| + | 9 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 9 | II.1-D4-7-1 | Site(s) où s'effectue la formation | Formation continue | Vandoeuvre- les-Nancy |
| + | 8 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 8 | II.1-D3-7-1 | Site(s) où s'effectue la formation | Formation continue | Vandoeuvre- les-Nancy |
| + | 7 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 7 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation continue | Vandoeuvre- les-Nancy |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 9 | II.1-D4-8.a | Niveau requis | Formation continue | 785 |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 8 | II.1-D3-8.a | Niveau requis | Formation continue | 785 |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation continue | 785 |
| + | 9 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 3 ans (Restreinte) |
| + | 8 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 3 ans (Restreinte) |
| + | 7 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 5 ans (Maximale) |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 9 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 8 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 9 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 8 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 7 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 6 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 7 ans (Maximale) |
| + | 6 | II.1-D1-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2022 |
| + | 6 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Vandoeuvre-les-Nancy |
| + | 6 | II.1-D1-11 |  | Formation initiale sous statut d'étudiant | Non |
| + | 8 | II.1-D4-1 |  | Valeur | de l'Université de Lorraine, spécialité Génie industriel et Ingénieur diplômé de l'Ecole polytechnique de l'Université de Lorraine, spécialité Génie industriel et gestion des risques |
| + | 8 | II.1.D4 |  | Valeur | de l'Université de Lorraine, spécialité Génie industriel et Ingénieur diplômé de l'Ecole polytechnique de l'Université de Lorraine, spécialité Génie industriel et gestion des risques |
| + | 7 | II.1-D3-1 |  | Valeur | de l'Université de Lorraine, spécialité Énergétique et Ingénieur diplômé de l'Ecole polytechnique de l'Université de Lorraine, spécialité Énergétique et Mécanique |
| + | 7 | II.1.D3 |  | Valeur | de l'Université de Lorraine, spécialité Énergétique et Ingénieur diplômé de l'Ecole polytechnique de l'Université de Lorraine, spécialité Énergétique et Mécanique |
| + | 8 | II.1-D4-2 |  | Valeur | Industriel engineering, Risk management |
| + | 3 | I.5 |  | Valeur | ISIN : 1960 - ESSTIN : 1985 |
| + | 6 | II.1-D1-6 | 1 | Voie | Formation initiale sous statut d'étudiant |

### NANCY-defi-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 21 | VII.8 |  | Valeur | 1ère année du cycle ingénieur (L3) : |
| − | 21 | VII.8 |  | Valeur | 2ème année du cycle ingénieur (M1) : |
| − | 21 | VII.8 |  | Valeur | 3ème année du cycle ingénieur (M2) : |

### NANTES-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 10 | II.1-D5-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 10 | II.1-D5-8.a | l'obtention du diplôme Niveau requis | Formation continue | 600 |
| − | 8 | II.1-D3-7-1 |  | Formation continue | (Maximale) |
| − | 8 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 8 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation continue | 600 |
| − | 7 | II.1-D2-7-1 |  | Formation continue | (Maximale) |
| − | 7 | II.1-D2-7-1 |  | Formation continue | La Roche-sur- |
| − | 7 | II.1-D2-7-1 |  | Formation continue | Yon |
| − | 11 | II.1.D7 |  | Formation continue | génie civil |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation continue | 600 |
| − | 10 | II.1.D6 |  | Formation continue | génie |
| − | 11 | II.1-D7-1 | Ingénieur | Formation continue | universitaire de |
| − | 10 | II.1-D5-7-1 |  | Formation continue | (Maximale) |
| − | 11 | II.1-D7-2 | Master’s Degree | Formation continue | School of |
| − | 11 | II.1-D7-2 | Engineering Civil Engineering | Formation continue | Nantes), major : |
| − | 10 | II.1-D6-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de |
| − | 10 | II.1-D6-1 |  | Formation continue | énergétique |
| − | 11 | II.1-D7-3 | d'ingénieur Structures et | Formation continue | Modeling) , |
| − | 10 | II.1-D6-2 |  | Formation continue | School of |
| − | 10 | II.1-D6-2 | Intitulé de ce diplôme en anglais | Formation continue | Nantes), major : |
| − | 8 | II.1.D4 |  | Formation continue | thermique- |
| − | 8 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de |
| − | 7 | II.1.D3 |  | Formation continue | informatique |
| − | 8 | II.1-D4-2 |  | Formation continue | School of |
| − | 8 | II.1-D4-2 | Intitulé de ce diplôme en anglais | Formation continue | Nantes), major : |
| − | 11 | II.1-D6-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 10 | II.1-D5-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 10 | II.1-D5-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 800 |
| − | 8 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 8 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 800 |
| − | 11 | II.1.D7 |  | Formation initiale sous statut d'apprenti | de l'Université de Nantes, spécialité |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 800 |
| − | 10 | II.1.D6 |  | Formation initiale sous statut d'apprenti | de Nantes, spécialité |
| − | 11 | II.1-D7-1 | Ingénieur | Formation initiale sous statut d'apprenti | diplômé de l'Ecole polytechnique |
| − | 11 | II.1-D7-1 | l'Université de | Formation initiale sous statut d'apprenti | Nantes, spécialité génie civil |
| − | 11 | II.1-D7-2 | Master’s Degree | Formation initiale sous statut d'apprenti | in Engineering from the Graduate |
| − | 11 | II.1-D7-2 | Engineering Civil Engineering | Formation initiale sous statut d'apprenti | of the University of Nantes (Polytech |
| − | 10 | II.1-D6-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 10 | II.1-D6-1 |  | Formation initiale sous statut d'apprenti | spécialité génie électrique et |
| − | 11 | II.1-D7-3 | d'ingénieur Structures et | Formation initiale sous statut d'apprenti | Matériaux , BIM (Building Information |
| − | 11 | II.1-D7-3 | Eco-conception | Formation initiale sous statut d'apprenti | , Génie urbain , Géotechnique |
| − | 10 | II.1-D6-2 |  | Formation initiale sous statut d'apprenti | from the Graduate |
| − | 10 | II.1-D6-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'apprenti | of Nantes (Polytech |
| − | 11 | II.1-D7-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/40775/ |
| − | 10 | II.1-D6-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | , Génie climatique , Distribution |
| − | 10 | II.1-D6-3 | (Mots clés) | Formation initiale sous statut d'apprenti | process , Énergies décarbonées |
| − | 10 | II.1-D6-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/40773/ |
| − | 8 | II.1.D4 |  | Formation initiale sous statut d'apprenti | de Nantes, spécialité |
| − | 8 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 8 | II.1-D4-1 |  | Formation initiale sous statut d'apprenti | spécialité thermique-énergétique |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'apprenti | de Nantes, spécialité |
| − | 8 | II.1-D4-2 |  | Formation initiale sous statut d'apprenti | from the Graduate |
| − | 8 | II.1-D4-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'apprenti | of Nantes (Polytech |
| − | 11 | II.1-D6-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 10 | II.1-D5-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 10 | II.1-D5-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| − | 8 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| − | 10 | II.1.D6 |  | Formation initiale sous statut d'étudiant | universitaire de l'Université |
| − | 10 | II.1-D6-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 10 | II.1-D6-1 |  | Formation initiale sous statut d'étudiant | l'Université de Nantes, |
| − | 10 | II.1-D6-2 |  | Formation initiale sous statut d'étudiant | Master’s Degree in Engineering |
| − | 10 | II.1-D6-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'étudiant | Engineering of the University |
| − | 10 | II.1-D6-2 |  | Formation initiale sous statut d'étudiant | Energy Control |
| − | 10 | II.1-D6-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Performance énergétique |
| − | 10 | II.1-D6-3 | (Mots clés) | Formation initiale sous statut d'étudiant | électrique , Pilotage de |
| − | 8 | II.1.D4 |  | Formation initiale sous statut d'étudiant | universitaire de l'Université |
| − | 8 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 8 | II.1-D4-1 |  | Formation initiale sous statut d'étudiant | l'Université de Nantes, |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'étudiant | universitaire de l'Université |
| − | 8 | II.1-D4-2 |  | Formation initiale sous statut d'étudiant | Master’s Degree in Engineering |
| − | 8 | II.1-D4-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'étudiant | Engineering of the University |
| − | 8 | II.1-D4-2 |  | Formation initiale sous statut d'étudiant | Thermal and energy sciences |
| − | 12 | II.1-D7-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 13 | II.1-D8-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 9 | II.1-D4-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 12 | II.1-D7-9 |  | Valeur | 0.63 |
| − | 13 | II.1-D8-9 |  | Valeur | 1.49 |
| − | 9 | II.1-D4-7-1 |  | Valeur | 2026 |
| − | 12 | II.1-D7-10.a |  | Valeur | 628 |
| − | 13 | II.1-D8-10.a |  | Valeur | 628 |
| − | 9 | II.1-D4-8.a |  | Valeur | TOEIC 800 |
| − | 12 | II.1-D7-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 13 | II.1-D8-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 12 | II.1-D7-11 |  | Valeur | Oui |
| − | 13 | II.1-D8-11 |  | Valeur | Oui |
| − | 9 | II.1-D4-9 |  | Valeur | effectuant une césure, quelle |
| − | 9 | II.1-D4-10.a |  | Valeur | 628 |
| − | 9 | II.1-D4-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 9 | II.1-D4-11 |  | Valeur | Oui |
| − | 12 | II.1-D7-7-1 |  | Valeur | 2026 |
| − | 13 | II.1-D8-7-1 |  | Valeur | 2026 |
| − | 12 | II.1-D7-8.a |  | Valeur | TOEIC 800 |
| − | 13 | II.1-D8-8.a |  | Valeur | TOEIC 800 |
| − | 6 | II.1-D1-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 6 | II.1-D1-7-1 |  | Valeur | 2026 |
| − | 6 | II.1-D1-8.a |  | Valeur | TOEIC 800 |
| − | 6 | II.1-D1-9 |  | Valeur | effectuant une césure, quelle |
| − | 6 | II.1-D1-10.a |  | Valeur | 628 |
| − | 6 | II.1-D1-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 6 | II.1-D1-11 |  | Valeur | Oui |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 10 | II.1-D5-8.a | Niveau requis | Formation continue | 600 |
| + | 8 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation continue | 3 ans (Maximale) |
| + | 7 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 6 ans (Maximale) |
| + | 7 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation continue | La Roche-sur- Yon |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 8 | II.1-D3-8.a | Niveau requis | Formation continue | 600 |
| + | 10 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation continue | 6 ans (Maximale) |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation continue | 600 |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 10 | II.1-D5-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 800 |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 8 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 800 |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 800 |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D5-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| + | 9 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 6 ans (Maximale) |
| + | 9 | II.1-D4-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2026 |
| + | 9 | II.1-D4-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Nantes |
| + | 13 | II.1-D8-9 |  | Formation initiale sous statut d'étudiant | 1.49 |
| + | 12 | II.1-D7-9 |  | Formation initiale sous statut d'étudiant | 0.63 |
| + | 13 | II.1-D8-10.a |  | Formation initiale sous statut d'étudiant | 628 |
| + | 12 | II.1-D7-10.a |  | Formation initiale sous statut d'étudiant | 628 |
| + | 13 | II.1-D8-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 6 ans (Maximale) |
| + | 13 | II.1-D8-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2026 |
| + | 13 | II.1-D8-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Saint-Nazaire |
| + | 12 | II.1-D7-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 6 ans (Maximale) |
| + | 12 | II.1-D7-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2026 |
| + | 12 | II.1-D7-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Saint-Nazaire |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| + | 13 | II.1-D8-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 12 | II.1-D7-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| + | 9 | II.1-D4-10.a |  | Formation initiale sous statut d'étudiant | 628 |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| + | 9 | II.1-D4-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 13 | II.1-D8-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| + | 13 | II.1-D8-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 12 | II.1-D7-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| + | 12 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 6 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 6 ans (Maximale) |
| + | 6 | II.1-D1-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2026 |
| + | 6 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Nantes |
| + | 6 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 6 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 800 |
| + | 6 | II.1-D1-10.a |  | Formation initiale sous statut d'étudiant | 628 |
| + | 6 | II.1-D1-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 11 | II.1-D7-1 |  | Valeur | universitaire de l'Université de Nantes, spécialité génie civil Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nantes, spécialité génie civil |
| + | 11 | II.1.D7 |  | Valeur | universitaire de l'Université de Nantes, spécialité génie civil Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nantes, spécialité génie civil |
| + | 10 | II.1-D6-1 |  | Valeur | universitaire de l'Université de Nantes, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nantes, spécialité génie électrique et énergétique |
| + | 10 | II.1.D6 |  | Valeur | universitaire de l'Université de Nantes, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nantes, spécialité génie électrique et énergétique |
| + | 11 | II.1-D7-2 |  | Valeur | Master’s Degree in Engineering from the Graduate School of Engineering of the University of Nantes (Polytech Nantes), major : Civil Engineering |
| + | 11 | II.1-D7-3 |  | Valeur | Structures et Matériaux , BIM (Building Information Modeling) , Eco-conception , Génie urbain , Géotechnique |
| + | 10 | II.1-D6-2 |  | Valeur | Master’s Degree in Engineering from the Graduate School of Engineering of the University of Nantes (Polytech Nantes), major : Energy Control |
| + | 11 | II.1-D7-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40775/ |
| + | 10 | II.1-D6-3 |  | Valeur | Performance énergétique , Génie climatique , Distribution électrique , Pilotage de process , Énergies décarbonées |
| + | 10 | II.1-D6-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40773/ |
| + | 8 | II.1-D4-1 |  | Valeur | universitaire de l'Université de Nantes, spécialité thermique- Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nantes, spécialité thermique-énergétique |
| + | 8 | II.1.D4 |  | Valeur | universitaire de l'Université de Nantes, spécialité thermique- Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nantes, spécialité thermique-énergétique |
| + | 7 | II.1.D3 |  | Valeur | universitaire de l'Université de Nantes, spécialité informatique |
| + | 8 | II.1-D4-2 |  | Valeur | Master’s Degree in Engineering from the Graduate School of Engineering of the University of Nantes (Polytech Nantes), major : Thermal and energy sciences |
| + | 9 | II.1-D4-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 12 | II.1-D7-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 13 | II.1-D8-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 6 | II.1-D1-6 | 1 | Voie | Formation initiale sous statut d'étudiant |

### NICE-cti-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 16 | II.1-D9-8.a | Nom | FISEA | TOEIC, TOEFL, IELTS, BULATS ou |
| − | 16 | II.1-D9-8.a | du(des) Exigence en anglais pour test(s) | FISEA | tout autre test certifié |
| − | 16 | II.1-D9-8.a | Niveau l'obtention du diplôme | FISEA | TOEIC : 785, BULATS : B2 ou niveau |
| − | 16 | II.1-D9-8.a | requis | FISEA | équivalent via les tests certifiés |
| − | 16 | II.1.D10 |  | FISEA | Côte d'Azur, spécialité Génie de |
| − | 16 | II.1-D10-1 |  | FISEA | polytechnique universitaire de |
| − | 16 | II.1-D10-1 | Intitulé exact du diplôme d'ingénieur | FISEA | spécialité Génie de l'eau et de |
| − | 16 | II.1-D10-2 |  | FISEA | from Higher Education Institution - |
| − | 16 | II.1-D10-2 | Intitulé de ce diplôme en anglais | FISEA | Côte d'Azur - in Water and |
| − | 16 | II.1-D10-3 |  | FISEA | réseaux de distribution et |
| − | 16 | II.1-D10-3 |  | FISEA | et simulation numérique , |
| − | 16 | II.1-D10-3 | Caractéristiques du diplôme d'ingénieur | FISEA | des réseaux , eaux de surface et |
| − | 16 | II.1-D10-3 | (Mots clés) | FISEA | paysager , sciences du végétal |
| − | 16 | II.1-D10-3 |  | FISEA | , systèmes d'information |
| − | 16 | II.1-D10-4 |  | FISEA | environnement |
| − | 15 | II.1-D8-8.a | Nom | Formation continue | TOEIC, TOEFL, IELTS, BULATS ou |
| − | 15 | II.1-D8-8.a | du(des) Exigence en anglais pour test(s) | Formation continue | tout autre test certifié |
| − | 15 | II.1-D8-8.a | Niveau l'obtention du diplôme | Formation continue | TOEIC : 785, BULATS : B2 ou niveau |
| − | 15 | II.1-D8-8.a | requis | Formation continue | équivalent via les tests certifiés |
| − | 18 | II.1-D11-anglais | Nom | Formation continue | TOEIC, TOEFL, IELTS, |
| − | 18 | II.1-D11-anglais | du(des) | Formation continue | BULATS ou tout autre test |
| − | 18 | II.1-D11-anglais | test(s) Exigence en anglais pour | Formation continue | certifié |
| − | 18 | II.1-D11-anglais | l'obtention du diplôme Niveau | Formation continue | TOEIC : 785, BULATS : B2 |
| − | 18 | II.1-D11-anglais | requis | Formation continue | ou niveau équivalent via |
| − | 8 | II.1-D1-8.a | Nom | Formation continue | TOEIC, TOEFL, IELTS, |
| − | 8 | II.1-D1-8.a | du(des) | Formation continue | BULATS ou tout autre test |
| − | 8 | II.1-D1-8.a | test(s) Exigence en anglais pour | Formation continue | certifié |
| − | 8 | II.1-D1-8.a | l'obtention du diplôme Niveau | Formation continue | TOEIC : 785, BULATS : B2 |
| − | 8 | II.1-D1-8.a | requis | Formation continue | ou niveau équivalent via |
| − | 18 | II.1-D11-8.b |  | Formation continue | les tests certifiés |
| − | 8 | II.1-D1-8.b |  | Formation continue | les tests certifiés |
| − | 10 | II.1.D4 |  | Formation continue | génie |
| − | 10 | II.1-D4-1 | Ingénieur | Formation continue | universitaire de |
| − | 15 | II.1.D9 |  | Formation continue | Côte d'Azur, spécialité |
| − | 10 | II.1-D4-2 | Engineering | Formation continue | Institution - |
| − | 10 | II.1-D4-2 | Ecole | Formation continue | Bioengineering |
| − | 15 | II.1-D9-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | polytechnique universitaire de |
| − | 15 | II.1-D9-1 |  | Formation continue | spécialité Mathématiques appliquées |
| − | 8 | II.1-D1-7-1 | universitaire Dernière rentrée accréditée | Formation continue | 2022 |
| − | 10 | II.1-D4-3 | toxicologie , | Formation continue | modélisation pour |
| − | 10 | II.1-D4-3 | d'ingénieur la biologie , | Formation continue | réglementaires pour le |
| − | 10 | II.1-D4-3 | vivant , | Formation continue | , sécurité |
| − | 18 | II.1-D11-7-1 | universitaire Dernière rentrée accréditée | Formation continue | 2027 |
| − | 8 | II.1.D2 |  | Formation continue | spécialité électronique |
| − | 15 | II.1-D9-2 |  | Formation continue | from Higher Education Institution - |
| − | 15 | II.1-D9-2 | Intitulé de ce diplôme en anglais | Formation continue | Côte d'Azur - in Applied |
| − | 8 | II.1-D2-1 |  | Formation continue | universitaire de |
| − | 15 | II.1-D9-3 |  | Formation continue | finances et assurances , pricing |
| − | 15 | II.1-D9-3 |  | Formation continue | numérique , optimisation et |
| − | 15 | II.1-D9-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation continue | simulation , data science et big data , |
| − | 15 | II.1-D9-3 |  | Formation continue | artificielle , algorithmique et |
| − | 10 | II.1-D4-5 | ISO 9001:2015 qualité | Formation continue | France. Date |
| − | 10 | II.1-D4-5 | d’entrée en | Formation continue | 28/09/2025. |
| − | 15 | II.1-D9-5 | Accréditations ou labels de qualité | Formation continue | Veritas Certification France. Date |
| − | 15 | II.1-D9-5 | obtenus et date de fin (autres | Formation continue | Valable jusqu’au 28/09/2025. |
| − | 15 | II.1-D9-5 | labels Développement Durable) | Formation continue | Affaire n° : 14391772 |
| − | 14 | II.1-D7-8.a | Nom | Formation initiale sous statut d'apprenti | TOEIC, TOEFL, IELTS, BULATS ou |
| − | 14 | II.1-D7-8.a | du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'apprenti | tout autre test certifié |
| − | 14 | II.1-D7-8.a | Niveau l'obtention du diplôme | Formation initiale sous statut d'apprenti | TOEIC : 785, BULATS : B2 ou niveau |
| − | 14 | II.1-D7-8.a | requis | Formation initiale sous statut d'apprenti | équivalent via les tests certifiés |
| − | 18 | II.1-D11-anglais | Nom | Formation initiale sous statut d'apprenti | TOEIC, TOEFL, IELTS, |
| − | 18 | II.1-D11-anglais | du(des) | Formation initiale sous statut d'apprenti | BULATS ou tout autre test |
| − | 18 | II.1-D11-anglais | test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | certifié |
| − | 18 | II.1-D11-anglais | l'obtention du diplôme Niveau | Formation initiale sous statut d'apprenti | TOEIC : 785, BULATS : B2 |
| − | 18 | II.1-D11-anglais | requis | Formation initiale sous statut d'apprenti | ou niveau équivalent via |
| − | 8 | II.1-D1-8.a | Nom | Formation initiale sous statut d'apprenti | TOEIC, TOEFL, IELTS, |
| − | 8 | II.1-D1-8.a | du(des) | Formation initiale sous statut d'apprenti | BULATS ou tout autre test |
| − | 8 | II.1-D1-8.a | test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | certifié |
| − | 8 | II.1-D1-8.a | l'obtention du diplôme Niveau | Formation initiale sous statut d'apprenti | TOEIC : 785, BULATS : B2 |
| − | 8 | II.1-D1-8.a | requis | Formation initiale sous statut d'apprenti | ou niveau équivalent via |
| − | 18 | II.1-D11-8.b |  | Formation initiale sous statut d'apprenti | les tests certifiés |
| − | 8 | II.1-D1-8.b |  | Formation initiale sous statut d'apprenti | les tests certifiés |
| − | 10 | II.1.D4 |  | Formation initiale sous statut d'apprenti | de l'Université de Nice, spécialité |
| − | 13 | II.1.D7 |  | Formation initiale sous statut d'apprenti | spécialité bâtiment |
| − | 10 | II.1-D4-1 | Ingénieur | Formation initiale sous statut d'apprenti | diplômé de l'Ecole polytechnique |
| − | 10 | II.1-D4-1 | l'Université de | Formation initiale sous statut d'apprenti | Nice, spécialité génie biologique |
| − | 14 | II.1.D8 |  | Formation initiale sous statut d'apprenti | Côte d'Azur, spécialité Robotique |
| − | 10 | II.1-D4-2 | Engineering | Formation initiale sous statut d'apprenti | master degree from Higher Education |
| − | 10 | II.1-D4-2 | Ecole | Formation initiale sous statut d'apprenti | polytechnique d’Université Côte d'Azur - in |
| − | 13 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | universitaire de |
| − | 14 | II.1-D8-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire de |
| − | 14 | II.1-D8-1 |  | Formation initiale sous statut d'apprenti | spécialité Robotique |
| − | 8 | II.1-D1-7-1 | universitaire Dernière rentrée accréditée | Formation initiale sous statut d'apprenti | 2027 |
| − | 10 | II.1-D4-3 | toxicologie , | Formation initiale sous statut d'apprenti | pharmacologie , bioinformatique , |
| − | 10 | II.1-D4-3 | d'ingénieur la biologie , | Formation initiale sous statut d'apprenti | évaluation du risque , affaires |
| − | 10 | II.1-D4-3 | vivant , | Formation initiale sous statut d'apprenti | biotechnologie , santé humaine , environnement |
| − | 10 | II.1-D4-3 | des produits | Formation initiale sous statut d'apprenti | chimiques et biologiques |
| − | 13 | II.1-D7-2 |  | Formation initiale sous statut d'apprenti | Education Institution - |
| − | 13 | II.1-D7-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'apprenti | d'Azur - in Civil |
| − | 18 | II.1-D11-7-1 | universitaire Dernière rentrée accréditée | Formation initiale sous statut d'apprenti | 2027 |
| − | 14 | II.1-D8-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'apprenti | from Higher Education Institution - |
| − | 14 | II.1-D8-2 |  | Formation initiale sous statut d'apprenti | Côte d'Azur - in Robotics |
| − | 14 | II.1-D8-2 |  | Formation initiale sous statut d'apprenti | autonomes , mécanique pour la |
| − | 8 | II.1.D2 |  | Formation initiale sous statut d'apprenti | de l'Université de Nice, |
| − | 10 | II.1-D4-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/36558/ |
| − | 13 | II.1-D7-3 |  | Formation initiale sous statut d'apprenti | mécanique des solides et |
| − | 13 | II.1-D7-3 |  | Formation initiale sous statut d'apprenti | thermique et |
| − | 13 | II.1-D7-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'apprenti | gestion énergétique des |
| − | 13 | II.1-D7-3 |  | Formation initiale sous statut d'apprenti | et éclairage , |
| − | 14 | II.1-D8-3 |  | Formation initiale sous statut d'apprenti | , traitement du signal , réseaux |
| − | 14 | II.1-D8-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | sans fil , robotic operating |
| − | 14 | II.1-D8-3 | (Mots clés) | Formation initiale sous statut d'apprenti | et ergonomie , électronique |
| − | 14 | II.1-D8-3 |  | Formation initiale sous statut d'apprenti | automatique continue et linéaire , |
| − | 8 | II.1-D2-1 |  | Formation initiale sous statut d'apprenti | diplômé de l'Ecole polytechnique |
| − | 8 | II.1-D2-1 |  | Formation initiale sous statut d'apprenti | de Nice, spécialité électronique |
| − | 10 | II.1-D4-5 | ISO 9001:2015 qualité | Formation initiale sous statut d'apprenti | par Bureau Veritas Certification |
| − | 10 | II.1-D4-5 | d’entrée en | Formation initiale sous statut d'apprenti | vigueur : 29/09/2022. Valable jusqu’au |
| − | 10 | II.1-D4-5 | Certificat n° : Eur-Ace et | Formation initiale sous statut d'apprenti | FR076131-2 Affaire n° : 14391772 |
| − | 13 | II.1-D7-5 | Accréditations ou labels de qualité | Formation initiale sous statut d'apprenti | France. Date |
| − | 13 | II.1-D7-5 | obtenus et date de fin (autres | Formation initiale sous statut d'apprenti | jusqu’au 28/09/2025. |
| − | 13 | II.1-D7-5 | qu'accréditation CTI, label Eur-Ace et labels Développement Durable) | Formation initiale sous statut d'apprenti | 14391772 |
| − | 14 | II.1-D8-5 | Accréditations ou labels de qualité | Formation initiale sous statut d'apprenti | Veritas Certification France. Date |
| − | 14 | II.1-D8-5 | obtenus et date de fin (autres | Formation initiale sous statut d'apprenti | Valable jusqu’au 28/09/2025. |
| − | 14 | II.1-D8-5 | labels Développement Durable) | Formation initiale sous statut d'apprenti | Affaire n° : 14391772 |
| − | 15 | II.1-D8-8.a | Nom | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou |
| − | 15 | II.1-D8-8.a | du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | tout autre test certifié |
| − | 15 | II.1-D8-8.a | Niveau l'obtention du diplôme | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau |
| − | 15 | II.1-D8-8.a | requis | Formation initiale sous statut d'étudiant | équivalent via les tests certifiés |
| − | 13 | II.1-D6-8.a | Nom | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout |
| − | 13 | II.1-D6-8.a | du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | autre test certifié |
| − | 13 | II.1-D6-8.a | Niveau l'obtention du diplôme | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau |
| − | 13 | II.1-D6-8.a | requis | Formation initiale sous statut d'étudiant | équivalent via les tests certifiés |
| − | 16 | II.1-D9-8.a | Nom | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou |
| − | 16 | II.1-D9-8.a | du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | tout autre test certifié |
| − | 16 | II.1-D9-8.a | Niveau l'obtention du diplôme | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau |
| − | 16 | II.1-D9-8.a | requis | Formation initiale sous statut d'étudiant | équivalent via les tests certifiés |
| − | 14 | II.1-D7-8.a | Nom | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou |
| − | 14 | II.1-D7-8.a | du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | tout autre test certifié |
| − | 14 | II.1-D7-8.a | Niveau l'obtention du diplôme | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau |
| − | 14 | II.1-D7-8.a | requis | Formation initiale sous statut d'étudiant | équivalent via les tests certifiés |
| − | 18 | II.1-D11-anglais | Nom | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, |
| − | 18 | II.1-D11-anglais | du(des) | Formation initiale sous statut d'étudiant | BULATS ou tout autre test |
| − | 18 | II.1-D11-anglais | test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | certifié |
| − | 18 | II.1-D11-anglais | l'obtention du diplôme Niveau | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 |
| − | 18 | II.1-D11-anglais | requis | Formation initiale sous statut d'étudiant | ou niveau équivalent via |
| − | 8 | II.1-D1-8.a | Nom | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, |
| − | 8 | II.1-D1-8.a | du(des) | Formation initiale sous statut d'étudiant | BULATS ou tout autre test |
| − | 8 | II.1-D1-8.a | test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | certifié |
| − | 8 | II.1-D1-8.a | l'obtention du diplôme Niveau | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 |
| − | 8 | II.1-D1-8.a | requis | Formation initiale sous statut d'étudiant | ou niveau équivalent via |
| − | 18 | II.1-D11-8.b |  | Formation initiale sous statut d'étudiant | les tests certifiés |
| − | 8 | II.1-D1-8.b |  | Formation initiale sous statut d'étudiant | les tests certifiés |
| − | 13 | II.1.D7 |  | Formation initiale sous statut d'étudiant | universitaire de l'Université de Nice, |
| − | 15 | II.1.D9 |  | Formation initiale sous statut d'étudiant | polytechnique universitaire de l'université |
| − | 16 | II.1.D10 |  | Formation initiale sous statut d'étudiant | polytechnique universitaire de l'université |
| − | 14 | II.1.D8 |  | Formation initiale sous statut d'étudiant | polytechnique universitaire de l'université |
| − | 13 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole polytechnique |
| − | 13 | II.1-D7-1 |  | Formation initiale sous statut d'étudiant | l'Université de Nice, spécialité bâtiment |
| − | 14 | II.1-D8-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'École |
| − | 14 | II.1-D8-1 |  | Formation initiale sous statut d'étudiant | l'université Côte d'Azur, |
| − | 15 | II.1-D9-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'École |
| − | 15 | II.1-D9-1 |  | Formation initiale sous statut d'étudiant | l'université Côte d'Azur, |
| − | 8 | II.1-D1-7-1 | universitaire Dernière rentrée accréditée | Formation initiale sous statut d'étudiant | 2027 |
| − | 16 | II.1-D10-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'École |
| − | 16 | II.1-D10-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | l'université Côte d'Azur, |
| − | 16 | II.1-D10-1 |  | Formation initiale sous statut d'étudiant | l'aménagement |
| − | 13 | II.1-D7-2 |  | Formation initiale sous statut d'étudiant | Engineering master degree from Higher |
| − | 13 | II.1-D7-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'étudiant | Ecole polytechnique d’Université Côte |
| − | 13 | II.1-D7-2 |  | Formation initiale sous statut d'étudiant | Engineering |
| − | 18 | II.1-D11-7-1 | universitaire Dernière rentrée accréditée | Formation initiale sous statut d'étudiant | 2027 |
| − | 14 | II.1-D8-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'étudiant | Engineering master degree |
| − | 14 | II.1-D8-2 |  | Formation initiale sous statut d'étudiant | Ecole polytechnique d’Université |
| − | 14 | II.1-D8-2 |  | Formation initiale sous statut d'étudiant | conception de véhicules |
| − | 8 | II.1.D2 |  | Formation initiale sous statut d'étudiant | l'Ecole polytechnique universitaire |
| − | 15 | II.1-D9-2 |  | Formation initiale sous statut d'étudiant | Engineering master degree |
| − | 15 | II.1-D9-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'étudiant | Ecole polytechnique d’Université |
| − | 15 | II.1-D9-2 |  | Formation initiale sous statut d'étudiant | Mathematics |
| − | 16 | II.1-D10-2 |  | Formation initiale sous statut d'étudiant | Engineering master degree |
| − | 16 | II.1-D10-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'étudiant | Ecole polytechnique d’Université |
| − | 16 | II.1-D10-2 |  | Formation initiale sous statut d'étudiant | Landscape Engineering |
| − | 13 | II.1-D7-3 |  | Formation initiale sous statut d'étudiant | génie civil , technique de construction , |
| − | 13 | II.1-D7-3 |  | Formation initiale sous statut d'étudiant | des fluides , structure de bâtiment , |
| − | 13 | II.1-D7-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'étudiant | thermodynamique , gestion immobilière , |
| − | 13 | II.1-D7-3 |  | Formation initiale sous statut d'étudiant | bâtiments , bâtiment intelligent , acoustique |
| − | 13 | II.1-D7-3 |  | Formation initiale sous statut d'étudiant | conditionnement de l'air |
| − | 14 | II.1-D8-3 |  | Formation initiale sous statut d'étudiant | robotique , intelligence artificielle |
| − | 14 | II.1-D8-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | de capteurs et communications |
| − | 14 | II.1-D8-3 | (Mots clés) | Formation initiale sous statut d'étudiant | system , interaction homme-machine |
| − | 14 | II.1-D8-3 |  | Formation initiale sous statut d'étudiant | de puissance et énergie , |
| − | 8 | II.1-D2-1 |  | Formation initiale sous statut d'étudiant | Ingénieur |
| − | 8 | II.1-D2-1 | Intitulé exact du diplôme | Formation initiale sous statut d'étudiant | d'ingénieur |
| − | 8 | II.1-D2-1 |  | Formation initiale sous statut d'étudiant | l'Université |
| − | 15 | II.1-D9-3 |  | Formation initiale sous statut d'étudiant | mathématiques appliquées , |
| − | 15 | II.1-D9-3 |  | Formation initiale sous statut d'étudiant | d'options , analyse et calcul |
| − | 15 | II.1-D9-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'étudiant | commande , modélisation et |
| − | 15 | II.1-D9-3 |  | Formation initiale sous statut d'étudiant | machine learning , intelligence |
| − | 15 | II.1-D9-3 |  | Formation initiale sous statut d'étudiant | programmation |
| − | 16 | II.1-D10-3 |  | Formation initiale sous statut d'étudiant | hydrologie et hydraulique , |
| − | 16 | II.1-D10-3 |  | Formation initiale sous statut d'étudiant | d'assainissement , modélisation |
| − | 16 | II.1-D10-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | dimensionnement et gestion |
| − | 16 | II.1-D10-3 | (Mots clés) | Formation initiale sous statut d'étudiant | eaux souterraines , aménagement |
| − | 16 | II.1-D10-3 |  | Formation initiale sous statut d'étudiant | , capteurs et mesures physiques |
| − | 13 | II.1-D7-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/38323/ |
| − | 8 | II.1-D2-2 |  | Formation initiale sous statut d'étudiant | anglais |
| − | 14 | II.1-D8-4 |  | Formation initiale sous statut d'étudiant | algorithmiques et programmation |
| − | 14 | II.1-D8-4 | Objectif de la formation : lien vers la fiche RNCP de cette formation | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/35637/ |
| − | 8 | II.1-D2-3 |  | Formation initiale sous statut d'étudiant | d'ingénieur |
| − | 15 | II.1-D9-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/37929/ |
| − | 13 | II.1-D7-5 | Accréditations ou labels de qualité | Formation initiale sous statut d'étudiant | ISO 9001:2015 par Bureau Veritas Certification |
| − | 13 | II.1-D7-5 | obtenus et date de fin (autres | Formation initiale sous statut d'étudiant | d’entrée en vigueur : 29/09/2022. Valable |
| − | 13 | II.1-D7-5 | qu'accréditation CTI, label Eur-Ace et labels Développement Durable) | Formation initiale sous statut d'étudiant | Certificat n° : FR076131-2 Affaire n° : |
| − | 16 | II.1-D10-4 |  | Formation initiale sous statut d'étudiant | géographique , pollution et |
| − | 16 | II.1-D10-4 | Objectif de la formation : lien vers la fiche RNCP de cette formation | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/38324/ |
| − | 8 | II.1-D2-4 |  | Formation initiale sous statut d'étudiant | lien vers la |
| − | 14 | II.1-D8-5 | Accréditations ou labels de qualité | Formation initiale sous statut d'étudiant | ISO 9001:2015 par Bureau |
| − | 14 | II.1-D8-5 | obtenus et date de fin (autres | Formation initiale sous statut d'étudiant | d’entrée en vigueur : 29/09/2022. |
| − | 14 | II.1-D8-5 | qu'accréditation CTI, label Eur-Ace | Formation initiale sous statut d'étudiant | et |
| − | 14 | II.1-D8-5 | labels Développement Durable) | Formation initiale sous statut d'étudiant | Certificat n° : FR076131-2 |
| − | 15 | II.1-D9-5 | Accréditations ou labels de qualité | Formation initiale sous statut d'étudiant | ISO 9001:2015 par Bureau |
| − | 15 | II.1-D9-5 | obtenus et date de fin (autres | Formation initiale sous statut d'étudiant | d’entrée en vigueur : 29/09/2022. |
| − | 15 | II.1-D9-5 | qu'accréditation CTI, label Eur-Ace | Formation initiale sous statut d'étudiant | et |
| − | 15 | II.1-D9-5 | labels Développement Durable) | Formation initiale sous statut d'étudiant | Certificat n° : FR076131-2 |
| − | 11 | II.1-D4-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 12 | II.1-D5-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 17 | II.1-D10-5 |  | Valeur | Certification France. Date jusqu’au 28/09/2025. 14391772 |
| − | 9 | II.1-D2-7-1 |  | Valeur | 2022 |
| − | 17 | II.1-D10-7-1 |  | Valeur | 2025 |
| − | 17 | II.1-D10-Exigence |  | Valeur | du(des) TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| − | 12 | II.1-D5-9 |  | Valeur | effectuant une césure, quelle |
| − | 11 | II.1-D4-9 |  | Valeur | 0 |
| − | 12 | II.1-D5-10.a |  | Valeur | préparation du diplôme - euros) |
| − | 9 | II.1-D2-9 |  | Valeur | effectuant une césure, quelle |
| − | 11 | II.1-D4-10.a |  | Valeur | 601 |
| − | 12 | II.1-D5-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 17 | II.1-D10-9 |  | Valeur | 1 |
| − | 9 | II.1-D2-10.a |  | Valeur | préparation du diplôme - euros) |
| − | 12 | II.1-D5-11 |  | Valeur | Oui |
| − | 11 | II.1-D4-10.b |  | Valeur | 0 |
| − | 9 | II.1-D2-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 17 | II.1-D10-10.a |  | Valeur | 0 |
| − | 11 | II.1-D4-11 |  | Valeur | Oui |
| − | 9 | II.1-D2-11 |  | Valeur | Oui |
| − | 17 | II.1-D10-10.b |  | Valeur | 0 |
| − | 17 | II.1-D10-11 |  | Valeur | Non |
| − | 11 | II.1-D4-7-1 |  | Valeur | 2027 |
| − | 12 | II.1-D5-7-1 |  | Valeur | 2022 |
| − | 9 | II.1-D2-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 17 | II.1-D10-6 |  | Valeur | Formation initiale sous statut d'apprenti |
| − | 12 | II.1-D6-5 |  | Valeur | Certification France. Date jusqu’au 28/09/2025. 14391772 |
| − | 17 | II.1-D11-5 |  | Valeur | Certification France. Date jusqu’au 28/09/2025. 14391772 |
| − | 3 | I.5 |  | Valeur | 17 ESINSA 1991. |
| − | 7 | II.1-D1-5 |  | Valeur | Certification France. Date jusqu’au 28/09/2025. 14391772 |
| − | 9 | II.1-D2-8.a | Nom du(des) test(s) | Valeur | l'obtention du diplôme |
| − | 12 | II.1-D5-8.a | Nom du(des) test(s) | Valeur | l'obtention du diplôme |
| − | 11 | II.1-D4-8.a | Niveau requis | Valeur | tests certifiés |
| + | 16 | II.1-D9-8.a | Nom du(des) test(s) | FISEA | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 16 | II.1-D9-8.a | Niveau requis | FISEA | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 16 | II.1-D9-7-1 | Durée d'accréditation CTI | FISEA | 3 ans (Restreinte) |
| + | 15 | II.1-D8-8.a | Nom du(des) test(s) | Formation continue | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 15 | II.1-D8-8.a | Niveau requis | Formation continue | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 18 | II.1-D11-anglais | Nom du(des) test(s) | Formation continue | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 18 | II.1-D11-anglais | Niveau requis | Formation continue | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 8 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 8 | II.1-D1-8.a | Niveau requis | Formation continue | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 15 | II.1-D8-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Restreinte) |
| + | 18 | II.1-D11-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 18 | II.1-D11-7-1 | Dernière rentrée universitaire accréditée | Formation continue | 2027 |
| + | 8 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation continue | 8 ans (Maximale) |
| + | 8 | II.1-D1-7-1 | Dernière rentrée universitaire accréditée | Formation continue | 2022 |
| + | 14 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 14 | II.1-D7-8.a | Niveau requis | Formation initiale sous statut d'apprenti | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 18 | II.1-D11-anglais | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 18 | II.1-D11-anglais | Niveau requis | Formation initiale sous statut d'apprenti | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 8 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 8 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'apprenti | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 17 | II.1-D10-Exigence | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 17 | II.1-D10-Exigence | Niveau requis | Formation initiale sous statut d'apprenti | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 17 | II.1-D10-9 |  | Formation initiale sous statut d'apprenti | 1 |
| + | 17 | II.1-D10-10.a |  | Formation initiale sous statut d'apprenti | 0 |
| + | 18 | II.1-D11-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 5 ans (Maximale) |
| + | 18 | II.1-D11-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'apprenti | 2027 |
| + | 13 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 3 ans (Restreinte) |
| + | 8 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 5 ans (Maximale) |
| + | 8 | II.1-D1-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'apprenti | 2027 |
| + | 14 | II.1-D7-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 5 ans (Maximale) |
| + | 17 | II.1-D10-10.b |  | Formation initiale sous statut d'apprenti | 0 |
| + | 17 | II.1-D10-11 |  | Formation initiale sous statut d'apprenti | Non |
| + | 17 | II.1-D10-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 3 ans (Restreinte) |
| + | 17 | II.1-D10-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'apprenti | 2025 |
| + | 17 | II.1-D10-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'apprenti | Sophia Antipolis |
| + | 15 | II.1-D8-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 15 | II.1-D8-8.a | Niveau requis | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 13 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 13 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 16 | II.1-D9-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 16 | II.1-D9-8.a | Niveau requis | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 14 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 14 | II.1-D7-8.a | Niveau requis | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 18 | II.1-D11-anglais | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 18 | II.1-D11-anglais | Niveau requis | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 8 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 8 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 11 | II.1-D4-9 |  | Formation initiale sous statut d'étudiant | 0 |
| + | 11 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 11 | II.1-D4-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2027 |
| + | 11 | II.1-D4-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Sophia Antipolis |
| + | 12 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 8 ans (Maximale) |
| + | 12 | II.1-D5-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2022 |
| + | 12 | II.1-D5-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Sophia Antipolis |
| + | 11 | II.1-D4-10.a |  | Formation initiale sous statut d'étudiant | 601 |
| + | 11 | II.1-D4-10.b |  | Formation initiale sous statut d'étudiant | 0 |
| + | 12 | II.1-D5-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 11 | II.1-D4-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 9 | II.1-D2-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 15 | II.1-D8-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Restreinte) |
| + | 18 | II.1-D11-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 18 | II.1-D11-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2027 |
| + | 13 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 16 | II.1-D9-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 8 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 8 | II.1-D1-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2027 |
| + | 14 | II.1-D7-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 9 | II.1-D2-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2022 |
| + | 9 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Sophia Antipolis |
| + | 9 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 8 ans (Maximale) |
| + | 11 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 11 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 17 | II.1-D10-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2022. Valable jusqu’au 28/09/2025. Certificat n° : FR076131-2 Affaire n° : 14391772 |
| + | 10 | II.1-D4-1 |  | Valeur | universitaire de l'Université de Nice, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nice, spécialité génie biologique |
| + | 10 | II.1.D4 |  | Valeur | universitaire de l'Université de Nice, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nice, spécialité génie biologique |
| + | 13 | II.1-D7-1 |  | Valeur | universitaire de l'Université de Nice, spécialité bâtiment Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nice, spécialité bâtiment |
| + | 13 | II.1.D7 |  | Valeur | universitaire de l'Université de Nice, spécialité bâtiment Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nice, spécialité bâtiment |
| + | 14 | II.1-D8-1 |  | Valeur | universitaire de l'université Côte d'Azur, spécialité Robotique Ingénieur diplômé de l'École polytechnique universitaire de l'université Côte d'Azur, spécialité Robotique |
| + | 14 | II.1.D8 |  | Valeur | universitaire de l'université Côte d'Azur, spécialité Robotique Ingénieur diplômé de l'École polytechnique universitaire de l'université Côte d'Azur, spécialité Robotique |
| + | 15 | II.1-D9-1 |  | Valeur | universitaire de l'université Côte d'Azur, spécialité Ingénieur diplômé de l'École polytechnique universitaire de l'université Côte d'Azur, spécialité Mathématiques appliquées |
| + | 15 | II.1.D9 |  | Valeur | universitaire de l'université Côte d'Azur, spécialité Ingénieur diplômé de l'École polytechnique universitaire de l'université Côte d'Azur, spécialité Mathématiques appliquées |
| + | 16 | II.1-D10-1 |  | Valeur | universitaire de l'université Côte d'Azur, spécialité Génie de Ingénieur diplômé de l'École polytechnique universitaire de l'université Côte d'Azur, spécialité Génie de l'eau et de l'aménagement |
| + | 16 | II.1.D10 |  | Valeur | universitaire de l'université Côte d'Azur, spécialité Génie de Ingénieur diplômé de l'École polytechnique universitaire de l'université Côte d'Azur, spécialité Génie de l'eau et de l'aménagement |
| + | 10 | II.1-D4-2 |  | Valeur | Engineering master degree from Higher Education Institution - Ecole polytechnique d’Université Côte d'Azur - in Bioengineering |
| + | 10 | II.1-D4-3 |  | Valeur | toxicologie , pharmacologie , bioinformatique , modélisation pour la biologie , évaluation du risque , affaires réglementaires pour le vivant , biotechnologie , santé humaine , environnement , sécurité des produits chimiques et biologiques |
| + | 13 | II.1-D7-2 |  | Valeur | Engineering master degree from Higher Education Institution - Ecole polytechnique d’Université Côte d'Azur - in Civil Engineering |
| + | 14 | II.1-D8-2 |  | Valeur | Engineering master degree from Higher Education Institution - Ecole polytechnique d’Université Côte d'Azur - in Robotics |
| + | 8 | II.1-D2-1 |  | Valeur | universitaire de l'Université de Nice, spécialité électronique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nice, spécialité électronique |
| + | 8 | II.1.D2 |  | Valeur | universitaire de l'Université de Nice, spécialité électronique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nice, spécialité électronique |
| + | 15 | II.1-D9-2 |  | Valeur | Engineering master degree from Higher Education Institution - Ecole polytechnique d’Université Côte d'Azur - in Applied Mathematics |
| + | 13 | II.1-D7-3 |  | Valeur | génie civil , technique de construction , mécanique des solides et des fluides , structure de bâtiment , thermique et thermodynamique , gestion immobilière , gestion énergétique des bâtiments , bâtiment intelligent , acoustique et éclairage , conditionnement de l'air |
| + | 16 | II.1-D10-2 |  | Valeur | Engineering master degree from Higher Education Institution - Ecole polytechnique d’Université Côte d'Azur - in Water and Landscape Engineering |
| + | 14 | II.1-D8-3 |  | Valeur | conception de véhicules autonomes , mécanique pour la robotique , intelligence artificielle , traitement du signal , réseaux de capteurs et communications sans fil , robotic operating system , interaction homme-machine et ergonomie , électronique de puissance et énergie , automatique continue et linéaire , algorithmiques et programmation |
| + | 10 | II.1-D4-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/36558/ |
| + | 12 | II.1-D6-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2022. Valable jusqu’au 28/09/2025. Certificat n° : FR076131-2 Affaire n° : 14391772 |
| + | 15 | II.1-D9-3 |  | Valeur | mathématiques appliquées , finances et assurances , pricing d'options , analyse et calcul numérique , optimisation et commande , modélisation et simulation , data science et big data , machine learning , intelligence artificielle , algorithmique et programmation |
| + | 10 | II.1-D4-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2022. Valable jusqu’au 28/09/2025. Certificat n° : FR076131-2 Affaire n° : 14391772 |
| + | 16 | II.1-D10-3 |  | Valeur | hydrologie et hydraulique , réseaux de distribution et d'assainissement , modélisation et simulation numérique , dimensionnement et gestion des réseaux , eaux de surface et eaux souterraines , aménagement paysager , sciences du végétal , capteurs et mesures physiques , systèmes d'information géographique , pollution et environnement |
| + | 13 | II.1-D7-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/38323/ |
| + | 14 | II.1-D8-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/35637/ |
| + | 13 | II.1-D7-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2022. Valable jusqu’au 28/09/2025. Certificat n° : FR076131-2 Affaire n° : 14391772 |
| + | 15 | II.1-D9-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37929/ |
| + | 14 | II.1-D8-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2022. Valable jusqu’au 28/09/2025. Certificat n° : FR076131-2 Affaire n° : 14391772 |
| + | 16 | II.1-D10-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/38324/ |
| + | 17 | II.1-D11-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2022. Valable jusqu’au 28/09/2025. Certificat n° : FR076131-2 Affaire n° : 14391772 |
| + | 15 | II.1-D9-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2022. Valable jusqu’au 28/09/2025. Certificat n° : FR076131-2 Affaire n° : 14391772 |
| + | 3 | I.5 |  | Valeur | Ecole Supérieure en Sciences Informatiques : ESSI créée le 17 mars 1986 par décret n°86-643. Ecole Supérieure d'Ingénieurs de Nice Sophia Antipolis : ESINSA créée le 14 février 1992 par décret n°92-148. Magistère de pharmacologie de l'université de Nice créé en 1991. |
| + | 7 | II.1-D1-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2022. Valable jusqu’au 28/09/2025. Certificat n° : FR076131-2 Affaire n° : 14391772 |
| + | 17 | II.1-D10-6 | 1 | Voie | Formation initiale sous statut d'apprenti |
| + | 9 | II.1-D2-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 11 | II.1-D4-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 12 | II.1-D5-6 | 1 | Voie | Formation initiale sous statut d'étudiant |

### NICE-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 15 | II.1-D9-8.a | Nom | FISEA | TOEIC, TOEFL, IELTS, BULATS ou |
| − | 15 | II.1-D9-8.a | du(des) Exigence en anglais pour test(s) | FISEA | tout autre test certifié |
| − | 15 | II.1-D9-8.a | Niveau l'obtention du diplôme | FISEA | TOEIC : 785, BULATS : B2 ou niveau |
| − | 15 | II.1-D9-8.a | requis | FISEA | équivalent via les tests certifiés |
| − | 15 | II.1.D10 |  | FISEA | Côte d'Azur, spécialité Génie de |
| − | 15 | II.1-D10-1 |  | FISEA | polytechnique universitaire de |
| − | 15 | II.1-D10-1 | Intitulé exact du diplôme d'ingénieur | FISEA | spécialité Génie de l'eau et de |
| − | 15 | II.1-D10-2 |  | FISEA | from Higher Education Institution - |
| − | 15 | II.1-D10-2 | Intitulé de ce diplôme en anglais | FISEA | Côte d'Azur - in Water and |
| − | 15 | II.1-D10-3 |  | FISEA | réseaux de distribution et |
| − | 15 | II.1-D10-3 | Caractéristiques du diplôme d'ingénieur | FISEA | et simulation numérique , |
| − | 15 | II.1-D10-3 | (Mots clés) | FISEA | , changement climatique et gestion |
| − | 15 | II.1-D10-5 | Accréditations ou labels de qualité | FISEA | Veritas Certification France. Date |
| − | 15 | II.1-D10-5 | obtenus et date de fin (autres | FISEA | Valable jusqu’au 28/09/2028. |
| − | 15 | II.1-D10-5 | labels Développement Durable) | FISEA | Affaire n° : 25310071 |
| − | 9 | II.1.D4 |  | Formation continue | génie |
| − | 9 | II.1-D4-1 | Ingénieur | Formation continue | universitaire de |
| − | 14 | II.1-D8-7-1 |  | Formation continue | Sophia |
| − | 14 | II.1-D8-7-1 |  | Formation continue | Antipolis |
| − | 14 | II.1-D8-7-1 |  | Formation continue | (Restreinte) |
| − | 17 | II.1-D11-7-1 |  | Formation continue | Sophia |
| − | 17 | II.1-D11-7-1 |  | Formation continue | Antipolis |
| − | 17 | II.1-D11-7-1 |  | Formation continue | (Maximale) |
| − | 9 | II.1-D4-2 | Engineering | Formation continue | Institution - |
| − | 9 | II.1-D4-2 | Ecole | Formation continue | Bioengineering |
| − | 7 | II.1-D1-7-1 | Site(s) où s'effectue la | Formation continue | Sophia |
| − | 7 | II.1-D1-7-1 | formation | Formation continue | Antipolis |
| − | 7 | II.1-D1-7-1 |  | Formation continue | (Maximale) |
| − | 14 | II.1-D9-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de |
| − | 14 | II.1-D9-1 |  | Formation continue | appliquées |
| − | 9 | II.1-D4-3 | d'ingénieur pharmacologie | Formation continue | moléculaire , |
| − | 9 | II.1-D4-3 | microbiologies | Formation continue | risques |
| − | 7 | II.1.D2 |  | Formation continue | électronique |
| − | 14 | II.1-D9-2 |  | Formation continue | Institution - |
| − | 14 | II.1-D9-2 | Intitulé de ce diplôme en anglais Ecole | Formation continue | Applied |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de |
| − | 14 | II.1-D9-3 |  | Formation continue | discrets et |
| − | 14 | II.1-D9-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation continue | systèmes |
| − | 14 | II.1-D9-3 |  | Formation continue | statistiques pour |
| − | 9 | II.1-D4-5 | ISO 9001:2015 qualité | Formation continue | France. Date |
| − | 9 | II.1-D4-5 | d’entrée en | Formation continue | 28/09/2028. |
| − | 14 | II.1-D9-5 | ISO Accréditations ou labels de qualité | Formation continue | Date |
| − | 14 | II.1-D9-5 | obtenus et date de fin (autres | Formation continue | 28/09/2028. |
| − | 13 | II.1-D7-8.a | Nom | Formation initiale sous statut d'apprenti | TOEIC, TOEFL, IELTS, BULATS ou |
| − | 13 | II.1-D7-8.a | du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'apprenti | tout autre test certifié |
| − | 13 | II.1-D7-8.a | Niveau l'obtention du diplôme | Formation initiale sous statut d'apprenti | TOEIC : 785, BULATS : B2 ou niveau |
| − | 13 | II.1-D7-8.a | requis | Formation initiale sous statut d'apprenti | équivalent via les tests certifiés |
| − | 7 | II.1-D1-8.a | Nom | Formation initiale sous statut d'apprenti | TOEIC, TOEFL, IELTS, BULATS |
| − | 7 | II.1-D1-8.a | du(des) Exigence en anglais test(s) | Formation initiale sous statut d'apprenti | ou tout autre test certifié |
| − | 7 | II.1-D1-8.a | diplôme pour l'obtention du Niveau | Formation initiale sous statut d'apprenti | TOEIC : 785, BULATS : B2 ou |
| − | 7 | II.1-D1-8.a | requis | Formation initiale sous statut d'apprenti | niveau équivalent via les tests |
| − | 7 | II.1-D1-8.b |  | Formation initiale sous statut d'apprenti | certifiés |
| − | 9 | II.1.D4 |  | Formation initiale sous statut d'apprenti | de l'Université de Nice, spécialité |
| − | 12 | II.1.D7 |  | Formation initiale sous statut d'apprenti | spécialité bâtiment |
| − | 9 | II.1-D4-1 | Ingénieur | Formation initiale sous statut d'apprenti | diplômé de l'Ecole polytechnique |
| − | 9 | II.1-D4-1 | l'Université de | Formation initiale sous statut d'apprenti | Nice, spécialité génie biologique |
| − | 13 | II.1.D8 |  | Formation initiale sous statut d'apprenti | Côte d'Azur, spécialité Robotique |
| − | 9 | II.1-D4-2 | Engineering | Formation initiale sous statut d'apprenti | master degree from Higher Education |
| − | 9 | II.1-D4-2 | Ecole | Formation initiale sous statut d'apprenti | polytechnique d’Université Côte d'Azur - in |
| − | 12 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | universitaire de |
| − | 7 | II.1-D1-7-1 |  | Formation initiale sous statut d'apprenti | Sophia Antipolis |
| − | 9 | II.1-D4-3 | d'ingénieur pharmacologie | Formation initiale sous statut d'apprenti | , biotechnologies , biologie |
| − | 9 | II.1-D4-3 | microbiologies | Formation initiale sous statut d'apprenti | , toxicologie et évaluation des |
| − | 7 | II.1.D2 |  | Formation initiale sous statut d'apprenti | l'Université de Nice, spécialité |
| − | 13 | II.1-D8-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire de |
| − | 13 | II.1-D8-1 |  | Formation initiale sous statut d'apprenti | spécialité Robotique |
| − | 12 | II.1-D7-2 |  | Formation initiale sous statut d'apprenti | Education Institution - |
| − | 12 | II.1-D7-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'apprenti | d'Azur - in Civil |
| − | 9 | II.1-D4-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/39450 |
| − | 13 | II.1-D8-2 |  | Formation initiale sous statut d'apprenti | from Higher Education Institution - |
| − | 13 | II.1-D8-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'apprenti | Côte d'Azur - in Autonomous |
| − | 12 | II.1-D7-3 |  | Formation initiale sous statut d'apprenti | structure de bâtiment , |
| − | 12 | II.1-D7-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | électronique et |
| − | 12 | II.1-D7-3 | (Mots clés) | Formation initiale sous statut d'apprenti | intelligent , énergie, |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | l'Ecole polytechnique universitaire |
| − | 7 | II.1-D2-1 |  | Formation initiale sous statut d'apprenti | spécialité électronique |
| − | 9 | II.1-D4-5 | ISO 9001:2015 qualité | Formation initiale sous statut d'apprenti | par Bureau Veritas Certification |
| − | 9 | II.1-D4-5 | d’entrée en | Formation initiale sous statut d'apprenti | vigueur : 29/09/2025. Valable jusqu’au |
| − | 9 | II.1-D4-5 | Certificat n° : Eur-Ace et | Formation initiale sous statut d'apprenti | FR098430-1 Affaire n° : 25310071 |
| − | 13 | II.1-D8-3 |  | Formation initiale sous statut d'apprenti | autonomes , mécanique et énergie pour |
| − | 13 | II.1-D8-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | artificielle et prise de décision , vision, |
| − | 13 | II.1-D8-3 | (Mots clés) | Formation initiale sous statut d'apprenti | réseaux de capteurs, |
| − | 13 | II.1-D8-3 |  | Formation initiale sous statut d'apprenti | navigation |
| − | 12 | II.1-D7-5 | Accréditations ou labels de qualité | Formation initiale sous statut d'apprenti | France. Date |
| − | 12 | II.1-D7-5 | obtenus et date de fin (autres | Formation initiale sous statut d'apprenti | jusqu’au 28/09/2028. |
| − | 12 | II.1-D7-5 | qu'accréditation CTI, label Eur-Ace et labels Développement Durable) | Formation initiale sous statut d'apprenti | 25310071 |
| − | 13 | II.1-D8-5 | Accréditations ou labels de qualité | Formation initiale sous statut d'apprenti | Veritas Certification France. Date |
| − | 13 | II.1-D8-5 | obtenus et date de fin (autres | Formation initiale sous statut d'apprenti | Valable jusqu’au 28/09/2028. |
| − | 13 | II.1-D8-5 | labels Développement Durable) | Formation initiale sous statut d'apprenti | Affaire n° : 25310071 |
| − | 15 | II.1-D9-8.a | Nom | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou |
| − | 15 | II.1-D9-8.a | du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | tout autre test certifié |
| − | 15 | II.1-D9-8.a | Niveau l'obtention du diplôme | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau |
| − | 15 | II.1-D9-8.a | requis | Formation initiale sous statut d'étudiant | équivalent via les tests certifiés |
| − | 13 | II.1-D7-8.a | Nom | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou |
| − | 13 | II.1-D7-8.a | du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | tout autre test certifié |
| − | 13 | II.1-D7-8.a | Niveau l'obtention du diplôme | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau |
| − | 13 | II.1-D7-8.a | requis | Formation initiale sous statut d'étudiant | équivalent via les tests certifiés |
| − | 12 | II.1-D6-8.a | Nom | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout |
| − | 12 | II.1-D6-8.a | du(des) Exigence en anglais pour test(s) | Formation initiale sous statut d'étudiant | autre test certifié |
| − | 12 | II.1-D6-8.a | Niveau l'obtention du diplôme | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau |
| − | 14 | II.1-D8-8.a | Nom du(des) | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout autre |
| − | 14 | II.1-D8-8.a | test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | test certifié |
| − | 14 | II.1-D8-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau équivalent |
| − | 14 | II.1-D8-8.a |  | Formation initiale sous statut d'étudiant | via les tests certifiés |
| − | 7 | II.1-D1-8.a | Nom | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS |
| − | 7 | II.1-D1-8.a | du(des) Exigence en anglais test(s) | Formation initiale sous statut d'étudiant | ou tout autre test certifié |
| − | 7 | II.1-D1-8.a | diplôme pour l'obtention du Niveau | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou |
| − | 7 | II.1-D1-8.a | requis | Formation initiale sous statut d'étudiant | niveau équivalent via les tests |
| − | 12 | II.1-D6-8.b |  | Formation initiale sous statut d'étudiant | équivalent via les tests certifiés |
| − | 7 | II.1-D1-8.b |  | Formation initiale sous statut d'étudiant | certifiés |
| − | 12 | II.1.D7 |  | Formation initiale sous statut d'étudiant | universitaire de l'Université de Nice, |
| − | 14 | II.1.D9 |  | Formation initiale sous statut d'étudiant | universitaire de l'université Côte d'Azur, spécialité |
| − | 15 | II.1.D10 |  | Formation initiale sous statut d'étudiant | polytechnique universitaire de l'université |
| − | 13 | II.1.D8 |  | Formation initiale sous statut d'étudiant | polytechnique universitaire de l'université |
| − | 12 | II.1-D7-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole polytechnique |
| − | 12 | II.1-D7-1 |  | Formation initiale sous statut d'étudiant | l'Université de Nice, spécialité bâtiment |
| − | 7 | II.1-D1-7-1 |  | Formation initiale sous statut d'étudiant | Sophia Antipolis |
| − | 14 | II.1-D9-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'École polytechnique universitaire |
| − | 14 | II.1-D9-1 |  | Formation initiale sous statut d'étudiant | l'université Côte d'Azur, spécialité Mathématiques |
| − | 7 | II.1.D2 |  | Formation initiale sous statut d'étudiant | polytechnique universitaire de |
| − | 13 | II.1-D8-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'École |
| − | 13 | II.1-D8-1 |  | Formation initiale sous statut d'étudiant | l'université Côte d'Azur, |
| − | 12 | II.1-D7-2 |  | Formation initiale sous statut d'étudiant | Engineering master degree from Higher |
| − | 12 | II.1-D7-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'étudiant | Ecole polytechnique d’Université Côte |
| − | 12 | II.1-D7-2 |  | Formation initiale sous statut d'étudiant | Engineering |
| − | 15 | II.1-D10-1 |  | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'École |
| − | 15 | II.1-D10-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | l'université Côte d'Azur, |
| − | 15 | II.1-D10-1 |  | Formation initiale sous statut d'étudiant | l'aménagement |
| − | 14 | II.1-D9-2 |  | Formation initiale sous statut d'étudiant | Engineering master degree from Higher Education |
| − | 14 | II.1-D9-2 | Intitulé de ce diplôme en anglais Ecole | Formation initiale sous statut d'étudiant | polytechnique d’Université Côte d'Azur - in |
| − | 14 | II.1-D9-2 |  | Formation initiale sous statut d'étudiant | Mathematics |
| − | 13 | II.1-D8-2 |  | Formation initiale sous statut d'étudiant | Engineering master degree |
| − | 13 | II.1-D8-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'étudiant | Ecole polytechnique d’Université |
| − | 13 | II.1-D8-2 |  | Formation initiale sous statut d'étudiant | Robotics |
| − | 12 | II.1-D7-3 |  | Formation initiale sous statut d'étudiant | génie civil , technique de construction et |
| − | 12 | II.1-D7-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | mécanique des solides et des fluides , |
| − | 12 | II.1-D7-3 | (Mots clés) | Formation initiale sous statut d'étudiant | informatique connectés pour le bâtiment |
| − | 12 | II.1-D7-3 |  | Formation initiale sous statut d'étudiant | thermique et thermodynamique |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de |
| − | 7 | II.1-D2-1 |  | Formation initiale sous statut d'étudiant | l'Université de Nice, |
| − | 15 | II.1-D10-2 |  | Formation initiale sous statut d'étudiant | Engineering master degree |
| − | 15 | II.1-D10-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'étudiant | Ecole polytechnique d’Université |
| − | 15 | II.1-D10-2 |  | Formation initiale sous statut d'étudiant | Environment Engineering |
| − | 14 | II.1-D9-3 |  | Formation initiale sous statut d'étudiant | intelligence artificielle et data sciences , mathématiques |
| − | 14 | II.1-D9-3 |  | Formation initiale sous statut d'étudiant | financières et actuarielles , résolution de problèmes |
| − | 14 | II.1-D9-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'étudiant | continus , modélisation et calcul numérique pour les |
| − | 14 | II.1-D9-3 |  | Formation initiale sous statut d'étudiant | complexes , méthodes d'optimisation et outils |
| − | 14 | II.1-D9-3 | l'aide | Formation initiale sous statut d'étudiant | à la décision |
| − | 13 | II.1-D8-3 |  | Formation initiale sous statut d'étudiant | ingénierie des véhicules |
| − | 13 | II.1-D8-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | la robotique , intelligence |
| − | 13 | II.1-D8-3 | (Mots clés) | Formation initiale sous statut d'étudiant | radar et traitement du signal , |
| − | 13 | II.1-D8-3 |  | Formation initiale sous statut d'étudiant | communications sans fil et |
| − | 12 | II.1-D7-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/38323 |
| − | 15 | II.1-D10-3 |  | Formation initiale sous statut d'étudiant | hydrologie et hydraulique , |
| − | 15 | II.1-D10-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | d'assainissement , modélisation |
| − | 15 | II.1-D10-3 | (Mots clés) | Formation initiale sous statut d'étudiant | protection de l'environnement |
| − | 15 | II.1-D10-3 |  | Formation initiale sous statut d'étudiant | des risques |
| − | 7 | II.1-D2-3 |  | Formation initiale sous statut d'étudiant | d'ingénieur |
| − | 14 | II.1-D9-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/37929 |
| − | 13 | II.1-D8-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/35637 |
| − | 7 | II.1-D2-4 |  | Formation initiale sous statut d'étudiant | la |
| − | 12 | II.1-D7-5 | Accréditations ou labels de qualité | Formation initiale sous statut d'étudiant | ISO 9001:2015 par Bureau Veritas Certification |
| − | 12 | II.1-D7-5 | obtenus et date de fin (autres | Formation initiale sous statut d'étudiant | d’entrée en vigueur : 29/09/2025. Valable |
| − | 12 | II.1-D7-5 | qu'accréditation CTI, label Eur-Ace et labels Développement Durable) | Formation initiale sous statut d'étudiant | Certificat n° : FR098430-1 Affaire n° : |
| − | 15 | II.1-D10-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/38324 |
| − | 14 | II.1-D9-5 | ISO Accréditations ou labels de qualité | Formation initiale sous statut d'étudiant | 9001:2015 par Bureau Veritas Certification France. |
| − | 14 | II.1-D9-5 | obtenus et date de fin (autres | Formation initiale sous statut d'étudiant | d’entrée en vigueur : 29/09/2025. Valable jusqu’au |
| − | 14 | II.1-D9-5 | qu'accréditation CTI, label Eur-Ace et labels Développement Durable) | Formation initiale sous statut d'étudiant | Certificat n° : FR098430-1 Affaire n° : 25310071 |
| − | 13 | II.1-D8-5 | Accréditations ou labels de qualité | Formation initiale sous statut d'étudiant | ISO 9001:2015 par Bureau |
| − | 13 | II.1-D8-5 | obtenus et date de fin (autres | Formation initiale sous statut d'étudiant | d’entrée en vigueur : 29/09/2025. |
| − | 13 | II.1-D8-5 | qu'accréditation CTI, label Eur-Ace | Formation initiale sous statut d'étudiant | et |
| − | 13 | II.1-D8-5 | labels Développement Durable) | Formation initiale sous statut d'étudiant | Certificat n° : FR098430-1 |
| − | 7 | II.1-D2-5 |  | Formation initiale sous statut d'étudiant | et |
| − | 15 | II.1-D10-5 | Accréditations ou labels de qualité | Formation initiale sous statut d'étudiant | ISO 9001:2015 par Bureau |
| − | 15 | II.1-D10-5 | obtenus et date de fin (autres | Formation initiale sous statut d'étudiant | d’entrée en vigueur : 29/09/2025. |
| − | 15 | II.1-D10-5 | qu'accréditation CTI, label Eur-Ace | Formation initiale sous statut d'étudiant | et |
| − | 15 | II.1-D10-5 | labels Développement Durable) | Formation initiale sous statut d'étudiant | Certificat n° : FR098430-1 |
| − | 8 | II.1-D2-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 10 | II.1-D4-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 11 | II.1-D5-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 16 | II.1-D10-6 |  | Valeur | Formation initiale sous statut d'apprenti |
| − | 16 | II.1-D10-Exigence |  | Valeur | du(des) TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| − | 8 | II.1-D2-9 |  | Valeur | effectuant une césure, quelle |
| − | 11 | II.1-D5-9 |  | Valeur | effectuant une césure, quelle |
| − | 10 | II.1-D4-9 |  | Valeur | 1 |
| − | 16 | II.1-D10-9 |  | Valeur | effectuant |
| − | 8 | II.1-D2-10.a |  | Valeur | à l'école par l'apprenant diplôme (hors CVEC) - |
| − | 11 | II.1-D5-10.a |  | Valeur | à l'école par l'apprenant diplôme (hors CVEC) - |
| − | 10 | II.1-D4-10.a |  | Valeur | 630 |
| − | 16 | II.1-D10-10.a |  | Valeur | à l'école préparation |
| − | 8 | II.1-D2-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 11 | II.1-D5-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 10 | II.1-D4-10.b |  | Valeur | préparation (hors |
| − | 8 | II.1-D2-11 |  | Valeur | Oui |
| − | 11 | II.1-D5-11 |  | Valeur | Oui |
| − | 16 | II.1-D10-10.b |  | Valeur | préparation (hors |
| − | 10 | II.1-D4-11 |  | Valeur | Oui |
| − | 16 | II.1-D10-11 |  | Valeur | Oui |
| − | 8 | II.1-D2-7-1 |  | Valeur | 2022 |
| − | 10 | II.1-D4-7-1 |  | Valeur | 2027 |
| − | 11 | II.1-D5-7-1 |  | Valeur | 2022 |
| − | 16 | II.1-D10-7-1 |  | Valeur | 2027 |
| − | 11 | II.1-D6-5 |  | Valeur | Certification France. Date jusqu’au 28/09/2028. 25310071 |
| − | 16 | II.1-D11-5 |  | Valeur | Certification France. Date jusqu’au 28/09/2028. 25310071 |
| − | 3 | I.5 |  | Valeur | 17 ESINSA 1991. |
| − | 6 | II.1-D1-5 |  | Valeur | Certification France. Date jusqu’au 28/09/2028. 25310071 |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) | Valeur | l'obtention du diplôme |
| − | 11 | II.1-D5-8.a | Nom du(des) test(s) | Valeur | l'obtention du diplôme |
| − | 10 | II.1-D4-8.a | Niveau requis | Valeur | tests certifiés |
| + | 15 | II.1-D9-8.a | Nom du(des) test(s) | FISEA | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 15 | II.1-D9-8.a | Niveau requis | FISEA | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 15 | II.1-D9-7-1 | Durée d'accréditation CTI | FISEA | 2 ans (Maximale) |
| + | 17 | II.1-D11-7-1 | Site(s) où s'effectue la formation | Formation continue | Sophia Antipolis |
| + | 17 | II.1-D11-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 7 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation continue | Sophia Antipolis |
| + | 7 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation continue | 8 ans (Maximale) |
| + | 14 | II.1-D8-7-1 | Site(s) où s'effectue la formation | Formation continue | Sophia Antipolis |
| + | 14 | II.1-D8-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Restreinte) |
| + | 16 | II.1-D10-Exigence | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 16 | II.1-D10-Exigence | Niveau requis | Formation initiale sous statut d'apprenti | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 13 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 13 | II.1-D7-8.a | Niveau requis | Formation initiale sous statut d'apprenti | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'apprenti | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 16 | II.1-D10-11 |  | Formation initiale sous statut d'apprenti | Oui |
| + | 13 | II.1-D7-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 5 ans (Maximale) |
| + | 16 | II.1-D10-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 2 ans (Restreinte) |
| + | 16 | II.1-D10-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'apprenti | 2027 |
| + | 16 | II.1-D10-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'apprenti | Sophia Antipolis |
| + | 7 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'apprenti | Sophia Antipolis |
| + | 7 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 5 ans (Maximale) |
| + | 12 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'apprenti | 3 ans (Restreinte) |
| + | 15 | II.1-D9-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 15 | II.1-D9-8.a | Niveau requis | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 13 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 13 | II.1-D7-8.a | Niveau requis | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 12 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 12 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 14 | II.1-D8-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 14 | II.1-D8-8.a | Niveau requis | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 10 | II.1-D4-9 |  | Formation initiale sous statut d'étudiant | 1 |
| + | 10 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 10 | II.1-D4-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2027 |
| + | 10 | II.1-D4-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Sophia Antipolis |
| + | 11 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 8 ans (Maximale) |
| + | 11 | II.1-D5-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2022 |
| + | 11 | II.1-D5-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Sophia Antipolis |
| + | 8 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 8 ans (Maximale) |
| + | 8 | II.1-D2-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2022 |
| + | 8 | II.1-D2-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Sophia Antipolis |
| + | 10 | II.1-D4-10.a |  | Formation initiale sous statut d'étudiant | 630 |
| + | 11 | II.1-D5-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 8 | II.1-D2-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 10 | II.1-D4-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 15 | II.1-D9-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 13 | II.1-D7-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 7 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Sophia Antipolis |
| + | 7 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 12 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC, TOEFL, IELTS, BULATS ou tout autre test certifié |
| + | 10 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'étudiant | TOEIC : 785, BULATS : B2 ou niveau équivalent via les tests certifiés |
| + | 9 | II.1-D4-1 |  | Valeur | universitaire de l'Université de Nice, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nice, spécialité génie biologique |
| + | 9 | II.1.D4 |  | Valeur | universitaire de l'Université de Nice, spécialité génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nice, spécialité génie biologique |
| + | 12 | II.1-D7-1 |  | Valeur | universitaire de l'Université de Nice, spécialité bâtiment Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nice, spécialité bâtiment |
| + | 12 | II.1.D7 |  | Valeur | universitaire de l'Université de Nice, spécialité bâtiment Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nice, spécialité bâtiment |
| + | 14 | II.1-D9-1 |  | Valeur | universitaire de l'université Côte d'Azur, spécialité Ingénieur diplômé de l'École polytechnique universitaire de l'université Côte d'Azur, spécialité Mathématiques appliquées |
| + | 14 | II.1.D9 |  | Valeur | universitaire de l'université Côte d'Azur, spécialité Ingénieur diplômé de l'École polytechnique universitaire de l'université Côte d'Azur, spécialité Mathématiques appliquées |
| + | 13 | II.1-D8-1 |  | Valeur | universitaire de l'université Côte d'Azur, spécialité Robotique Ingénieur diplômé de l'École polytechnique universitaire de l'université Côte d'Azur, spécialité Robotique |
| + | 13 | II.1.D8 |  | Valeur | universitaire de l'université Côte d'Azur, spécialité Robotique Ingénieur diplômé de l'École polytechnique universitaire de l'université Côte d'Azur, spécialité Robotique |
| + | 15 | II.1-D10-1 |  | Valeur | universitaire de l'université Côte d'Azur, spécialité Génie de Ingénieur diplômé de l'École polytechnique universitaire de l'université Côte d'Azur, spécialité Génie de l'eau et de l'aménagement |
| + | 15 | II.1.D10 |  | Valeur | universitaire de l'université Côte d'Azur, spécialité Génie de Ingénieur diplômé de l'École polytechnique universitaire de l'université Côte d'Azur, spécialité Génie de l'eau et de l'aménagement |
| + | 9 | II.1-D4-2 |  | Valeur | Engineering master degree from Higher Education Institution - Ecole polytechnique d’Université Côte d'Azur - in Bioengineering |
| + | 9 | II.1-D4-3 |  | Valeur | pharmacologie , biotechnologies , biologie moléculaire , microbiologies , toxicologie et évaluation des risques |
| + | 12 | II.1-D7-2 |  | Valeur | Engineering master degree from Higher Education Institution - Ecole polytechnique d’Université Côte d'Azur - in Civil Engineering |
| + | 7 | II.1-D2-1 |  | Valeur | universitaire de l'Université de Nice, spécialité électronique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nice, spécialité électronique |
| + | 7 | II.1.D2 |  | Valeur | universitaire de l'Université de Nice, spécialité électronique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Nice, spécialité électronique |
| + | 14 | II.1-D9-2 |  | Valeur | Engineering master degree from Higher Education Institution - Ecole polytechnique d’Université Côte d'Azur - in Applied Mathematics |
| + | 9 | II.1-D4-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/39450 |
| + | 13 | II.1-D8-2 |  | Valeur | Engineering master degree from Higher Education Institution - Ecole polytechnique d’Université Côte d'Azur - in Autonomous Robotics |
| + | 12 | II.1-D7-3 |  | Valeur | génie civil , technique de construction et structure de bâtiment , mécanique des solides et des fluides , électronique et informatique connectés pour le bâtiment intelligent , énergie, thermique et thermodynamique |
| + | 11 | II.1-D6-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2025. Valable jusqu’au 28/09/2028. Certificat n° : FR098430-1 Affaire n° : 25310071 |
| + | 15 | II.1-D10-2 |  | Valeur | Engineering master degree from Higher Education Institution - Ecole polytechnique d’Université Côte d'Azur - in Water and Environment Engineering |
| + | 14 | II.1-D9-3 |  | Valeur | intelligence artificielle et data sciences , mathématiques financières et actuarielles , résolution de problèmes discrets et continus , modélisation et calcul numérique pour les systèmes complexes , méthodes d'optimisation et outils statistiques pour l'aide à la décision |
| + | 9 | II.1-D4-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2025. Valable jusqu’au 28/09/2028. Certificat n° : FR098430-1 Affaire n° : 25310071 |
| + | 13 | II.1-D8-3 |  | Valeur | ingénierie des véhicules autonomes , mécanique et énergie pour la robotique , intelligence artificielle et prise de décision , vision, radar et traitement du signal , réseaux de capteurs, communications sans fil et navigation |
| + | 15 | II.1-D10-3 |  | Valeur | hydrologie et hydraulique , réseaux de distribution et d'assainissement , modélisation et simulation numérique , protection de l'environnement , changement climatique et gestion des risques |
| + | 12 | II.1-D7-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/38323 |
| + | 16 | II.1-D11-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2025. Valable jusqu’au 28/09/2028. Certificat n° : FR098430-1 Affaire n° : 25310071 |
| + | 14 | II.1-D9-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/37929 |
| + | 13 | II.1-D8-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/35637 |
| + | 12 | II.1-D7-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2025. Valable jusqu’au 28/09/2028. Certificat n° : FR098430-1 Affaire n° : 25310071 |
| + | 15 | II.1-D10-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/38324 |
| + | 14 | II.1-D9-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2025. Valable jusqu’au 28/09/2028. Certificat n° : FR098430-1 Affaire n° : 25310071 |
| + | 13 | II.1-D8-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2025. Valable jusqu’au 28/09/2028. Certificat n° : FR098430-1 Affaire n° : 25310071 |
| + | 15 | II.1-D10-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2025. Valable jusqu’au 28/09/2028. Certificat n° : FR098430-1 Affaire n° : 25310071 |
| + | 3 | I.5 |  | Valeur | Ecole Supérieure en Sciences Informatiques : ESSI créée le 17 mars 1986 par décret n°86-643. Ecole Supérieure d'Ingénieurs de Nice Sophia Antipolis : ESINSA créée le 14 février 1992 par décret n°92-148. Magistère de pharmacologie de l'université de Nice créé en 1991. |
| + | 6 | II.1-D1-5 |  | Valeur | ISO 9001:2015 par Bureau Veritas Certification France. Date d’entrée en vigueur : 29/09/2025. Valable jusqu’au 28/09/2028. Certificat n° : FR098430-1 Affaire n° : 25310071 |
| + | 16 | II.1-D10-6 | 1 | Voie | Formation initiale sous statut d'apprenti |
| + | 8 | II.1-D2-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 10 | II.1-D4-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 11 | II.1-D5-6 | 1 | Voie | Formation initiale sous statut d'étudiant |

### ORLEANS-cti-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 14 | II.1-D7-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 14 | II.1-D7-8.a | l'obtention du diplôme Niveau requis | Formation continue | B1 (550) |
| − | 10 | II.1.D4 |  | Formation continue | Système |
| − | 11 | II.1.D5 |  | Formation continue | Matériaux et |
| − | 13 | II.1.D7 |  | Formation continue | Génie |
| − | 9 | II.1.D3 |  | Formation continue | Génie |
| − | 12 | II.1.D6 |  | Formation continue | Energétique |
| − | 8 | II.1.D2 |  | Formation continue | Génie civil et |
| − | 12 | II.1-D6-1 | Ingénieur | Formation continue | universitaire de |
| − | 14 | II.1-D7-7-1 |  | Formation continue | (Maximale) |
| − | 11 | II.1-D5-1 | Ingénieur | Formation continue | universitaire de |
| − | 11 | II.1-D5-1 | l'université | Formation continue | mécatronique |
| − | 13 | II.1-D7-1 | Ingénieur | Formation continue | universitaire de |
| − | 9 | II.1-D3-1 | Ingénieur | Formation continue | universitaire de |
| − | 9 | II.1-D3-1 | l'université | Formation continue | et production |
| − | 8 | II.1-D2-1 | Ingénieur | Formation continue | universitaire de |
| − | 8 | II.1-D2-1 | l'université | Formation continue | environnement |
| − | 10 | II.1-D4-1 | Ingénieur | Formation continue | universitaire de |
| − | 10 | II.1-D4-1 | l'université bâtiment | Formation continue | d'information pour le |
| − | 9 | II.1-D3-2 |  | Formation continue | engineering |
| − | 11 | II.1-D5-2 |  | Formation continue | and |
| − | 12 | II.1-D6-3 | Energétique , | Formation continue | , |
| − | 12 | II.1-D6-3 | Combustion , d'ingénieur | Formation continue | Gestion de |
| − | 13 | II.1-D7-3 | Usine 4.0 , | Formation continue | industriels , |
| − | 13 | II.1-D7-3 | Supply chain d'ingénieur | Formation continue | Production , |
| − | 8 | II.1-D2-3 | Génie civil , | Formation continue | , Géo-sciences , |
| − | 8 | II.1-D2-3 | Travaux publics d'ingénieur | Formation continue | Construction durable |
| − | 8 | II.1-D2-3 | , Ingénierie | Formation continue | Bâtiment |
| − | 9 | II.1-D3-3 | Gestion de | Formation continue | , Optimisation |
| − | 9 | II.1-D3-3 | d'ingénieur des flux , Lean | Formation continue | Management de |
| − | 9 | II.1-D3-3 | projet , | Formation continue | , Qualité, |
| − | 9 | II.1-D3-3 | sécurité, | Formation continue | , Logistique |
| − | 11 | II.1-D5-3 | Conception | Formation continue | , Simulation |
| − | 11 | II.1-D5-3 | numérique , d'ingénieur | Formation continue | Céramiques , |
| − | 11 | II.1-D5-3 | Composites , | Formation continue | automatisés |
| − | 10 | II.1-D4-3 | Réseaux du | Formation continue | bâtiment , |
| − | 10 | II.1-D4-3 | d'ingénieur Domotique , | Formation continue | Ecoconception , |
| − | 10 | II.1-D4-3 | Construction intelligents | Formation continue | domicile , Capteurs |
| − | 12 | II.1-D6-5 |  | Formation continue | (15/02/2024 - |
| − | 13 | II.1-D7-5 |  | Formation continue | (15/02/2024 - |
| − | 8 | II.1-D2-5 |  | Formation continue | (15/02/2024 - |
| − | 11 | II.1-D5-5 |  | Formation continue | (15/02/2024 - |
| − | 9 | II.1-D3-5 |  | Formation continue | (15/02/2024 - |
| − | 10 | II.1-D4-5 |  | Formation continue | (15/02/2024 - |
| − | 10 | II.1-D3-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 11 | II.1-D4-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 13 | II.1-D6-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 9 | II.1-D2-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 12 | II.1-D5-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 8 | II.1-D1-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 14 | II.1-D7-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 14 | II.1-D7-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | B2 (785) |
| − | 10 | II.1.D4 |  | Formation initiale sous statut d'apprenti | de l'université d'Orléans, spécialité |
| − | 11 | II.1.D5 |  | Formation initiale sous statut d'apprenti | de l'université d'Orléans, spécialité |
| − | 11 | II.1-D5-1 | Ingénieur | Formation initiale sous statut d'apprenti | diplômé de l'Ecole polytechnique |
| − | 11 | II.1-D5-1 | l'université | Formation initiale sous statut d'apprenti | d'Orléans, spécialité Matériaux et |
| − | 10 | II.1-D4-1 | Ingénieur | Formation initiale sous statut d'apprenti | diplômé de l'Ecole polytechnique |
| − | 10 | II.1-D4-1 | l'université bâtiment | Formation initiale sous statut d'apprenti | d'Orléans, spécialité Système |
| − | 11 | II.1-D5-2 |  | Formation initiale sous statut d'apprenti | Master degree in Mechanical, material |
| − | 10 | II.1-D4-2 |  | Formation initiale sous statut d'apprenti | Master degree in Smart building |
| − | 11 | II.1-D5-3 | Conception | Formation initiale sous statut d'apprenti | mécanique , Conception de systèmes |
| − | 11 | II.1-D5-3 | numérique , d'ingénieur | Formation initiale sous statut d'apprenti | Calcul de structures , Matériaux , |
| − | 11 | II.1-D5-3 | Composites , | Formation initiale sous statut d'apprenti | Thermique , Mécatronique , Systèmes |
| − | 10 | II.1-D4-3 | Réseaux du | Formation initiale sous statut d'apprenti | bâtiment , Gestion technique du |
| − | 10 | II.1-D4-3 | d'ingénieur Domotique , | Formation initiale sous statut d'apprenti | Régulation thermique , Eclairage , |
| − | 10 | II.1-D4-3 | Construction intelligents | Formation initiale sous statut d'apprenti | durable , Energies , Maintien à |
| − | 11 | II.1-D5-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/39835/ |
| − | 10 | II.1-D4-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/36844/ |
| − | 11 | II.1-D5-5 |  | Formation initiale sous statut d'apprenti | certifiée par AFNOR qualification |
| − | 10 | II.1-D4-5 |  | Formation initiale sous statut d'apprenti | certifiée par AFNOR qualification |
| − | 10 | II.1-D3-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 11 | II.1-D4-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 14 | II.1-D7-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 14 | II.1-D7-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | B2 (785) |
| − | 13 | II.1.D7 |  | Formation initiale sous statut d'étudiant | de l'université d'Orléans, spécialité |
| − | 9 | II.1.D3 |  | Formation initiale sous statut d'étudiant | de l'université d'Orléans, spécialité |
| − | 12 | II.1.D6 |  | Formation initiale sous statut d'étudiant | de l'université d'Orléans, spécialité |
| − | 8 | II.1.D2 |  | Formation initiale sous statut d'étudiant | de l'université d'Orléans, spécialité |
| − | 12 | II.1-D6-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 12 | II.1-D6-1 | l'université | Formation initiale sous statut d'étudiant | d'Orléans, spécialité Energétique |
| − | 13 | II.1-D7-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 13 | II.1-D7-1 | l'université | Formation initiale sous statut d'étudiant | d'Orléans, spécialité Génie industriel |
| − | 9 | II.1-D3-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 9 | II.1-D3-1 | l'université | Formation initiale sous statut d'étudiant | d'Orléans, spécialité Génie mécanique |
| − | 8 | II.1-D2-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 8 | II.1-D2-1 | l'université | Formation initiale sous statut d'étudiant | d'Orléans, spécialité Génie civil et |
| − | 12 | II.1-D6-2 |  | Formation initiale sous statut d'étudiant | Master degree in Energy and mechanics |
| − | 13 | II.1-D7-2 |  | Formation initiale sous statut d'étudiant | Master degree in Industrial engineering |
| − | 9 | II.1-D3-2 |  | Formation initiale sous statut d'étudiant | Master degree in Manufacturing |
| − | 8 | II.1-D2-2 |  | Formation initiale sous statut d'étudiant | Master degree in Civil engineering |
| − | 12 | II.1-D6-3 | Energétique , | Formation initiale sous statut d'étudiant | Energie , Aérodynamique , Motorisation |
| − | 12 | II.1-D6-3 | Combustion , d'ingénieur | Formation initiale sous statut d'étudiant | Fluides , Aérospatial , Automobile , |
| − | 12 | II.1-D6-3 | l'énergie , | Formation initiale sous statut d'étudiant | Propulsion |
| − | 13 | II.1-D7-3 | Usine 4.0 , | Formation initiale sous statut d'étudiant | Performance industrielle , Procédés |
| − | 13 | II.1-D7-3 | Supply chain d'ingénieur | Formation initiale sous statut d'étudiant | , Systèmes d'information , Qualité , |
| − | 13 | II.1-D7-3 | Cosmétique , | Formation initiale sous statut d'étudiant | Pharmacie , Agro-alimentaire |
| − | 8 | II.1-D2-3 | Génie civil , | Formation initiale sous statut d'étudiant | Géo-environnement , Géo-matériaux |
| − | 8 | II.1-D2-3 | Travaux publics d'ingénieur | Formation initiale sous statut d'étudiant | , Infrastructures routières , |
| − | 8 | II.1-D2-3 | , Ingénierie | Formation initiale sous statut d'étudiant | environnementale , Ville durable , |
| − | 9 | II.1-D3-3 | Gestion de | Formation initiale sous statut d'étudiant | production , Performance industrielle |
| − | 9 | II.1-D3-3 | d'ingénieur des flux , Lean | Formation initiale sous statut d'étudiant | manufacturing , Supply chain , |
| − | 9 | II.1-D3-3 | projet , | Formation initiale sous statut d'étudiant | Mangement des femmes et des hommes |
| − | 9 | II.1-D3-3 | sécurité, | Formation initiale sous statut d'étudiant | environnement , Amélioration continue |
| − | 12 | II.1-D6-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/38075/ |
| − | 13 | II.1-D7-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/39187/ |
| − | 8 | II.1-D2-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/38074/ |
| − | 9 | II.1-D3-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/38055/ |
| − | 12 | II.1-D6-5 |  | Formation initiale sous statut d'étudiant | certifiée par AFNOR qualification |
| − | 13 | II.1-D7-5 |  | Formation initiale sous statut d'étudiant | certifiée par AFNOR qualification |
| − | 8 | II.1-D2-5 |  | Formation initiale sous statut d'étudiant | certifiée par AFNOR qualification |
| − | 9 | II.1-D3-5 |  | Formation initiale sous statut d'étudiant | certifiée par AFNOR qualification |
| − | 13 | II.1-D6-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 9 | II.1-D2-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 12 | II.1-D5-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D1-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 3 | I.5 |  | Valeur | 1983 24 |
| + | 10 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 11 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 13 | II.1-D6-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 9 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 12 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 8 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 14 | II.1-D7-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 14 | II.1-D7-8.a | Niveau requis | Formation continue | B1 (550) |
| + | 14 | II.1-D7-7-1 | Durée d'accréditation CTI | Formation continue | 3 ans (Maximale) |
| + | 10 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 11 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 14 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 14 | II.1-D7-8.a | Niveau requis | Formation initiale sous statut d'apprenti | B2 (785) |
| + | 13 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 12 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 14 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 14 | II.1-D7-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 (785) |
| + | 12 | II.1-D6-1 |  | Valeur | universitaire de l'université d'Orléans, spécialité Energétique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Energétique |
| + | 12 | II.1.D6 |  | Valeur | universitaire de l'université d'Orléans, spécialité Energétique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Energétique |
| + | 8 | II.1-D2-1 |  | Valeur | universitaire de l'université d'Orléans, spécialité Génie civil et Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Génie civil et environnement |
| + | 9 | II.1-D3-1 |  | Valeur | universitaire de l'université d'Orléans, spécialité Génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Génie mécanique et production |
| + | 11 | II.1-D5-1 |  | Valeur | universitaire de l'université d'Orléans, spécialité Matériaux et Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Matériaux et mécatronique |
| + | 13 | II.1-D7-1 |  | Valeur | universitaire de l'université d'Orléans, spécialité Génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Génie industriel |
| + | 8 | II.1.D2 |  | Valeur | universitaire de l'université d'Orléans, spécialité Génie civil et Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Génie civil et environnement |
| + | 9 | II.1.D3 |  | Valeur | universitaire de l'université d'Orléans, spécialité Génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Génie mécanique et production |
| + | 11 | II.1.D5 |  | Valeur | universitaire de l'université d'Orléans, spécialité Matériaux et Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Matériaux et mécatronique |
| + | 13 | II.1.D7 |  | Valeur | universitaire de l'université d'Orléans, spécialité Génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Génie industriel |
| + | 10 | II.1-D4-1 |  | Valeur | universitaire de l'université d'Orléans, spécialité Système Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Système d'information pour le bâtiment |
| + | 10 | II.1.D4 |  | Valeur | universitaire de l'université d'Orléans, spécialité Système Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Système d'information pour le bâtiment |
| + | 12 | II.1-D6-2 |  | Valeur | Engineering Master degree in Energy and mechanics |
| + | 8 | II.1-D2-2 |  | Valeur | Engineering Master degree in Civil engineering |
| + | 9 | II.1-D3-2 |  | Valeur | Engineering Master degree in Manufacturing engineering |
| + | 13 | II.1-D7-2 |  | Valeur | Engineering Master degree in Industrial engineering |
| + | 11 | II.1-D5-2 |  | Valeur | Engineering Master degree in Mechanical, material and mechatronics |
| + | 12 | II.1-D6-3 |  | Valeur | Energétique , Energie , Aérodynamique , Motorisation , Combustion , Fluides , Aérospatial , Automobile , Gestion de l'énergie , Propulsion |
| + | 10 | II.1-D4-2 |  | Valeur | Engeneering Master degree in Smart building |
| + | 13 | II.1-D7-3 |  | Valeur | Usine 4.0 , Performance industrielle , Procédés industriels , Supply chain , Systèmes d'information , Qualité , Production , Cosmétique , Pharmacie , Agro-alimentaire |
| + | 8 | II.1-D2-3 |  | Valeur | Génie civil , Géo-environnement , Géo-matériaux , Géo-sciences , Travaux publics , Infrastructures routières , Construction durable , Ingénierie environnementale , Ville durable , Bâtiment |
| + | 9 | II.1-D3-3 |  | Valeur | Gestion de production , Performance industrielle , Optimisation des flux , Lean manufacturing , Supply chain , Management de projet , Mangement des femmes et des hommes , Qualité, sécurité, environnement , Amélioration continue , Logistique |
| + | 11 | II.1-D5-3 |  | Valeur | Conception mécanique , Conception de systèmes , Simulation numérique , Calcul de structures , Matériaux , Céramiques , Composites , Thermique , Mécatronique , Systèmes automatisés |
| + | 10 | II.1-D4-3 |  | Valeur | Réseaux du bâtiment , Gestion technique du bâtiment , Domotique , Régulation thermique , Eclairage , Ecoconception , Construction durable , Energies , Maintien à domicile , Capteurs intelligents |
| + | 12 | II.1-D6-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/38075/ |
| + | 8 | II.1-D2-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/38074/ |
| + | 13 | II.1-D7-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/39187/ |
| + | 11 | II.1-D5-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/39835/ |
| + | 9 | II.1-D3-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/38055/ |
| + | 12 | II.1-D6-5 |  | Valeur | ISO 9001 : 2015 certifiée par AFNOR qualification (15/02/2024 - 02/02/2027) |
| + | 10 | II.1-D4-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/36844/ |
| + | 8 | II.1-D2-5 |  | Valeur | ISO 9001 : 2015 certifiée par AFNOR qualification (15/02/2024 - 02/02/2027) |
| + | 13 | II.1-D7-5 |  | Valeur | ISO 9001 : 2015 certifiée par AFNOR qualification (15/02/2024 - 02/02/2027) |
| + | 11 | II.1-D5-5 |  | Valeur | ISO 9001 : 2015 certifiée par AFNOR qualification (15/02/2024 - 02/02/2027) |
| + | 9 | II.1-D3-5 |  | Valeur | ISO 9001 : 2015 certifiée par AFNOR qualification (15/02/2024 - 02/02/2027) |
| + | 10 | II.1-D4-5 |  | Valeur | ISO 9001 : 2015 certifiée par AFNOR qualification (15/02/2024 - 02/02/2027) |
| + | 3 | I.5 |  | Valeur | Ecole Supérieure de l'énergie et des matériaux - 22 février 1983 Ecole Supérieure des procédés électroniques et optiques - 24 mars 1993 Institut polytechnique de l'Université d'Orléans - 16 avril 2002 |

### ORLEANS-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 12 | II.1-D7-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 12 | II.1-D7-8.a | l'obtention du diplôme Niveau requis | Formation continue | B1 (550) |
| − | 8 | II.1-D3-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 7 | II.1-D2-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 10 | II.1.D6 |  | Formation continue | Energétique |
| − | 11 | II.1.D7 |  | Formation continue | Génie |
| − | 9 | II.1.D5 |  | Formation continue | Matériaux et |
| − | 10 | II.1-D6-1 | Ingénieur | Formation continue | universitaire de |
| − | 12 | II.1-D7-7-1 |  | Formation continue | (Maximale) |
| − | 11 | II.1-D7-1 | Ingénieur | Formation continue | universitaire de |
| − | 9 | II.1-D5-1 | Ingénieur | Formation continue | universitaire de |
| − | 9 | II.1-D5-1 | l'université | Formation continue | mécatronique |
| − | 9 | II.1-D5-2 |  | Formation continue | and |
| − | 10 | II.1-D6-3 | d'ingénieur Energie , | Formation continue | , |
| − | 8 | II.1.D4 |  | Formation continue | Système |
| − | 11 | II.1-D7-3 | d'ingénieur Usine 4.0 , | Formation continue | industriels , |
| − | 9 | II.1-D5-3 | d'ingénieur Matériaux , | Formation continue | numérique , |
| − | 10 | II.1-D6-5 |  | Formation continue | (15/02/2024 - |
| − | 8 | II.1-D4-1 | Ingénieur | Formation continue | universitaire de |
| − | 8 | II.1-D4-1 | l'université bâtiment | Formation continue | d'information pour le |
| − | 11 | II.1-D7-5 |  | Formation continue | (15/02/2024 - |
| − | 9 | II.1-D5-5 |  | Formation continue | (15/02/2024 - |
| − | 7 | II.1.D3 |  | Formation continue | Génie |
| − | 8 | II.1-D4-3 | d'ingénieur Réseaux du | Formation continue | bâtiment , |
| − | 7 | II.1-D3-1 | Ingénieur | Formation continue | universitaire de |
| − | 7 | II.1-D3-1 | l'université | Formation continue | et production |
| − | 8 | II.1-D4-5 |  | Formation continue | (15/02/2024 - |
| − | 7 | II.1-D3-2 |  | Formation continue | engineering |
| − | 10 | II.1-D5-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 11 | II.1-D6-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 9 | II.1-D4-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 6 | II.1-D1-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 12 | II.1-D7-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 12 | II.1-D7-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | B2 (785) |
| − | 8 | II.1-D3-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 9 | II.1.D5 |  | Formation initiale sous statut d'apprenti | de l'université d'Orléans, spécialité |
| − | 9 | II.1-D5-1 | Ingénieur | Formation initiale sous statut d'apprenti | diplômé de l'Ecole polytechnique |
| − | 9 | II.1-D5-1 | l'université | Formation initiale sous statut d'apprenti | d'Orléans, spécialité Matériaux et |
| − | 9 | II.1-D5-2 |  | Formation initiale sous statut d'apprenti | Master degree in Mechanical, material |
| − | 8 | II.1.D4 |  | Formation initiale sous statut d'apprenti | de l'université d'Orléans, spécialité |
| − | 9 | II.1-D5-3 | d'ingénieur Matériaux , | Formation initiale sous statut d'apprenti | Mécanique , Mécatronique , Simulation |
| − | 9 | II.1-D5-3 | Conception | Formation initiale sous statut d'apprenti | de systèmes complexes |
| − | 9 | II.1-D5-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/42555/ |
| − | 8 | II.1-D4-1 | Ingénieur | Formation initiale sous statut d'apprenti | diplômé de l'Ecole polytechnique |
| − | 8 | II.1-D4-1 | l'université bâtiment | Formation initiale sous statut d'apprenti | d'Orléans, spécialité Système |
| − | 9 | II.1-D5-5 |  | Formation initiale sous statut d'apprenti | certifiée par AFNOR qualification |
| − | 8 | II.1-D4-2 |  | Formation initiale sous statut d'apprenti | Master degree in Smart building |
| − | 8 | II.1-D4-3 | d'ingénieur Réseaux du | Formation initiale sous statut d'apprenti | bâtiment , Gestion technique du |
| − | 8 | II.1-D4-3 | Domotique , | Formation initiale sous statut d'apprenti | Régulation thermique , Eclairage |
| − | 8 | II.1-D4-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/38056/ |
| − | 8 | II.1-D4-5 |  | Formation initiale sous statut d'apprenti | certifiée par AFNOR qualification |
| − | 9 | II.1-D4-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 12 | II.1-D7-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 12 | II.1-D7-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | B2 (785) |
| − | 7 | II.1-D2-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 10 | II.1.D6 |  | Formation initiale sous statut d'étudiant | de l'université d'Orléans, spécialité |
| − | 11 | II.1.D7 |  | Formation initiale sous statut d'étudiant | de l'université d'Orléans, spécialité |
| − | 10 | II.1-D6-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 10 | II.1-D6-1 | l'université | Formation initiale sous statut d'étudiant | d'Orléans, spécialité Energétique |
| − | 11 | II.1-D7-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 11 | II.1-D7-1 | l'université | Formation initiale sous statut d'étudiant | d'Orléans, spécialité Génie industriel |
| − | 10 | II.1-D6-2 |  | Formation initiale sous statut d'étudiant | Master degree in Energy and mechanics |
| − | 11 | II.1-D7-2 |  | Formation initiale sous statut d'étudiant | Master degree in Industrial engineering |
| − | 10 | II.1-D6-3 | d'ingénieur Energie , | Formation initiale sous statut d'étudiant | Aéronautique et Aérospatial , Motorisation |
| − | 10 | II.1-D6-3 | Aérodynamique | Formation initiale sous statut d'étudiant | , Combustion |
| − | 11 | II.1-D7-3 | d'ingénieur Usine 4.0 , | Formation initiale sous statut d'étudiant | Performance industrielle , Procédés |
| − | 11 | II.1-D7-3 | Supply chain | Formation initiale sous statut d'étudiant | , Systèmes d'information |
| − | 10 | II.1-D6-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/41597/ |
| − | 11 | II.1-D7-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/41596/ |
| − | 10 | II.1-D6-5 |  | Formation initiale sous statut d'étudiant | certifiée par AFNOR qualification |
| − | 11 | II.1-D7-5 |  | Formation initiale sous statut d'étudiant | certifiée par AFNOR qualification |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'étudiant | de l'université d'Orléans, spécialité |
| − | 7 | II.1-D3-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 7 | II.1-D3-1 | l'université | Formation initiale sous statut d'étudiant | d'Orléans, spécialité Génie mécanique |
| − | 7 | II.1-D3-2 |  | Formation initiale sous statut d'étudiant | Master degree in Manufacturing |
| − | 10 | II.1-D5-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 11 | II.1-D6-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 6 | II.1-D1-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| − | 3 | I.5 |  | Valeur | 1983 24 |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 12 | II.1-D7-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 12 | II.1-D7-8.a | Niveau requis | Formation continue | B1 (550) |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 12 | II.1-D7-7-1 | Durée d'accréditation CTI | Formation continue | 3 ans (Maximale) |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 6 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 12 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 12 | II.1-D7-8.a | Niveau requis | Formation initiale sous statut d'apprenti | B2 (785) |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 12 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 12 | II.1-D7-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 (785) |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 6 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D6-1 |  | Valeur | universitaire de l'université d'Orléans, spécialité Energétique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Energétique |
| + | 10 | II.1.D6 |  | Valeur | universitaire de l'université d'Orléans, spécialité Energétique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Energétique |
| + | 9 | II.1-D5-1 |  | Valeur | universitaire de l'université d'Orléans, spécialité Matériaux et Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Matériaux et mécatronique |
| + | 11 | II.1-D7-1 |  | Valeur | universitaire de l'université d'Orléans, spécialité Génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Génie industriel |
| + | 9 | II.1.D5 |  | Valeur | universitaire de l'université d'Orléans, spécialité Matériaux et Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Matériaux et mécatronique |
| + | 11 | II.1.D7 |  | Valeur | universitaire de l'université d'Orléans, spécialité Génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Génie industriel |
| + | 10 | II.1-D6-2 |  | Valeur | Engineering Master degree in Energy and mechanics |
| + | 11 | II.1-D7-2 |  | Valeur | Engineering Master degree in Industrial engineering |
| + | 9 | II.1-D5-2 |  | Valeur | Engineering Master degree in Mechanical, material and mechatronics |
| + | 10 | II.1-D6-3 |  | Valeur | Energie , Aéronautique et Aérospatial , Motorisation , Aérodynamique , Combustion |
| + | 11 | II.1-D7-3 |  | Valeur | Usine 4.0 , Performance industrielle , Procédés industriels , Supply chain , Systèmes d'information |
| + | 8 | II.1-D4-1 |  | Valeur | universitaire de l'université d'Orléans, spécialité Système Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Système d'information pour le bâtiment |
| + | 8 | II.1.D4 |  | Valeur | universitaire de l'université d'Orléans, spécialité Système Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Système d'information pour le bâtiment |
| + | 9 | II.1-D5-3 |  | Valeur | Matériaux , Mécanique , Mécatronique , Simulation numérique , Conception de systèmes complexes |
| + | 10 | II.1-D6-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/41597/ |
| + | 11 | II.1-D7-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/41596/ |
| + | 9 | II.1-D5-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/42555/ |
| + | 10 | II.1-D6-5 |  | Valeur | ISO 9001 : 2015 certifiée par AFNOR qualification (15/02/2024 - 02/02/2027) |
| + | 11 | II.1-D7-5 |  | Valeur | ISO 9001 : 2015 certifiée par AFNOR qualification (15/02/2024 - 02/02/2027) |
| + | 9 | II.1-D5-5 |  | Valeur | ISO 9001 : 2015 certifiée par AFNOR qualification (15/02/2024 - 02/02/2027) |
| + | 8 | II.1-D4-2 |  | Valeur | Engeneering Master degree in Smart building |
| + | 7 | II.1-D3-1 |  | Valeur | universitaire de l'université d'Orléans, spécialité Génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Génie mécanique et production |
| + | 7 | II.1.D3 |  | Valeur | universitaire de l'université d'Orléans, spécialité Génie Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université d'Orléans, spécialité Génie mécanique et production |
| + | 8 | II.1-D4-3 |  | Valeur | Réseaux du bâtiment , Gestion technique du bâtiment , Domotique , Régulation thermique , Eclairage |
| + | 8 | II.1-D4-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/38056/ |
| + | 8 | II.1-D4-5 |  | Valeur | ISO 9001 : 2015 certifiée par AFNOR qualification (15/02/2024 - 02/02/2027) |
| + | 7 | II.1-D3-2 |  | Valeur | Engineering Master degree in Manufacturing engineering |
| + | 3 | I.5 |  | Valeur | Ecole Supérieure de l'énergie et des matériaux - 22 février 1983 Ecole Supérieure des procédés électroniques et optiques - 24 mars 1993 Institut polytechnique de l'Université d'Orléans - 16 avril 2002 |

### SACLAY-cti-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 10 | II.1-D4-7-1 |  | Formation continue | (Maximale) |
| − | 9 | II.1-D3-7-1 |  | Formation continue | (Maximale) |
| − | 10 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 10 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation continue | B2 |
| − | 9 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 9 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation continue | B2 |
| − | 8 | II.1-D2-7-1 |  | Formation continue | (Maximale) |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation continue | B2 |
| − | 9 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de |
| − | 8 | II.1.D3 |  | Formation continue | photonique |
| − | 9 | II.1-D4-2 | Intitulé de ce diplôme en anglais | Formation continue | Saclay |
| − | 8 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de |
| − | 7 | II.1-D1-7-1 |  | Formation continue | (Maximale) |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation continue | B2 |
| − | 10 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 10 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| − | 9 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 9 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| − | 9 | II.1.D4 |  | Formation initiale sous statut d'apprenti | Paris Saclay, spécialité |
| − | 9 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 9 | II.1-D4-1 |  | Formation initiale sous statut d'apprenti | spécialité électronique |
| − | 8 | II.1.D3 |  | Formation initiale sous statut d'apprenti | Paris Saclay, spécialité |
| − | 9 | II.1-D4-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'apprenti | Engineering degree of Paris |
| − | 8 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 8 | II.1-D3-1 |  | Formation initiale sous statut d'apprenti | spécialité photonique |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| − | 10 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 10 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| − | 9 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 9 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| − | 9 | II.1.D4 |  | Formation initiale sous statut d'étudiant | universitaire de l'université |
| − | 9 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 9 | II.1-D4-1 |  | Formation initiale sous statut d'étudiant | l'université Paris Saclay, |
| − | 8 | II.1.D3 |  | Formation initiale sous statut d'étudiant | universitaire de l'université |
| − | 9 | II.1-D4-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'étudiant | Electrical and Electronics |
| − | 9 | II.1-D4-2 |  | Formation initiale sous statut d'étudiant | University |
| − | 8 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 8 | II.1-D3-1 |  | Formation initiale sous statut d'étudiant | l'université Paris Saclay, |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| − | 3 | I.5 |  | Valeur | de nom de l'IFIPS (Institut de l'Université Paris-Sud), qui a été créé d'une école au sens de résulte lui-même de la fusion l’Université Paris Sud-Orsay en Informatique de la 1990 en Optronique (NFIO) créée en Techniques Numériques (NFI TEAN) créée en |
| − | 40 | X.1 |  | Valeur | sécuriser La proche. Des 13 oeuvre. Ce |
| + | 10 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 9 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 10 | II.1-D4-8.a | Niveau requis | Formation continue | B2 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation continue | B2 |
| + | 8 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation continue | B2 |
| + | 7 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation continue | B2 |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 10 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| + | 9 | II.1-D4-1 |  | Valeur | universitaire de l'université Paris Saclay, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université Paris Saclay, spécialité électronique |
| + | 9 | II.1.D4 |  | Valeur | universitaire de l'université Paris Saclay, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université Paris Saclay, spécialité électronique |
| + | 8 | II.1-D3-1 |  | Valeur | universitaire de l'université Paris Saclay, spécialité photonique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université Paris Saclay, spécialité photonique |
| + | 8 | II.1.D3 |  | Valeur | universitaire de l'université Paris Saclay, spécialité photonique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université Paris Saclay, spécialité photonique |
| + | 9 | II.1-D4-2 |  | Valeur | Electrical and Electronics Engineering degree of Paris Saclay University |
| + | 3 | I.5 |  | Valeur | L'école résulte du changement de nom de l'IFIPS (Institut de Formation d'Ingénieurs de l'Université Paris-Sud), qui a été créé en 2004, et a pris le statut juridique d'une école au sens de l'article L713-9 le 13/09/2005. L'IFIPS résulte lui-même de la fusion de : - la Formation d’Ingénieurs de l’Université Paris Sud-Orsay (FIUPSO) créée en 1983 - la Nouvelle Formation d’Ingénieurs en Informatique de la Faculté d’Orsay (FIIFO) créée en 1990 - la Nouvelle Formation d’Ingénieurs en Optronique (NFIO) créée en 1990 - la Nouvelle Formation d’Ingénieurs en Techniques Électroniques Analogiques et Numériques (NFI TEAN) créée en 1991. |
| + | 40 | X.1 |  | Valeur | oeuvrent pour sécuriser l'activité et, dans un processus d'amélioration continue, pour bonifier les pratiques, sécuriser l'activité tout en mettant en place des plans d'actions. La certification n'est pas visée mais la démarche en est proche. Des revues de processus font le point annuellement sur les 13 processus de l'école avec notamment un point sur les indicateurs choisis et sur les plans d'actions à mettre en oeuvre. Un bilan de chaque revu est réalisé en conseil de direction. Ce |

### SACLAY-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 10 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 10 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation continue | B2 |
| − | 9 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 9 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation continue | B2 |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation continue | B2 |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation continue | B2 |
| − | 8 | II.1.D3 |  | Formation continue | photonique |
| − | 10 | II.1-D4-7-1 |  | Formation continue | (Maximale) |
| − | 9 | II.1-D3-7-1 |  | Formation continue | (Maximale) |
| − | 7 | II.1-D1-7-1 |  | Formation continue | (Maximale) |
| − | 8 | II.1-D2-7-1 |  | Formation continue | (Maximale) |
| − | 8 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de |
| − | 9 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de |
| − | 7 | II.1-D2-2 |  | Formation continue | University |
| − | 9 | II.1-D4-2 | Intitulé de ce diplôme en anglais | Formation continue | Saclay |
| − | 7 | II.1-D2-3 |  | Formation continue | de gestion |
| − | 9 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur | Formation continue | Informatique |
| − | 10 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 10 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| − | 9 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 9 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| − | 9 | II.1.D4 |  | Formation initiale sous statut d'apprenti | Paris Saclay, spécialité |
| − | 7 | II.1.D2 |  | Formation initiale sous statut d'apprenti | Paris Saclay, spécialité |
| − | 8 | II.1.D3 |  | Formation initiale sous statut d'apprenti | Paris Saclay, spécialité |
| − | 8 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 8 | II.1-D3-1 |  | Formation initiale sous statut d'apprenti | spécialité photonique |
| − | 9 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 9 | II.1-D4-1 |  | Formation initiale sous statut d'apprenti | spécialité électronique |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 7 | II.1-D2-1 |  | Formation initiale sous statut d'apprenti | spécialité informatique |
| − | 8 | II.1-D3-2 |  | Formation initiale sous statut d'apprenti | degree of Paris Saclay University |
| − | 7 | II.1-D2-2 |  | Formation initiale sous statut d'apprenti | degree of Paris Saclay |
| − | 9 | II.1-D4-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'apprenti | Engineering degree of Paris |
| − | 8 | II.1-D3-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Telecoms optiques , Photonique |
| − | 8 | II.1-D3-3 | (Mots clés) | Formation initiale sous statut d'apprenti | le médical |
| − | 7 | II.1-D2-3 |  | Formation initiale sous statut d'apprenti | programmation , Systèmes |
| − | 7 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'apprenti | Réseau informatique , Intelligence |
| − | 9 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | Systèmes embarqués , |
| − | 9 | II.1-D4-3 | (Mots clés) | Formation initiale sous statut d'apprenti | FPGA , Traitement du signal |
| − | 8 | II.1-D3-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/40953 |
| − | 7 | II.1-D2-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/40952 |
| − | 9 | II.1-D4-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/41168 |
| − | 10 | II.1-D4-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 10 | II.1-D4-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| − | 9 | II.1-D3-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 9 | II.1-D3-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| − | 9 | II.1.D4 |  | Formation initiale sous statut d'étudiant | universitaire de l'université |
| − | 7 | II.1.D2 |  | Formation initiale sous statut d'étudiant | universitaire de l'université |
| − | 8 | II.1.D3 |  | Formation initiale sous statut d'étudiant | universitaire de l'université |
| − | 8 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 8 | II.1-D3-1 |  | Formation initiale sous statut d'étudiant | l'université Paris Saclay, |
| − | 9 | II.1-D4-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 9 | II.1-D4-1 |  | Formation initiale sous statut d'étudiant | l'université Paris Saclay, |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 7 | II.1-D2-1 |  | Formation initiale sous statut d'étudiant | l'université Paris Saclay, |
| − | 8 | II.1-D3-2 |  | Formation initiale sous statut d'étudiant | Photonics Engineering |
| − | 7 | II.1-D2-2 |  | Formation initiale sous statut d'étudiant | Computer Science Engineering |
| − | 9 | II.1-D4-2 | Intitulé de ce diplôme en anglais | Formation initiale sous statut d'étudiant | Electrical and Electronics |
| − | 9 | II.1-D4-2 |  | Formation initiale sous statut d'étudiant | University |
| − | 8 | II.1-D3-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Lasers , Fibres optiques , |
| − | 8 | II.1-D3-3 | (Mots clés) | Formation initiale sous statut d'étudiant | biomédicale , Imagerie pour |
| − | 7 | II.1-D2-3 |  | Formation initiale sous statut d'étudiant | Génie logiciel , Analyse et |
| − | 7 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'étudiant | de bases de données , |
| − | 7 | II.1-D2-3 |  | Formation initiale sous statut d'étudiant | artificielle |
| − | 9 | II.1-D4-3 | Caractéristiques du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Systèmes numériques , |
| − | 9 | II.1-D4-3 | (Mots clés) | Formation initiale sous statut d'étudiant | Industrielle , Codesign sur |
| − | 8 | II.1-D3-5 |  | Formation initiale sous statut d'étudiant | GIFAS |
| − | 9 | II.1-D4-5 |  | Formation initiale sous statut d'étudiant | GIFAS |
| − | 7 | II.1-D2-5 |  | Formation initiale sous statut d'étudiant | GIFAS |
| − | 3 | I.5 |  | Valeur | de nom de l'IFIPS (Institut de l'Université Paris-Sud), qui a été créé d'une école au sens de résulte lui-même de la fusion l’Université Paris Sud-Orsay en Informatique de la 1990 en Optronique (NFIO) créée en Techniques Numériques (NFI TEAN) créée en |
| − | 3 | I.7 |  | Valeur | 620 Joliot-Curie 91190 Gif sur Yvette |
| − | 44 | X.1 |  | Valeur | sécuriser La proche. Des 13 oeuvre. |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 10 | II.1-D4-8.a | Niveau requis | Formation continue | B2 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation continue | B2 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation continue | B2 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation continue | B2 |
| + | 10 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 9 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 7 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 8 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 10 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | B2 |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 10 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | B2 |
| + | 8 | II.1-D3-1 |  | Valeur | universitaire de l'université Paris Saclay, spécialité photonique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université Paris Saclay, spécialité photonique |
| + | 8 | II.1.D3 |  | Valeur | universitaire de l'université Paris Saclay, spécialité photonique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université Paris Saclay, spécialité photonique |
| + | 7 | II.1-D2-1 |  | Valeur | universitaire de l'université Paris Saclay, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université Paris Saclay, spécialité informatique |
| + | 9 | II.1-D4-1 |  | Valeur | universitaire de l'université Paris Saclay, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université Paris Saclay, spécialité électronique |
| + | 7 | II.1.D2 |  | Valeur | universitaire de l'université Paris Saclay, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université Paris Saclay, spécialité informatique |
| + | 9 | II.1.D4 |  | Valeur | universitaire de l'université Paris Saclay, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université Paris Saclay, spécialité électronique |
| + | 8 | II.1-D3-2 |  | Valeur | Photonics Engineering degree of Paris Saclay University |
| + | 7 | II.1-D2-2 |  | Valeur | Computer Science Engineering degree of Paris Saclay University |
| + | 9 | II.1-D4-2 |  | Valeur | Electrical and Electronics Engineering degree of Paris Saclay University |
| + | 8 | II.1-D3-3 |  | Valeur | Lasers , Fibres optiques , Telecoms optiques , Photonique biomédicale , Imagerie pour le médical |
| + | 7 | II.1-D2-3 |  | Valeur | Génie logiciel , Analyse et programmation , Systèmes de gestion de bases de données , Réseau informatique , Intelligence artificielle |
| + | 9 | II.1-D4-3 |  | Valeur | Systèmes numériques , Systèmes embarqués , Informatique Industrielle , Codesign sur FPGA , Traitement du signal |
| + | 8 | II.1-D3-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40953 |
| + | 9 | II.1-D4-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/41168 |
| + | 7 | II.1-D2-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40952 |
| + | 8 | II.1-D3-5 |  | Valeur | GIFAS |
| + | 9 | II.1-D4-5 |  | Valeur | GIFAS |
| + | 7 | II.1-D2-5 |  | Valeur | GIFAS |
| + | 3 | I.5 |  | Valeur | L'école résulte du changement de nom de l'IFIPS (Institut de Formation d'Ingénieurs de l'Université Paris-Sud), qui a été créé en 2004, et a pris le statut juridique d'une école au sens de l'article L713-9 le 13/09/2005. L'IFIPS résulte lui-même de la fusion de : - la Formation d’Ingénieurs de l’Université Paris Sud-Orsay (FIUPSO) créée en 1983 - la Nouvelle Formation d’Ingénieurs en Informatique de la Faculté d’Orsay (FIIFO) créée en 1990 - la Nouvelle Formation d’Ingénieurs en Optronique (NFIO) créée en 1990 - la Nouvelle Formation d’Ingénieurs en Techniques Électroniques Analogiques et Numériques (NFI TEAN) créée en 1991. |
| + | 3 | I.7 |  | Valeur | Bâtiment 620 15, Rue Joliot-Curie 91190 Gif sur Yvette |
| + | 44 | X.1 |  | Valeur | oeuvrent pour sécuriser l'activité et, dans un processus d'amélioration continue, pour bonifier les pratiques, sécuriser l'activité tout en mettant en place des plans d'actions. La certification n'est pas visée mais la démarche en est proche. Des revues de processus font le point annuellement sur les 13 processus de l'école avec notamment un point sur les indicateurs choisis et sur les plans d'actions à mettre en oeuvre. |

### SACLAY-defi-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 22 | VII.8 |  | Valeur | 1ère année du cycle ingénieur (L3) : |
| − | 22 | VII.8 |  | Valeur | 2ème année du cycle ingénieur (M1) : |
| − | 22 | VII.8 |  | Valeur | 3ème année du cycle ingénieur (M2) : |

### SORBONNE-cti-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 8 | II.1-D2-7-1 |  | Formation continue | (Maximale) |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation continue | 605 |
| − | 8 | II.1.D3 |  | Formation continue | spécialité |
| − | 8 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de |
| − | 13 | II.1-D7-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 8 | II.1.D3 |  | Formation initiale sous statut d'apprenti | Sorbonne Université, |
| − | 8 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 8 | II.1-D3-1 |  | Formation initiale sous statut d'apprenti | Université, spécialité Matériaux |
| − | 13 | II.1-D7-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 8 | II.1.D3 |  | Formation initiale sous statut d'étudiant | universitaire de l'université |
| − | 8 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 8 | II.1-D3-1 |  | Formation initiale sous statut d'étudiant | l'université Sorbonne |
| − | 19 | III.7 |  | Valeur | UMR UMR de UMR Spatiales 7622 Paris - - Paris - UMR - en des 7159 UMR |
| − | 10 | II.1-D4-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 11 | II.1-D5-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 12 | II.1-D6-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 9 | II.1-D3-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 10 | II.1-D4-9 |  | Valeur | 0 |
| − | 11 | II.1-D5-9 |  | Valeur | 0.9 |
| − | 12 | II.1-D6-9 |  | Valeur | 0 |
| − | 10 | II.1-D4-10.a |  | Valeur | 618 |
| − | 11 | II.1-D5-10.a |  | Valeur | 618 |
| − | 12 | II.1-D6-10.a |  | Valeur | 618 |
| − | 9 | II.1-D3-7-1 |  | Valeur | 2028 |
| − | 10 | II.1-D4-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 11 | II.1-D5-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 12 | II.1-D6-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 9 | II.1-D3-8.a |  | Valeur | TOEIC 785 |
| − | 10 | II.1-D4-11 |  | Valeur | Oui |
| − | 11 | II.1-D5-11 |  | Valeur | Oui |
| − | 12 | II.1-D6-11 |  | Valeur | Oui |
| − | 9 | II.1-D3-9 |  | Valeur | 0 |
| − | 9 | II.1-D3-10.a |  | Valeur | 618 |
| − | 9 | II.1-D3-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 9 | II.1-D3-11 |  | Valeur | Oui |
| − | 10 | II.1-D4-7-1 |  | Valeur | 2028 |
| − | 11 | II.1-D5-7-1 |  | Valeur | 2028 |
| − | 12 | II.1-D6-7-1 |  | Valeur | 2028 |
| − | 10 | II.1-D4-8.a |  | Valeur | TOIEC 785 |
| − | 11 | II.1-D5-8.a |  | Valeur | TOEIC 785 |
| − | 12 | II.1-D6-8.a |  | Valeur | TOEIC 785 |
| − | 3 | I.7 |  | Valeur | 135 75252 Paris |
| − | 7 | II.1-D1-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 7 | II.1-D1-7-1 |  | Valeur | 2028 |
| − | 7 | II.1-D1-8.a |  | Valeur | TOEIC 785 |
| − | 7 | II.1-D1-9 |  | Valeur | effectuant une césure, quelle |
| − | 7 | II.1-D1-10.a |  | Valeur | 618 |
| − | 7 | II.1-D1-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 7 | II.1-D1-11 |  | Valeur | Oui |
| + | 13 | II.1-D7-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 8 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation continue | 605 |
| + | 13 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 10 | II.1-D4-9 |  | Formation initiale sous statut d'étudiant | 0 |
| + | 11 | II.1-D5-9 |  | Formation initiale sous statut d'étudiant | 0.9 |
| + | 12 | II.1-D6-9 |  | Formation initiale sous statut d'étudiant | 0 |
| + | 9 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 9 | II.1-D3-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2028 |
| + | 9 | II.1-D3-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Paris |
| + | 10 | II.1-D4-10.a |  | Formation initiale sous statut d'étudiant | 618 |
| + | 11 | II.1-D5-10.a |  | Formation initiale sous statut d'étudiant | 618 |
| + | 12 | II.1-D6-10.a |  | Formation initiale sous statut d'étudiant | 618 |
| + | 10 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 10 | II.1-D4-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2028 |
| + | 10 | II.1-D4-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Paris |
| + | 11 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 11 | II.1-D5-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2028 |
| + | 11 | II.1-D5-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Paris |
| + | 12 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 12 | II.1-D6-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2028 |
| + | 12 | II.1-D6-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Paris |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 10 | II.1-D4-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 11 | II.1-D5-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 12 | II.1-D6-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 9 | II.1-D3-9 |  | Formation initiale sous statut d'étudiant | 0 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 9 | II.1-D3-10.a |  | Formation initiale sous statut d'étudiant | 618 |
| + | 9 | II.1-D3-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 10 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOIEC |
| + | 11 | II.1-D5-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 11 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 12 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 12 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 7 | II.1-D1-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2028 |
| + | 7 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Paris |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 7 | II.1-D1-10.a |  | Formation initiale sous statut d'étudiant | 618 |
| + | 7 | II.1-D1-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 19 | III.7 |  | Valeur | Biologie Computationnelle et Quantitative (LCBQ) – UMR 7838 Centre de Recherche Saint-Antoine – UMRS 938 Chimie du solide et de l'énergie - UMR 8260 Institut de Mathématiques de Jussieu – UMR 7586 Institut de Recherche de Chimie Paris - UMR 8247 Institut de Systématique, Evolution, Biodiversité - UMR 7205 Institut d'écologie et des sciences de l'environnement de Paris - UMR 7618 Institut des Nanosciences de Paris - UMR 7588 Institut des Sciences de la Terre de Paris - UMR 7193 Institut des systèmes intelligents et de robotique – UMR 7222 Institut Jean Le Rond d'Alembert - UMR7190 Institut Parisien de Chimie Moléculaire – UMR7201 Laboratoire Atmosphères, Milieux, Observations Spatiales – UMR 8190 Laboratoire de Biologie du Développement – UMR 7622 Laboratoire de Chimie de la Matière Condensée de Paris - UMR 7574 Laboratoire de Chimie Physique - Matière et Rayonnement - UMR 7614 Laboratoire de Génie Electrique et Electronique de Paris - UMR 8507 Laboratoire de Physique et d'Etude des Matériaux - UMR 8213 Laboratoire de Probabilités, Statistique et Modélisation - UMR 8001 Laboratoire de Réactivité de Surface - UMR 7197 Laboratoire des biomolécules - UMR 7203 Laboratoire d'Etude du Rayonnement et de la Matière en Astrophysique - UMR 8112 Laboratoire D'Informatique De Paris 6 - UMR7606 Laboratoire d'Informatique Médicale et Ingénierie des Connaissances en e-Santé – UMRS 1142 Laboratoire d'Océanographie et du Climat : Expérimentations et Approches Numériques – UMR 7159 Laboratoire Jacques-Louis Lions – UMR 7598 Laboratoire Jean Perrin – UMR 8237 Laboratoire pour l'utilisation des lasers intenses - UMR 7605 |
| + | 8 | II.1-D3-1 |  | Valeur | universitaire de l'université Sorbonne Université, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université Sorbonne Université, spécialité Matériaux |
| + | 8 | II.1.D3 |  | Valeur | universitaire de l'université Sorbonne Université, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université Sorbonne Université, spécialité Matériaux |
| + | 3 | I.7 |  | Valeur | Bâtiment Esclangon Case courrier 135 4 place Jussieu 75252 Paris |
| + | 9 | II.1-D3-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 10 | II.1-D4-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 11 | II.1-D5-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 12 | II.1-D6-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 7 | II.1-D1-6 | 1 | Voie | Formation initiale sous statut d'étudiant |

### SORBONNE-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 7 | II.1-D2-7-1 |  | Formation continue | (Maximale) |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation continue | 605 |
| − | 7 | II.1.D3 |  | Formation continue | spécialité |
| − | 7 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de |
| − | 12 | II.1-D7-8.a | Nom du(des) du test(s) | Formation continue | TOEIC |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'apprenti | Sorbonne Université, |
| − | 7 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 7 | II.1-D3-1 |  | Formation initiale sous statut d'apprenti | Université, spécialité Matériaux |
| − | 7 | II.1-D3-2 |  | Formation initiale sous statut d'apprenti | in Materials Science |
| − | 12 | II.1-D7-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| − | 7 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC |
| − | 7 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 7 | II.1.D3 |  | Formation initiale sous statut d'étudiant | universitaire de l'université |
| − | 7 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 7 | II.1-D3-1 |  | Formation initiale sous statut d'étudiant | l'université Sorbonne |
| − | 7 | II.1-D3-2 |  | Formation initiale sous statut d'étudiant | Engineering Master Degree |
| − | 9 | II.1-D4-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 10 | II.1-D5-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 11 | II.1-D6-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 8 | II.1-D3-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 9 | II.1-D4-9 |  | Valeur | 0 |
| − | 10 | II.1-D5-9 |  | Valeur | 0.9 |
| − | 11 | II.1-D6-9 |  | Valeur | 0 |
| − | 8 | II.1-D3-7-1 |  | Valeur | 2028 |
| − | 9 | II.1-D4-10.a |  | Valeur | 628 |
| − | 10 | II.1-D5-10.a |  | Valeur | 628 |
| − | 11 | II.1-D6-10.a |  | Valeur | 628 |
| − | 8 | II.1-D3-8.a |  | Valeur | TOEIC 785 |
| − | 18 | III.7 |  | Valeur | - Paris - UMR - en des 7159 UMR dans |
| − | 9 | II.1-D4-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 10 | II.1-D5-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 11 | II.1-D6-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 9 | II.1-D4-11 |  | Valeur | Oui |
| − | 10 | II.1-D5-11 |  | Valeur | Oui |
| − | 11 | II.1-D6-11 |  | Valeur | Oui |
| − | 8 | II.1-D3-9 |  | Valeur | 0 |
| − | 8 | II.1-D3-10.a |  | Valeur | 628 |
| − | 8 | II.1-D3-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 8 | II.1-D3-11 |  | Valeur | Oui |
| − | 9 | II.1-D4-7-1 |  | Valeur | 2028 |
| − | 10 | II.1-D5-7-1 |  | Valeur | 2028 |
| − | 11 | II.1-D6-7-1 |  | Valeur | 2028 |
| − | 9 | II.1-D4-8.a |  | Valeur | TOIEC 785 |
| − | 10 | II.1-D5-8.a |  | Valeur | TOEIC 785 |
| − | 11 | II.1-D6-8.a |  | Valeur | TOEIC 785 |
| − | 3 | I.7 |  | Valeur | 135 75252 Paris |
| − | 6 | II.1-D1-6 |  | Valeur | Formation initiale sous statut d'étudiant |
| − | 6 | II.1-D1-7-1 |  | Valeur | 2028 |
| − | 6 | II.1-D1-8.a |  | Valeur | TOEIC 785 |
| − | 6 | II.1-D1-9 |  | Valeur | effectuant une césure, quelle |
| − | 6 | II.1-D1-10.a |  | Valeur | 628 |
| − | 6 | II.1-D1-10.b |  | Valeur | préparation du diplôme - euros) |
| − | 6 | II.1-D1-11 |  | Valeur | Oui |
| + | 12 | II.1-D7-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 7 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation continue | 605 |
| + | 12 | II.1-D7-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 8 | II.1-D3-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 8 | II.1-D3-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2028 |
| + | 8 | II.1-D3-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Paris |
| + | 10 | II.1-D5-9 |  | Formation initiale sous statut d'étudiant | 0.9 |
| + | 11 | II.1-D6-9 |  | Formation initiale sous statut d'étudiant | 0 |
| + | 9 | II.1-D4-9 |  | Formation initiale sous statut d'étudiant | 0 |
| + | 10 | II.1-D5-10.a |  | Formation initiale sous statut d'étudiant | 628 |
| + | 11 | II.1-D6-10.a |  | Formation initiale sous statut d'étudiant | 628 |
| + | 9 | II.1-D4-10.a |  | Formation initiale sous statut d'étudiant | 628 |
| + | 8 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 8 | II.1-D3-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 10 | II.1-D5-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 10 | II.1-D5-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2028 |
| + | 10 | II.1-D5-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Paris |
| + | 11 | II.1-D6-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 11 | II.1-D6-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2028 |
| + | 11 | II.1-D6-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Paris |
| + | 9 | II.1-D4-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 9 | II.1-D4-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2028 |
| + | 9 | II.1-D4-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Paris |
| + | 10 | II.1-D5-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 11 | II.1-D6-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 9 | II.1-D4-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 8 | II.1-D3-9 |  | Formation initiale sous statut d'étudiant | 0 |
| + | 8 | II.1-D3-10.a |  | Formation initiale sous statut d'étudiant | 628 |
| + | 7 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 7 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 8 | II.1-D3-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 10 | II.1-D5-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 10 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 11 | II.1-D6-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 11 | II.1-D6-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 9 | II.1-D4-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 9 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOIEC |
| + | 6 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation initiale sous statut d'étudiant | 5 ans (Maximale) |
| + | 6 | II.1-D1-7-1 | Dernière rentrée universitaire accréditée | Formation initiale sous statut d'étudiant | 2028 |
| + | 6 | II.1-D1-7-1 | Site(s) où s'effectue la formation | Formation initiale sous statut d'étudiant | Paris |
| + | 6 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC |
| + | 6 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 6 | II.1-D1-10.a |  | Formation initiale sous statut d'étudiant | 628 |
| + | 6 | II.1-D1-11 |  | Formation initiale sous statut d'étudiant | Oui |
| + | 18 | III.7 |  | Valeur | Laboratoire de Chimie Physique - Matière et Rayonnement - UMR 7614 Laboratoire de Génie Electrique et Electronique de Paris - UMR 8507 Laboratoire de Physique et d'Etude des Matériaux - UMR 8213 Laboratoire de Probabilités, Statistique et Modélisation - UMR 8001 Laboratoire de Réactivité de Surface - UMR 7197 Laboratoire des biomolécules - UMR 7203 Laboratoire d'Etude du Rayonnement et de la Matière en Astrophysique - UMR 8112 Laboratoire D'Informatique De Paris 6 - UMR7606 Laboratoire d'Informatique Médicale et Ingénierie des Connaissances en e-Santé – UMRS 1142 Laboratoire d'Océanographie et du Climat : Expérimentations et Approches Numériques – UMR 7159 Laboratoire Jacques-Louis Lions – UMR 7598 Laboratoire Jean Perrin – UMR 8237 Laboratoire pour l'utilisation des lasers intenses - UMR 7605 Milieux Environnementaux, Transferts et Interactions dans les hydrosystèmes et les Sols – UMR 7619 PHysicochimie des Electrolytes et Nanosystèmes InterfaciauX – UMR 7195 Sciences et Ingénierie de la Matière Molle - UMR7615 Physique des Cellules et Cancer – UMR 168 |
| + | 7 | II.1-D3-1 |  | Valeur | universitaire de l'université Sorbonne Université, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université Sorbonne Université, spécialité Matériaux |
| + | 7 | II.1.D3 |  | Valeur | universitaire de l'université Sorbonne Université, spécialité Ingénieur diplômé de l'Ecole polytechnique universitaire de l'université Sorbonne Université, spécialité Matériaux |
| + | 7 | II.1-D3-2 |  | Valeur | Engineering Master Degree in Materials Science |
| + | 3 | I.7 |  | Valeur | Bâtiment Esclangon Case courrier 135 4 place Jussieu 75252 Paris |
| + | 8 | II.1-D3-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 9 | II.1-D4-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 10 | II.1-D5-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 11 | II.1-D6-6 | 1 | Voie | Formation initiale sous statut d'étudiant |
| + | 6 | II.1-D1-6 | 1 | Voie | Formation initiale sous statut d'étudiant |

### SORBONNE-defi-2025.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 18 | VII.8 |  | Valeur | 1ère année du cycle ingénieur (L3) : |
| − | 18 | VII.8 |  | Valeur | 2ème année du cycle ingénieur (M1) : |
| − | 18 | VII.8 |  | Valeur | 3ème année du cycle ingénieur (M2) : |

### TOURS-cti-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC B2 |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation continue | 785 |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation continue | TOEIC B2 |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation continue | 785 |
| − | 10 | II.1.D5 |  | Formation continue | génie de |
| − | 9 | II.1.D4 |  | Formation continue | informatique |
| − | 7 | II.1.D2 |  | Formation continue | mécanique et |
| − | 8 | II.1.D3 |  | Formation continue | informatique |
| − | 7 | II.1-D1-7-1 |  | Formation continue | (Maximale) |
| − | 8 | II.1-D2-7-1 |  | Formation continue | (Maximale) |
| − | 9 | II.1-D4-1 | Ingénieur | Formation continue | universitaire de |
| − | 9 | II.1-D4-1 | l'Université de | Formation continue | industrielle |
| − | 10 | II.1-D5-1 | Ingénieur | Formation continue | universitaire de |
| − | 10 | II.1-D5-1 | l'Université de l'environnement | Formation continue | l'aménagement et de |
| − | 8 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation continue | de |
| − | 7 | II.1-D2-1 |  | Formation continue | mécanique |
| − | 10 | II.1-D5-2 | Urban planning | Formation continue | spatial planning |
| − | 9 | II.1-D4-3 | Industrie 4.0 | Formation continue | et Internet des |
| − | 9 | II.1-D4-3 | objets , Systèmes d'ingénieur | Formation continue | Informatique, |
| − | 10 | II.1-D5-3 | Planification | Formation continue | de |
| − | 10 | II.1-D5-3 | l'environnement d'ingénieur | Formation continue | Géomatique et |
| − | 10 | II.1-D5-3 | Système | Formation continue | et mobilités |
| − | 8 | II.1-D3-3 |  | Formation continue | , |
| − | 8 | II.1-D3-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation continue | et Gestion |
| − | 7 | II.1-D2-3 |  | Formation continue | mécanique , |
| − | 7 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation continue | et |
| − | 10 | II.1-D4-8.a | Nom du(des) du test(s) | Formation continue | TOEIC B2 |
| − | 11 | II.1-D5-8.a | Nom du(des) du test(s) | Formation continue | TOEIC B2 |
| − | 9 | II.1-D3-8.a | Nom du(des) du test(s) | Formation continue | TOEIC B2 |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC B2 |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'apprenti | TOEIC B2 |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| − | 10 | II.1.D5 |  | Formation initiale sous statut d'apprenti | de l'Université de Tours, spécialité |
| − | 7 | II.1.D2 |  | Formation initiale sous statut d'apprenti | de Tours, spécialité |
| − | 8 | II.1.D3 |  | Formation initiale sous statut d'apprenti | de Tours, spécialité |
| − | 10 | II.1-D5-1 | Ingénieur | Formation initiale sous statut d'apprenti | diplômé de l'Ecole polytechnique |
| − | 10 | II.1-D5-1 | l'Université de l'environnement | Formation initiale sous statut d'apprenti | Tours, spécialité génie de |
| − | 8 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 8 | II.1-D3-1 |  | Formation initiale sous statut d'apprenti | spécialité informatique |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'apprenti | polytechnique universitaire |
| − | 7 | II.1-D2-1 |  | Formation initiale sous statut d'apprenti | spécialité mécanique et génie |
| − | 10 | II.1-D5-2 | Urban planning | Formation initiale sous statut d'apprenti | engineering or Urbanism and |
| − | 10 | II.1-D5-2 | and Environmental | Formation initiale sous statut d'apprenti | engineering |
| − | 7 | II.1-D2-2 |  | Formation initiale sous statut d'apprenti | and Mechanical engineering |
| − | 10 | II.1-D5-3 | Planification | Formation initiale sous statut d'apprenti | stratégique , Droit de l'urbanisme et |
| − | 10 | II.1-D5-3 | l'environnement d'ingénieur | Formation initiale sous statut d'apprenti | , Sociologie urbaine et habitat , |
| − | 10 | II.1-D5-3 | Système | Formation initiale sous statut d'apprenti | d'information Géographique , Transports |
| − | 8 | II.1-D3-3 |  | Formation initiale sous statut d'apprenti | projets , Outils mathématiques |
| − | 8 | II.1-D3-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'apprenti | , Systèmes d'Informations |
| − | 7 | II.1-D2-3 |  | Formation initiale sous statut d'apprenti | Technologie et conception |
| − | 7 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'apprenti | et structures , Conception |
| − | 7 | II.1-D2-3 |  | Formation initiale sous statut d'apprenti | Mécanique durable |
| − | 10 | II.1-D5-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/40207/ |
| − | 8 | II.1-D3-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/40122/ |
| − | 7 | II.1-D2-4 |  | Formation initiale sous statut d'apprenti | https://www.francecompetences.fr/recherche/rncp/40020/ |
| − | 10 | II.1-D4-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'apprenti | TOEIC B2 |
| − | 7 | II.1-D1-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC B2 |
| − | 7 | II.1-D1-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 8 | II.1-D2-8.a | Nom du(des) test(s) Exigence en anglais pour | Formation initiale sous statut d'étudiant | TOEIC B2 |
| − | 8 | II.1-D2-8.a | l'obtention du diplôme Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| − | 9 | II.1.D4 |  | Formation initiale sous statut d'étudiant | de l'Université de Tours, spécialité |
| − | 7 | II.1.D2 |  | Formation initiale sous statut d'étudiant | universitaire de l'Université |
| − | 8 | II.1.D3 |  | Formation initiale sous statut d'étudiant | universitaire de l'Université |
| − | 9 | II.1-D4-1 | Ingénieur | Formation initiale sous statut d'étudiant | diplômé de l'Ecole polytechnique |
| − | 9 | II.1-D4-1 | l'Université de | Formation initiale sous statut d'étudiant | Tours, spécialité informatique |
| − | 8 | II.1-D3-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 8 | II.1-D3-1 |  | Formation initiale sous statut d'étudiant | l'Université de Tours, |
| − | 9 | II.1-D4-2 |  | Formation initiale sous statut d'étudiant | engineering |
| − | 7 | II.1-D2-1 | Intitulé exact du diplôme d'ingénieur | Formation initiale sous statut d'étudiant | Ingénieur diplômé de l'Ecole |
| − | 7 | II.1-D2-1 |  | Formation initiale sous statut d'étudiant | l'Université de Tours, |
| − | 8 | II.1-D3-2 |  | Formation initiale sous statut d'étudiant | Computer science |
| − | 9 | II.1-D4-3 | Industrie 4.0 | Formation initiale sous statut d'étudiant | et usine du futur , Objets connectés |
| − | 9 | II.1-D4-3 | objets , Systèmes d'ingénieur | Formation initiale sous statut d'étudiant | embarqués et/ou temps réel , |
| − | 9 | II.1-D4-3 | Génie locigiel | Formation initiale sous statut d'étudiant | , Electronique numérique |
| − | 7 | II.1-D2-2 |  | Formation initiale sous statut d'étudiant | Mechanical engineering |
| − | 8 | II.1-D3-3 |  | Formation initiale sous statut d'étudiant | Génie logiciel , Conduite de |
| − | 8 | II.1-D3-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'étudiant | Recherche opérationnelle |
| − | 8 | II.1-D3-3 |  | Formation initiale sous statut d'étudiant | de Données Réparties |
| − | 9 | II.1-D4-4 |  | Formation initiale sous statut d'étudiant | https://www.francecompetences.fr/recherche/rncp/40208/ |
| − | 7 | II.1-D2-3 |  | Formation initiale sous statut d'étudiant | Mécanique théorique , |
| − | 7 | II.1-D2-3 | Caractéristiques du diplôme d'ingénieur (Mots clés) | Formation initiale sous statut d'étudiant | Comportement des matériaux |
| − | 7 | II.1-D2-3 |  | Formation initiale sous statut d'étudiant | fabrication innovantes , |
| − | 8 | II.1-D3-5 |  | Formation initiale sous statut d'étudiant | CGE |
| − | 7 | II.1-D2-5 |  | Formation initiale sous statut d'étudiant | CGE |
| − | 11 | II.1-D5-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC B2 |
| − | 9 | II.1-D3-8.a | Nom du(des) du test(s) | Formation initiale sous statut d'étudiant | TOEIC B2 |
| − | 3 | I.5 |  | Valeur | (CESA) créée 1985 l'Industrie (E3I) créée |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation continue | TOEIC B2 |
| + | 11 | II.1-D5-8.a | Nom du(des) test(s) | Formation continue | TOEIC B2 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation continue | TOEIC B2 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation continue | TOEIC B2 |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation continue | 785 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation continue | TOEIC B2 |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation continue | 785 |
| + | 7 | II.1-D1-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 8 | II.1-D2-7-1 | Durée d'accréditation CTI | Formation continue | 5 ans (Maximale) |
| + | 10 | II.1-D4-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC B2 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC B2 |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'apprenti | TOEIC B2 |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'apprenti | 785 |
| + | 11 | II.1-D5-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC B2 |
| + | 9 | II.1-D3-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC B2 |
| + | 7 | II.1-D1-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC B2 |
| + | 7 | II.1-D1-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 8 | II.1-D2-8.a | Nom du(des) test(s) | Formation initiale sous statut d'étudiant | TOEIC B2 |
| + | 8 | II.1-D2-8.a | Niveau requis | Formation initiale sous statut d'étudiant | 785 |
| + | 9 | II.1-D4-1 |  | Valeur | universitaire de l'Université de Tours, spécialité informatique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Tours, spécialité informatique industrielle |
| + | 9 | II.1.D4 |  | Valeur | universitaire de l'Université de Tours, spécialité informatique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Tours, spécialité informatique industrielle |
| + | 10 | II.1-D5-1 |  | Valeur | universitaire de l'Université de Tours, spécialité génie de Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Tours, spécialité génie de l'aménagement et de l'environnement |
| + | 10 | II.1.D5 |  | Valeur | universitaire de l'Université de Tours, spécialité génie de Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Tours, spécialité génie de l'aménagement et de l'environnement |
| + | 8 | II.1-D3-1 |  | Valeur | universitaire de l'Université de Tours, spécialité informatique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Tours, spécialité informatique |
| + | 8 | II.1.D3 |  | Valeur | universitaire de l'Université de Tours, spécialité informatique Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Tours, spécialité informatique |
| + | 7 | II.1-D2-1 |  | Valeur | universitaire de l'Université de Tours, spécialité mécanique et Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Tours, spécialité mécanique et génie mécanique |
| + | 7 | II.1.D2 |  | Valeur | universitaire de l'Université de Tours, spécialité mécanique et Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université de Tours, spécialité mécanique et génie mécanique |
| + | 9 | II.1-D4-2 |  | Valeur | Computer engineering |
| + | 10 | II.1-D5-2 |  | Valeur | Urban planning engineering or Urbanism and spatial planning and Environmental engineering |
| + | 9 | II.1-D4-3 |  | Valeur | Industrie 4.0 et usine du futur , Objets connectés et Internet des objets , Systèmes embarqués et/ou temps réel , Informatique, Génie locigiel , Electronique numérique |
| + | 8 | II.1-D3-2 |  | Valeur | Computer science |
| + | 7 | II.1-D2-2 |  | Valeur | Mechanical engineering and Mechanical engineering |
| + | 10 | II.1-D5-3 |  | Valeur | Planification stratégique , Droit de l'urbanisme et de l'environnement , Sociologie urbaine et habitat , Géomatique et Système d'information Géographique , Transports et mobilités |
| + | 8 | II.1-D3-3 |  | Valeur | Génie logiciel , Conduite de projets , Outils mathématiques , Recherche opérationnelle , Systèmes d'Informations et Gestion de Données Réparties |
| + | 7 | II.1-D2-3 |  | Valeur | Mécanique théorique , Technologie et conception mécanique , Comportement des matériaux et structures , Conception et fabrication innovantes , Mécanique durable |
| + | 9 | II.1-D4-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40208/ |
| + | 10 | II.1-D5-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40207/ |
| + | 8 | II.1-D3-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40122/ |
| + | 9 | II.1-D4-5 |  | Valeur | CGE |
| + | 7 | II.1-D2-4 |  | Valeur | https://www.francecompetences.fr/recherche/rncp/40020/ |
| + | 10 | II.1-D5-5 |  | Valeur | CGE |
| + | 8 | II.1-D3-5 |  | Valeur | CGE |
| + | 7 | II.1-D2-5 |  | Valeur | CGE |
| + | 3 | I.5 |  | Valeur | Fusion de 3 composantes : - Le Centre d’Études Supérieures en Aménagement (CESA) créée en 1969 - L’École d'Ingénieurs de Tours (EIT) créée en 1985 - L’École d'Ingénieurs en Informatique pour l'Industrie (E3I) créée en 1991 |

### TOURS-defi-2026.pdf

| | Page | Rubrique | Ligne | Colonne | Valeur |
|---|---|---|---|---|---|
| − | 18 | VII.8 |  | Valeur | 1ère année du cycle ingénieur (L3) : |
| − | 18 | VII.8 |  | Valeur | 2ème année du cycle ingénieur (M1) : |
| − | 18 | VII.8 |  | Valeur | 3ème année du cycle ingénieur (M2) : |
