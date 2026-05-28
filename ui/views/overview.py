"""Vue Overview : cartes KPI globales + grille de cards serveurs."""
from __future__ import annotations

from typing import Dict

from dash import html

from ui.components import empty_state, kpi_card
from ui.helpers import status_pill
from ui.theme import COLORS


def _server_card(snap: Dict) -> html.Div:
    """Carte résumé cliquable pour un serveur (utilisée dans la grille Overview)."""
    server = snap.get("server", {})
    server_id = server.get("id", "")
    nickname = server.get("nickname") or server_id
    metrics = snap.get("metrics", {})
    system = metrics.get("system", {})
    cpu_avg = (metrics.get("cpu") or {}).get("usage_avg")
    ram_avg = (metrics.get("ram") or {}).get("usage_percent")
    status = snap.get("status", "down")
    pill = status_pill(status)
    hostname = system.get("hostname") or "—"
    ip = system.get("ip") or "—"

    def metric_row(label: str, value, unit: str = "%") -> html.Div:
        if value is None:
            value_str, color = "—", COLORS["text_muted"]
        else:
            value_str = f"{value:.1f}{unit}"
            if value > 90:
                color = COLORS["danger"]
            elif value > 70:
                color = COLORS["warning"]
            else:
                color = COLORS["text_strong"]
        return html.Div(
            style={
                "display": "flex", "justifyContent": "space-between",
                "alignItems": "center", "padding": "6px 0",
                "borderBottom": f"1px solid {COLORS['border_soft']}",
            },
            children=[
                html.Span(label, style={
                    "color": COLORS["text_dim"], "fontSize": "0.78em", "fontWeight": "500",
                }),
                html.Span(value_str, style={
                    "color": color, "fontSize": "0.95em", "fontWeight": "700",
                }),
            ]
        )

    return html.Div(
        id={"type": "server-card", "index": server_id},
        n_clicks=0,
        className="machine-card",
        style={
            "position": "relative", "backgroundColor": COLORS["card_bg"],
            "padding": "18px 20px", "borderRadius": "10px",
            "border": f"1px solid {COLORS['border']}",
            "borderLeft": f"3px solid {pill['color']}",
            "boxShadow": "0 1px 2px rgba(15, 23, 42, 0.04), 0 4px 12px rgba(15, 23, 42, 0.04)",
            "cursor": "pointer", "transition": "all 0.2s ease",
        },
        children=[
            html.Div(
                style={"display": "flex", "alignItems": "center",
                       "justifyContent": "space-between", "marginBottom": "4px"},
                children=[
                    html.H4(nickname, style={
                        "margin": "0", "color": COLORS["text_strong"],
                        "fontSize": "1em", "fontWeight": "600",
                    }),
                    html.Span(pill["label"], style={
                        "fontSize": "0.65em", "fontWeight": "700",
                        "padding": "3px 9px", "borderRadius": "999px",
                        "backgroundColor": pill["bg"], "color": pill["color"],
                        "letterSpacing": "1px",
                    }),
                ]
            ),
            html.P(hostname, style={
                "margin": "0", "fontSize": "0.78em",
                "color": COLORS["text_dim"], "fontFamily": "ui-monospace, monospace",
            }),
            html.P(ip, style={
                "margin": "0 0 12px 0", "fontSize": "0.72em",
                "color": COLORS["text_muted"], "fontFamily": "ui-monospace, monospace",
            }),
            metric_row("CPU avg", cpu_avg),
            metric_row("RAM", ram_avg),
        ]
    )


def render_overview(snapshots: Dict[str, Dict], summary: Dict) -> html.Div:
    """Vue principale : KPIs globaux + grille de cards serveurs."""
    servers = list(snapshots.values()) if snapshots else []

    kpis = html.Div(
        style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)",
               "gap": "16px", "marginBottom": "24px"},
        children=[
            kpi_card("Total servers", summary.get("total", 0),
                     COLORS["text_strong"], COLORS["secondary"],
                     "monitored", COLORS["secondary_soft"]),
            kpi_card("Online", summary.get("up", 0),
                     COLORS["success"], COLORS["success"],
                     "healthy" if summary.get("up", 0) else "—",
                     COLORS["success_soft"]),
            kpi_card("Warnings", summary.get("warning", 0),
                     COLORS["warning"], COLORS["warning"],
                     "load", COLORS["warning_soft"]),
            kpi_card("Critical", summary.get("critical", 0),
                     COLORS["danger"], COLORS["danger"],
                     "alert", COLORS["danger_soft"]),
        ]
    )

    if not servers:
        grid = empty_state(
            "No servers monitored yet",
            "Add a server in the Settings section to start.",
            icon="◌",
        )
    else:
        grid = html.Div(
            style={"display": "grid",
                   "gridTemplateColumns": "repeat(auto-fill, minmax(280px, 1fr))",
                   "gap": "16px"},
            children=[_server_card(s) for s in servers]
        )

    return html.Div([
        kpis,
        html.Div(
            style={"display": "flex", "alignItems": "center",
                   "justifyContent": "space-between", "margin": "8px 0 14px 0"},
            children=[
                html.H3("Servers", style={
                    "margin": "0", "color": COLORS["text_strong"],
                    "fontSize": "1.15em", "fontWeight": "600",
                }),
                html.P(f"{len(servers)} server(s) — click a card for details",
                       style={"margin": "0", "color": COLORS["text_dim"], "fontSize": "0.85em"}),
            ]
        ),
        grid,
    ])
