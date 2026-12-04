"""Administration en ligne de commande : premier compte, mot de passe, purge (F41, NF9).

    uv run tai-api-admin create-user --email admin@exemple.fr --role admin
    uv run tai-api-admin set-password --email admin@exemple.fr
    uv run tai-api-admin purge            # à lancer chaque jour (cron, systemd timer)

Le mot de passe est lu dans `TAI_NEW_PASSWORD` s'il est défini (scripts), sinon demandé
deux fois sans écho : il n'apparaît jamais sur la ligne de commande ni dans l'historique.
La base est celle de `TAI_DATABASE_URL` ; un compte `app_rw` suffit.
"""

from __future__ import annotations

import argparse
import getpass
import os
import sys
from collections.abc import Sequence

from sqlalchemy import select

from tai_api import accounts, journal
from tai_api.accounts import Role
from tai_api.db import make_engine, utilisateurs
from tai_api.security import WeakPasswordError, check_password_policy
from tai_api.settings import Settings


def read_password() -> str:
    password = os.environ.get("TAI_NEW_PASSWORD")
    if password:
        check_password_policy(password)
        return password
    first = getpass.getpass("Mot de passe (12 caractères au moins) : ")
    check_password_policy(first)
    if getpass.getpass("Confirmation : ") != first:
        msg = "les deux saisies diffèrent"
        raise WeakPasswordError(msg)
    return first


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tai-api-admin", description=(__doc__ or "").splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("create-user", help="crée un compte")
    create.add_argument("--email", required=True)
    create.add_argument("--role", choices=Role.ALL, default=Role.LECTEUR)
    create.add_argument("--nom", default="")
    reset = commands.add_parser(
        "set-password", help="change le mot de passe d'un compte et ferme ses sessions"
    )
    reset.add_argument("--email", required=True)
    commands.add_parser("purge", help="supprime le journal de plus de 12 mois et les sessions expirées (NF9)")
    args = parser.parse_args(argv)

    settings = Settings()
    if settings.database_url is None:
        print("TAI_DATABASE_URL n'est pas définie.", file=sys.stderr)
        return 2
    engine = make_engine(settings.database_url.get_secret_value())
    try:
        if args.command == "purge":
            with engine.begin() as conn:
                purged = journal.purge(conn, retention_days=settings.retention_days)
            print(
                f"Purge : {purged.questions} questions, {purged.sessions} sessions, "
                f"{purged.attempts} tentatives de connexion supprimées."
            )
            return 0
        password = read_password()
        with engine.begin() as conn:
            if args.command == "create-user":
                user = accounts.create_user(conn, args.email, password, args.role, args.nom)
                print(f"Compte créé : {user.email} ({user.role}).")
                return 0
            email = accounts.normalize_email(args.email)
            user_id = conn.execute(select(utilisateurs.c.id).where(utilisateurs.c.email == email)).scalar()
            if user_id is None:
                print(f"Aucun compte pour {email}.", file=sys.stderr)
                return 1
            accounts.update_user(conn, user_id, password=password)
            print(f"Mot de passe changé pour {email} ; ses sessions sont fermées.")
            return 0
    except (WeakPasswordError, accounts.EmailTakenError) as exc:
        message = f"adresse déjà prise : {exc}" if isinstance(exc, accounts.EmailTakenError) else str(exc)
        print(f"Erreur : {message}.", file=sys.stderr)
        return 1
    finally:
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
