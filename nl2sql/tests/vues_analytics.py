"""Vues du schéma analytics (migration 0002), liste blanche du validateur dans les tests.

Un test d'intégration vérifie qu'elle correspond aux vues réellement présentes en base.
"""

ANALYTICS_VIEWS = (
    "catalogue_indicateurs", "documents", "duree_obtention_diplome", "ecoles", "effectifs", "formations",
    "indicateurs", "insertion", "international", "ouverture_sociale", "personnels", "recherche_innovation",
    "reussite", "salaires",
)  # fmt: skip
