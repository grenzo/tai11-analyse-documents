"""Curation des exemples few-shot par l'administrateur (F31, F44).

« Promouvoir » une réponse, c'est créer un exemple avec sa question et son SQL, relus et corrigés au
besoin ; `request_id` marque alors son retour comme traité. Le SQL est validé puis exécuté avec le
rôle de lecture avant d'être enregistré. Le moteur en tient compte dans les secondes qui suivent.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy import Engine

from nl2sql.engine import CheckedSQL
from nl2sql.engine import Engine as QuestionEngine
from tai_api import examples, journal
from tai_api.auth import Admin, get_db
from tai_api.errors import ApiError, not_found, problems
from tai_api.examples import StoredExample
from tai_api.routes.questions import get_engine
from tai_api.schemas import ExampleCreate, ExampleOut, ExampleUpdate, RowId

router = APIRouter(prefix="/api/v1/admin/examples", tags=["administration"])
ERRORS = (401, 403, 404)
Db = Annotated[Engine, Depends(get_db)]
Moteur = Annotated[QuestionEngine, Depends(get_engine)]


def _out(example: StoredExample) -> ExampleOut:
    return ExampleOut(
        id=example.id,
        question=example.question,
        sql=example.sql,
        actif=example.actif,
        nb_lignes=example.nb_lignes,
        cree_le=example.cree_le,
        modifie_le=example.modifie_le,
    )


def _checked(engine: QuestionEngine, sql: str) -> CheckedSQL:
    """SQL validé, exécuté et normalisé ; sa mise en forme peut l'allonger."""
    checked = engine.check(sql)
    if len(checked.sql) > examples.MAX_SQL_LENGTH:
        raise ApiError(
            422, "sql_refused", "Requête refusée", "Cette requête est trop longue pour servir d'exemple."
        )
    return checked


def _duplicate() -> ApiError:
    return ApiError(409, "example_exists", "Exemple déjà présent", "Un exemple porte déjà cette question.")


@router.get("", responses=problems(*ERRORS))
def list_examples(_: Admin, db: Db) -> list[ExampleOut]:
    """Exemples ajoutés, les plus récents d'abord ; ceux livrés avec le moteur n'y figurent pas."""
    with db.begin() as conn:
        return [_out(example) for example in examples.list_all(conn)]


@router.post("", status_code=status.HTTP_201_CREATED, responses=problems(*ERRORS, 409, 422, 503))
def create_example(body: ExampleCreate, _: Admin, db: Db, engine: Moteur) -> ExampleOut:
    """Ajoute un exemple, ou promeut une réponse du journal (`request_id`)."""
    checked = _checked(engine, body.sql)
    try:
        with db.begin() as conn:
            created = examples.add(conn, body.question, checked.sql, checked.row_count)
            if body.request_id is not None:
                journal.mark_handled(conn, body.request_id)
    except examples.DuplicateQuestionError:
        raise _duplicate() from None
    except examples.LimitReachedError:
        raise ApiError(
            409, "limit_reached", "Limite atteinte", f"Au plus {examples.MAX_EXAMPLES} exemples."
        ) from None
    return _out(created)


@router.patch("/{example_id}", responses=problems(*ERRORS, 409, 422, 503))
def update_example(example_id: RowId, body: ExampleUpdate, _: Admin, db: Db, engine: Moteur) -> ExampleOut:
    """Corrige un exemple, ou le met de côté (`actif` à faux). Le SQL est revérifié à la réactivation."""
    with db.begin() as conn:
        current = examples.find(conn, example_id)
    if current is None:
        raise not_found("Exemple")
    values: dict[str, object] = {}
    if body.question is not None:
        values["question"] = body.question
    if body.actif is not None:
        values["actif"] = body.actif
    if body.sql is not None or (body.actif and not current.actif):
        checked = _checked(engine, body.sql or current.sql)
        values |= {"sql": checked.sql, "nb_lignes": checked.row_count}
    if not values:
        return _out(current)
    try:
        with db.begin() as conn:
            changed = examples.change(conn, current, values)
    except examples.DuplicateQuestionError:
        raise _duplicate() from None
    except examples.ChangedMeanwhileError:
        raise ApiError(
            409, "example_changed", "Exemple modifié entre-temps", "Rechargez la liste, puis recommencez."
        ) from None
    if changed is None:
        raise not_found("Exemple")
    return _out(changed)


@router.delete("/{example_id}", status_code=status.HTTP_204_NO_CONTENT, responses=problems(*ERRORS))
def delete_example(example_id: RowId, _: Admin, db: Db) -> None:
    """Supprime un exemple."""
    with db.begin() as conn:
        if not examples.remove(conn, example_id):
            raise not_found("Exemple")
