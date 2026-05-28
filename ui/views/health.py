"""Vues System Health et Machine Details body : jauges CPU/RAM/Disk + historique."""
from __future__ import annotations

from typing import Dict, List, Optional

import plotly.graph_objects as go
from dash import dcc, html

from data import cpu_history_df, ram_history_df
from ui.components import (
    CARD_STYLE,
    H4_STYLE,
    create_chart_layout,
    empty_state,
    make_gauge,
)
from ui.helpers import (
    cpu_freq_str,
    no_server_msg,
    picker_wrap,
    processor_name_str,
    ram_usage_str,
)
from ui.theme import COLORS


# ---------------------------------------------------------------------------
# Sous-fonctions
# ---------------------------------------------------------------------------

def _info_card(label: str, value, font_size: str = "1.15em") -> html.Div:
    """Petite carte affichant un label et une valeur."""
    return html.Div(
        style=CARD_STYLE,
        children=[
            html.P(label, style={
                "color": COLORS["text_dim"], "fontSize": "0.72em",
                "margin": "0 0 8px 0", "fontWeight": "600",
                "letterSpacing": "1px", "textTransform": "uppercase",
            }),
            html.P(str(value), style={
                "color": COLORS["text_strong"],
                "fontSize": font_size, "fontWeight": "600", "margin": "0",
            }),
        ]
    )


def _history_card(title: str, df, ycol: str, color: str, y_label: str) -> html.Div:
    """Carte graphique d'historique (ligne) avec fallback état vide."""
    if df.empty:
        body = empty_state(
            "No history data yet",
            "Wait a few moments after the server starts.",
            icon="〰",
        )
    else:
        body = dcc.Graph(
            figure=go.Figure(
                data=[go.Scatter(
                    x=df["timestamp"], y=df[ycol], mode="lines",
                    line=dict(color=color, width=2, shape="spline", smoothing=0.6),
                    fill="tozeroy",
                    fillcolor=(COLORS["glow_primary"] if color == COLORS["primary"]
                               else COLORS["glow_cyan"]),
                )],
                layout=create_chart_layout(title_x="Time", title_y=y_label, height=250),
            ),
            config={"displayModeBar": False, "responsive": True},
            style={"height": "300px"},
        )
    return html.Div(style=CARD_STYLE, children=[html.H4(title, style=H4_STYLE), body])


# ---------------------------------------------------------------------------
# Corps réutilisable (appelé aussi depuis machine_details.py)
# ---------------------------------------------------------------------------

def render_system_health_body(snap: Dict) -> html.Div:
    """
    Rendu interne : specs, jauges CPU/RAM/Disk.
    Appelé par render_system_health() et render_machine_details().
    """
    metrics = snap["metrics"]
    system = metrics["system"]
    cpu = metrics["cpu"]
    ram = metrics["ram"]
    disk = metrics["disk"]
    cpu_specs = cpu.get("specs", {})
    ram_specs = ram.get("specs", {})

    specs_row = html.Div(
        style={"display": "grid", "gridTemplateColumns": "repeat(5, 1fr)",
               "gap": "16px", "marginBottom": "16px"},
        children=[
            _info_card("Hostname", system.get("hostname", "—"), "1.05em"),
            _info_card("IP", system.get("ip", "—"), "1.05em"),
            _info_card("Processor", processor_name_str(cpu_specs), "1.05em"),
            _info_card("CPU frequency", cpu_freq_str(cpu_specs), "1.05em"),
            _info_card(
                "Cores / RAM",
                (f"{cpu_specs.get('cores', 0)} / "
                 f"{ram_specs.get('total', 0):.1f} GB"
                 if ram_specs.get("total") is not None else "—"),
                "1.05em",
            ),
        ]
    )

    gauges_row = html.Div(
        style={"display": "grid", "gridTemplateColumns": "repeat(3, 1fr)", "gap": "16px"},
        children=[
            html.Div(style=CARD_STYLE, children=[
                html.H4("CPU", style=H4_STYLE),
                dcc.Graph(
                    figure=make_gauge(cpu.get("usage_avg") or 0, COLORS["primary"], height=180),
                    config={"displayModeBar": False},
                    style={"height": "190px"},
                ),
            ]),
            html.Div(style=CARD_STYLE, children=[
                html.H4("RAM", style=H4_STYLE),
                dcc.Graph(
                    figure=make_gauge(ram.get("usage_percent") or 0, COLORS["secondary"], height=180),
                    config={"displayModeBar": False},
                    style={"height": "190px"},
                ),
                html.P(ram_usage_str(ram, ram_specs), style={
                    "textAlign": "center", "margin": "2px 0 0 0",
                    "color": COLORS["text_dim"], "fontSize": "0.8em", "fontWeight": "600",
                }),
            ]),
            html.Div(style=CARD_STYLE, children=[
                html.H4("Disk", style=H4_STYLE),
                dcc.Graph(
                    figure=make_gauge(disk.get("percent") or 0, COLORS["warning"], height=180),
                    config={"displayModeBar": False},
                    style={"height": "190px"},
                ),
            ]),
        ]
    )

    return html.Div([specs_row, gauges_row])


# ---------------------------------------------------------------------------
# Vue complète System Health (avec picker serveur)
# ---------------------------------------------------------------------------

def render_system_health(
    snapshots: Dict[str, Dict],
    selected_id: Optional[str],
    servers: List[Dict],
) -> html.Div:
    """Section 'System Health' complète : specs + jauges + historiques CPU/RAM."""
    err = no_server_msg(snapshots, selected_id)
    if err is not None:
        return picker_wrap(servers, selected_id, err)

    snap = snapshots[selected_id]
    metrics = snap["metrics"]
    cpu = metrics["cpu"]
    ram = metrics["ram"]
    disk = metrics["disk"]
    cpu_specs = cpu.get("specs", {})
    ram_specs = ram.get("specs", {})
    system = metrics["system"]

    # Ligne d'info (4 colonnes)
    header_row = html.Div(
        style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)",
               "gap": "16px", "marginBottom": "20px"},
        children=[
            _info_card("Hostname", system.get("hostname", "—")),
            _info_card("IP", system.get("ip", "—")),
            # On se base sur `snap["status"]` (calculé par polling.py via
            # GET /health du serveur) plutôt que `system["health"]` qui est
            # peu fiable (l'agent renvoie False quand `ping` n'est pas
            # installé dans le container — cf. python:3.13-slim).
            _info_card("Status", "Healthy" if snap.get("status") == "up" else "Unreachable"),
            _info_card("Nickname", system.get("nickname", "—")),
        ]
    )

    specs_row = html.Div(
        style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)",
               "gap": "16px", "marginBottom": "20px"},
        children=[
            _info_card("Processor", processor_name_str(cpu_specs)),
            _info_card("CPU cores", cpu_specs.get("cores", cpu.get("cores", 0))),
            _info_card("CPU frequency", cpu_freq_str(cpu_specs)),
            _info_card(
                "RAM total",
                f"{ram_specs.get('total', ram.get('total_gb', 0)):.1f} GB"
                if ram_specs.get("total") is not None else "—",
            ),
        ]
    )

    gauges_row = html.Div(
        style={"display": "grid", "gridTemplateColumns": "repeat(3, 1fr)",
               "gap": "16px", "marginBottom": "20px"},
        children=[
            html.Div(style=CARD_STYLE, children=[
                html.H4("CPU usage", style=H4_STYLE),
                dcc.Graph(
                    figure=make_gauge(cpu.get("usage_avg") or 0, COLORS["primary"]),
                    config={"displayModeBar": False},
                    style={"height": "200px"},
                ),
            ]),
            html.Div(style=CARD_STYLE, children=[
                html.H4("RAM usage", style=H4_STYLE),
                dcc.Graph(
                    figure=make_gauge(ram.get("usage_percent") or 0, COLORS["secondary"]),
                    config={"displayModeBar": False},
                    style={"height": "200px"},
                ),
                html.P(ram_usage_str(ram, ram_specs), style={
                    "textAlign": "center", "margin": "4px 0 0 0",
                    "color": COLORS["text_dim"], "fontSize": "0.82em", "fontWeight": "600",
                }),
            ]),
            html.Div(style=CARD_STYLE, children=[
                html.H4("Disk usage", style=H4_STYLE),
                dcc.Graph(
                    figure=make_gauge(disk.get("percent") or 0, COLORS["warning"]),
                    config={"displayModeBar": False},
                    style={"height": "200px"},
                ),
            ]),
        ]
    )

    cpu_df = cpu_history_df(metrics.get("history", {}).get("cpu", []))
    ram_df = ram_history_df(metrics.get("history", {}).get("ram", []))

    history_row = html.Div(
        style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px"},
        children=[
            _history_card("CPU history (1h)", cpu_df, "cpu_usage", COLORS["primary"], "CPU (%)"),
            _history_card("RAM history (1h)", ram_df, "memory_usage", COLORS["secondary"], "RAM (%)"),
        ]
    )

    return picker_wrap(
        servers, selected_id,
        html.Div([header_row, specs_row, gauges_row, history_row]),
    )
