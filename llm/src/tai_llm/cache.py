"""Cache disque des réponses (F22) : même fournisseur, même corps de requête ⇒ aucun appel.

La clé est le SHA-256 du corps exact envoyé (modèle, messages, paramètres, schéma)
et de l'URL du fournisseur ; la clé d'API n'y entre pas. Chaque réponse est un
fichier JSON écrit de façon atomique : un processus interrompu ne laisse pas
d'entrée tronquée, et un fichier illisible compte comme absent.
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import tempfile
from collections.abc import Mapping
from pathlib import Path
from typing import Any


class DiskCache:
    def __init__(self, root: Path) -> None:
        self.root = root

    @staticmethod
    def key(payload: Mapping[str, Any]) -> str:
        canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def _path(self, key: str) -> Path:
        return self.root / key[:2] / f"{key}.json"

    def get(self, key: str) -> dict[str, Any] | None:
        path = self._path(key)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None
        except (OSError, ValueError, RecursionError):
            self.discard(key)
            return None
        return data if isinstance(data, dict) else None

    def put(self, key: str, value: Mapping[str, Any]) -> None:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".json")
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                json.dump(value, handle, ensure_ascii=False)
            os.replace(temporary, path)
        except BaseException:
            Path(temporary).unlink(missing_ok=True)
            raise

    def purge(self, older_than: float) -> int:
        """Supprime les entrées écrites avant `older_than` (horodatage Unix) ; renvoie leur nombre."""
        removed = 0
        for path in [*self.root.glob("*/*.json"), *self.root.glob("*/.tmp-*")]:
            with contextlib.suppress(OSError):
                if path.stat().st_mtime < older_than:
                    path.unlink()
                    removed += 1
        return removed

    def discard(self, key: str) -> None:
        # Fichier verrouillé (Windows) : il sera réécrit au prochain appel réussi.
        with contextlib.suppress(OSError):
            self._path(key).unlink(missing_ok=True)
