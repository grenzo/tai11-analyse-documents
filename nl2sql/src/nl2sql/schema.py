"""Catalogue du schéma `analytics`, rendu pour le prompt (S0 : DDL brut ; S1 et suivantes : enrichi).

Le catalogue est lu avec le rôle `nl2sql_reader` : noms, types et commentaires des vues
(`COMMENT ON`, issus du catalogue d'indicateurs curé, jamais du texte brut des PDF : T2),
et valeurs d'exemple de quelques colonnes catégorielles en liste blanche. Aucune autre
valeur ne sort de la base (T6, F9).

Le rendu enrichi reste compact (NF4) : les colonnes communes à toutes les vues (école,
campagne, source, provenance…) sont décrites une seule fois, et chaque commentaire est
réduit à sa première phrase.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path

import psycopg
from psycopg import sql

from nl2sql.sandbox import READER_ROLE, READER_URL_ENV

SCHEMA = "analytics"
# Colonnes dont les valeurs distinctes peuvent figurer dans le prompt : catégorielles,
# publiques, sans donnée personnelle, et fixées par le code ou le catalogue curé plutôt que
# par le texte libre des PDF (T2 : `formation`, recopiée des fiches, n'y figure donc pas).
# Longueur et jeu de caractères sont filtrés en plus, et chaque valeur est rendue comme un
# littéral SQL (apostrophes doublées) : elle ne peut pas fermer sa citation.
SAMPLE_COLUMNS = frozenset(
    {"ecole", "source", "campagne", "perimetre", "sexe", "voie", "promotion", "recrutement", "theme"}
)
SAMPLES_ENV = "NL2SQL_SCHEMA_SAMPLES"  # « off » : aucune valeur d'exemple dans les prompts (T2, T6)
MAX_SAMPLES = 40
MAX_SAMPLE_LENGTH = 60
_SAFE_SAMPLE = re.compile(r"^[\w '’().,+/&-]+$")
# Fin de phrase : un point suivi d'une majuscule, sauf après une abréviation (« ex. », « cf. », « p. »).
_SENTENCE_END = re.compile(r"(?<!\bex)(?<!\bcf)(?<!\bp)\.\s+(?=[A-ZÀ-Ý«])")
_NUMERIC_TYPES = ("integer", "bigint", "smallint", "numeric", "real", "double precision")
COMMON_COLUMNS = (
    "ecole",
    "nom_ecole",
    "reseau_polytech",
    "campagne",
    "source",
    "est_derniere_campagne",
    "document_id",
    "page",
)
GLOSSARY = (
    "CTI : fiche certifiée pour la Commission des titres d'ingénieur ; "
    "DEFI : fiche « Données des écoles françaises d'ingénieurs » (CDEFI-CGE-CTI).",
    "Campagne : année de collecte lue dans la fiche ({campaigns}) ; une école n'a pas toutes les campagnes.",
    "FISE : sous statut étudiant ; FISA : par apprentissage ; FISEA : mixte ; FC : formation continue.",
    "sexe = 'T' : total tous sexes (à utiliser sauf si la question distingue femmes et hommes).",
    "Polytech <Ville> se désigne par le code école en majuscules (ex. 'MARSEILLE', 'ANNECY-CHAMBERY').",
    "Les vues se joignent sur ecole, campagne et source, plus formation et voie quand les deux en ont.",
)


class CatalogError(RuntimeError):
    """Catalogue illisible. Le message ne reprend jamais celui de libpq, qui peut citer l'URL."""


_CATALOG_SQL = """
SELECT c.relname, obj_description(c.oid, 'pg_class'), a.attname,
       format_type(a.atttypid, a.atttypmod), col_description(c.oid, a.attnum)
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
JOIN pg_attribute a ON a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped
WHERE n.nspname = %s AND c.relkind IN ('v', 'm')
ORDER BY c.relname, a.attnum
"""


@dataclass(frozen=True)
class ColumnInfo:
    name: str
    type: str
    comment: str = ""
    samples: tuple[str, ...] = ()


@dataclass(frozen=True)
class ViewInfo:
    name: str
    comment: str
    columns: tuple[ColumnInfo, ...] = field(default_factory=tuple)

    def column(self, name: str) -> ColumnInfo | None:
        return next((column for column in self.columns if column.name == name), None)

    @property
    def has_provenance(self) -> bool:
        return self.column("document_id") is not None and self.column("page") is not None


def _first_sentence(text: str, limit: int = 300) -> str:
    text = _SENTENCE_END.split(" ".join(text.split()), maxsplit=1)[0].rstrip(".")
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _safe_sample(value: object) -> str | None:
    text = str(value)
    if len(text) > MAX_SAMPLE_LENGTH or not _SAFE_SAMPLE.match(text):
        return None
    return text


def _literal(value: str) -> str:
    """Valeur rendue comme un littéral SQL : une apostrophe ne peut pas fermer la citation (T2)."""
    return "'" + value.replace("'", "''") + "'"


@dataclass(frozen=True)
class SchemaCatalog:
    views: tuple[ViewInfo, ...]

    # --- Construction -------------------------------------------------------------------

    @classmethod
    def from_database(cls, url: str, *, samples: bool = True) -> SchemaCatalog:
        """Lit le catalogue avec le rôle de lecture (l'URL de NL2SQL_DATABASE_URL), et lui seul."""
        try:
            return cls._read(url, samples=samples)
        except psycopg.Error:
            # Le message de libpq peut citer l'URL, mot de passe compris si elle est mal formée.
            raise CatalogError(f"catalogue illisible : vérifier {READER_URL_ENV}") from None

    @classmethod
    def _read(cls, url: str, *, samples: bool) -> SchemaCatalog:
        with psycopg.connect(url, connect_timeout=5) as connection:
            connection.read_only = True
            session = connection.execute("SELECT current_user, session_user").fetchone()
            if session is None or tuple(session) != (READER_ROLE, READER_ROLE):
                # Échouer au démarrage plutôt qu'à la première question (le bac à sable refuserait).
                raise CatalogError(f"connexion attendue avec le seul rôle {READER_ROLE}")
            grouped: dict[str, tuple[str, list[tuple[str, str, str]]]] = {}
            for view, view_comment, column, column_type, comment in connection.execute(
                _CATALOG_SQL, (SCHEMA,)
            ):
                entry = grouped.setdefault(view, (view_comment or "", []))
                entry[1].append((column, column_type, comment or ""))
            views = []
            for view, (view_comment, columns) in grouped.items():
                infos = []
                for column, column_type, comment in columns:
                    values: tuple[str, ...] = ()
                    if samples and column in SAMPLE_COLUMNS:
                        values = cls._samples(connection, view, column)
                    infos.append(ColumnInfo(column, column_type, comment, values))
                views.append(ViewInfo(view, view_comment, tuple(infos)))
            connection.rollback()
        return cls(tuple(views))

    @staticmethod
    def _samples(connection: psycopg.Connection, view: str, column: str) -> tuple[str, ...]:
        query = sql.SQL(
            "SELECT DISTINCT {col} FROM {schema}.{view} WHERE {col} IS NOT NULL ORDER BY 1 LIMIT {n}"
        )
        rows = connection.execute(
            query.format(
                col=sql.Identifier(column),
                schema=sql.Identifier(SCHEMA),
                view=sql.Identifier(view),
                n=sql.Literal(MAX_SAMPLES + 1),
            )
        ).fetchall()
        if len(rows) > MAX_SAMPLES:
            return ()  # trop de valeurs : la colonne n'est pas vraiment catégorielle
        return tuple(text for (value,) in rows if (text := _safe_sample(value)) is not None)

    def to_json(self) -> str:
        return json.dumps([asdict(view) for view in self.views], ensure_ascii=False, indent=1)

    @classmethod
    def from_json(cls, text: str) -> SchemaCatalog:
        views = []
        for view in json.loads(text):
            columns = tuple(
                ColumnInfo(c["name"], c["type"], c.get("comment", ""), tuple(c.get("samples", ())))
                for c in view["columns"]
            )
            views.append(ViewInfo(view["name"], view.get("comment", ""), columns))
        return cls(tuple(views))

    @classmethod
    def from_file(cls, path: Path) -> SchemaCatalog:
        return cls.from_json(path.read_text(encoding="utf-8"))

    # --- Consultation -------------------------------------------------------------------

    @property
    def names(self) -> frozenset[str]:
        return frozenset(view.name for view in self.views)

    def samples_of(self, column: str) -> list[str]:
        """Valeurs d'exemple d'une colonne, réunies sur toutes les vues."""
        return sorted({s for view in self.views if (c := view.column(column)) is not None for s in c.samples})

    @property
    def campaigns(self) -> str:
        """Campagnes présentes, pour le glossaire et l'intention (« 2024 à 2026 »)."""
        years = sorted(int(value) for value in self.samples_of("campagne") if value.isdigit())
        if not years:
            return "campagnes disponibles dans la base"
        return str(years[0]) if len(years) == 1 else f"{years[0]} à {years[-1]}"

    @property
    def school_count(self) -> int:
        return len(self.samples_of("ecole"))

    def view(self, name: str) -> ViewInfo | None:
        return next((view for view in self.views if view.name == name), None)

    def subset(self, names: Iterable[str]) -> SchemaCatalog:
        wanted = set(names)
        return SchemaCatalog(tuple(view for view in self.views if view.name in wanted))

    # --- Rendu pour le prompt -----------------------------------------------------------

    def render_raw(self) -> str:
        """DDL brut, sans commentaires (stratégie S0)."""
        blocks = []
        for view in self.views:
            columns = ",\n".join(f"  {column.name} {column.type}" for column in view.columns)
            blocks.append(f"CREATE VIEW {SCHEMA}.{view.name} (\n{columns}\n);")
        return "\n\n".join(blocks)

    def render_enriched(self) -> str:
        """Schéma commenté et compact : colonnes communes une fois, puis chaque vue (S1 et suivantes)."""
        parts = self._glossary()
        common = self._common_columns()
        if common:
            parts.append("Colonnes communes à la plupart des vues :")
            parts.extend(self._column_line(column) for column in common)
            parts.append("")
        common_names = {column.name for column in common}
        for view in self.views:
            parts.append(f"Vue {SCHEMA}.{view.name} : {_first_sentence(view.comment, 240)}")
            shared = [column.name for column in view.columns if column.name in common_names]
            if shared:
                parts.append(f"  colonnes communes : {', '.join(shared)}")
            parts.extend(
                "  " + self._column_line(column) for column in view.columns if column.name not in common_names
            )
            parts.append("")
        return "\n".join(parts).rstrip()

    def render_summary(self) -> str:
        """Schéma résumé et borné : glossaire, colonnes communes, puis une ligne par vue.

        Repli du schema linking quand sa sortie est inutilisable (NF4) : le schéma enrichi
        complet dépasserait le budget de tokens d'un appel.
        """
        parts = self._glossary()
        common = self._common_columns()
        if common:
            parts.append("Colonnes communes à la plupart des vues :")
            parts.extend(self._column_line(column) for column in common)
            parts.append("")
        parts.append("Vues (colonnes propres à chacune) :")
        common_names = {column.name for column in common}
        for view in self.views:
            columns = ", ".join(column.name for column in view.columns if column.name not in common_names)
            parts.append(
                f"- {SCHEMA}.{view.name} : {_first_sentence(view.comment, 160)}. Colonnes : {columns}"
            )
        return "\n".join(parts)

    def _glossary(self) -> list[str]:
        entries = [entry.format(campaigns=self.campaigns) for entry in GLOSSARY]
        return ["Glossaire :", *(f"- {entry}" for entry in entries), ""]

    def render_overview(self) -> str:
        """Liste courte des vues et de leurs colonnes, pour l'intention et le schema linking."""
        common = [column.name for column in self._common_columns()]
        lines = [f"Colonnes communes à la plupart des vues : {', '.join(common)}."] if common else []
        for view in self.views:
            columns = ", ".join(column.name for column in view.columns if column.name not in COMMON_COLUMNS)
            lines.append(f"- {view.name} : {_first_sentence(view.comment, 200)}. Colonnes : {columns}")
        return "\n".join(lines)

    def _common_columns(self) -> list[ColumnInfo]:
        found = []
        for name in COMMON_COLUMNS:
            holders = [view.column(name) for view in self.views if view.column(name) is not None]
            if len(holders) >= 2:
                best = max(holders, key=lambda column: len(column.comment) if column else 0)
                if best is not None:
                    samples = tuple(sorted({s for c in holders if c is not None for s in c.samples}))
                    found.append(ColumnInfo(best.name, best.type, best.comment, samples[:MAX_SAMPLES]))
        return found

    @staticmethod
    def _column_line(column: ColumnInfo) -> str:
        line = f"- {column.name} ({column.type})"
        if column.comment:
            line += f" : {_first_sentence(column.comment)}"
        if column.samples:
            numeric = column.type.startswith(_NUMERIC_TYPES)
            values = column.samples if numeric else [_literal(value) for value in column.samples]
            line += f". Valeurs : {', '.join(values)}"
        return line


def estimate_tokens(text: str) -> int:
    """Estimation grossière (4 caractères par token), pour suivre l'objectif NF4 de 2 500 tokens par appel."""
    return len(text) // 4


def render(catalog: SchemaCatalog, *, enriched: bool, views: Sequence[str] | None = None) -> str:
    selected = catalog.subset(views) if views else catalog
    return selected.render_enriched() if enriched else selected.render_raw()
