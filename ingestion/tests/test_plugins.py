"""Plugins : découverte par point d'entrée, reconnaissance et identité du document (F3, F7)."""

from importlib.metadata import EntryPoint
from pathlib import Path

import pytest

from ingestion import plugins as plugins_module
from ingestion.model import Cell, DocumentMeta
from ingestion.plugins import FirstPage, UnknownDocumentError, discover_plugins, select_plugin
from ingestion.plugins.cti import CTIPlugin, _is_title_anchor
from ingestion.plugins.defi import DEFIPlugin
from ingestion.schools import identify_school, load_schools

CTI_FIRST_PAGE = """Par la direction de :
ECOLE POLYTECHNIQUE
UNIVERSITAIRE DE L'UNIVERSITÉ
D'AIX-MARSEILLE
Académie : Aix-Marseille
A la demande de la CTI
Campagne 2026"""

DEFI_FIRST_PAGE = """Conférence des Directeurs des Écoles Françaises d'Ingénieurs
Ecole polytechnique universitaire de l'Institut national polytechnique de
Clermont Auvergne
Aubière
Données des Ecoles Françaises d'Ingénieurs - CDEFI-CGE-CTI
Campagne 2026
/"""


def first(text: str, name: str) -> FirstPage:
    return FirstPage(path=Path(name), text=text, nb_pages=50)


def test_builtin_plugins_are_discovered() -> None:
    assert [p.name for p in discover_plugins()] == ["cti", "defi"]


class FakePlugin:
    name = "factice"
    version = "factice-0"

    def detect(self, first: FirstPage) -> bool:
        return "FACTICE" in first.text

    def read_meta(self, first: FirstPage) -> DocumentMeta:
        return DocumentMeta("factice", "MARSEILLE", 2026, None, "École factice", first.nb_pages)

    def extract(self, path: Path) -> list[Cell]:
        return [
            Cell(
                page=1,
                code_brut="Z.1",
                valeur_texte="42",
                valeur_num=42.0,
                type_valeur="number",
                methode=f"factice:{path.name}",
                confiance=1.0,
            )
        ]


def test_a_registered_fake_plugin_is_discovered_and_called(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_ep = EntryPoint(name="factice", value="test_plugins:FakePlugin", group="tai11.extractors")
    real = plugins_module.entry_points

    def patched(*, group: str) -> list[EntryPoint]:
        return [*real(group=group), fake_ep]

    monkeypatch.setattr(plugins_module, "entry_points", patched)
    found = discover_plugins()
    assert [p.name for p in found] == ["cti", "defi", "factice"]
    plugin = select_plugin(first("Document FACTICE", "x.pdf"), found)
    assert plugin.name == "factice"
    assert plugin.extract(Path("x.pdf"))[0].valeur_num == 42.0


def test_cti_document_is_recognised_and_identified() -> None:
    page = first(CTI_FIRST_PAGE, "MARSEILLE-cti-2026.pdf")
    assert select_plugin(page, discover_plugins()).name == "cti"
    meta = CTIPlugin().read_meta(page)
    assert (meta.source, meta.ecole, meta.campagne, meta.campagne_nom_fichier) == (
        "cti",
        "MARSEILLE",
        2026,
        2026,
    )
    assert meta.issues == ()


def test_misnamed_file_keeps_the_campaign_read_in_the_pdf() -> None:
    meta = DEFIPlugin().read_meta(first(DEFI_FIRST_PAGE, "CLERMONT-defi-2025.pdf"))
    assert (meta.source, meta.ecole, meta.campagne, meta.campagne_nom_fichier) == (
        "defi",
        "CLERMONT",
        2026,
        2025,
    )
    assert [i.code for i in meta.issues] == ["campagne_nom_fichier"]
    # La ville (dernière ligne du bloc) ne fait pas partie du nom d'établissement.
    assert "Aubière" not in meta.etablissement


def test_unknown_document_is_rejected() -> None:
    with pytest.raises(UnknownDocumentError, match="non reconnu"):
        select_plugin(first("Facture d'électricité", "facture.pdf"), discover_plugins())


def test_unknown_school_is_reported() -> None:
    text = CTI_FIRST_PAGE.replace("D'AIX-MARSEILLE", "DE NULLE PART")
    meta = CTIPlugin().read_meta(first(text, "X-cti-2026.pdf"))
    assert meta.ecole is None
    assert [i.code for i in meta.issues] == ["ecole_inconnue"]


def test_schools_reference() -> None:
    schools = load_schools()
    assert len(schools) == 19
    assert sum(s.reseau_polytech for s in schools) == 16
    assert identify_school("Ecole polytechnique universitaire de l'université Côte d'Azur") == "NICE"
    # « Grenoble » est l'académie d'Annecy-Chambéry : seul le nom d'établissement compte.
    assert identify_school("ECOLE POLYTECHNIQUE UNIVERSITAIRE DE SAVOIE") == "ANNECY-CHAMBERY"
    assert identify_school("École inconnue") is None


def _word(text: str, x0: float, top: float) -> dict[str, object]:
    return {"text": text, "x0": x0, "top": top}


def test_title_anchor_split_over_two_lines_is_recognised() -> None:
    """À partir de D10, le PDF coupe le code en « II.1-D10- » puis « 1 » à la ligne."""
    anchor = _word("II.1-D10-", 15, 427)
    words = [anchor, _word("1", 15, 437), _word("Intitulé", 60, 433)]
    match = _is_title_anchor(anchor, words)
    assert match is not None
    assert match.group(1) == "10"
    assert _is_title_anchor(_word("II.1-D6-1", 15, 300), []) is not None
    # « II.1-D10- » suivi d'un autre numéro (rubrique 2, 3…) n'est pas l'intitulé.
    other = _word("II.1-D10-", 15, 467)
    assert _is_title_anchor(other, [other, _word("2", 15, 477)]) is None
