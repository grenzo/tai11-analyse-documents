"""Règles de normalisation : code, formation, voie, sexe (F8)."""

import pytest

from ingestion.normalize import (
    coordinates,
    diploma_index,
    formation_key,
    normalize_code,
    specialty,
    split_path,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("II.1-D6-7-1", "II.1-D*-7-1"),
        ("II.1-D2-7-1", "II.1-D*-7-1"),
        ("VIII-D12-7", "VIII-D*-7"),
        ("II.2.D3-1", "II.2.D*-1"),
        ("II.1.D10", "II.1.D*"),
        ("I.18.a", "I.18.a"),
        ("XI.Q1.BAC+2", "XI.Q1.BAC+2"),
        ("II.1-D4-Exigence", "II.1-D*-8.a"),
        ("II.1-D1-anglais", "II.1-D*-8.a"),
    ],
)
def test_normalize_code(raw: str, expected: str) -> None:
    assert normalize_code(raw) == expected


def test_diploma_index() -> None:
    assert diploma_index("II.1-D6-7-1") == "D6"
    assert diploma_index("VIII-D12-7") == "D12"
    assert diploma_index("II.1.D10") == "D10"
    assert diploma_index("I.16.a") is None
    # « DEFI » ou « D » dans un libellé ne sont pas des indices de diplôme.
    assert diploma_index("IV.Dossier") is None


def test_salary_cell_is_split_into_voie_sexe_and_measure() -> None:
    c = coordinates(
        ["Avec prime"],
        split_path("FISE > Salaire médian > F"),
        rows_by_sex=False,
        columns_by_sex=True,
    )
    assert (c.voie, c.sexe, c.ligne, c.colonne) == ("FISE", "F", "Avec prime", "Salaire médian")


def test_grouped_apprenticeship_voie() -> None:
    c = coordinates(
        [], split_path("FISA + FISEA > Nombre de réponses > Total"), rows_by_sex=False, columns_by_sex=True
    )
    assert (c.voie, c.sexe, c.colonne) == ("FISA+FISEA", "T", "Nombre de réponses")


def test_long_voie_labels() -> None:
    c = coordinates(
        ["Dernière rentrée universitaire accréditée"],
        ["Formation initiale sous statut d'apprenti"],
        rows_by_sex=False,
        columns_by_sex=False,
    )
    assert (c.voie, c.sexe, c.ligne, c.colonne) == (
        "FISA",
        None,
        "Dernière rentrée universitaire accréditée",
        "",
    )


def test_total_is_a_sex_only_when_the_axis_is_split_by_sex() -> None:
    by_sex = coordinates(["Total"], ["Nombre total"], rows_by_sex=True, columns_by_sex=False)
    assert (by_sex.sexe, by_sex.ligne, by_sex.colonne) == ("T", "", "Nombre total")
    not_by_sex = coordinates([], ["Total"], rows_by_sex=False, columns_by_sex=False)
    assert (not_by_sex.sexe, not_by_sex.colonne) == (None, "Total")


def test_generic_value_column_leaves_no_residual() -> None:
    c = coordinates([], ["Valeur"], rows_by_sex=False, columns_by_sex=False)
    assert (c.voie, c.sexe, c.ligne, c.colonne) == (None, None, "", "")


def test_unrecognised_labels_are_kept() -> None:
    c = coordinates(
        ["Hommes"], ["Statut étudiant (FISE)", "Dont étrangers (4)"], rows_by_sex=True, columns_by_sex=False
    )
    assert (c.voie, c.sexe, c.colonne) == ("FISE", "H", "Dont étrangers (4)")


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        (
            "Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Université d'Aix – Marseille, "
            "spécialité informatique",
            "Informatique",
        ),
        (
            "Ingénieur diplômé de l'Ecole polytechnique universitaire de Savoie, "
            "spécialité mécanique- matériaux",
            "Mécanique-matériaux",
        ),
        (
            "Ingénieur diplômé de l'Ecole polytechnique universitaire de l'Institut national polytechnique "
            "Clermont Auvergne, spécialité génie électrique et systèmes embarqués "
            "(ancien intitulé : génie électrique)",
            "Génie électrique et systèmes embarqués",
        ),
        (
            "Ingénieur spécialisé en Intrapreneuriat et Innovation, "
            "diplômé de l'Ecole polytechnique universitaire",
            "Intrapreneuriat et Innovation",
        ),
        (
            "Ingénieur diplômé de l'Ecole supérieure des sciences et technologies de l'ingénieur de Nancy",
            "Ingénieur diplômé de l'Ecole supérieure des sciences et technologies de l'ingénieur de Nancy",
        ),
    ],
)
def test_specialty(title: str, expected: str) -> None:
    assert specialty(title) == expected


def test_formation_key_ignores_case_accents_and_punctuation() -> None:
    a = formation_key("Ingénieur diplômé …, spécialité Génie biomédical")
    b = formation_key("Ingénieur diplômé …, spécialité génie biomedical")
    assert a == b == "genie biomedical"
