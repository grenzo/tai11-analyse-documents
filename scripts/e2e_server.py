"""Pile d'essai des parcours Playwright : base neuve, comptes, worker d'import et API (moteur simulé).

Lancé par `frontend/playwright.config.ts` (`make e2e`). La base `tai11_e2e` est recréée à chaque
fois sur le serveur de `DATABASE_URL` ; aucune autre base n'est modifiée. Les rôles, eux, sont
communs au serveur : `app_rw` et `ingest_rw` y prennent les mots de passe de `APP_RW_PASSWORD` et
`INGEST_RW_PASSWORD`. Seul un serveur local est donc accepté.
"""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import tempfile

import psycopg
from psycopg import sql
from sqlalchemy.engine import make_url

from tai_api import accounts
from tai_api.db import make_engine

DATABASE = "tai11_e2e"
LOCAL_HOSTS = {"localhost", "127.0.0.1", "db"}  # « db » : service de compose.dev.yaml
PORT = os.environ.get("E2E_API_PORT", "8010")


def recreate(admin_url: str) -> None:
    with psycopg.connect(admin_url, autocommit=True) as conn:
        name = sql.Identifier(DATABASE)
        conn.execute(sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(name))
        conn.execute(sql.SQL("CREATE DATABASE {}").format(name))


def main() -> int:
    needed = ("DATABASE_URL", "APP_RW_PASSWORD", "INGEST_RW_PASSWORD", "E2E_PASSWORD")
    if missing := [name for name in needed if not os.environ.get(name)]:
        print(f"Variables à définir : {', '.join(missing)}.", file=sys.stderr)
        return 2
    owner = make_url(os.environ["DATABASE_URL"]).set(drivername="postgresql")
    if owner.host not in LOCAL_HOSTS:
        print("DATABASE_URL doit désigner un serveur de développement local.", file=sys.stderr)
        return 2
    # Sans cela, l'arrêt demandé par Playwright laisserait le worker et le dossier temporaire.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    recreate(owner.render_as_string(hide_password=False))

    def url(role: str | None = None, password: str | None = None) -> str:
        target = owner.set(database=DATABASE)
        if role:
            target = target.set(username=role, password=password)
        return target.render_as_string(hide_password=False)

    app_url = url("app_rw", os.environ["APP_RW_PASSWORD"])
    python = sys.executable
    subprocess.run(  # noqa: S603 — commande fixe
        [python, "-m", "ingestion.cli", "--migrer-seulement"],
        env={k: v for k, v in os.environ.items() if k != "NL2SQL_READER_PASSWORD"} | {"DATABASE_URL": url()},
        check=True,
    )
    with make_engine(app_url).begin() as conn:
        for role in accounts.Role.ALL:
            accounts.create_user(conn, f"{role}@exemple.fr", os.environ["E2E_PASSWORD"], role)

    with tempfile.TemporaryDirectory(prefix="tai11-e2e-") as folder:
        deposit, storage = os.path.join(folder, "depot"), os.path.join(folder, "pdf")
        os.mkdir(deposit)
        os.mkdir(storage)
        env = os.environ | {
            "INGEST_DATABASE_URL": url("ingest_rw", os.environ["INGEST_RW_PASSWORD"]),
            "TAI_DATABASE_URL": app_url,
            "TAI_DEPOSIT_DIR": deposit,
            "TAI_STORAGE_DIR": storage,
            "TAI_ENGINE": "fake",
            "TAI_PSEUDONYM_SECRET": "parcours-de-bout-en-bout-sans-valeur",
            "TAI_COOKIE_SECURE": "false",
        }
        worker = subprocess.Popen([python, "-m", "ingestion.worker"], env=env)  # noqa: S603 — commande fixe
        try:
            api = [python, "-m", "uvicorn", "tai_api.app:create_app", "--factory", "--port", PORT]
            return subprocess.run(api, env=env, check=False).returncode  # noqa: S603 — commande fixe
        finally:
            worker.terminate()
            worker.wait(timeout=30)


if __name__ == "__main__":
    raise SystemExit(main())
