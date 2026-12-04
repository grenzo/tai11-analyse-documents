"""Vues `analytics` en `security_barrier` : aucune valeur personnelle atteignable (F9).

Révision : 0004
Précédente : 0003

Défaut relevé par la revue de sécurité de la phase 4 et vérifié : la vue
`indicateurs` écarte les rubriques personnelles par sa jointure
(`NOT i.personnel`), mais le planificateur peut évaluer avant elle un prédicat de
la requête appelante sur `core.fait_valeur`. Avec le seul rôle `nl2sql_reader`,
`WHERE CASE WHEN valeur_texte = '…' THEN 1/0 END = 0` servait ainsi d'oracle sur
des valeurs personnelles, et une conversion ratée (`valeur_texte::int`) pouvait en
citer une dans le message d'erreur.

`security_barrier` oblige PostgreSQL à appliquer les conditions de la vue avant
toute fonction non étanche (« leakproof ») de la requête appelante. Toutes les
vues du schéma sont concernées : les vues thématiques lisent aussi
`core.fait_valeur`. Un test d'intégration vérifie que chaque vue d'`analytics`
porte l'option, et que l'oracle reste muet.

Attention pour les migrations suivantes : `CREATE OR REPLACE VIEW` remplace les
options de la vue. Toute vue créée ou recréée dans `analytics` doit l'être avec
`WITH (security_barrier = true)` ; le test des droits du rôle le vérifie.
"""

from __future__ import annotations

from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def _set_barrier(value: str) -> None:
    op.execute(
        f"""
        DO $$
        DECLARE
            vue text;
        BEGIN
            FOR vue IN SELECT viewname FROM pg_views WHERE schemaname = 'analytics' LOOP
                EXECUTE format('ALTER VIEW analytics.%I {value}', vue);
            END LOOP;
        END
        $$
        """
    )


def upgrade() -> None:
    _set_barrier("SET (security_barrier = true)")


def downgrade() -> None:
    _set_barrier("RESET (security_barrier)")
