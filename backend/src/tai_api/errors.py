"""Erreurs de l'API au format problem+json (RFC 9457), avec leur documentation OpenAPI."""

from __future__ import annotations

from fastapi.responses import JSONResponse

from nl2sql.contract import Problem

DESCRIPTIONS: dict[int, str] = {
    400: "Stratégie demandée non livrée (seulement si le moteur accepte celle de l'appelant)",
    401: "Connexion requise, ou identifiants refusés",
    403: "Rôle insuffisant, ou jeton CSRF absent ou faux",
    404: "Ressource introuvable, ou comptes désactivés (mode démonstration)",
    408: "Envoi de fichier trop lent",
    409: "Conflit avec l'état actuel : adresse déjà prise, dernier administrateur, limite de nombre "
    "atteinte, widget dont la requête ne s'exécute plus, document qui n'attend pas de décision",
    413: "Fichier trop volumineux",
    415: "Type de contenu refusé : JSON attendu, ou PDF pour un import",
    422: "Entrée refusée : paramètre, nom de fichier ou requête SQL",
    429: (
        "Limite de questions (par heure ou simultanées), de widgets rafraîchis à la fois ou de connexions "
        "(en-tête Retry-After), ou quota du fournisseur"
    ),
    500: "Erreur interne du moteur",
    503: "Modèle de langage ou base de données indisponible, serveur occupé ou file d'attente pleine (busy), "
    "ou import non configuré",
}


def problems(*statuses: int) -> dict[int | str, dict[str, object]]:
    """Réponses d'erreur à déclarer sur une route, pour l'instantané OpenAPI."""
    return {
        status: {
            "model": Problem,
            "content": {"application/problem+json": {}},
            "description": DESCRIPTIONS[status],
        }
        for status in statuses
    }


class ApiError(Exception):
    """Erreur de l'API (hors moteur), traduite en problem+json par l'application."""

    def __init__(
        self,
        status: int,
        code: str,
        title: str,
        detail: str,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(detail)
        self.status, self.code, self.title, self.detail = status, code, title, detail
        self.headers = headers or {}


def problem_response(
    status: int, code: str, title: str, detail: str, headers: dict[str, str] | None = None
) -> JSONResponse:
    problem = Problem(title=title, status=status, detail=detail, code=code)
    return JSONResponse(
        problem.model_dump(), status_code=status, media_type="application/problem+json", headers=headers
    )


def unauthenticated() -> ApiError:
    return ApiError(401, "authentication_required", "Connexion requise", "Connectez-vous pour continuer.")


def forbidden() -> ApiError:
    return ApiError(403, "forbidden", "Accès refusé", "Votre rôle ne permet pas cette action.")


def not_found(what: str) -> ApiError:
    return ApiError(404, "not_found", "Introuvable", f"{what} introuvable.")


def accounts_disabled() -> ApiError:
    return ApiError(
        404,
        "accounts_disabled",
        "Comptes désactivés",
        "Cette instance tourne en mode démonstration, sans comptes ni journal.",
    )
