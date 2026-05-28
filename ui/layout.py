"""Construction du layout Dash principal (app.layout)."""
from __future__ import annotations

from dash import dcc, html

from ui.sidebar import build_sidebar
from ui.theme import CARD_STYLE, COLORS


def build_layout(
    initial_servers: list,
    initial_snapshots: dict,
    initial_summary: dict,
    initial_selected: str | None,
    default_refresh_ms: int,
) -> html.Div:
    """
    Retourne le composant racine du layout Dash.

    Parameters
    ----------
    initial_servers:    liste de serveurs chargée au démarrage
    initial_snapshots:  résultats du premier poll
    initial_summary:    résumé agrégé du premier poll
    initial_selected:   ID du serveur sélectionné par défaut
    default_refresh_ms: intervalle de rafraîchissement par défaut (ms)
    """
    return html.Div(
        style={
            "display": "flex", "minHeight": "100vh", "margin": "0", "padding": "0",
            "backgroundColor": COLORS["main_bg"],
            "fontFamily": "Inter, sans-serif", "color": COLORS["text_dark"],
        },
        children=[
            build_sidebar(),
            html.Div(
                style={
                    "marginLeft": "248px", "flex": "1", "minHeight": "100vh",
                    "overflow": "auto", "backgroundColor": COLORS["main_bg"],
                    "padding": "24px 32px 40px 32px",
                },
                children=[
                    # ---- En-tête ----
                    html.Div(
                        style={
                            "display": "flex", "alignItems": "center",
                            "justifyContent": "space-between", "gap": "24px",
                            "padding": "22px 28px", "marginBottom": "22px",
                            **CARD_STYLE,
                        },
                        children=[
                            html.Div([
                                html.H2("Server monitoring dashboard", style={
                                    "margin": "0", "fontSize": "1.35em", "fontWeight": "700",
                                    "color": COLORS["text_strong"], "letterSpacing": "-0.2px",
                                }),
                                html.P("Real-time monitoring of your infrastructure", style={
                                    "margin": "6px 0 0 0", "fontSize": "0.88em",
                                    "color": COLORS["text_dim"],
                                }),
                            ]),
                            html.Div(
                                style={"display": "flex", "alignItems": "center", "gap": "10px"},
                                children=[
                                    html.Div(
                                        id="header-live",
                                        style={
                                            "display": "flex", "alignItems": "center",
                                            "gap": "7px", "padding": "6px 12px",
                                            "backgroundColor": COLORS["success_soft"],
                                            "border": f"1px solid {COLORS['success_soft']}",
                                            "borderRadius": "999px",
                                        },
                                        children=[
                                            html.Div(className="live-dot", style={
                                                "width": "7px", "height": "7px",
                                                "borderRadius": "50%",
                                                "backgroundColor": COLORS["success"],
                                            }),
                                            html.Span("LIVE", style={
                                                "fontSize": "0.7em", "fontWeight": "700",
                                                "color": COLORS["success"], "letterSpacing": "1.2px",
                                            }),
                                        ]
                                    ),
                                    html.Div(
                                        id="header-servers-count",
                                        style={
                                            "padding": "6px 14px",
                                            "backgroundColor": COLORS["secondary_soft"],
                                            "borderRadius": "999px",
                                            "fontSize": "0.72em", "fontWeight": "700",
                                            "color": COLORS["secondary"],
                                            "letterSpacing": "1px",
                                            "textTransform": "uppercase",
                                        },
                                        children=f"{len(initial_servers)} servers",
                                    ),
                                ]
                            ),
                        ]
                    ),
                    # ---- Zone de contenu principal ----
                    html.Div(id="main-content"),
                    # ---- Stores et interval (données réactives) ----
                    dcc.Interval(id="poll-interval",
                                 interval=default_refresh_ms, n_intervals=0),
                    dcc.Store(id="snapshots-store", data=initial_snapshots),
                    dcc.Store(id="summary-store", data=initial_summary),
                    dcc.Store(id="servers-store", data=initial_servers),
                    dcc.Store(id="selected-server", data=initial_selected),
                    dcc.Store(id="current-section", data="overview"),
                    dcc.Store(id="refresh-rate-store", data=default_refresh_ms),
                ]
            ),
        ]
    )
