"""F19 : le schéma OpenAPI généré doit coïncider avec l'instantané versionné."""

from __future__ import annotations

from tai_api.openapi_export import SNAPSHOT, current_schema, render


def test_openapi_matches_versioned_snapshot() -> None:
    assert SNAPSHOT.exists(), "instantané absent : lancer `uv run tai-api-openapi`"
    expected = SNAPSHOT.read_text(encoding="utf-8")
    assert render(current_schema()) == expected, (
        "le contrat a changé : si c'est voulu, lancer `uv run tai-api-openapi`, "
        "mettre à jour SPEC §8.1 et le signaler dans la PR"
    )
