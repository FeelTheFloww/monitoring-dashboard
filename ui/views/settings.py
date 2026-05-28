"""Vue Settings : ajout/suppression de serveurs, taux de rafraîchissement, déploiement SSH."""
from __future__ import annotations

from typing import Dict, List

from dash import dcc, html

from ui.components import CARD_STYLE, empty_state
from ui.theme import COLORS


def render_settings(servers: List[Dict], refresh_rate_ms: int) -> html.Div:
    """Section 'Settings' : formulaire d'ajout (URL + SSH) + liste des serveurs + refresh rate."""

    rate_options = [
        {"label": "1 s", "value": 1000},
        {"label": "2 s", "value": 2000},
        {"label": "5 s", "value": 5000},
        {"label": "10 s", "value": 10000},
        {"label": "30 s", "value": 30000},
        {"label": "1 min", "value": 60000},
    ]

    _lbl = {
        "fontWeight": "600", "marginBottom": "6px", "color": COLORS["text_dim"],
        "fontSize": "0.78em", "letterSpacing": "0.4px",
        "textTransform": "uppercase", "display": "block",
    }
    _inp = {
        "width": "100%", "padding": "10px 12px", "borderRadius": "8px",
        "border": f"1px solid {COLORS['border']}", "backgroundColor": COLORS["card_bg"],
        "color": COLORS["text_dark"], "marginBottom": "12px", "outline": "none",
        "fontSize": "0.9em", "boxSizing": "border-box",
    }

    # ---- Formulaire d'ajout ----
    add_form = html.Div(style=CARD_STYLE, children=[
        html.H3("Add new server", style={
            "marginBottom": "18px", "color": COLORS["text_strong"],
            "fontSize": "1.15em", "fontWeight": "600",
        }),

        html.Label("Nickname", style=_lbl),
        dcc.Input(id="add-server-nickname", type="text",
                  placeholder="e.g., Lancelot", style=_inp),

        html.Label("Base URL", style=_lbl),
        dcc.Input(id="add-server-url", type="text",
                  placeholder="http://hostname.example.com:8080",
                  style={**_inp, "fontFamily": "ui-monospace, monospace"}),

        html.Button("Add server", id="add-server-btn", n_clicks=0, style={
            "width": "100%", "padding": "12px",
            "background": f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['accent']} 100%)",
            "color": "white", "border": "none", "borderRadius": "8px",
            "cursor": "pointer", "fontWeight": "600",
            "fontSize": "0.9em", "marginBottom": "20px",
        }),

        html.Hr(style={
            "border": "none", "borderTop": f"1px solid {COLORS['border_soft']}",
            "margin": "4px 0 20px",
        }),

        # ---- Déploiement SSH ----
        html.H4("Deploy & Add via SSH", style={
            "marginBottom": "14px", "color": COLORS["text_strong"],
            "fontSize": "0.95em", "fontWeight": "600",
        }),
        html.P(
            "Automatically installs the monitoring agent on the remote server.",
            style={"color": COLORS["text_dim"], "fontSize": "0.82em", "marginBottom": "14px"},
        ),

        html.Div(
            style={"display": "grid", "gridTemplateColumns": "3fr 1fr", "gap": "10px"},
            children=[
                html.Div([html.Label("SSH Host", style=_lbl),
                          dcc.Input(id="ssh-host", type="text",
                                    placeholder="hostname.example.com", style=_inp)]),
                html.Div([html.Label("SSH Port", style=_lbl),
                          dcc.Input(id="ssh-port", type="number", value=22, style=_inp)]),
            ]
        ),

        html.Div(
            style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "10px"},
            children=[
                html.Div([html.Label("Username", style=_lbl),
                          dcc.Input(id="ssh-user", type="text", placeholder="root", style=_inp)]),
                html.Div([html.Label("Password", style=_lbl),
                          dcc.Input(id="ssh-password", type="password",
                                    placeholder="••••••", style=_inp)]),
            ]
        ),

        html.Div(
            style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "10px"},
            children=[
                html.Div([html.Label("Agent Port", style=_lbl),
                          dcc.Input(id="ssh-agent-port", type="number", value=8080, style=_inp)]),
                html.Div([html.Label("Log Path (optionnel)", style=_lbl),
                          dcc.Input(id="ssh-log-path", type="text",
                                    placeholder="/var/log/apache2/other_vhosts_access.log",
                                    style={**_inp, "fontFamily": "ui-monospace, monospace"})]),
            ]
        ),

        html.Button("Deploy & Add", id="deploy-server-btn", n_clicks=0, style={
            "width": "100%", "padding": "12px",
            "background": f"linear-gradient(135deg, {COLORS['success']} 0%, #16a34a 100%)",
            "color": "white", "border": "none", "borderRadius": "8px",
            "cursor": "pointer", "fontWeight": "600", "fontSize": "0.9em",
        }),

        html.Div(id="add-server-feedback",
                 style={"marginTop": "10px", "fontSize": "0.85em", "minHeight": "1.2em"}),
    ])

    # ---- Taux de rafraîchissement ----
    refresh_card = html.Div(style=CARD_STYLE, children=[
        html.H3("Refresh rate", style={
            "marginBottom": "12px", "color": COLORS["text_strong"],
            "fontSize": "1.15em", "fontWeight": "600",
        }),
        html.P("How often the dashboard polls servers.",
               style={"color": COLORS["text_dim"], "fontSize": "0.85em", "marginBottom": "12px"}),
        dcc.RadioItems(
            id="refresh-rate-radio",
            options=rate_options,
            value=refresh_rate_ms,
            inline=True,
            inputStyle={"marginRight": "6px", "marginLeft": "10px"},
            labelStyle={
                "display": "inline-block", "marginRight": "8px",
                "padding": "4px 10px", "borderRadius": "999px",
                "fontSize": "0.85em", "color": COLORS["text_dark"],
            },
        ),
    ])

    # ---- Liste des serveurs ----
    if not servers:
        servers_list = empty_state(
            "No servers configured",
            "Use the form on the left to add one.",
            icon="◌",
        )
    else:
        rows = []
        for s in servers:
            rows.append(html.Div(
                style={
                    "display": "flex", "justifyContent": "space-between",
                    "alignItems": "center", "padding": "12px 0",
                    "borderBottom": f"1px solid {COLORS['border_soft']}",
                },
                children=[
                    html.Div([
                        html.Div(s.get("nickname", s.get("id")), style={
                            "color": COLORS["text_strong"], "fontWeight": "600", "fontSize": "0.95em",
                        }),
                        html.Div(s.get("url", ""), style={
                            "color": COLORS["text_dim"], "fontSize": "0.8em",
                            "fontFamily": "ui-monospace, monospace", "marginTop": "2px",
                        }),
                    ]),
                    html.Button(
                        "Remove",
                        id={"type": "remove-server-btn", "index": s.get("id")},
                        n_clicks=0,
                        style={
                            "padding": "6px 14px",
                            "backgroundColor": "transparent",
                            "color": COLORS["danger"],
                            "border": f"1px solid {COLORS['danger']}",
                            "borderRadius": "6px", "cursor": "pointer",
                            "fontSize": "0.82em", "fontWeight": "600",
                        }
                    ),
                ]
            ))
        servers_list = html.Div(style=CARD_STYLE, children=[
            html.H3(f"Servers ({len(servers)})", style={
                "marginBottom": "12px", "color": COLORS["text_strong"],
                "fontSize": "1.15em", "fontWeight": "600",
            }),
            html.Div(rows),
        ])

    return html.Div([
        refresh_card,
        html.Div(style={"height": "20px"}),
        html.Div(
            style={"display": "grid", "gridTemplateColumns": "1fr 1.4fr", "gap": "20px"},
            children=[add_form, servers_list],
        ),
    ])
