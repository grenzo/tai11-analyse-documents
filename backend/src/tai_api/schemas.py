"""Modèles des routes de comptes, de retours et d'administration (hors contrat des questions §8.1)."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal, Self
from uuid import UUID

from fastapi import Path
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator, model_validator

from nl2sql.contract import ChartSuggestion, ChartType

RoleCode = Literal["admin", "editeur", "lecteur"]
SourceCode = Literal["cti", "defi"]
# Espaces de tête et de fin retirés, minuscules : une adresse, un seul compte.
Email = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, to_lower=True, min_length=3, max_length=320, pattern=r"^[^@\s]+@[^@\s]+$"
    ),
]
Password = Annotated[str, Field(min_length=1, max_length=256)]


# Identifiant de ligne dans une adresse : au-delà, PostgreSQL lèverait une erreur (500).
RowId = Annotated[int, Path(ge=1, le=2**63 - 1)]


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid")

    @field_validator("*")
    @classmethod
    def _no_nul(cls, value: object) -> object:
        # PostgreSQL refuse ce caractère dans un texte : 422 plutôt que 500.
        if isinstance(value, str) and "\0" in value:
            raise ValueError("caractère nul interdit")
        return value


class LoginRequest(_Model):
    email: Email
    password: Password


class UserOut(_Model):
    id: int
    email: str
    nom: str
    role: RoleCode
    actif: bool


class SessionOut(_Model):
    """Compte connecté et jeton CSRF, à renvoyer dans l'en-tête `X-CSRF-Token` des requêtes qui écrivent."""

    user: UserOut
    csrf_token: str
    expires_at: datetime


class UserCreate(_Model):
    email: Email
    nom: Annotated[str, Field(max_length=120)] = ""
    role: RoleCode
    password: Annotated[str, Field(min_length=12, max_length=256)]


class UserUpdate(_Model):
    nom: Annotated[str, Field(max_length=120)] | None = None
    role: RoleCode | None = None
    actif: bool | None = None
    password: Annotated[str, Field(min_length=12, max_length=256)] | None = None


class FeedbackRequest(_Model):
    note: Literal[-1, 1] = Field(description="1 : réponse utile ; -1 : réponse fausse ou inutile.")
    commentaire: Annotated[str, Field(max_length=1000)] = ""


class FeedbackOut(_Model):
    request_id: UUID
    question: str
    statut: str
    sql: str | None
    commentaire: str
    cree_le: datetime


class StatisticsOut(_Model):
    depuis: datetime
    questions: int
    repondues: int
    vides: int
    clarifications: int
    abstentions: int
    erreurs: int
    taux_succes: float | None = Field(
        description="Réponses (non vides ou vides) sur toutes les questions, erreurs comprises."
    )
    taux_abstention: float | None = Field(description="Abstentions sur les questions qui n'ont pas échoué.")
    cout_usd: float
    latence_p50_ms: int | None
    latence_p95_ms: int | None
    retours_negatifs_a_traiter: int


# --- Tableaux de bord (F33 à F37) --------------------------------------------------------

DashboardName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
WidgetTitle = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


# Nom de colonne : 63 octets au plus dans PostgreSQL. Borne aussi ce qu'un widget stocke (T4).
ColumnName = Annotated[str, Field(max_length=63)]


class WidgetChart(_Model):
    """Graphique d'un widget : même forme que `chart_suggestion`, aux longueurs bornées."""

    type: ChartType
    x: ColumnName | None = None
    y: ColumnName | None = None
    series: ColumnName | None = None

    def suggestion(self) -> ChartSuggestion:
        return ChartSuggestion(type=self.type, x=self.x, y=self.y, series=self.series)


class DashboardTitle(_Model):
    titre: DashboardName


class DashboardOut(_Model):
    id: UUID
    titre: str
    proprietaire: str
    a_moi: bool = Field(description="Vrai pour son propre tableau ; faux s'il est partagé en lecture.")
    nb_widgets: int
    modifie_le: datetime


class WidgetOut(_Model):
    id: UUID
    titre: str
    question: str
    sql: str
    graphique: ChartSuggestion
    niveau_confiance: str | None = Field(description="Confiance de la réponse au moment de l'épinglage.")
    x: int
    y: int
    largeur: int
    hauteur: int


class DashboardDetail(DashboardOut):
    widgets: list[WidgetOut]


class WidgetPin(_Model):
    request_id: UUID = Field(description="`meta.request_id` de la réponse à épingler.")
    titre: WidgetTitle | None = Field(default=None, description="Par défaut, la question.")
    graphique: WidgetChart | None = Field(default=None, description="Par défaut, un tableau.")


class WidgetUpdate(_Model):
    titre: WidgetTitle | None = None
    graphique: WidgetChart | None = None


class LayoutItem(_Model):
    """Place d'un widget dans la grille de 12 colonnes."""

    id: UUID
    x: Annotated[int, Field(ge=0, le=11)]
    y: Annotated[int, Field(ge=0, le=1000)]
    largeur: Annotated[int, Field(ge=1, le=12)]
    hauteur: Annotated[int, Field(ge=1, le=24)]

    @model_validator(mode="after")
    def _inside_the_grid(self) -> Self:
        if self.x + self.largeur > 12:
            raise ValueError("le widget dépasse la grille de 12 colonnes")
        return self


class ShareCreate(_Model):
    email: Email


class ShareOut(_Model):
    utilisateur_id: int
    email: str
    nom: str


# --- Documents (F1 à F6) -----------------------------------------------------------------


class DocumentOut(_Model):
    id: int
    nom_fichier: str
    source: str = Field(description="`cti`, `defi`, ou `inconnue` avant l'extraction.")
    ecole: str | None
    campagne: int | None
    statut: Literal["en_attente", "en_cours", "extrait", "a_decider", "doublon", "erreur"] = Field(
        description="`a_decider` : deux fiches pour la même école, source et campagne, ou fiche non reconnue."
    )
    detail: str
    actif: bool = Field(description="Vrai si ses valeurs servent aux réponses.")
    doublon_de: int | None
    nb_pages: int
    nb_valeurs: int
    nb_anomalies: int = Field(description="Avertissements et erreurs, hors informations.")
    duree_s: float | None
    importe_le: datetime


class ImportRequestOut(_Model):
    """Demande traitée par le worker d'import."""

    id: int
    type: Literal["import", "activation"]
    nom_fichier: str | None
    document_id: int | None
    statut: Literal["en_attente", "en_cours", "terminee", "echec"]
    resultat: str | None = Field(
        description="Issue d'une demande terminée : `extrait`, `a_decider`, `doublon`, `deja_importe`."
    )
    detail: str
    cree_le: datetime


class DocumentsOut(_Model):
    documents: list[DocumentOut]
    demandes: list[ImportRequestOut]


class ImportOut(_Model):
    """Une demande d'import, ou le document existant si ce fichier était déjà importé."""

    demande: ImportRequestOut | None
    deja_importe: DocumentOut | None


class IssueOut(_Model):
    page: int | None
    section_code: str
    code: str
    gravite: Literal["info", "avertissement", "erreur"]
    message: str


# --- Exemples few-shot (F31, F44) ----------------------------------------------------------

ExampleQuestion = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]
# Large ici (borne du validateur) : c'est la requête normalisée qui compte, 2000 caractères au plus, et son
# refus est expliqué (`sql_refused`).
ExampleSQL = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20_000)]


class ExampleCreate(_Model):
    question: ExampleQuestion
    sql: ExampleSQL
    request_id: UUID | None = Field(
        default=None, description="Question du journal dont l'exemple vient : son retour est marqué traité."
    )


class ExampleUpdate(_Model):
    question: ExampleQuestion | None = None
    sql: ExampleSQL | None = None
    actif: bool | None = None


class ExampleOut(_Model):
    id: int
    question: str
    sql: str
    actif: bool = Field(description="Faux : mis de côté, le moteur ne s'en sert pas.")
    nb_lignes: int = Field(description="Lignes rendues par la requête à sa dernière vérification.")
    cree_le: datetime
    modifie_le: datetime
