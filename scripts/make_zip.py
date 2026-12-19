"""Archive de rendu `TAI_11_code_NOM1_NOM2.zip` (F53), contrôlée avant d'être écrite.

    make zip NOMS=NOM1_NOM2

Contenu : les fichiers du dernier commit, sauf les fiches PDF, qui citent des directeurs et
directrices d'école. Le moindre secret, artefact ou contact personnel arrête tout.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
# Les PDF, et un inventaire tiré des PDF qui recopie des contacts (docs/audit/scripts le régénère).
EXCLUDED = ("documents_brut/", "docs/audit/data/indicator_codes.csv")
REQUIRED = {
    "README.md",
    "SPEC.md",
    "uv.lock",
    "deploy/installer.sh",
    "deploy/compose.yaml",
    "docs/guide-administrateur.md",
    "frontend/package-lock.json",
}
FORBIDDEN_PARTS = {".git", ".venv", "node_modules", "dist", "__pycache__", "sauvegardes", "certs"}
FORBIDDEN_SUFFIXES = {".pdf", ".sqlite", ".sqlite3", ".db", ".dump", ".tar", ".pem", ".key", ".pyc", ".zip"}
CONTENT = {
    "clé d'un fournisseur": re.compile(
        rb"\b(?:gsk_[A-Za-z0-9]{20,}|sk-(?!test-NE-DOIT-JAMAIS)[A-Za-z0-9_-]{20,}|AIza[A-Za-z0-9_-]{30,}|gh[pousr]_[A-Za-z0-9]{30,})"
        rb"|(?:GROQ|MISTRAL|GEMINI|OPENROUTER)_API_KEY[ \t]*[=:][ \t]*[\"']?[A-Za-z0-9_-]{16,}"
    ),
    "clé privée": re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "numéro de téléphone": re.compile(rb"(?<![\w.,-])(?:\+33[ .]?|0)[1-9](?:[ .-]\d\d){4}(?![\w-]|[.,]\d)"),
}
EMAIL = re.compile(rb"[A-Za-z0-9._%+-]+@((?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,})\b")
# Domaines d'exemple (RFC 2606) et leurs équivalents français utilisés dans la documentation.
EXAMPLE_DOMAIN = re.compile(rb"(?:^|\.)(?:example\.(?:org|com|net)|exemple\.(?:fr|org)|test|invalid)$")


def problems(name: str, data: bytes) -> list[str]:
    """Raisons de refuser un fichier ; liste vide s'il peut être rendu."""
    path = PurePosixPath(name)
    found = []
    if FORBIDDEN_PARTS & set(path.parts) or path.suffix.lower() in FORBIDDEN_SUFFIXES:
        found.append("fichier interdit")
    if (path.name.startswith(".env") and path.name != ".env.example") or path.name == "secrets.toml":
        found.append("fichier de secrets")
    found += [label for label, pattern in CONTENT.items() if pattern.search(data)]
    if any(not EXAMPLE_DOMAIN.search(domain.lower()) for domain in EMAIL.findall(data)):
        found.append("adresse de messagerie")
    return found


def check_archive(path: Path, prefix: str) -> list[str]:
    """Relit l'archive écrite : c'est elle qui est rendue, pas le dépôt."""
    with zipfile.ZipFile(path) as archive:
        if damaged := archive.testzip():
            return [f"{damaged} : archive abîmée"]
        names = {name.removeprefix(prefix): name for name in archive.namelist() if not name.endswith("/")}
        errors = [f"{name} : absent" for name in sorted(REQUIRED - names.keys())]
        for name, full in sorted(names.items()):
            errors += [f"{name} : {reason}" for reason in problems(name, archive.read(full))]
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Archive de rendu TAI_11_code_NOM1_NOM2.zip")
    parser.add_argument("noms", help="NOM1_NOM2, en majuscules et sans accent")
    noms = parser.parse_args().noms
    if not re.fullmatch(r"[A-Z0-9-]+(?:_[A-Z0-9-]+)+", noms):
        parser.error("attendu : make zip NOMS=NOM1_NOM2, en majuscules et sans accent")
    stem = f"TAI_11_code_{noms}"
    target, partial = ROOT / f"{stem}.zip", ROOT / f"{stem}.partiel"
    git = ["git", "-C", str(ROOT)]
    if subprocess.run([*git, "status", "--porcelain", "-uno"], check=True, capture_output=True).stdout:  # noqa: S603 — commande fixe
        print("Attention : les modifications non commitées ne sont pas dans l'archive.", file=sys.stderr)
    pathspecs = [".", *(f":(exclude){path}" for path in EXCLUDED)]
    command = [
        *git,
        "archive",
        "--format=zip",
        f"--prefix={stem}/",
        f"--output={partial}",
        "HEAD",
        *pathspecs,
    ]
    subprocess.run(command, check=True)  # noqa: S603 — commande fixe, NOMS vérifié
    try:
        if errors := check_archive(partial, f"{stem}/"):
            print("Archive refusée :", *errors, sep="\n  ", file=sys.stderr)
            return 1
        partial.replace(target)
    finally:
        partial.unlink(missing_ok=True)
    with zipfile.ZipFile(target) as archive:
        count = sum(not info.is_dir() for info in archive.infolist())
    print(f"{target.name} : {count} fichiers, {target.stat().st_size / 1e6:.1f} Mo, contrôlée")
    return 0


if __name__ == "__main__":
    sys.exit(main())
