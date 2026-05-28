"""Monitoring Dashboard — application Dash multi-serveurs."""
from __future__ import annotations

import logging
from typing import Dict, List, Optional

import dash
import plotly.graph_objects as go
from dash import ALL, Input, Output, State, callback, ctx, dcc, html, no_update

from data import cpu_history_df, ram_history_df
from polling import poll_all_servers, summarize
from servers_registry import add_server, load_servers, remove_server

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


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
<html lang=\"fr\">
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
    </head>
    <body style=\"background:#F4F6FA; margin:0;\">
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>"""


COLORS = {
    "sidebar_bg": "#0B1929",
    "sidebar_alt": "#102236",
    "main_bg": "#F4F6FA",
    "card_bg": "#ffffff",
    "card_hover": "#fafbfd",
    "elevated": "#ffffff",
    "border": "#E5E9F0",
    "border_soft": "#EEF1F6",
    "divider": "#F0F2F6",
    "text_light": "#ffffff",
    "text_dim": "#8A94A6",
    "text_muted": "#A8B0BD",
    "text_dark": "#1F2937",
    "text_strong": "#0F172A",
    "primary": "#E91E63",
    "primary_soft": "#FCE4EC",
    "secondary": "#2196F3",
    "secondary_soft": "#E3F2FD",
    "accent": "#7C4DFF",
    "success": "#22C55E",
    "success_soft": "#E6F8EE",
    "warning": "#F59E0B",
    "warning_soft": "#FEF4E1",
    "danger": "#EF4444",
    "danger_soft": "#FDECEC",
    "info": "#0EA5E9",
    "chart_grid": "rgba(160, 174, 192, 0.18)",
    "chart_axis": "#CBD5E1",
    "glow_primary": "rgba(233, 30, 99, 0.08)",
    "glow_cyan": "rgba(33, 150, 243, 0.08)",
    "glow_warn": "rgba(245, 158, 11, 0.10)",
    "glow_danger": "rgba(239, 68, 68, 0.10)",
    "glow_success": "rgba(34, 197, 94, 0.10)",
}

CARD_STYLE = {
    "backgroundColor": COLORS["card_bg"],
    "padding": "20px",
    "borderRadius": "10px",
    "border": f"1px solid {COLORS['border']}",
    "boxShadow": "0 1px 2px rgba(15, 23, 42, 0.04), 0 4px 12px rgba(15, 23, 42, 0.04)",
}

H4_STYLE = {
    "margin": "0 0 14px 0",
    "color": COLORS["text_strong"],
    "fontSize": "0.95em",
    "fontWeight": "600",
    "letterSpacing": "0.1px",
}


def create_chart_layout(title_x="Time", title_y="Value", height=300, show_grid=True):
    return go.Layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        margin=dict(l=60, r=20, t=20, b=40),
        xaxis=dict(
            showgrid=show_grid, gridcolor=COLORS["chart_grid"], zeroline=False,
            title=dict(text=title_x, font=dict(size=11, color=COLORS["text_dim"])),
            tickformat="%H:%M",
            linecolor=COLORS["chart_axis"], tickcolor=COLORS["chart_axis"],
            tickfont=dict(color=COLORS["text_dim"], size=10), showline=True,
        ),
        yaxis=dict(
            showgrid=show_grid, gridcolor=COLORS["chart_grid"], zeroline=False,
            title=dict(text=title_y, font=dict(size=11, color=COLORS["text_dim"])),
            linecolor=COLORS["chart_axis"], tickcolor=COLORS["chart_axis"],
            tickfont=dict(color=COLORS["text_dim"], size=10), showline=True,
        ),
        font=dict(color=COLORS["text_dark"], size=11, family="Inter, sans-serif"),
        hoverlabel=dict(bgcolor=COLORS["card_bg"], bordercolor=COLORS["border"],
                        font=dict(color=COLORS["text_dark"], size=12)),
        height=height, showlegend=False,
    )


def gauge_layout(height=200):
    return go.Layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=COLORS["text_dark"], size=13, family="Inter, sans-serif"),
        height=height, margin=dict(l=20, r=20, t=20, b=20),
    )


def gauge_steps():
    return [
        {"range": [0, 50], "color": COLORS["glow_success"]},
        {"range": [50, 80], "color": COLORS["glow_warn"]},
        {"range": [80, 100], "color": COLORS["glow_danger"]},
    ]


def make_gauge(value, bar_color, label="%", height=180):
    return go.Figure(
        data=[go.Indicator(
            mode="gauge+number",
            value=value if value is not None else 0,
            number={"suffix": label, "font": {"size": 24}},
            domain={"x": [0, 1], "y": [0, 1]},
            gauge={
                "axis": {"range": [0, 100],
                         "tickcolor": COLORS["text_dim"],
                         "tickfont": {"color": COLORS["text_dim"], "size": 10}},
                "bar": {"color": bar_color, "thickness": 0.25},
                "bgcolor": COLORS["border_soft"],
                "borderwidth": 0,
                "steps": gauge_steps(),
                "threshold": {"line": {"color": COLORS["danger"], "width": 3},
                              "thickness": 0.85, "value": 90},
            },
        )],
        layout=gauge_layout(height=height),
    )


def kpi_card(label, value, value_color=None, accent_color=None, badge=None, badge_bg=None):
    value_color = value_color or COLORS["text_strong"]
    accent_color = accent_color or COLORS["secondary"]
    return html.Div(
        className="kpi-card",
        style={
            "position": "relative",
            "backgroundColor": COLORS["card_bg"],
            "padding": "20px 22px 20px 24px",
            "borderRadius": "10px",
            "border": f"1px solid {COLORS['border']}",
            "boxShadow": "0 1px 2px rgba(15, 23, 42, 0.04), 0 4px 12px rgba(15, 23, 42, 0.04)",
            "overflow": "hidden",
            "transition": "transform 0.2s ease, box-shadow 0.2s ease",
        },
        children=[
            html.Div(style={"position": "absolute", "left": 0, "top": 0, "bottom": 0,
                            "width": "3px", "backgroundColor": accent_color}),
            html.Div(
                style={"display": "flex", "justifyContent": "space-between", "alignItems": "flex-start"},
                children=[
                    html.P(label, style={"color": COLORS["text_dim"], "fontSize": "0.72em",
                                          "margin": "0", "fontWeight": "600",
                                          "letterSpacing": "1px", "textTransform": "uppercase"}),
                    (html.Span(badge, style={"fontSize": "0.7em", "color": accent_color,
                                              "backgroundColor": badge_bg or COLORS["main_bg"],
                                              "padding": "3px 9px", "borderRadius": "999px",
                                              "fontWeight": "600"})
                     if badge else html.Span()),
                ]
            ),
            html.P(str(value), style={"color": value_color, "fontSize": "2em",
                                       "fontWeight": "700", "margin": "8px 0 0 0",
                                       "letterSpacing": "-0.5px", "lineHeight": "1.1"}),
        ]
    )


def alert_card(title, subtitle, time_str, severity="info"):
    sev_map = {
        "warning": (COLORS["warning"], COLORS["warning_soft"], "WARNING"),
        "critical": (COLORS["danger"], COLORS["danger_soft"], "CRITICAL"),
        "info": (COLORS["info"], COLORS["secondary_soft"], "INFO"),
    }
    color, soft_bg, label = sev_map.get(severity, sev_map["info"])
    return html.Div(
        className="alert-card",
        style={
            "position": "relative", "backgroundColor": COLORS["card_bg"],
            "padding": "16px 20px 16px 22px", "borderRadius": "10px",
            "border": f"1px solid {COLORS['border']}",
            "borderLeft": f"3px solid {color}",
            "boxShadow": "0 1px 2px rgba(15, 23, 42, 0.04), 0 4px 12px rgba(15, 23, 42, 0.04)",
            "transition": "transform 0.2s ease, box-shadow 0.2s ease",
        },
        children=[
            html.Div(
                style={"display": "flex", "justifyContent": "space-between",
                       "alignItems": "center", "gap": "16px"},
                children=[
                    html.Div([
                        html.P(title, style={"margin": "0", "fontWeight": "600",
                                              "fontSize": "0.95em", "color": COLORS["text_strong"]}),
                        html.P(subtitle, style={"margin": "4px 0 0 0", "fontSize": "0.85em",
                                                "color": COLORS["text_dim"]}),
                    ], style={"flex": "1"}),
                    html.Div(
                        style={"display": "flex", "alignItems": "center", "gap": "12px"},
                        children=[
                            html.Span(time_str, style={"fontSize": "0.78em",
                                                        "color": COLORS["text_muted"],
                                                        "fontFamily": "ui-monospace, monospace"}),
                            html.Span(label, style={"backgroundColor": soft_bg, "color": color,
                                                     "padding": "4px 10px", "borderRadius": "999px",
                                                     "fontSize": "0.68em", "fontWeight": "700",
                                                     "letterSpacing": "1px"}),
                        ]
                    ),
                ]
            ),
        ]
    )


def empty_state(title, subtitle=None, icon="◌"):
    return html.Div(
        style={
            "textAlign": "center", "padding": "60px 40px",
            "backgroundColor": COLORS["card_bg"],
            "border": f"1px dashed {COLORS['border']}", "borderRadius": "10px",
            "color": COLORS["text_dim"],
        },
        children=[
            html.Div(icon, style={"fontSize": "2em", "color": COLORS["text_muted"],
                                   "marginBottom": "12px"}),
            html.Div(title, style={"fontSize": "1em", "fontWeight": "600",
                                    "color": COLORS["text_dark"]}),
            html.Div(subtitle or "", style={"fontSize": "0.85em", "marginTop": "4px"})
            if subtitle else None,
        ]
    )


SIDEBAR_GROUPS = [
    ("Global", [
        ("section-overview", "Overview", "▦"),
        ("section-alerts", "Alerts", "!"),
        ("section-errors", "Error Management", "×"),
    ]),
    ("Per server", [
        ("section-details", "Machine Details", "⌖"),
        ("section-health", "System Health", "◉"),
        ("section-disk", "Disk Usage", "◐"),
        ("section-network", "Network", "⇅"),
        ("section-processes", "Top Processes", "≡"),
        ("section-wordpress", "Wordpress", "Ⓦ"),
    ]),
    ("Config", [
        ("section-settings", "Settings", "⚙"),
    ]),
]
ALL_SECTION_IDS = [item[0] for _, items in SIDEBAR_GROUPS for item in items]


def sidebar_item(item_id, label, icon):
    return html.Div(
        id=item_id, n_clicks=0, className="sidebar-item",
        children=[
            html.Span(icon, style={"display": "inline-block", "width": "22px",
                                    "textAlign": "center", "marginRight": "12px",
                                    "fontSize": "1em",
                                    "color": "rgba(255, 255, 255, 0.55)",
                                    "transition": "color 0.2s ease"}),
            html.Span(label, style={"fontSize": "0.92em", "letterSpacing": "0.2px"}),
        ],
        style={"display": "flex", "alignItems": "center",
               "padding": "10px 14px 10px 11px",
               "color": "rgba(255, 255, 255, 0.65)",
               "cursor": "pointer", "borderRadius": "8px",
               "marginBottom": "3px", "fontWeight": "500",
               "transition": "all 0.2s ease",
               "borderLeft": "3px solid transparent"},
    )


def build_sidebar():
    sections = []
    for group_title, items in SIDEBAR_GROUPS:
        sections.append(html.P(
            group_title,
            style={"color": "rgba(255, 255, 255, 0.40)", "fontSize": "0.66em",
                   "padding": "0 14px", "margin": "16px 0 8px 0",
                   "fontWeight": "600", "textTransform": "uppercase",
                   "letterSpacing": "1.5px"}
        ))
        for item_id, label, icon in items:
            sections.append(sidebar_item(item_id, label, icon))

    return html.Div(
        style={"position": "fixed", "left": 0, "top": 0, "width": "248px",
               "height": "100vh", "backgroundColor": COLORS["sidebar_bg"],
               "borderRight": f"1px solid {COLORS['border']}",
               "overflowY": "auto", "overflowX": "hidden", "zIndex": 1000,
               "display": "flex", "flexDirection": "column"},
        children=[
            # Brand
            html.Div(
                style={"padding": "26px 22px 22px 22px",
                       "borderBottom": f"2px solid {COLORS['primary']}",
                       "textAlign": "center"},
                children=[
                    html.H3("MONITORING SERVER",
                            style={"color": COLORS["text_light"], "margin": "0",
                                   "fontSize": "1.05em", "fontWeight": "700",
                                   "letterSpacing": "2.5px"}),
                    html.Div("infrastructure console",
                             style={"color": "rgba(255,255,255,0.45)",
                                    "fontSize": "0.66em", "letterSpacing": "1.2px",
                                    "textTransform": "uppercase", "marginTop": "6px"}),
                ]
            ),
            # Nav
            html.Div(style={"padding": "10px 12px", "flex": "1"}, children=sections),
            # Footer compte
            html.Div(
                style={"padding": "16px 22px",
                       "borderTop": "1px solid rgba(255, 255, 255, 0.08)",
                       "display": "flex", "alignItems": "center",
                       "justifyContent": "space-between"},
                children=[
                    html.Div(
                        style={"display": "flex", "alignItems": "center", "gap": "10px"},
                        children=[
                            html.Div("F",
                                     style={"width": "32px", "height": "32px",
                                            "borderRadius": "50%",
                                            "background": f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['accent']} 100%)",
                                            "color": COLORS["text_light"],
                                            "display": "flex", "alignItems": "center",
                                            "justifyContent": "center",
                                            "fontSize": "0.85em", "fontWeight": "700",
                                            "boxShadow": "0 2px 6px rgba(233, 30, 99, 0.35)"}),
                            html.Div([
                                html.Div("Florian",
                                         style={"color": COLORS["text_light"],
                                                "fontSize": "0.82em", "fontWeight": "600"}),
                                html.Div("Admin",
                                         style={"color": "rgba(255,255,255,0.45)",
                                                "fontSize": "0.68em",
                                                "letterSpacing": "0.5px"}),
                            ]),
                        ]
                    ),
                    html.Div("⎋", title="Logout",
                             style={"color": "rgba(255, 255, 255, 0.5)",
                                    "cursor": "pointer", "fontSize": "1.1em",
                                    "padding": "4px 8px", "borderRadius": "5px"}),
                ]
            ),
        ]
    )


def _status_pill(status: str):
    if status == "up":
        return {"color": COLORS["success"], "bg": COLORS["success_soft"], "label": "UP"}
    if status == "partial":
        return {"color": COLORS["warning"], "bg": COLORS["warning_soft"], "label": "PARTIAL"}
    return {"color": COLORS["danger"], "bg": COLORS["danger_soft"], "label": "DOWN"}


def _server_card(snap: Dict):
    server = snap.get("server", {})
    server_id = server.get("id", "")
    nickname = server.get("nickname") or server_id
    metrics = snap.get("metrics", {})
    system = metrics.get("system", {})
    cpu_avg = (metrics.get("cpu") or {}).get("usage_avg")
    ram_avg = (metrics.get("ram") or {}).get("usage_percent")
    status = snap.get("status", "down")
    pill = _status_pill(status)
    hostname = system.get("hostname") or "—"
    ip = system.get("ip") or "—"

    def metric_row(label, value, unit="%"):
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
            style={"display": "flex", "justifyContent": "space-between",
                   "alignItems": "center", "padding": "6px 0",
                   "borderBottom": f"1px solid {COLORS['border_soft']}"},
            children=[
                html.Span(label, style={"color": COLORS["text_dim"],
                                          "fontSize": "0.78em", "fontWeight": "500"}),
                html.Span(value_str, style={"color": color,
                                              "fontSize": "0.95em", "fontWeight": "700"}),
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
                    html.H4(nickname,
                            style={"margin": "0", "color": COLORS["text_strong"],
                                   "fontSize": "1em", "fontWeight": "600"}),
                    html.Span(pill["label"], style={
                        "fontSize": "0.65em", "fontWeight": "700",
                        "padding": "3px 9px", "borderRadius": "999px",
                        "backgroundColor": pill["bg"], "color": pill["color"],
                        "letterSpacing": "1px"}),
                ]
            ),
            html.P(f"{hostname}",
                   style={"margin": "0", "fontSize": "0.78em",
                          "color": COLORS["text_dim"],
                          "fontFamily": "ui-monospace, monospace"}),
            html.P(ip,
                   style={"margin": "0 0 12px 0", "fontSize": "0.72em",
                          "color": COLORS["text_muted"],
                          "fontFamily": "ui-monospace, monospace"}),
            metric_row("CPU avg", cpu_avg),
            metric_row("RAM", ram_avg),
        ]
    )


def render_overview(snapshots: Dict[str, Dict], summary: Dict):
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
                html.H3("Servers",
                        style={"margin": "0", "color": COLORS["text_strong"],
                               "fontSize": "1.15em", "fontWeight": "600"}),
                html.P(f"{len(servers)} server(s) — click a card for details",
                       style={"margin": "0", "color": COLORS["text_dim"],
                              "fontSize": "0.85em"}),
            ]
        ),
        grid,
    ])


def _server_picker(servers: List[Dict], selected_id: Optional[str]):
    options = [{"label": s.get("nickname") or s.get("id"),
                "value": s.get("id")} for s in servers]
    return html.Div(
        style={"display": "flex", "alignItems": "center", "gap": "12px",
               "marginBottom": "20px"},
        children=[
            html.Label("Server:",
                       style={"color": COLORS["text_dim"], "fontSize": "0.78em",
                              "fontWeight": "600", "letterSpacing": "0.6px",
                              "textTransform": "uppercase"}),
            dcc.Dropdown(
                id="server-picker",
                options=options, value=selected_id,
                clearable=False, searchable=False,
                style={"width": "260px", "fontSize": "0.9em"},
            ),
        ]
    )


def _picker_wrap(servers, selected_id, body):
    return html.Div([_server_picker(servers, selected_id), body])


def _selected_snapshot(snapshots: Dict[str, Dict], server_id: Optional[str]) -> Optional[Dict]:
    if not server_id or not snapshots:
        return None
    return snapshots.get(server_id)


def _no_server_msg(snapshots: Dict[str, Dict], server_id: Optional[str]):
    if not snapshots:
        return empty_state(
            "No servers configured",
            "Add a server in Settings to begin.", icon="◌"
        )
    if not server_id:
        return empty_state(
            "Select a server",
            "Use the dropdown above or click a card in Overview.", icon="⌖"
        )
    snap = snapshots.get(server_id)
    if not snap:
        return empty_state("Server not found",
                            "It may have been removed from Settings.", icon="?")
    if snap.get("status") == "down":
        return empty_state(
            f"Server '{snap['server'].get('nickname', server_id)}' is unreachable",
            snap.get("error") or "No response within the timeout.",
            icon="✕",
        )
    return None


def _cpu_freq_str(cpu_specs: Dict) -> str:
    freq = cpu_specs.get("frequency")
    if not freq:
        return "—"
    try:
        freq = float(freq)
    except (TypeError, ValueError):
        return "—"
    if freq >= 1000:
        return f"{freq / 1000:.2f} GHz"
    return f"{freq:.0f} MHz"


def _ram_usage_str(ram: Dict, ram_specs: Dict) -> str:
    total = ram_specs.get("total") or ram.get("total_gb")
    pct = ram.get("usage_percent")
    if total is None or pct is None:
        return "—"
    try:
        total = float(total)
        used = total * float(pct) / 100.0
    except (TypeError, ValueError):
        return "—"
    return f"{used:.1f} / {total:.1f} GB"


def render_system_health(snapshots, selected_id, servers):
    body_or_err = _no_server_msg(snapshots, selected_id)
    if body_or_err is not None:
        return _picker_wrap(servers, selected_id, body_or_err)

    snap = snapshots[selected_id]
    metrics = snap["metrics"]
    system = metrics["system"]
    cpu = metrics["cpu"]
    ram = metrics["ram"]
    disk = metrics["disk"]

    def info_card(label, value):
        return html.Div(
            style=CARD_STYLE,
            children=[
                html.P(label, style={"color": COLORS["text_dim"], "fontSize": "0.72em",
                                      "margin": "0 0 8px 0", "fontWeight": "600",
                                      "letterSpacing": "1px", "textTransform": "uppercase"}),
                html.P(str(value), style={"color": COLORS["text_strong"],
                                            "fontSize": "1.15em", "fontWeight": "600",
                                            "margin": "0"}),
            ]
        )

    cpu_specs = cpu.get("specs", {})
    ram_specs = ram.get("specs", {})

    header_row = html.Div(
        style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)",
               "gap": "16px", "marginBottom": "20px"},
        children=[
            info_card("Hostname", system.get("hostname", "—")),
            info_card("IP", system.get("ip", "—")),
            info_card("Status",
                      "Healthy" if system.get("health") else "Unreachable"),
            info_card("Nickname", system.get("nickname", "—")),
        ]
    )

    specs_row = html.Div(
        style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)",
               "gap": "16px", "marginBottom": "20px"},
        children=[
            info_card("Processor",
                      f"{cpu_specs.get('processor_name', '—')}"),
            info_card("CPU cores", cpu_specs.get("cores", cpu.get("cores", 0))),
            info_card("CPU frequency", _cpu_freq_str(cpu_specs)),
            info_card("RAM total",
                      f"{ram_specs.get('total', ram.get('total_gb', 0)):.1f} GB"
                      if ram_specs.get("total") is not None else "—"),
        ]
    )

    gauges_row = html.Div(
        style={"display": "grid", "gridTemplateColumns": "repeat(3, 1fr)",
               "gap": "16px", "marginBottom": "20px"},
        children=[
            html.Div(style=CARD_STYLE, children=[
                html.H4("CPU usage", style=H4_STYLE),
                dcc.Graph(figure=make_gauge(cpu.get("usage_avg") or 0,
                                            COLORS["primary"]),
                          config={"displayModeBar": False},
                          style={"height": "200px"}),
            ]),
            html.Div(style=CARD_STYLE, children=[
                html.H4("RAM usage", style=H4_STYLE),
                dcc.Graph(figure=make_gauge(ram.get("usage_percent") or 0,
                                            COLORS["secondary"]),
                          config={"displayModeBar": False},
                          style={"height": "200px"}),
                html.P(_ram_usage_str(ram, ram_specs),
                       style={"textAlign": "center", "margin": "4px 0 0 0",
                              "color": COLORS["text_dim"], "fontSize": "0.82em",
                              "fontWeight": "600"}),
            ]),
            html.Div(style=CARD_STYLE, children=[
                html.H4("Disk usage", style=H4_STYLE),
                dcc.Graph(figure=make_gauge(disk.get("percent") or 0,
                                            COLORS["warning"]),
                          config={"displayModeBar": False},
                          style={"height": "200px"}),
            ]),
        ]
    )

    # History charts
    cpu_df = cpu_history_df(metrics.get("history", {}).get("cpu", []))
    ram_df = ram_history_df(metrics.get("history", {}).get("ram", []))

    def history_card(title, df, ycol, color, y_label):
        if df.empty:
            body = empty_state("No history data yet",
                                "Wait a few moments after the server starts.",
                                icon="〰")
        else:
            body = dcc.Graph(
                figure=go.Figure(
                    data=[go.Scatter(x=df["timestamp"], y=df[ycol], mode="lines",
                                     line=dict(color=color, width=2,
                                               shape="spline", smoothing=0.6),
                                     fill="tozeroy",
                                     fillcolor=(COLORS["glow_primary"]
                                                if color == COLORS["primary"]
                                                else COLORS["glow_cyan"]))],
                    layout=create_chart_layout(title_x="Time", title_y=y_label,
                                                height=250),
                ),
                config={"displayModeBar": False, "responsive": True},
                style={"height": "300px"},
            )
        return html.Div(style=CARD_STYLE, children=[html.H4(title, style=H4_STYLE), body])

    history_row = html.Div(
        style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px"},
        children=[
            history_card("CPU history (1h)", cpu_df, "cpu_usage",
                          COLORS["primary"], "CPU (%)"),
            history_card("RAM history (1h)", ram_df, "memory_usage",
                          COLORS["secondary"], "RAM (%)"),
        ]
    )

    return _picker_wrap(servers, selected_id,
                        html.Div([header_row, specs_row, gauges_row, history_row]))


def render_machine_details(snapshots, selected_id, servers):
    body_or_err = _no_server_msg(snapshots, selected_id)
    if body_or_err is not None:
        return _picker_wrap(servers, selected_id, body_or_err)

    # On réutilise les pièces des autres render_* pour assembler la vue complète.
    snap = snapshots[selected_id]
    nickname = snap["server"].get("nickname") or selected_id

    title = html.Div(
        style={"display": "flex", "alignItems": "center",
               "justifyContent": "space-between", "margin": "4px 0 14px 0"},
        children=[
            html.H3(f"Machine details — {nickname}",
                    style={"margin": "0", "color": COLORS["text_strong"],
                           "fontSize": "1.15em", "fontWeight": "600"}),
            html.Span(_status_pill(snap.get("status", "down"))["label"],
                       style={"fontSize": "0.7em", "fontWeight": "700",
                              "padding": "4px 12px", "borderRadius": "999px",
                              "backgroundColor": _status_pill(snap.get("status", "down"))["bg"],
                              "color": _status_pill(snap.get("status", "down"))["color"],
                              "letterSpacing": "1px"}),
        ]
    )

    return _picker_wrap(servers, selected_id, html.Div([
        title,
        # System info + specs + gauges + history (reuse System Health body but pass through)
        html.Div(render_system_health_body(snap)),
        html.Hr(style={"margin": "24px 0", "border": "none",
                       "borderTop": f"1px solid {COLORS['border']}"}),
        # Disk
        html.H4("Disk usage", style={**H4_STYLE, "fontSize": "1em",
                                       "marginBottom": "12px"}),
        render_disk_body(snap),
        html.Hr(style={"margin": "24px 0", "border": "none",
                       "borderTop": f"1px solid {COLORS['border']}"}),
        # Network
        html.H4("Network traffic", style={**H4_STYLE, "fontSize": "1em",
                                            "marginBottom": "12px"}),
        render_network_body(snap),
        html.Hr(style={"margin": "24px 0", "border": "none",
                       "borderTop": f"1px solid {COLORS['border']}"}),
        # Top processes
        html.H4("Top processes", style={**H4_STYLE, "fontSize": "1em",
                                          "marginBottom": "12px"}),
        render_processes_body(snap),
        html.Hr(style={"margin": "24px 0", "border": "none",
                       "borderTop": f"1px solid {COLORS['border']}"}),
        # Wordpress
        html.H4("Wordpress logs", style={**H4_STYLE, "fontSize": "1em",
                                            "marginBottom": "12px"}),
        render_wordpress_body(snap),
    ]))


def render_system_health_body(snap: Dict):
    metrics = snap["metrics"]
    system = metrics["system"]
    cpu = metrics["cpu"]
    ram = metrics["ram"]
    disk = metrics["disk"]
    cpu_specs = cpu.get("specs", {})
    ram_specs = ram.get("specs", {})

    def info_card(label, value):
        return html.Div(
            style=CARD_STYLE,
            children=[
                html.P(label, style={"color": COLORS["text_dim"], "fontSize": "0.72em",
                                      "margin": "0 0 8px 0", "fontWeight": "600",
                                      "letterSpacing": "1px", "textTransform": "uppercase"}),
                html.P(str(value), style={"color": COLORS["text_strong"],
                                            "fontSize": "1.05em", "fontWeight": "600",
                                            "margin": "0"}),
            ]
        )

    return html.Div([
        html.Div(
            style={"display": "grid", "gridTemplateColumns": "repeat(5, 1fr)",
                   "gap": "16px", "marginBottom": "16px"},
            children=[
                info_card("Hostname", system.get("hostname", "—")),
                info_card("IP", system.get("ip", "—")),
                info_card("Processor", cpu_specs.get("processor_name", "—")),
                info_card("CPU frequency", _cpu_freq_str(cpu_specs)),
                info_card("Cores / RAM",
                          f"{cpu_specs.get('cores', 0)} / "
                          f"{ram_specs.get('total', 0):.1f} GB"
                          if ram_specs.get("total") is not None else "—"),
            ]
        ),
        html.Div(
            style={"display": "grid", "gridTemplateColumns": "repeat(3, 1fr)",
                   "gap": "16px"},
            children=[
                html.Div(style=CARD_STYLE, children=[
                    html.H4("CPU", style=H4_STYLE),
                    dcc.Graph(figure=make_gauge(cpu.get("usage_avg") or 0,
                                                COLORS["primary"], height=180),
                              config={"displayModeBar": False},
                              style={"height": "190px"}),
                ]),
                html.Div(style=CARD_STYLE, children=[
                    html.H4("RAM", style=H4_STYLE),
                    dcc.Graph(figure=make_gauge(ram.get("usage_percent") or 0,
                                                COLORS["secondary"], height=180),
                              config={"displayModeBar": False},
                              style={"height": "190px"}),
                    html.P(_ram_usage_str(ram, ram_specs),
                           style={"textAlign": "center", "margin": "2px 0 0 0",
                                  "color": COLORS["text_dim"], "fontSize": "0.8em",
                                  "fontWeight": "600"}),
                ]),
                html.Div(style=CARD_STYLE, children=[
                    html.H4("Disk", style=H4_STYLE),
                    dcc.Graph(figure=make_gauge(disk.get("percent") or 0,
                                                COLORS["warning"], height=180),
                              config={"displayModeBar": False},
                              style={"height": "190px"}),
                ]),
            ]
        ),
    ])


def render_disk_body(snap: Dict):
    disk = snap["metrics"].get("disk", {})
    unit = disk.get("unit", "GB")

    def info(label, value, color=None):
        return html.Div(style=CARD_STYLE, children=[
            html.P(label, style={"color": COLORS["text_dim"], "fontSize": "0.72em",
                                  "margin": "0 0 8px 0", "fontWeight": "600",
                                  "letterSpacing": "1px", "textTransform": "uppercase"}),
            html.P(value, style={"color": color or COLORS["text_strong"],
                                  "fontSize": "1.3em", "fontWeight": "700", "margin": "0"}),
        ])

    cards = html.Div(
        style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)",
               "gap": "16px", "marginBottom": "16px"},
        children=[
            info("Total", f"{disk.get('total', 0):.0f} {unit}"),
            info("Used", f"{disk.get('used', 0):.0f} {unit}", COLORS["danger"]),
            info("Free", f"{disk.get('free', 0):.0f} {unit}", COLORS["success"]),
            info("Usage", f"{disk.get('percent', 0):.1f}%"),
        ]
    )

    pie = html.Div(style=CARD_STYLE, children=[
        html.H4("Distribution", style=H4_STYLE),
        dcc.Graph(
            figure=go.Figure(
                data=[go.Pie(
                    labels=["Used", "Free"],
                    values=[disk.get("used", 0), disk.get("free", 0)],
                    hole=0.55,
                    marker=dict(colors=[COLORS["danger"], COLORS["success"]]),
                    textinfo="label+percent",
                    hovertemplate="<b>%{label}</b><br>%{value:.1f} " + unit
                                  + "<extra></extra>",
                )],
                layout=go.Layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color=COLORS["text_dark"], size=12,
                              family="Inter, sans-serif"),
                    height=320, margin=dict(l=20, r=20, t=20, b=20),
                    showlegend=False,
                )
            ),
            config={"displayModeBar": False, "responsive": True},
            style={"height": "360px"},
        ),
    ])
    return html.Div([cards, pie])


def render_disk(snapshots, selected_id, servers):
    body_or_err = _no_server_msg(snapshots, selected_id)
    if body_or_err is not None:
        return _picker_wrap(servers, selected_id, body_or_err)
    return _picker_wrap(servers, selected_id,
                        render_disk_body(snapshots[selected_id]))


def render_network_body(snap: Dict):
    net = snap["metrics"].get("network", {})
    bytes_unit = net.get("bytes_unit", "GB")
    pkts_unit = net.get("packets_unit", "millions")

    def info(label, value, color):
        return html.Div(style=CARD_STYLE, children=[
            html.P(label, style={"color": COLORS["text_dim"], "fontSize": "0.72em",
                                  "margin": "0 0 8px 0", "fontWeight": "600",
                                  "letterSpacing": "1px", "textTransform": "uppercase"}),
            html.P(value, style={"color": color, "fontSize": "1.2em",
                                  "fontWeight": "700", "margin": "0"}),
        ])

    cards = html.Div(
        style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)",
               "gap": "16px", "marginBottom": "16px"},
        children=[
            info("Bytes sent", f"{net.get('bytes_sent', 0)} {bytes_unit}",
                 COLORS["primary"]),
            info("Bytes received", f"{net.get('bytes_recv', 0)} {bytes_unit}",
                 COLORS["secondary"]),
            info("Packets sent", f"{net.get('packets_sent', 0)} {pkts_unit}",
                 COLORS["warning"]),
            info("Packets received", f"{net.get('packets_recv', 0)} {pkts_unit}",
                 COLORS["info"]),
        ]
    )

    bars = html.Div(
        style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px"},
        children=[
            html.Div(style=CARD_STYLE, children=[
                html.H4("Bytes traffic", style=H4_STYLE),
                dcc.Graph(figure=go.Figure(
                    data=[go.Bar(x=["Sent", "Received"],
                                  y=[net.get("bytes_sent", 0), net.get("bytes_recv", 0)],
                                  marker=dict(color=[COLORS["primary"], COLORS["secondary"]]))],
                    layout=create_chart_layout(title_x="", title_y=f"Bytes ({bytes_unit})",
                                                height=260),
                ), config={"displayModeBar": False, "responsive": True},
                style={"height": "300px"}),
            ]),
            html.Div(style=CARD_STYLE, children=[
                html.H4("Packets traffic", style=H4_STYLE),
                dcc.Graph(figure=go.Figure(
                    data=[go.Bar(x=["Sent", "Received"],
                                  y=[net.get("packets_sent", 0), net.get("packets_recv", 0)],
                                  marker=dict(color=[COLORS["warning"], COLORS["info"]]))],
                    layout=create_chart_layout(title_x="", title_y=f"Packets ({pkts_unit})",
                                                height=260),
                ), config={"displayModeBar": False, "responsive": True},
                style={"height": "300px"}),
            ]),
        ]
    )
    return html.Div([cards, bars])


def render_network(snapshots, selected_id, servers):
    body_or_err = _no_server_msg(snapshots, selected_id)
    if body_or_err is not None:
        return _picker_wrap(servers, selected_id, body_or_err)
    return _picker_wrap(servers, selected_id,
                        render_network_body(snapshots[selected_id]))


def render_processes_body(snap: Dict):
    procs = snap["metrics"].get("top_processes")
    if procs is None:
        return html.Div(style=CARD_STYLE, children=[
            empty_state(
                "Top processes endpoint not available",
                "Add GET /metrics/v1/processes/top to the server to enable this section.",
                icon="≡",
            )
        ])
    if not procs:
        return html.Div(style=CARD_STYLE, children=[
            empty_state("No processes data", icon="≡")
        ])

    rows = []
    for p in procs[:15]:
        cpu_pct = p.get("cpu_percent", 0) or 0
        mem_pct = p.get("memory_percent", 0) or 0
        rows.append(html.Div(
            style={"display": "grid",
                   "gridTemplateColumns": "60px 1fr 100px 100px 100px",
                   "gap": "12px", "alignItems": "center",
                   "padding": "10px 14px",
                   "borderBottom": f"1px solid {COLORS['border_soft']}"},
            children=[
                html.Span(p.get("pid", "?"),
                           style={"fontFamily": "ui-monospace, monospace",
                                  "fontSize": "0.85em",
                                  "color": COLORS["text_muted"]}),
                html.Span(p.get("name", "?"),
                           style={"color": COLORS["text_strong"],
                                  "fontSize": "0.9em", "fontWeight": "500"}),
                html.Span(p.get("username", "—"),
                           style={"color": COLORS["text_dim"],
                                  "fontSize": "0.8em"}),
                html.Span(f"{cpu_pct:.1f}%",
                           style={"color": COLORS["primary"], "fontWeight": "700",
                                  "textAlign": "right"}),
                html.Span(f"{mem_pct:.1f}%",
                           style={"color": COLORS["secondary"], "fontWeight": "700",
                                  "textAlign": "right"}),
            ]
        ))

    header = html.Div(
        style={"display": "grid",
               "gridTemplateColumns": "60px 1fr 100px 100px 100px",
               "gap": "12px", "padding": "10px 14px",
               "backgroundColor": COLORS["main_bg"],
               "borderBottom": f"1px solid {COLORS['border']}",
               "fontSize": "0.7em", "fontWeight": "700",
               "color": COLORS["text_dim"],
               "letterSpacing": "0.8px", "textTransform": "uppercase"},
        children=[
            html.Span("PID"), html.Span("Name"), html.Span("User"),
            html.Span("CPU", style={"textAlign": "right"}),
            html.Span("MEM", style={"textAlign": "right"}),
        ]
    )

    return html.Div(
        style={**CARD_STYLE, "padding": "0", "overflow": "hidden"},
        children=[header, *rows]
    )


def render_processes(snapshots, selected_id, servers):
    body_or_err = _no_server_msg(snapshots, selected_id)
    if body_or_err is not None:
        return _picker_wrap(servers, selected_id, body_or_err)
    return _picker_wrap(servers, selected_id,
                        render_processes_body(snapshots[selected_id]))


def render_wordpress_body(snap: Dict):
    wp = snap["metrics"].get("wordpress")
    if wp is None:
        return html.Div(style=CARD_STYLE, children=[
            empty_state(
                "Wordpress endpoint not available",
                "Add a GET route exposing /logs/wordpress/stats on the server "
                "(parses the apache/wp log).",
                icon="Ⓦ",
            )
        ])

    unique_ips = wp.get("UNIQUE_IPS", 0)
    errors = wp.get("ERROR", 0)
    info_count = wp.get("INFO", 0)
    top_ips = wp.get("TOP_IPS", [])
    top_pages = wp.get("TOP_PAGES", [])
    last_errors = wp.get("LAST_ERRORS", [])

    kpis = html.Div(
        style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)",
               "gap": "16px", "marginBottom": "16px"},
        children=[
            kpi_card("Unique IPs", unique_ips, COLORS["secondary"], COLORS["secondary"],
                     None, COLORS["secondary_soft"]),
            kpi_card("Total visits", info_count, COLORS["success"], COLORS["success"],
                     "INFO", COLORS["success_soft"]),
            kpi_card("Errors", errors, COLORS["danger"], COLORS["danger"],
                     "logs", COLORS["danger_soft"]),
            kpi_card("Most viewed",
                     (top_pages[0][0] if top_pages else "—")
                     if isinstance(top_pages[0], (list, tuple))
                     else (top_pages[0] if top_pages else "—"),
                     COLORS["primary"], COLORS["primary"], None,
                     COLORS["primary_soft"]) if top_pages else
            kpi_card("Most viewed", "—", COLORS["text_muted"],
                     COLORS["secondary"], None),
        ]
    )

    def small_table(title, rows):
        if not rows:
            return html.Div(style=CARD_STYLE, children=[
                html.H4(title, style=H4_STYLE),
                empty_state("No data", icon="—")
            ])
        return html.Div(style=CARD_STYLE, children=[
            html.H4(title, style=H4_STYLE),
            html.Div(
                style={"display": "flex", "flexDirection": "column",
                       "gap": "0"},
                children=[
                    html.Div(
                        style={"display": "flex",
                               "justifyContent": "space-between",
                               "padding": "8px 0",
                               "borderBottom": f"1px solid {COLORS['border_soft']}"
                                                if i < len(rows) - 1 else "none"},
                        children=[
                            html.Span(str(r[0]),
                                       style={"color": COLORS["text_dark"],
                                              "fontFamily": "ui-monospace, monospace",
                                              "fontSize": "0.85em"}),
                            html.Span(str(r[1]),
                                       style={"color": COLORS["primary"],
                                              "fontWeight": "700",
                                              "fontSize": "0.9em"}),
                        ]
                    ) for i, r in enumerate(rows[:10])
                ]
            )
        ])

    last_errors_card = html.Div(style=CARD_STYLE, children=[
        html.H4("Last errors", style=H4_STYLE),
        empty_state("No recent errors", icon="✓") if not last_errors else
        html.Div([
            html.Div(
                str(err),
                style={"padding": "8px 0", "fontSize": "0.85em",
                       "color": COLORS["text_dark"],
                       "fontFamily": "ui-monospace, monospace",
                       "borderBottom": f"1px solid {COLORS['border_soft']}"
                                        if i < len(last_errors) - 1 else "none"}
            ) for i, err in enumerate(last_errors[:5])
        ])
    ])

    tables_row = html.Div(
        style={"display": "grid",
               "gridTemplateColumns": "1fr 1fr 1fr", "gap": "16px"},
        children=[
            small_table("Top IPs", top_ips),
            small_table("Top pages", top_pages),
            last_errors_card,
        ]
    )

    return html.Div([kpis, tables_row])


def render_wordpress(snapshots, selected_id, servers):
    body_or_err = _no_server_msg(snapshots, selected_id)
    if body_or_err is not None:
        return _picker_wrap(servers, selected_id, body_or_err)
    return _picker_wrap(servers, selected_id,
                        render_wordpress_body(snapshots[selected_id]))


def _compute_alerts(snapshots: Dict[str, Dict]) -> List[Dict]:
    alerts = []
    for sid, snap in (snapshots or {}).items():
        name = snap["server"].get("nickname") or sid
        status = snap.get("status")
        if status == "down":
            alerts.append({
                "title": "Server unreachable",
                "subtitle": f"{name} — {snap.get('error') or 'no response'}",
                "time": (snap.get("polled_at") or "")[11:19],
                "severity": "critical",
            })
            continue
        m = snap.get("metrics", {})
        cpu = (m.get("cpu") or {}).get("usage_avg")
        ram = (m.get("ram") or {}).get("usage_percent")
        disk = (m.get("disk") or {}).get("percent")
        if cpu is not None and cpu > 90:
            alerts.append({"title": "High CPU usage",
                            "subtitle": f"{name} — CPU at {cpu:.1f}%",
                            "time": (snap.get("polled_at") or "")[11:19],
                            "severity": "critical"})
        elif cpu is not None and cpu > 70:
            alerts.append({"title": "Elevated CPU usage",
                            "subtitle": f"{name} — CPU at {cpu:.1f}%",
                            "time": (snap.get("polled_at") or "")[11:19],
                            "severity": "warning"})
        if ram is not None and ram > 90:
            alerts.append({"title": "RAM threshold exceeded",
                            "subtitle": f"{name} — RAM at {ram:.1f}%",
                            "time": (snap.get("polled_at") or "")[11:19],
                            "severity": "critical"})
        elif ram is not None and ram > 70:
            alerts.append({"title": "RAM usage elevated",
                            "subtitle": f"{name} — RAM at {ram:.1f}%",
                            "time": (snap.get("polled_at") or "")[11:19],
                            "severity": "warning"})
        if disk is not None and disk > 90:
            alerts.append({"title": "Disk nearly full",
                            "subtitle": f"{name} — disk at {disk:.1f}%",
                            "time": (snap.get("polled_at") or "")[11:19],
                            "severity": "warning"})
    return alerts


def render_alerts(snapshots):
    alerts = _compute_alerts(snapshots)
    if not alerts:
        return html.Div([
            html.H3("Alerts & events",
                    style={"marginBottom": "18px", "color": COLORS["text_strong"],
                           "fontSize": "1.15em", "fontWeight": "600"}),
            empty_state("All systems nominal",
                         "No active alerts on monitored servers.", icon="✓"),
        ])
    return html.Div([
        html.H3("Alerts & events",
                style={"marginBottom": "18px", "color": COLORS["text_strong"],
                       "fontSize": "1.15em", "fontWeight": "600"}),
        html.Div(
            style={"display": "flex", "flexDirection": "column", "gap": "10px"},
            children=[alert_card(a["title"], a["subtitle"], a["time"], a["severity"])
                      for a in alerts]
        )
    ])


def render_errors(snapshots):
    items = []
    for sid, snap in (snapshots or {}).items():
        if snap.get("status") == "down" and snap.get("error"):
            items.append(alert_card(
                f"Server '{snap['server'].get('nickname', sid)}' down",
                snap.get("error", "Unknown error"),
                (snap.get("polled_at") or "")[11:19],
                "critical",
            ))
    if not items:
        return html.Div([
            html.H3("Error management",
                    style={"marginBottom": "18px", "color": COLORS["text_strong"],
                           "fontSize": "1.15em", "fontWeight": "600"}),
            empty_state("No errors detected",
                         "Connection errors will appear here.", icon="✓"),
        ])
    return html.Div([
        html.H3("Error management",
                style={"marginBottom": "18px", "color": COLORS["text_strong"],
                       "fontSize": "1.15em", "fontWeight": "600"}),
        html.Div(style={"display": "flex", "flexDirection": "column", "gap": "10px"},
                 children=items),
    ])


def render_settings(servers: List[Dict], refresh_rate_ms: int):
    rate_options = [
        {"label": "1 s", "value": 1000},
        {"label": "2 s", "value": 2000},
        {"label": "5 s", "value": 5000},
        {"label": "10 s", "value": 10000},
        {"label": "30 s", "value": 30000},
        {"label": "1 min", "value": 60000},
    ]

    _lbl = {"fontWeight": "600", "marginBottom": "6px", "color": COLORS["text_dim"],
            "fontSize": "0.78em", "letterSpacing": "0.4px",
            "textTransform": "uppercase", "display": "block"}
    _inp = {"width": "100%", "padding": "10px 12px", "borderRadius": "8px",
            "border": f"1px solid {COLORS['border']}", "backgroundColor": COLORS["card_bg"],
            "color": COLORS["text_dark"], "marginBottom": "12px", "outline": "none",
            "fontSize": "0.9em", "boxSizing": "border-box"}

    add_form = html.Div(style=CARD_STYLE, children=[
        html.H3("Add new server",
                style={"marginBottom": "18px", "color": COLORS["text_strong"],
                       "fontSize": "1.15em", "fontWeight": "600"}),

        html.Label("Nickname", style=_lbl),
        dcc.Input(id="add-server-nickname", type="text",
                   placeholder="e.g., Lancelot", style=_inp),

        html.Label("Base URL", style=_lbl),
        dcc.Input(id="add-server-url", type="text",
                   placeholder="http://hostname.example.com:8080",
                   style={**_inp, "fontFamily": "ui-monospace, monospace"}),

        html.Button("Add server", id="add-server-btn", n_clicks=0,
                     style={"width": "100%", "padding": "12px",
                            "background": f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['accent']} 100%)",
                            "color": "white", "border": "none", "borderRadius": "8px",
                            "cursor": "pointer", "fontWeight": "600",
                            "fontSize": "0.9em", "marginBottom": "20px"}),

        html.Hr(style={"border": "none", "borderTop": f"1px solid {COLORS['border_soft']}",
                        "margin": "4px 0 20px"}),

        html.H4("Deploy & Add via SSH",
                 style={"marginBottom": "14px", "color": COLORS["text_strong"],
                        "fontSize": "0.95em", "fontWeight": "600"}),
        html.P("Automatically installs the monitoring agent on the remote server.",
                style={"color": COLORS["text_dim"], "fontSize": "0.82em",
                       "marginBottom": "14px"}),

        html.Div(style={"display": "grid", "gridTemplateColumns": "3fr 1fr", "gap": "10px"}, children=[
            html.Div([html.Label("SSH Host", style=_lbl),
                      dcc.Input(id="ssh-host", type="text",
                                 placeholder="hostname.example.com", style=_inp)]),
            html.Div([html.Label("SSH Port", style=_lbl),
                      dcc.Input(id="ssh-port", type="number", value=22, style=_inp)]),
        ]),

        html.Div(style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "10px"}, children=[
            html.Div([html.Label("Username", style=_lbl),
                      dcc.Input(id="ssh-user", type="text", placeholder="root", style=_inp)]),
            html.Div([html.Label("Password", style=_lbl),
                      dcc.Input(id="ssh-password", type="password", placeholder="••••••", style=_inp)]),
        ]),

        html.Div(style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "10px"}, children=[
            html.Div([html.Label("Agent Port", style=_lbl),
                      dcc.Input(id="ssh-agent-port", type="number", value=8080, style=_inp)]),
            html.Div([html.Label("Log Path (optionnel)", style=_lbl),
                      dcc.Input(id="ssh-log-path", type="text",
                                 placeholder="/var/log/apache2/other_vhosts_access.log",
                                 style={**_inp, "fontFamily": "ui-monospace, monospace"})]),
        ]),

        html.Button("Deploy & Add", id="deploy-server-btn", n_clicks=0,
                     style={"width": "100%", "padding": "12px",
                            "background": f"linear-gradient(135deg, {COLORS['success']} 0%, #16a34a 100%)",
                            "color": "white", "border": "none", "borderRadius": "8px",
                            "cursor": "pointer", "fontWeight": "600", "fontSize": "0.9em"}),

        html.Div(id="add-server-feedback",
                  style={"marginTop": "10px", "fontSize": "0.85em", "minHeight": "1.2em"}),
    ])

    refresh_card = html.Div(style=CARD_STYLE, children=[
        html.H3("Refresh rate",
                style={"marginBottom": "12px", "color": COLORS["text_strong"],
                       "fontSize": "1.15em", "fontWeight": "600"}),
        html.P("How often the dashboard polls servers.",
                style={"color": COLORS["text_dim"], "fontSize": "0.85em",
                       "marginBottom": "12px"}),
        dcc.RadioItems(
            id="refresh-rate-radio", options=rate_options, value=refresh_rate_ms,
            inline=True,
            inputStyle={"marginRight": "6px", "marginLeft": "10px"},
            labelStyle={"display": "inline-block", "marginRight": "8px",
                        "padding": "4px 10px", "borderRadius": "999px",
                        "fontSize": "0.85em",
                        "color": COLORS["text_dark"]},
        ),
    ])

    if not servers:
        servers_list = empty_state("No servers configured",
                                    "Use the form on the left to add one.",
                                    icon="◌")
    else:
        rows = []
        for s in servers:
            rows.append(html.Div(
                style={"display": "flex", "justifyContent": "space-between",
                       "alignItems": "center", "padding": "12px 0",
                       "borderBottom": f"1px solid {COLORS['border_soft']}"},
                children=[
                    html.Div([
                        html.Div(s.get("nickname", s.get("id")),
                                  style={"color": COLORS["text_strong"],
                                         "fontWeight": "600",
                                         "fontSize": "0.95em"}),
                        html.Div(s.get("url", ""),
                                  style={"color": COLORS["text_dim"],
                                         "fontSize": "0.8em",
                                         "fontFamily": "ui-monospace, monospace",
                                         "marginTop": "2px"}),
                    ]),
                    html.Button(
                        "Remove",
                        id={"type": "remove-server-btn", "index": s.get("id")},
                        n_clicks=0,
                        style={"padding": "6px 14px",
                                "backgroundColor": "transparent",
                                "color": COLORS["danger"],
                                "border": f"1px solid {COLORS['danger']}",
                                "borderRadius": "6px", "cursor": "pointer",
                                "fontSize": "0.82em", "fontWeight": "600"}
                    ),
                ]
            ))
        servers_list = html.Div(style=CARD_STYLE, children=[
            html.H3(f"Servers ({len(servers)})",
                    style={"marginBottom": "12px", "color": COLORS["text_strong"],
                           "fontSize": "1.15em", "fontWeight": "600"}),
            html.Div(rows),
        ])

    return html.Div([
        refresh_card,
        html.Div(style={"height": "20px"}),
        html.Div(
            style={"display": "grid",
                   "gridTemplateColumns": "1fr 1.4fr", "gap": "20px"},
            children=[add_form, servers_list]
        ),
    ])


def render_section(section: str, snapshots: Dict, summary: Dict,
                    selected_id: Optional[str], servers: List[Dict],
                    refresh_rate_ms: int):
    if section == "overview":
        return render_overview(snapshots, summary)
    if section == "alerts":
        return render_alerts(snapshots)
    if section == "errors":
        return render_errors(snapshots)
    if section == "details":
        return render_machine_details(snapshots, selected_id, servers)
    if section == "health":
        return render_system_health(snapshots, selected_id, servers)
    if section == "disk":
        return render_disk(snapshots, selected_id, servers)
    if section == "network":
        return render_network(snapshots, selected_id, servers)
    if section == "processes":
        return render_processes(snapshots, selected_id, servers)
    if section == "wordpress":
        return render_wordpress(snapshots, selected_id, servers)
    if section == "settings":
        return render_settings(servers, refresh_rate_ms)
    return render_overview(snapshots, summary)


INITIAL_SERVERS = load_servers()
try:
    INITIAL_SNAPSHOTS = poll_all_servers(INITIAL_SERVERS)
except Exception as exc:  # pragma: no cover — safety net
    logger.warning("Poll initial échoué: %s", exc)
    INITIAL_SNAPSHOTS = {}
INITIAL_SUMMARY = summarize(INITIAL_SNAPSHOTS)
INITIAL_SELECTED = (INITIAL_SERVERS[0]["id"]
                     if INITIAL_SERVERS else None)
DEFAULT_REFRESH_MS = 5000


app.layout = html.Div(
    style={"display": "flex", "minHeight": "100vh", "margin": "0", "padding": "0",
           "backgroundColor": COLORS["main_bg"],
           "fontFamily": "Inter, sans-serif", "color": COLORS["text_dark"]},
    children=[
        build_sidebar(),
        html.Div(
            style={"marginLeft": "248px", "flex": "1", "minHeight": "100vh",
                   "overflow": "auto", "backgroundColor": COLORS["main_bg"],
                   "padding": "24px 32px 40px 32px"},
            children=[
                # Header card
                html.Div(
                    style={"display": "flex", "alignItems": "center",
                           "justifyContent": "space-between", "gap": "24px",
                           "padding": "22px 28px", "marginBottom": "22px",
                           **CARD_STYLE},
                    children=[
                        html.Div([
                            html.H2("Server monitoring dashboard",
                                    style={"margin": "0", "fontSize": "1.35em",
                                           "fontWeight": "700",
                                           "color": COLORS["text_strong"],
                                           "letterSpacing": "-0.2px"}),
                            html.P("Real-time monitoring of your infrastructure",
                                    style={"margin": "6px 0 0 0",
                                           "fontSize": "0.88em",
                                           "color": COLORS["text_dim"]}),
                        ]),
                        html.Div(
                            style={"display": "flex", "alignItems": "center", "gap": "10px"},
                            children=[
                                html.Div(
                                    id="header-live",
                                    style={"display": "flex", "alignItems": "center",
                                           "gap": "7px", "padding": "6px 12px",
                                           "backgroundColor": COLORS["success_soft"],
                                           "border": f"1px solid {COLORS['success_soft']}",
                                           "borderRadius": "999px"},
                                    children=[
                                        html.Div(className="live-dot",
                                                  style={"width": "7px", "height": "7px",
                                                         "borderRadius": "50%",
                                                         "backgroundColor": COLORS["success"]}),
                                        html.Span("LIVE", style={"fontSize": "0.7em",
                                                                   "fontWeight": "700",
                                                                   "color": COLORS["success"],
                                                                   "letterSpacing": "1.2px"}),
                                    ]
                                ),
                                html.Div(id="header-servers-count",
                                          style={"padding": "6px 14px",
                                                 "backgroundColor": COLORS["secondary_soft"],
                                                 "borderRadius": "999px",
                                                 "fontSize": "0.72em",
                                                 "fontWeight": "700",
                                                 "color": COLORS["secondary"],
                                                 "letterSpacing": "1px",
                                                 "textTransform": "uppercase"},
                                          children=f"{len(INITIAL_SERVERS)} servers"),
                            ]
                        ),
                    ]
                ),
                # Main content
                html.Div(id="main-content"),
                # Plumbing
                dcc.Interval(id="poll-interval",
                              interval=DEFAULT_REFRESH_MS, n_intervals=0),
                dcc.Store(id="snapshots-store", data=INITIAL_SNAPSHOTS),
                dcc.Store(id="summary-store", data=INITIAL_SUMMARY),
                dcc.Store(id="servers-store", data=INITIAL_SERVERS),
                dcc.Store(id="selected-server", data=INITIAL_SELECTED),
                dcc.Store(id="current-section", data="overview"),
                dcc.Store(id="refresh-rate-store", data=DEFAULT_REFRESH_MS),
            ]
        )
    ]
)


@callback(
    Output("snapshots-store", "data"),
    Output("summary-store", "data"),
    Output("servers-store", "data"),
    Output("header-servers-count", "children"),
    Input("poll-interval", "n_intervals"),
)
def on_poll(_n):
    servers = load_servers()
    snaps = poll_all_servers(servers)
    summary = summarize(snaps)
    return snaps, summary, servers, f"{len(servers)} servers"


# 2) Sélection d'une section dans la sidebar
@callback(
    Output("current-section", "data"),
    [Input(sec_id, "n_clicks") for sec_id in ALL_SECTION_IDS],
    State("current-section", "data"),
    prevent_initial_call=False,
)
def on_section_click(*args):
    if not ctx.triggered:
        return "overview"
    trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]
    mapping = {
        "section-overview": "overview",
        "section-alerts": "alerts",
        "section-errors": "errors",
        "section-details": "details",
        "section-health": "health",
        "section-disk": "disk",
        "section-network": "network",
        "section-processes": "processes",
        "section-wordpress": "wordpress",
        "section-settings": "settings",
    }
    return mapping.get(trigger_id, args[-1] or "overview")


# 3) Styles d'items sidebar selon section active
def _sidebar_item_style(item_id, active_section_id):
    base = {"display": "flex", "alignItems": "center",
            "padding": "10px 14px 10px 11px", "borderRadius": "8px",
            "marginBottom": "3px", "fontWeight": "500",
            "cursor": "pointer", "transition": "all 0.2s ease"}
    if item_id == active_section_id:
        return {**base, "backgroundColor": COLORS["sidebar_alt"],
                "color": COLORS["text_light"],
                "borderLeft": f"3px solid {COLORS['primary']}",
                "boxShadow": "inset 0 0 0 1px rgba(255, 255, 255, 0.04)"}
    return {**base, "backgroundColor": "transparent",
            "color": "rgba(255, 255, 255, 0.65)",
            "borderLeft": "3px solid transparent"}


@callback(
    [Output(sid, "style") for sid in ALL_SECTION_IDS],
    Input("current-section", "data"),
)
def style_sidebar(current_section_key):
    """current_section_key is one of 'overview', 'health', etc."""
    section_id = f"section-{current_section_key}" if current_section_key else "section-overview"
    return [_sidebar_item_style(sid, section_id) for sid in ALL_SECTION_IDS]


# 4) Render principal — toute la zone main-content
@callback(
    Output("main-content", "children"),
    Input("current-section", "data"),
    Input("snapshots-store", "data"),
    Input("summary-store", "data"),
    Input("selected-server", "data"),
    Input("servers-store", "data"),
    State("refresh-rate-store", "data"),
)
def render_main(section, snapshots, summary, selected_id, servers, refresh_rate):
    return render_section(section or "overview",
                           snapshots or {}, summary or {},
                           selected_id, servers or [],
                           refresh_rate or DEFAULT_REFRESH_MS)


# 5) Sync selected-server quand on choisit dans le picker
@callback(
    Output("selected-server", "data", allow_duplicate=True),
    Input("server-picker", "value"),
    prevent_initial_call=True,
)
def on_picker_change(value):
    return value or no_update


# 6) Click sur une card Overview → set selected + jump to Machine Details
@callback(
    Output("selected-server", "data", allow_duplicate=True),
    Output("current-section", "data", allow_duplicate=True),
    Input({"type": "server-card", "index": ALL}, "n_clicks"),
    prevent_initial_call=True,
)
def on_card_click(_clicks):
    if not ctx.triggered_id or not any(_clicks):
        return no_update, no_update
    sid = ctx.triggered_id.get("index") if isinstance(ctx.triggered_id, dict) else None
    if not sid:
        return no_update, no_update
    return sid, "details"


# 7) Refresh rate slider → update Interval
@callback(
    Output("poll-interval", "interval"),
    Output("refresh-rate-store", "data"),
    Input("refresh-rate-radio", "value"),
    prevent_initial_call=True,
)
def on_refresh_change(value):
    if value is None:
        return no_update, no_update
    return value, value


# 8) Settings: Add server (URL only)
@callback(
    Output("servers-store", "data", allow_duplicate=True),
    Output("add-server-feedback", "children"),
    Output("add-server-nickname", "value"),
    Output("add-server-url", "value"),
    Input("add-server-btn", "n_clicks"),
    State("add-server-nickname", "value"),
    State("add-server-url", "value"),
    prevent_initial_call=True,
)
def on_add_server(n_clicks, nickname, url):
    if not n_clicks:
        return no_update, "", no_update, no_update
    try:
        add_server(nickname=nickname or "", url=url or "")
    except ValueError as exc:
        return no_update, html.Span(f"✕ {exc}",
                                     style={"color": COLORS["danger"]}), \
               no_update, no_update
    new_servers = load_servers()
    return new_servers, \
           html.Span(f"✓ '{nickname}' added.",
                      style={"color": COLORS["success"]}), \
           "", ""


# 8b) Settings: Deploy & Add via SSH
@callback(
    Output("servers-store", "data", allow_duplicate=True),
    Output("add-server-feedback", "children", allow_duplicate=True),
    Input("deploy-server-btn", "n_clicks"),
    State("add-server-nickname", "value"),
    State("ssh-host", "value"),
    State("ssh-port", "value"),
    State("ssh-user", "value"),
    State("ssh-password", "value"),
    State("ssh-agent-port", "value"),
    State("ssh-log-path", "value"),
    prevent_initial_call=True,
)
def on_deploy_server(n_clicks, nickname, host, port, user, password, agent_port, log_path):
    if not n_clicks:
        return no_update, no_update

    from ssh_deploy import DeployConfig, DeployError, deploy

    missing = [f for f, v in [("Nickname", nickname), ("SSH Host", host),
                               ("Username", user), ("Password", password)] if not v]
    if missing:
        return no_update, html.Span(f"✕ Champs manquants : {', '.join(missing)}",
                                     style={"color": COLORS["danger"]})

    cfg = DeployConfig(
        hostname=host.strip(),
        ssh_port=int(port or 22),
        username=user.strip(),
        password=password,
        nickname=nickname.strip(),
        agent_port=int(agent_port or 8080),
        log_path=(log_path or "/var/log/apache2/other_vhosts_access.log").strip(),
    )

    try:
        agent_url = deploy(cfg)
        add_server(nickname=nickname.strip(), url=agent_url)
    except DeployError as exc:
        return no_update, html.Span(f"✕ {exc}", style={"color": COLORS["danger"]})
    except ValueError as exc:
        return no_update, html.Span(f"✕ {exc}", style={"color": COLORS["danger"]})

    return load_servers(), html.Span(
        f"✓ '{nickname}' déployé et ajouté ({agent_url})",
        style={"color": COLORS["success"]}
    )


# 9) Settings: Remove server
@callback(
    Output("servers-store", "data", allow_duplicate=True),
    Input({"type": "remove-server-btn", "index": ALL}, "n_clicks"),
    prevent_initial_call=True,
)
def on_remove_server(_clicks):
    if not ctx.triggered_id or not any(_clicks):
        return no_update
    sid = ctx.triggered_id.get("index") if isinstance(ctx.triggered_id, dict) else None
    if not sid:
        return no_update
    remove_server(sid)
    return load_servers()


if __name__ == "__main__":
    print("=" * 50)
    print(f"Monitoring dashboard starting — {len(INITIAL_SERVERS)} server(s) configured")
    for s in INITIAL_SERVERS:
        print(f"  • {s.get('nickname'):20} {s.get('url')}")
    print("=" * 50)
    app.run(debug=True, host="0.0.0.0", port=8050)
