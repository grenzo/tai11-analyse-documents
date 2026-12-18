"""Extraction d'un PDF non fiable dans un processus jetable (T9, ADR 0009).

Le worker lance `python -I -m ingestion.isolated <pdf> <réponse.json>` :

- l'environnement de ce processus ne contient aucun secret (ni URL de base, ni mot de passe) ;
- il est tué au bout du délai ; sa mémoire et la taille de sa réponse sont bornées (Linux) ;
- sa réponse est du JSON, relu champ par champ : jamais de pickle, qui exécuterait du code.

Ce n'est pas une frontière complète : le processus tourne sous le même compte que le worker. Le
conteneur (réseau limité à la base, mémoire, système de fichiers) s'en charge au déploiement.
"""

from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from dataclasses import asdict, fields
from pathlib import Path
from typing import Any

from ingestion.model import Cell, DocumentMeta, Extraction, ImportRefusedError, Issue, Severity
from ingestion.pipeline import Extracted, extract_timed
from ingestion.plugins import UnknownDocumentError, discover_plugins, read_first_page

log = logging.getLogger(__name__)

MAX_PAGES = 200
MAX_CELLS = 50_000  # 2 710 au plus dans le corpus
MAX_ANSWER_BYTES = 64 * 1024 * 1024
MAX_MEMORY_BYTES = 2 * 1024 * 1024 * 1024
# Seules variables transmises : ce qu'il faut à Python pour démarrer et écrire un fichier temporaire.
KEPT_VARIABLES = ("PATH", "SYSTEMROOT", "TEMP", "TMP", "TMPDIR", "LANG", "LC_ALL")
STOPPED_MESSAGE = "l'extraction s'est arrêtée : PDF abîmé, ou trop lourd à lire"
UNREADABLE_MESSAGE = "PDF illisible, ou différent des formulaires CTI et DEFI attendus"


# --- Processus enfant --------------------------------------------------------------------


def _limit_resources() -> None:
    if sys.platform != "win32":
        import resource  # noqa: PLC0415 — absent de Windows

        resource.setrlimit(resource.RLIMIT_AS, (MAX_MEMORY_BYTES, MAX_MEMORY_BYTES))
        resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_ANSWER_BYTES, MAX_ANSWER_BYTES))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def answer(path: Path) -> dict[str, Any]:
    """Réponse de l'enfant : `extraction`, `refus` (message pour l'utilisateur) ou `erreur` (journal)."""
    try:
        pages = read_first_page(path).nb_pages
        if pages > MAX_PAGES:
            return {"refus": f"{pages} pages : le maximum est de {MAX_PAGES}"}
        plugin, extraction, duration = extract_timed(path, discover_plugins())
        return {"extraction": asdict(extraction), "plugin": plugin, "duree_s": duration}
    except UnknownDocumentError as error:
        return {"refus": str(error)}
    except Exception as error:
        return {"erreur": f"{type(error).__name__} : {error}"[:2000]}


def main(argv: Sequence[str]) -> int:
    source, target = argv
    _limit_resources()
    Path(target).write_text(json.dumps(answer(Path(source))), encoding="utf-8")
    return 0


# --- Processus parent --------------------------------------------------------------------

_TYPES: dict[str, tuple[type, ...]] = {
    "str": (str,),
    "str | None": (str, type(None)),
    "int": (int,),
    "int | None": (int, type(None)),
    "float": (int, float),
    "float | None": (int, float, type(None)),
}


def _build[T](cls: type[T], raw: object, **given: object) -> T:
    """Instance de `cls` (cellule, anomalie, identité) depuis du JSON, types vérifiés."""
    if not isinstance(raw, dict):
        raise TypeError(f"{cls.__name__} : objet attendu")
    values = dict(given)
    for field in fields(cls):  # type: ignore[arg-type]
        if field.name in given:
            continue
        value = raw[field.name]
        if field.type == "Severity":
            value = Severity(value)
        elif isinstance(value, bool) or not isinstance(value, _TYPES[str(field.type)]):
            raise TypeError(f"{cls.__name__}.{field.name} : type inattendu")
        # PostgreSQL refuse le caractère nul, que certains PDF contiennent.
        values[field.name] = value.replace("\0", "") if type(value) is str else value
    return cls(**values)


def _read_answer(text: str) -> Extracted:
    data = json.loads(text)
    if "refus" in data:
        raise ImportRefusedError(str(data["refus"])[:500])
    if "erreur" in data:
        log.warning("extraction en échec : %s", data["erreur"])
        raise ImportRefusedError(UNREADABLE_MESSAGE)
    raw = data["extraction"]
    if len(raw["cells"]) > MAX_CELLS:
        raise ImportRefusedError(f"plus de {MAX_CELLS} valeurs : ce document n'est pas une fiche CTI ou DEFI")
    meta_issues = tuple(_build(Issue, issue) for issue in raw["meta"]["issues"])
    extraction = Extraction(
        meta=_build(DocumentMeta, raw["meta"], issues=meta_issues),
        cells=[_build(Cell, cell) for cell in raw["cells"]],
        issues=[_build(Issue, issue) for issue in raw["issues"]],
    )
    return str(data["plugin"]), extraction, float(data["duree_s"])


def extract_isolated(path: Path, *, timeout_s: float) -> Extracted:
    """Extrait dans un processus à part ; tout échec devient un `ImportRefusedError` lisible."""
    environment = {name: os.environ[name] for name in KEPT_VARIABLES if name in os.environ}
    with tempfile.TemporaryDirectory(prefix="tai-extraction-") as folder:
        target = Path(folder) / "reponse.json"
        try:
            done = subprocess.run(  # noqa: S603 — commande fixe, chemins créés par le worker
                [sys.executable, "-I", "-m", "ingestion.isolated", str(path), str(target)],
                env=environment,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=timeout_s,
                check=False,
            )
        except subprocess.TimeoutExpired:
            raise ImportRefusedError(f"extraction interrompue après {timeout_s:g} s") from None
        if done.returncode != 0 or not target.is_file() or target.stat().st_size > MAX_ANSWER_BYTES:
            log.warning("processus d'extraction arrêté (code %s)", done.returncode)
            raise ImportRefusedError(STOPPED_MESSAGE)
        text = target.read_text(encoding="utf-8")
    try:
        return _read_answer(text)
    except (KeyError, TypeError, ValueError, RecursionError) as error:
        if isinstance(error, ImportRefusedError):
            raise
        log.warning("réponse d'extraction non conforme : %s", error)
        raise ImportRefusedError(STOPPED_MESSAGE) from None


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
