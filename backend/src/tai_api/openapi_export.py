"""Écrit l'instantané OpenAPI versionné (docs/api/openapi-v1.json).

Usage : ``uv run tai-api-openapi`` après une modification volontaire du contrat.
Le test d'instantané échoue tant que le fichier n'est pas régénéré et commité.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from tai_api.app import create_app

SNAPSHOT = Path(__file__).resolve().parents[3] / "docs" / "api" / "openapi-v1.json"


def current_schema() -> dict[str, Any]:
    schema: dict[str, Any] = create_app().openapi()
    return schema


def render(schema: dict[str, Any]) -> str:
    return json.dumps(schema, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main() -> None:
    SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
    SNAPSHOT.write_text(render(current_schema()), encoding="utf-8", newline="\n")
    print(f"Instantané écrit : {SNAPSHOT}")


if __name__ == "__main__":
    main()
