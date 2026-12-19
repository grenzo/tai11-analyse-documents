"""Contrôle de l'archive de rendu (F53)."""

from __future__ import annotations

import zipfile
from pathlib import Path

import pytest

from make_zip import REQUIRED, check_archive, problems


@pytest.mark.parametrize(
    ("name", "data"),
    [
        ("deploy/.env", b""),
        (".env.production", b""),
        ("legacy/.streamlit/secrets.toml", b""),
        ("frontend/node_modules/react/index.js", b""),
        ("documents_brut/LYON-cti-2026.pdf", b""),
        ("deploy/sauvegardes/tai11-20270101-020000.tar", b""),
        ("notes.md", b"cle : gsk_" + b"a1B2" * 8),
        ("notes.md", b"sk-or-" + b"v1-" + b"a1b2" * 8),
        ("notes.md", b"MISTRAL_API_" + b"KEY=" + b"a1B2" * 8),
        ("contacts.csv", b"04-91-" + b"00-00-00"),
        ("cle.txt", b"-----BEGIN RSA " + b"PRIVATE KEY-----"),
        ("contacts.csv", b"accueil;04 91 " + b"00 00 00"),
        ("contacts.csv", b"prenom.nom@" + b"univ-amu.fr"),
    ],
)
def test_secrets_artifacts_and_personal_data_are_refused(name: str, data: bytes) -> None:
    assert problems(name, data)


@pytest.mark.parametrize(
    ("name", "data"),
    [
        (".env.example", b"GROQ_API_KEY="),
        ("docs/guide.md", "prenom.nom@exemple.fr, 1 250,50 €, 0.12 34".encode()),
        ("env.modele", b"GROQ_API_KEY=\nMISTRAL_API_KEY=\n"),
        ("uv.lock", b"sha256:0123456789012345678901234567890"),
    ],
)
def test_ordinary_files_are_accepted(name: str, data: bytes) -> None:
    assert problems(name, data) == []


def test_the_written_archive_is_checked(tmp_path: Path) -> None:
    path = tmp_path / "rendu.zip"
    with zipfile.ZipFile(path, "w") as archive:
        for name in sorted(REQUIRED - {"README.md"}):
            archive.writestr(f"rendu/{name}", "contenu")
        archive.writestr("rendu/deploy/.env", "SECRET=1")
    assert check_archive(path, "rendu/") == ["README.md : absent", "deploy/.env : fichier de secrets"]
