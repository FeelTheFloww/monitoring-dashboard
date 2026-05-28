"""Monitoring Dashboard — point d'entrée de l'application Dash.

Structure du projet :
    app.py          ← ce fichier : crée l'app, assemble layout + callbacks
    callbacks.py    ← toute la logique réactive Dash
    ui/
        theme.py        ← couleurs et styles globaux
        components.py   ← composants réutilisables (jauges, KPI cards, …)
        helpers.py      ← utilitaires partagés entre les vues
        sidebar.py      ← barre latérale de navigation
        layout.py       ← construction du html.Div racine
        views/
            __init__.py         ← dispatcher render_section()
            overview.py
            health.py
            disk.py
            network.py
            processes.py
            wordpress.py
            alerts.py
            settings.py
            machine_details.py
    data.py             ← helpers DataFrames historique
    polling.py          ← poll_all_servers, summarize
    servers_registry.py ← load/add/remove serveurs (JSON)
    ssh_deploy.py       ← déploiement SSH de l'agent
"""
from __future__ import annotations

import logging

import dash

from polling import poll_all_servers, summarize
from servers_registry import load_servers
from ui.layout import build_layout

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Instance Dash
# ---------------------------------------------------------------------------

app = dash.Dash(
    __name__,
    title="Monitoring Server — Dashboard",
    update_title=None,
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"},
        {"name": "theme-color", "content": "#F4F6FA"},
    ],
    suppress_callback_exceptions=True,
)

app.index_string = """<!DOCTYPE html>
<html lang="fr">
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
    </head>
    <body style="background:#F4F6FA; margin:0;">
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>"""

# ---------------------------------------------------------------------------
# Données initiales (chargées une seule fois au démarrage)
# ---------------------------------------------------------------------------

DEFAULT_REFRESH_MS = 5000

INITIAL_SERVERS = load_servers()
try:
    INITIAL_SNAPSHOTS = poll_all_servers(INITIAL_SERVERS)
except Exception as exc:  # pragma: no cover — filet de sécurité
    logger.warning("Poll initial échoué: %s", exc)
    INITIAL_SNAPSHOTS = {}

INITIAL_SUMMARY = summarize(INITIAL_SNAPSHOTS)
INITIAL_SELECTED = INITIAL_SERVERS[0]["id"] if INITIAL_SERVERS else None

# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

app.layout = build_layout(
    initial_servers=INITIAL_SERVERS,
    initial_snapshots=INITIAL_SNAPSHOTS,
    initial_summary=INITIAL_SUMMARY,
    initial_selected=INITIAL_SELECTED,
    default_refresh_ms=DEFAULT_REFRESH_MS,
)

# ---------------------------------------------------------------------------
# Callbacks — importé pour ses effets de bord (enregistrement des @callback)
# ---------------------------------------------------------------------------

import callbacks  # noqa: E402, F401

# ---------------------------------------------------------------------------
# Point d'entrée
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 50)
    print(f"Monitoring dashboard starting — {len(INITIAL_SERVERS)} server(s) configured")
    for s in INITIAL_SERVERS:
        print(f"  • {s.get('nickname'):20} {s.get('url')}")
    print("=" * 50)
    app.run(debug=True, host="0.0.0.0", port=8050)
