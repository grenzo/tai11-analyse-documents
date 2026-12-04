"""Schéma analytics : vues lisibles, seule surface exposée au LLM (SPEC §8.2).

Révision : 0002
Précédente : 0001

Chaque vue et chaque colonne porte un commentaire (sens, unité, exemples) :
c'est ce que le LLM lira pour écrire ses requêtes. Les rubriques à caractère
personnel (`dim_indicateur.personnel`) n'apparaissent dans aucune vue (F9).

Les définitions sont figées ici : une évolution passe par une nouvelle migration
(`CREATE OR REPLACE VIEW`), pas par une modification de celle-ci.
"""

from __future__ import annotations

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

# Colonnes communes aux vues thématiques.
COMMON = {
    "ecole": "Code de l'école (ex. 'MARSEILLE', 'LILLE', 'ENSIM') ; libellés dans analytics.ecoles.",
    "nom_ecole": "Nom usuel de l'école (ex. 'Polytech Marseille').",
    "reseau_polytech": "Vrai si l'école appartient au réseau Polytech (16 écoles sur 19).",
    "campagne": "Année de la campagne de collecte, lue dans la fiche (ex. 2026).",
    "source": "Fiche d'origine : 'cti' (données certifiées CTI) ou 'defi' (données DEFI CDEFI-CGE-CTI).",
    "est_derniere_campagne": "Vrai pour la campagne la plus récente disponible pour cette école et cette source.",
    "document_id": "Document d'origine (provenance) ; voir analytics.documents.",
    "page": "Page du PDF où figure la valeur (provenance).",
    "formation": "Spécialité du diplôme d'ingénieur (ex. 'Informatique', 'Génie civil').",
    "voie": (
        "Voie de formation : 'FISE' (sous statut étudiant), 'FISA' (apprentissage), 'FISEA', "
        "'FC' (formation continue), 'FISA+FISEA' (regroupés dans certaines rubriques)."
    ),
    "sexe": "'H' (hommes), 'F' (femmes) ou 'T' (total tous sexes).",
}

_FACTS_COLUMNS = "ecole, nom_ecole, reseau_polytech, campagne, source, est_derniere_campagne, document_id"

VIEWS: list[tuple[str, str, str, dict[str, str]]] = [
    (
        "ecoles",
        "Référentiel des écoles du corpus (une ligne par école).",
        """
        SELECT code AS ecole, nom, nom_officiel, ville, academie, reseau_polytech
        FROM core.dim_ecole
        """,
        {
            "ecole": "Code de l'école, utilisé dans toutes les vues (ex. 'MARSEILLE').",
            "nom": "Nom usuel (ex. 'Polytech Marseille').",
            "nom_officiel": "Nom officiel de l'établissement.",
            "ville": "Ville du siège.",
            "academie": "Académie de rattachement.",
            "reseau_polytech": COMMON["reseau_polytech"],
        },
    ),
    (
        "documents",
        "Fiches importées et actives (une ligne par fiche : école × source × campagne).",
        """
        SELECT d.id AS document_id, d.ecole, e.nom AS nom_ecole, d.source, d.campagne,
               d.nom_fichier, d.nb_pages,
               (SELECT count(*) FROM core.fait_valeur f WHERE f.document_id = d.id) AS nb_valeurs,
               d.campagne = max(d.campagne) OVER (PARTITION BY d.ecole, d.source) AS est_derniere_campagne
        FROM raw.documents d
        JOIN core.dim_ecole e ON e.code = d.ecole
        WHERE d.actif
        """,
        {
            "document_id": "Identifiant du document.",
            "ecole": COMMON["ecole"],
            "nom_ecole": COMMON["nom_ecole"],
            "source": COMMON["source"],
            "campagne": COMMON["campagne"],
            "nom_fichier": "Nom du fichier PDF importé (peut contredire la campagne réelle : se fier à campagne).",
            "nb_pages": "Nombre de pages du PDF.",
            "nb_valeurs": "Nombre de valeurs chargées depuis ce document.",
            "est_derniere_campagne": COMMON["est_derniere_campagne"],
        },
    ),
    (
        "catalogue_indicateurs",
        "Catalogue des rubriques des fiches (hors données personnelles) : sens, unité, type.",
        """
        SELECT i.source, i.code, i.libelle, i.section, i.theme, NULLIF(i.unite, '') AS unite,
               i.type_valeur, NULLIF(i.definition, '') AS definition, i.par_formation,
               (SELECT string_agg(c.campagne::text || ' ' || c.code_brut_normalise, ', '
                                  ORDER BY c.campagne)
                FROM core.correspondance_code c WHERE c.indicateur_id = i.id) AS codes_equivalents,
               (SELECT count(*) FROM core.fait_valeur f WHERE f.indicateur_id = i.id) AS nb_valeurs
        FROM core.dim_indicateur i
        WHERE NOT i.personnel
        """,
        {
            "source": COMMON["source"],
            "code": "Code de la rubrique, sans indice de diplôme (ex. 'I.18.a', 'II.1-D*-7-1').",
            "libelle": "Intitulé de la rubrique.",
            "section": "Section de la fiche (ex. 'I', 'VIII').",
            "theme": "Thème (ex. 'Personnels', 'Insertion professionnelle').",
            "unite": "Unité des valeurs numériques : 'nombre', '%', '€', 'ans', 'mois', 'heures', 'semaines'.",
            "type_valeur": "Type des valeurs : 'nombre', 'texte', 'booleen', 'date' ou 'mixte'.",
            "definition": "Précisions sur le sens ou le périmètre.",
            "par_formation": "Vrai si la rubrique est renseignée diplôme par diplôme.",
            "codes_equivalents": "Codes d'origine renumérotés selon la campagne (ex. '2024 II.2' pour la DEFI).",
            "nb_valeurs": "Nombre de valeurs chargées pour cette rubrique.",
        },
    ),
    (
        "indicateurs",
        (
            "Toutes les valeurs élémentaires des fiches, une ligne par valeur : à utiliser pour les "
            "rubriques absentes des vues thématiques (filtrer sur indicateur_code)."
        ),
        """
        SELECT i.code AS indicateur_code, i.libelle AS indicateur_libelle, i.theme,
               NULLIF(i.unite, '') AS unite,
               f.ecole, e.nom AS nom_ecole, e.reseau_polytech, f.campagne, f.source,
               fo.intitule AS formation, f.voie, f.sexe,
               NULLIF(f.ligne, '') AS ligne, NULLIF(f.colonne, '') AS colonne,
               f.valeur_num, f.valeur_texte,
               f.campagne = m.derniere_campagne AS est_derniere_campagne,
               f.document_id, f.page
        FROM core.fait_valeur f
        JOIN core.dim_indicateur i ON i.id = f.indicateur_id AND NOT i.personnel
        JOIN core.dim_ecole e ON e.code = f.ecole
        LEFT JOIN core.dim_formation fo ON fo.id = f.formation_id
        JOIN (SELECT ecole, source, max(campagne) AS derniere_campagne
              FROM raw.documents WHERE actif GROUP BY ecole, source) m
          ON m.ecole = f.ecole AND m.source = f.source
        """,
        {
            "indicateur_code": "Code de la rubrique (voir analytics.catalogue_indicateurs).",
            "indicateur_libelle": "Intitulé de la rubrique.",
            "theme": "Thème de la rubrique.",
            "unite": "Unité de valeur_num.",
            "ecole": COMMON["ecole"],
            "nom_ecole": COMMON["nom_ecole"],
            "reseau_polytech": COMMON["reseau_polytech"],
            "campagne": COMMON["campagne"],
            "source": COMMON["source"],
            "formation": COMMON["formation"] + " NULL si la rubrique ne porte pas sur un diplôme.",
            "voie": COMMON["voie"] + " NULL si non ventilé.",
            "sexe": COMMON["sexe"] + " NULL si non ventilé.",
            "ligne": "Libellé de ligne du tableau d'origine, hors voie et sexe (ex. 'Avec prime').",
            "colonne": "Libellé de colonne du tableau d'origine, hors voie et sexe (ex. '>= à 64h').",
            "valeur_num": "Valeur numérique, si la valeur en est une.",
            "valeur_texte": "Valeur telle qu'écrite dans la fiche.",
            "est_derniere_campagne": COMMON["est_derniere_campagne"],
            "document_id": COMMON["document_id"],
            "page": COMMON["page"],
        },
    ),
    (
        "effectifs",
        (
            "Effectifs d'apprenants, par périmètre et par sexe. CTI : rubrique I.16.a (école) ; "
            "DEFI : I.1 (formation d'ingénieur et ses cycles), I.1.bis (part de femmes), I.5 (établissement)."
        ),
        f"""
        WITH base AS (
            SELECT *,
                   CASE
                       WHEN indicateur_code = 'I.16.a' THEN 'ecole'
                       WHEN indicateur_code = 'I.5' THEN 'etablissement'
                       WHEN ligne ILIKE 'total%' THEN 'total_avec_cycle_preparatoire'
                       WHEN ligne ILIKE 'cycle ing%' THEN 'cycle_ingenieur'
                       WHEN ligne ILIKE 'cycle pr%' THEN 'cycle_preparatoire'
                       WHEN ligne ILIKE '%sp_cialisation%' THEN 'specialisation'
                   END AS perimetre
            FROM analytics.indicateurs
            WHERE (source = 'cti' AND indicateur_code = 'I.16.a')
               OR (source = 'defi' AND indicateur_code IN ('I.1', 'I.5'))
        ),
        agg AS (
            SELECT {_FACTS_COLUMNS}, perimetre, coalesce(sexe, 'T') AS sexe, min(page) AS page,
                   max(valeur_num) FILTER (
                       WHERE colonne IS NULL OR colonne IN ('Nombre total', 'Effectif total')) AS effectif,
                   max(valeur_num) FILTER (WHERE colonne ILIKE 'dont apprentis%') AS dont_apprentis,
                   max(valeur_num) FILTER (WHERE colonne ILIKE 'dont boursiers _tat%') AS dont_boursiers_etat,
                   sum(valeur_num) FILTER (WHERE colonne ILIKE 'dont _trangers%') AS dont_etrangers,
                   max(valeur_num) FILTER (
                       WHERE colonne ILIKE 'dont _tudiants inscrits en double dipl%') AS dont_double_diplome
            FROM base
            WHERE perimetre IS NOT NULL
            GROUP BY {_FACTS_COLUMNS}, perimetre, coalesce(sexe, 'T')
        ),
        part AS (
            SELECT document_id, max(valeur_num) FILTER (WHERE sexe = 'F') AS part_femmes
            FROM analytics.indicateurs
            WHERE source = 'defi' AND indicateur_code = 'I.1.bis'
            GROUP BY document_id
        )
        SELECT a.ecole, a.nom_ecole, a.reseau_polytech, a.campagne, a.source, a.perimetre, a.sexe,
               a.effectif, a.dont_apprentis, a.dont_boursiers_etat, a.dont_etrangers, a.dont_double_diplome,
               CASE WHEN a.sexe = 'T' THEN coalesce(
                   CASE WHEN a.perimetre = 'total_avec_cycle_preparatoire' THEN p.part_femmes END,
                   round(100 * max(a.effectif) FILTER (WHERE a.sexe = 'F') OVER w
                         / NULLIF(max(a.effectif) FILTER (WHERE a.sexe = 'T') OVER w, 0), 2))
               END AS part_femmes_pct,
               a.est_derniere_campagne, a.document_id, a.page
        FROM agg a
        LEFT JOIN part p ON p.document_id = a.document_id
        WINDOW w AS (PARTITION BY a.document_id, a.perimetre)
        """,
        {
            **{k: COMMON[k] for k in ("ecole", "nom_ecole", "reseau_polytech", "campagne", "source")},
            "perimetre": (
                "Population comptée : 'ecole' (CTI I.16.a : tous les apprenants de bac à bac+6), "
                "'cycle_ingenieur' (DEFI I.1 : élèves du cycle ingénieur, le sens usuel de « préparer un "
                "diplôme d'ingénieur »), 'cycle_preparatoire' et 'specialisation' (DEFI I.1), "
                "'total_avec_cycle_preparatoire' (DEFI I.1 : cycle préparatoire + cycle ingénieur + "
                "spécialisation), "
                "'etablissement' (DEFI I.5 : tous les étudiants de l'établissement)."
            ),
            "sexe": COMMON["sexe"],
            "effectif": "Nombre d'apprenants (personnes).",
            "dont_apprentis": "Dont apprentis (DEFI uniquement).",
            "dont_boursiers_etat": "Dont boursiers de l'État via le CROUS (DEFI uniquement).",
            "dont_etrangers": "Dont étudiants étrangers, intra et extracommunautaires (DEFI uniquement).",
            "dont_double_diplome": "Dont inscrits en double diplôme dans l'école (CTI uniquement).",
            "part_femmes_pct": (
                "Part de femmes en %, sur la ligne sexe = 'T' (ex. 32.77). La « part de femmes en formation "
                "d'ingénieur » publiée par la DEFI (I.1.bis) est celle du périmètre 'total_avec_cycle_preparatoire'."
            ),
            "est_derniere_campagne": COMMON["est_derniere_campagne"],
            "document_id": COMMON["document_id"],
            "page": COMMON["page"],
        },
    ),
    (
        "personnels",
        "Corps enseignant et intervenants extérieurs (CTI, rubriques I.17 à I.21), une ligne par fiche.",
        f"""
        SELECT {_FACTS_COLUMNS}, min(page) AS page,
               max(valeur_num) FILTER (WHERE indicateur_code = 'I.18.a' AND sexe IS NULL) AS enseignants_chercheurs,
               max(valeur_num) FILTER (WHERE indicateur_code = 'I.18.b' AND sexe IS NULL)
                   AS enseignants_chercheurs_etp,
               max(valeur_num) FILTER (WHERE indicateur_code = 'I.17.a' AND sexe IS NULL)
                   AS enseignants_sans_recherche,
               max(valeur_num) FILTER (WHERE indicateur_code = 'I.17.b' AND sexe IS NULL)
                   AS enseignants_sans_recherche_etp,
               max(valeur_num) FILTER (WHERE indicateur_code = 'I.19' AND colonne LIKE '<%')
                   AS intervenants_socioeco_moins_64h,
               max(valeur_num) FILTER (WHERE indicateur_code = 'I.19' AND colonne LIKE '>%')
                   AS intervenants_socioeco_64h_et_plus,
               max(valeur_num) FILTER (WHERE indicateur_code = 'I.20' AND colonne LIKE '<%')
                   AS intervenants_enseignement_moins_64h,
               max(valeur_num) FILTER (WHERE indicateur_code = 'I.20' AND colonne LIKE '>%')
                   AS intervenants_enseignement_64h_et_plus,
               max(valeur_num) FILTER (WHERE indicateur_code = 'I.21' AND colonne LIKE '<%')
                   AS intervenants_recherche_moins_64h,
               max(valeur_num) FILTER (WHERE indicateur_code = 'I.21' AND colonne LIKE '>%')
                   AS intervenants_recherche_64h_et_plus
        FROM analytics.indicateurs
        WHERE source = 'cti' AND indicateur_code IN ('I.17.a', 'I.17.b', 'I.18.a', 'I.18.b', 'I.19', 'I.20', 'I.21')
        GROUP BY {_FACTS_COLUMNS}
        """,
        {
            **{k: COMMON[k] for k in ("ecole", "nom_ecole", "reseau_polytech", "campagne", "source")},
            "est_derniere_campagne": COMMON["est_derniere_campagne"],
            "document_id": COMMON["document_id"],
            "page": COMMON["page"],
            "enseignants_chercheurs": (
                "Enseignants-chercheurs et chercheurs permanents de l'école (I.18.a), en personnes (ex. 124)."
            ),
            "enseignants_chercheurs_etp": "Équivalents temps plein des enseignants-chercheurs permanents (I.18.b).",
            "enseignants_sans_recherche": "Enseignants statutaires sans mission de recherche (I.17.a), en personnes.",
            "enseignants_sans_recherche_etp": "Équivalents temps plein des enseignants sans mission de recherche.",
            "intervenants_socioeco_moins_64h": (
                "Intervenants extérieurs du monde socio-économique (hors recherche) assurant moins de 64 h (I.19)."
            ),
            "intervenants_socioeco_64h_et_plus": (
                "Intervenants extérieurs du monde socio-économique assurant au moins 64 h (I.19)."
            ),
            "intervenants_enseignement_moins_64h": (
                "Intervenants extérieurs dont l'activité principale est l'enseignement, moins de 64 h (I.20)."
            ),
            "intervenants_enseignement_64h_et_plus": (
                "Intervenants extérieurs dont l'activité principale est l'enseignement, au moins 64 h (I.20)."
            ),
            "intervenants_recherche_moins_64h": "Intervenants extérieurs ayant une activité de recherche, moins de 64 h (I.21).",
            "intervenants_recherche_64h_et_plus": (
                "Intervenants extérieurs ayant une activité de recherche, au moins 64 h (I.21)."
            ),
        },
    ),
    (
        "formations",
        "Diplômes d'ingénieur par voie : accréditation CTI, anglais exigé, frais (CTI, rubriques II.1-Dn).",
        rf"""
        WITH agg AS (
            -- Les libellés sur deux lignes sortent parfois dans le désordre
            -- (« d'accréditation Durée CTI ») : les filtres ne dépendent pas de l'ordre des mots.
            SELECT {_FACTS_COLUMNS}, formation, voie, min(page) AS page,
                   max(valeur_texte) FILTER (
                       WHERE indicateur_code = 'II.1-D*-7-1' AND ligne ILIKE '%dur_e%'
                         AND ligne ILIKE '%accr_ditation%') AS duree_accreditation,
                   max(valeur_num) FILTER (
                       WHERE indicateur_code = 'II.1-D*-7-1' AND ligne ILIKE '%derni_re%'
                         AND ligne ILIKE '%rentr_e%') AS derniere_rentree_accreditee,
                   max(valeur_texte) FILTER (
                       WHERE indicateur_code = 'II.1-D*-7-1' AND ligne ILIKE '%site(s)%') AS sites,
                   max(valeur_texte) FILTER (
                       WHERE indicateur_code = 'II.1-D*-8.a' AND ligne ILIKE '%nom%'
                         AND ligne NOT ILIKE '%niveau%') AS test_anglais,
                   max(valeur_texte) FILTER (
                       WHERE indicateur_code = 'II.1-D*-8.a'
                         AND (ligne ILIKE '%niveau%' OR ligne ILIKE 'requis%')) AS niveau_anglais_requis,
                   max(valeur_num) FILTER (WHERE indicateur_code = 'II.1-D*-10.a') AS frais_annuels_eur
            FROM analytics.indicateurs
            WHERE source = 'cti' AND formation IS NOT NULL AND voie IS NOT NULL
              AND indicateur_code IN ('II.1-D*-7-1', 'II.1-D*-8.a', 'II.1-D*-10.a')
            GROUP BY {_FACTS_COLUMNS}, formation, voie
        )
        SELECT ecole, nom_ecole, reseau_polytech, campagne, source, formation, voie,
               duree_accreditation,
               substring(duree_accreditation FROM '(\d+)\s*ans?')::int AS duree_accreditation_ans,
               lower(substring(duree_accreditation FROM '\(([^)]+)\)')) AS type_accreditation,
               derniere_rentree_accreditee::int AS derniere_rentree_accreditee,
               sites, test_anglais, niveau_anglais_requis, frais_annuels_eur,
               est_derniere_campagne, document_id, page
        FROM agg
        """,
        {
            **{k: COMMON[k] for k in ("ecole", "nom_ecole", "reseau_polytech", "campagne", "source")},
            "formation": COMMON["formation"],
            "voie": COMMON["voie"],
            "duree_accreditation": "Durée d'accréditation CTI telle qu'écrite (ex. '5 ans (Restreinte)').",
            "duree_accreditation_ans": "Durée d'accréditation CTI en années (ex. 5).",
            "type_accreditation": "'maximale' ou 'restreinte'.",
            "derniere_rentree_accreditee": "Dernière rentrée universitaire accréditée (année, ex. 2027).",
            "sites": "Site(s) où s'effectue la formation.",
            "test_anglais": "Test(s) d'anglais exigé(s) pour le diplôme (ex. 'TOEIC').",
            "niveau_anglais_requis": "Niveau d'anglais requis (ex. '785', 'B2').",
            "frais_annuels_eur": "Montant maximal annuel obligatoire dû à l'école, en euros (hors CVEC).",
            "est_derniere_campagne": COMMON["est_derniere_campagne"],
            "document_id": COMMON["document_id"],
            "page": COMMON["page"],
        },
    ),
    (
        "reussite",
        "Taux de réussite, de redoublement et d'abandon par année d'études (CTI, rubriques IV.6.a à IV.6.f).",
        f"""
        SELECT {_FACTS_COLUMNS},
               CASE right(indicateur_code, 1)
                   WHEN 'a' THEN 1 WHEN 'b' THEN 2 WHEN 'c' THEN 3
                   WHEN 'd' THEN 4 WHEN 'e' THEN 5 WHEN 'f' THEN 6 END AS annee,
               CASE right(indicateur_code, 1)
                   WHEN 'a' THEN 'fin de 1re année' WHEN 'b' THEN 'fin de 2e année'
                   WHEN 'c' THEN 'fin de 3e année' WHEN 'd' THEN 'fin de 4e année'
                   WHEN 'e' THEN 'fin de 5e année'
                   WHEN 'f' THEN 'fin du cursus de spécialisation (bac+6)' END AS libelle_annee,
               min(page) AS page,
               max(valeur_num) FILTER (WHERE colonne ILIKE '% de r_ussite%') AS taux_reussite_pct,
               max(valeur_num) FILTER (WHERE colonne ILIKE '% de redoublants%') AS taux_redoublement_pct,
               max(valeur_num) FILTER (WHERE colonne ILIKE '% de d_missions%') AS taux_abandon_pct
        FROM analytics.indicateurs
        WHERE source = 'cti' AND indicateur_code LIKE 'IV.6._'
        GROUP BY {_FACTS_COLUMNS}, indicateur_code
        """,
        {
            **{k: COMMON[k] for k in ("ecole", "nom_ecole", "reseau_polytech", "campagne", "source")},
            "est_derniere_campagne": COMMON["est_derniere_campagne"],
            "document_id": COMMON["document_id"],
            "page": COMMON["page"],
            "annee": "Année d'études (1 à 5 ; 6 = fin du cursus de spécialisation bac+6).",
            "libelle_annee": "Année d'études en clair (ex. 'fin de 5e année').",
            "taux_reussite_pct": "Taux de réussite en % (ex. 88.2).",
            "taux_redoublement_pct": "Taux de redoublants en %.",
            "taux_abandon_pct": "Taux de démissions et d'exclusions en %.",
        },
    ),
    (
        "duree_obtention_diplome",
        "Durée moyenne pour obtenir le diplôme d'ingénieur selon le niveau de recrutement (CTI, IV.7 et IV.8).",
        f"""
        SELECT {_FACTS_COLUMNS},
               CASE indicateur_code WHEN 'IV.7' THEN 'bac' ELSE 'bac+2' END AS recrutement,
               max(valeur_num) AS duree_moyenne_ans,
               min(page) AS page
        FROM analytics.indicateurs
        WHERE source = 'cti' AND indicateur_code IN ('IV.7', 'IV.8') AND valeur_num IS NOT NULL
        GROUP BY {_FACTS_COLUMNS}, indicateur_code
        """,
        {
            **{k: COMMON[k] for k in ("ecole", "nom_ecole", "reseau_polytech", "campagne", "source")},
            "est_derniere_campagne": COMMON["est_derniere_campagne"],
            "document_id": COMMON["document_id"],
            "recrutement": "Niveau de recrutement des élèves : 'bac' (cursus en 5 ans) ou 'bac+2'.",
            "duree_moyenne_ans": "Durée moyenne d'obtention du diplôme, en années (ex. 5.13).",
            "page": COMMON["page"],
        },
    ),
    (
        "insertion",
        (
            "Situation des diplômés à l'enquête de janvier, par diplôme, voie et sexe (CTI, rubriques VIII-Dn). "
            "promotion = 'derniere' (diplômés de l'année) ou 'avant_derniere' (plus d'un an après la sortie)."
        ),
        r"""
        WITH base AS (
            SELECT *, substring(indicateur_code FROM '-(\d+)$')::int AS n
            FROM analytics.indicateurs
            WHERE source = 'cti' AND indicateur_code LIKE 'VIII-D*-%'
              AND (colonne IS NULL OR colonne = 'Nombre' OR colonne ILIKE '%r_ponses%')
        )
        SELECT ecole, nom_ecole, reseau_polytech, campagne, source, formation, voie,
               coalesce(sexe, 'T') AS sexe,
               CASE WHEN n <= 10 THEN 'derniere' ELSE 'avant_derniere' END AS promotion,
               max(valeur_num) FILTER (WHERE n IN (1, 11) AND colonne ILIKE '%r_ponses%') AS nb_reponses,
               max(valeur_num) FILTER (WHERE n IN (1, 11) AND (colonne IS NULL OR colonne = 'Nombre'))
                   AS diplomes_en_emploi,
               max(valeur_num) FILTER (WHERE n IN (2, 12) AND (colonne IS NULL OR colonne = 'Nombre'))
                   AS emploi_moins_2_mois,
               max(valeur_num) FILTER (WHERE n = 3 AND (colonne IS NULL OR colonne = 'Nombre')) AS en_recherche_emploi,
               max(valeur_num) FILTER (WHERE n = 4 AND (colonne IS NULL OR colonne = 'Nombre')) AS cadres,
               max(valeur_num) FILTER (WHERE n IN (5, 13) AND (colonne IS NULL OR colonne = 'Nombre')) AS cdi,
               max(valeur_num) FILTER (WHERE n = 14 AND (colonne IS NULL OR colonne = 'Nombre')) AS emploi_france,
               max(valeur_num) FILTER (WHERE n IN (6, 15) AND (colonne IS NULL OR colonne = 'Nombre'))
                   AS emploi_etranger,
               max(valeur_num) FILTER (WHERE n IN (8, 17) AND (colonne IS NULL OR colonne = 'Nombre')) AS en_these,
               max(valeur_num) FILTER (WHERE n IN (10, 19) AND (colonne IS NULL OR colonne = 'Nombre'))
                   AS poursuite_etudes,
               est_derniere_campagne, document_id, min(page) AS page
        FROM base
        WHERE n NOT IN (7, 9, 16, 18)
        GROUP BY ecole, nom_ecole, reseau_polytech, campagne, source, formation, voie, coalesce(sexe, 'T'),
                 CASE WHEN n <= 10 THEN 'derniere' ELSE 'avant_derniere' END,
                 est_derniere_campagne, document_id
        """,
        {
            **{k: COMMON[k] for k in ("ecole", "nom_ecole", "reseau_polytech", "campagne", "source")},
            "formation": COMMON["formation"],
            "voie": COMMON["voie"],
            "sexe": COMMON["sexe"],
            "promotion": "'derniere' (enquête juste après le diplôme) ou 'avant_derniere' (plus d'un an après).",
            "nb_reponses": "Nombre de diplômés ayant répondu à l'enquête.",
            "diplomes_en_emploi": "Diplômés ayant un emploi (thèses, services civiques et volontariats compris).",
            "emploi_moins_2_mois": "Diplômés ayant trouvé un emploi en moins de deux mois.",
            "en_recherche_emploi": "Diplômés en recherche d'emploi six mois après le diplôme (dernière promotion).",
            "cadres": "Diplômés embauchés avec un statut de cadre (dernière promotion).",
            "cdi": "Diplômés embauchés pour une durée indéterminée.",
            "emploi_france": "Diplômés ayant un emploi basé en France (avant-dernière promotion).",
            "emploi_etranger": "Diplômés ayant un emploi basé à l'étranger.",
            "en_these": "Diplômés qui font une thèse.",
            "poursuite_etudes": "Diplômés en poursuite d'études (hors thèses).",
            "est_derniere_campagne": COMMON["est_derniere_campagne"],
            "document_id": COMMON["document_id"],
            "page": COMMON["page"],
        },
    ),
    (
        "salaires",
        (
            "Salaire annuel brut médian des diplômés en France (hors thèses et services civiques), par diplôme, "
            "voie, sexe, avec ou sans primes (CTI, rubriques VIII-Dn-7 et VIII-Dn-16)."
        ),
        f"""
        WITH base AS (
            SELECT *,
                   CASE WHEN indicateur_code = 'VIII-D*-7' THEN 'derniere' ELSE 'avant_derniere' END AS promotion,
                   CASE WHEN ligne ILIKE 'avec%' THEN true
                        WHEN ligne ILIKE 'sans%' OR indicateur_code = 'VIII-D*-16' THEN false END AS avec_primes
            FROM analytics.indicateurs
            WHERE source = 'cti' AND indicateur_code IN ('VIII-D*-7', 'VIII-D*-16')
        )
        SELECT {_FACTS_COLUMNS}, formation, voie, coalesce(sexe, 'T') AS sexe, promotion, avec_primes,
               max(valeur_num) FILTER (WHERE colonne IS NULL OR colonne ILIKE 'salaire%') AS salaire_brut_median_eur,
               max(valeur_num) FILTER (WHERE colonne ILIKE '%r_ponses%') AS nb_reponses,
               min(page) AS page
        FROM base
        WHERE avec_primes IS NOT NULL
        GROUP BY {_FACTS_COLUMNS}, formation, voie, coalesce(sexe, 'T'), promotion, avec_primes
        """,
        {
            **{k: COMMON[k] for k in ("ecole", "nom_ecole", "reseau_polytech", "campagne", "source")},
            "est_derniere_campagne": COMMON["est_derniere_campagne"],
            "document_id": COMMON["document_id"],
            "formation": COMMON["formation"],
            "voie": COMMON["voie"],
            "sexe": COMMON["sexe"],
            "promotion": "'derniere' (enquête juste après le diplôme) ou 'avant_derniere' (plus d'un an après).",
            "avec_primes": "Vrai : salaire primes comprises ; faux : hors primes.",
            "salaire_brut_median_eur": "Salaire annuel brut médian, en euros (ex. 41000).",
            "nb_reponses": "Nombre de réponses sur lesquelles porte la médiane.",
            "page": COMMON["page"],
        },
    ),
    (
        "international",
        "Mobilité sortante des diplômés, par diplôme (CTI, rubriques VII-Dn-3).",
        f"""
        SELECT {_FACTS_COLUMNS}, formation, min(page) AS page,
               max(valeur_num) FILTER (WHERE indicateur_code = 'VII-D*-3.a') AS mobilite_sortante_pct,
               max(valeur_num) FILTER (WHERE indicateur_code = 'VII-D*-3.b') AS duree_moyenne_mobilite_mois
        FROM analytics.indicateurs
        WHERE source = 'cti' AND indicateur_code IN ('VII-D*-3.a', 'VII-D*-3.b') AND formation IS NOT NULL
        GROUP BY {_FACTS_COLUMNS}, formation
        """,
        {
            **{k: COMMON[k] for k in ("ecole", "nom_ecole", "reseau_polytech", "campagne", "source")},
            "est_derniere_campagne": COMMON["est_derniere_campagne"],
            "document_id": COMMON["document_id"],
            "formation": COMMON["formation"],
            "page": COMMON["page"],
            "mobilite_sortante_pct": "Part des diplômés ayant effectué une mobilité à l'étranger (études ou stage), en %.",
            "duree_moyenne_mobilite_mois": "Durée moyenne de cette mobilité, en mois.",
        },
    ),
    (
        "ouverture_sociale",
        "Boursiers, aides, handicap, sportifs de haut niveau (CTI, rubriques V.1 à V.6), une ligne par fiche.",
        f"""
        SELECT {_FACTS_COLUMNS}, min(page) AS page,
               max(valeur_num) FILTER (WHERE indicateur_code = 'V.1') AS boursiers,
               max(valeur_num) FILTER (WHERE indicateur_code = 'V.2') AS aides_financieres_etablissement,
               max(valeur_num) FILTER (WHERE indicateur_code = 'V.3') AS eleves_fonctionnaires,
               max(valeur_num) FILTER (WHERE indicateur_code = 'V.4' AND coalesce(sexe, 'T') = 'T')
                   AS apprenants_handicap,
               max(valeur_num) FILTER (WHERE indicateur_code = 'V.4' AND sexe = 'H') AS apprenants_handicap_hommes,
               max(valeur_num) FILTER (WHERE indicateur_code = 'V.4' AND sexe = 'F') AS apprenants_handicap_femmes,
               max(valeur_num) FILTER (WHERE indicateur_code = 'V.6') AS sportifs_haut_niveau
        FROM analytics.indicateurs
        WHERE source = 'cti' AND indicateur_code IN ('V.1', 'V.2', 'V.3', 'V.4', 'V.6')
        GROUP BY {_FACTS_COLUMNS}
        """,
        {
            **{k: COMMON[k] for k in ("ecole", "nom_ecole", "reseau_polytech", "campagne", "source")},
            "est_derniere_campagne": COMMON["est_derniere_campagne"],
            "document_id": COMMON["document_id"],
            "page": COMMON["page"],
            "boursiers": "Élèves ingénieurs boursiers sur critères sociaux (bourse nationale, V.1).",
            "aides_financieres_etablissement": "Élèves aidés financièrement par l'établissement ou sa fondation (V.2).",
            "eleves_fonctionnaires": "Élèves officiers ou fonctionnaires rémunérés (V.3).",
            "apprenants_handicap": "Apprenants en situation de handicap reconnue en formation d'ingénieur (V.4).",
            "apprenants_handicap_hommes": "Dont hommes (V.4).",
            "apprenants_handicap_femmes": "Dont femmes (V.4).",
            "sportifs_haut_niveau": "Sportifs de haut niveau, artistes ou autres profils à emploi du temps aménagé (V.6).",
        },
    ),
    (
        "recherche_innovation",
        (
            "Recherche, entrepreneuriat et projets, une ligne par fiche. CTI : III.1 à III.6, VI.2, VI.4 ; "
            "DEFI : II.4, II.5, IV.2, IV.3. Les colonnes d'une source sont vides pour l'autre."
        ),
        f"""
        SELECT {_FACTS_COLUMNS}, min(page) AS page,
               max(valeur_num) FILTER (WHERE source = 'cti' AND indicateur_code = 'III.1') AS chercheurs_permanents,
               max(valeur_num) FILTER (WHERE source = 'cti' AND indicateur_code = 'III.2') AS hdr,
               max(valeur_num) FILTER (WHERE source = 'cti' AND indicateur_code = 'III.3') AS doctorants,
               max(valeur_num) FILTER (WHERE source = 'cti' AND indicateur_code = 'III.4') AS doctorants_cotutelle,
               max(valeur_num) FILTER (WHERE source = 'cti' AND indicateur_code = 'III.5') AS theses_soutenues,
               max(valeur_num) FILTER (WHERE source = 'cti' AND indicateur_code = 'III.6') AS unites_recherche,
               coalesce(
                   max(valeur_num) FILTER (WHERE source = 'cti' AND indicateur_code = 'VI.2'),
                   max(valeur_num) FILTER (WHERE source = 'defi' AND indicateur_code = 'IV.3' AND colonne = 'Total'))
                   AS createurs_entreprise_3_ans,
               max(valeur_num) FILTER (WHERE source = 'cti' AND indicateur_code = 'VI.4') AS etudiants_entrepreneurs,
               max(valeur_num) FILTER (WHERE source = 'defi' AND indicateur_code = 'II.4') AS brevets,
               max(valeur_num) FILTER (WHERE source = 'defi' AND indicateur_code = 'II.5') AS startups,
               max(valeur_num) FILTER (WHERE source = 'defi' AND indicateur_code = 'IV.2' AND ligne ILIKE '%heures%')
                   AS heures_projet_min,
               max(valeur_num) FILTER (WHERE source = 'defi' AND indicateur_code = 'IV.2' AND ligne ILIKE '%ECTS%')
                   AS ects_projet
        FROM analytics.indicateurs
        WHERE (source = 'cti' AND indicateur_code IN ('III.1', 'III.2', 'III.3', 'III.4', 'III.5', 'III.6', 'VI.2', 'VI.4'))
           OR (source = 'defi' AND indicateur_code IN ('II.4', 'II.5', 'IV.2', 'IV.3'))
        GROUP BY {_FACTS_COLUMNS}
        """,
        {
            **{k: COMMON[k] for k in ("ecole", "nom_ecole", "reseau_polytech", "campagne", "source")},
            "est_derniere_campagne": COMMON["est_derniere_campagne"],
            "document_id": COMMON["document_id"],
            "page": COMMON["page"],
            "chercheurs_permanents": "Enseignants-chercheurs et chercheurs permanents en activité de recherche (CTI III.1).",
            "hdr": "Titulaires d'une HDR parmi eux (CTI III.2).",
            "doctorants": "Doctorants encadrés par des personnels de l'école (CTI III.3).",
            "doctorants_cotutelle": "Doctorants en cotutelle avec un établissement étranger (CTI III.4).",
            "theses_soutenues": "Thèses soutenues lors de la dernière année (CTI III.5).",
            "unites_recherche": "Unités de recherche évaluées par le Hcéres (CTI III.6).",
            "createurs_entreprise_3_ans": (
                "Diplômés des 3 dernières promotions ayant créé ou repris une entreprise (CTI VI.2, DEFI IV.3)."
            ),
            "etudiants_entrepreneurs": "Bénéficiaires du statut d'étudiant-entrepreneur (CTI VI.4).",
            "brevets": "Brevets déposés par l'école ou ses personnels (DEFI II.4).",
            "startups": "Start-up et spin-off créées au nom de l'école ou de ses personnels (DEFI II.5, depuis 2025).",
            "heures_projet_min": "Nombre minimal d'heures de projet par étudiant dans la maquette (DEFI IV.2).",
            "ects_projet": "Crédits ECTS associés à ces heures de projet (DEFI IV.2).",
        },
    ),
]


def _quote(text: str) -> str:
    return "'" + text.replace("'", "''") + "'"


def upgrade() -> None:
    op.execute("CREATE SCHEMA analytics")
    op.execute(
        "COMMENT ON SCHEMA analytics IS "
        + _quote("Vues lisibles sur les fiches CTI et DEFI : seule surface du LLM.")
    )
    for name, comment, sql, columns in VIEWS:
        op.execute(f"CREATE VIEW analytics.{name} AS {sql}")
        op.execute(f"COMMENT ON VIEW analytics.{name} IS {_quote(comment)}")
        for column, column_comment in columns.items():
            op.execute(f"COMMENT ON COLUMN analytics.{name}.{column} IS {_quote(column_comment)}")


def downgrade() -> None:
    op.execute("DROP SCHEMA IF EXISTS analytics CASCADE")
