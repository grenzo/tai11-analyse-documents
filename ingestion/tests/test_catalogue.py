"""Catalogue des indicateurs et correspondances entre campagnes (F8, F9)."""

from collections import Counter

from ingestion.facts import catalogue, correspondences
from ingestion.normalize import normalize_code

TYPES = {"nombre", "texte", "booleen", "date", "mixte"}


def test_codes_are_unique_and_typed() -> None:
    keys = Counter((r.source, r.code) for r in catalogue())
    assert [k for k, n in keys.items() if n > 1] == []
    assert {r.type_valeur for r in catalogue()} <= TYPES
    assert all(r.libelle and r.theme for r in catalogue())


def test_codes_are_normalised() -> None:
    """Un code du catalogue ne porte jamais d'indice de diplôme propre à une école."""
    assert all(normalize_code(r.code) == r.code for r in catalogue() if "@" not in r.code)
    assert normalize_code("II.1-D6-7-1") == normalize_code("II.1-D2-7-1") == "II.1-D*-7-1"
    assert ("cti", "II.1-D*-7-1") in {(r.source, r.code) for r in catalogue()}


def test_every_correspondence_targets_a_catalogued_indicator() -> None:
    codes = {(r.source, r.code) for r in catalogue()}
    assert [c for c in correspondences() if (c[0], c[3]) not in codes] == []


def test_defi_2024_renumbering_is_covered() -> None:
    """Section II de la DEFI renumérotée entre 2024 et 2025 (audit §4.2)."""
    mapping = {(s, y, raw): target for s, y, raw, target in correspondences()}
    assert mapping[("defi", 2024, "II.2")] == "II.1"
    assert mapping[("defi", 2024, "II.3")] == "II.4"
    assert mapping[("defi", 2026, "VI.1")] == "VI.1@2026"  # passage des mois aux semaines


def test_personal_indicators_are_flagged() -> None:
    personal = {(r.source, r.code) for r in catalogue() if r.personnel}
    assert personal == {("cti", "I.10"), ("cti", "I.11"), ("cti", "I.12"), ("defi", "META.CERTIFICATION")}
