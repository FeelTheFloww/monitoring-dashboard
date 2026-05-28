"""Composants Dash réutilisables : jauges, KPI cards, alert cards, empty states, layouts graphiques."""
from __future__ import annotations

import plotly.graph_objects as go
from dash import dcc, html

from ui.theme import CARD_STYLE, COLORS, H4_STYLE


# ---------------------------------------------------------------------------
# Layouts Plotly partagés
# ---------------------------------------------------------------------------

def create_chart_layout(
    title_x: str = "Time",
    title_y: str = "Value",
    height: int = 300,
    show_grid: bool = True,
) -> go.Layout:
    """Retourne un go.Layout standard pour les graphiques linéaires/barres."""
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
        hoverlabel=dict(
            bgcolor=COLORS["card_bg"],
            bordercolor=COLORS["border"],
            font=dict(color=COLORS["text_dark"], size=12),
        ),
        height=height,
        showlegend=False,
    )


def gauge_layout(height: int = 200) -> go.Layout:
    """Layout minimal pour les indicateurs jauge."""
    return go.Layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=COLORS["text_dark"], size=13, family="Inter, sans-serif"),
        height=height,
        margin=dict(l=20, r=20, t=20, b=20),
    )


def gauge_steps() -> list:
    """Paliers de couleur pour les jauges (vert / orange / rouge)."""
    return [
        {"range": [0, 50], "color": COLORS["glow_success"]},
        {"range": [50, 80], "color": COLORS["glow_warn"]},
        {"range": [80, 100], "color": COLORS["glow_danger"]},
    ]


def make_gauge(
    value: float | None,
    bar_color: str,
    label: str = "%",
    height: int = 180,
) -> go.Figure:
    """Crée une figure Plotly de type gauge+number."""
    return go.Figure(
        data=[go.Indicator(
            mode="gauge+number",
            value=value if value is not None else 0,
            number={"suffix": label, "font": {"size": 24}},
            domain={"x": [0, 1], "y": [0, 1]},
            gauge={
                "axis": {
                    "range": [0, 100],
                    "tickcolor": COLORS["text_dim"],
                    "tickfont": {"color": COLORS["text_dim"], "size": 10},
                },
                "bar": {"color": bar_color, "thickness": 0.25},
                "bgcolor": COLORS["border_soft"],
                "borderwidth": 0,
                "steps": gauge_steps(),
                "threshold": {
                    "line": {"color": COLORS["danger"], "width": 3},
                    "thickness": 0.85,
                    "value": 90,
                },
            },
        )],
        layout=gauge_layout(height=height),
    )


# ---------------------------------------------------------------------------
# Cartes d'information
# ---------------------------------------------------------------------------

def kpi_card(
    label: str,
    value,
    value_color: str | None = None,
    accent_color: str | None = None,
    badge: str | None = None,
    badge_bg: str | None = None,
) -> html.Div:
    """Grande carte KPI avec barre colorée sur la gauche et badge optionnel."""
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
            html.Div(style={
                "position": "absolute", "left": 0, "top": 0, "bottom": 0,
                "width": "3px", "backgroundColor": accent_color,
            }),
            html.Div(
                style={"display": "flex", "justifyContent": "space-between",
                       "alignItems": "flex-start"},
                children=[
                    html.P(label, style={
                        "color": COLORS["text_dim"], "fontSize": "0.72em",
                        "margin": "0", "fontWeight": "600",
                        "letterSpacing": "1px", "textTransform": "uppercase",
                    }),
                    (html.Span(badge, style={
                        "fontSize": "0.7em", "color": accent_color,
                        "backgroundColor": badge_bg or COLORS["main_bg"],
                        "padding": "3px 9px", "borderRadius": "999px",
                        "fontWeight": "600",
                    }) if badge else html.Span()),
                ]
            ),
            html.P(str(value), style={
                "color": value_color, "fontSize": "2em",
                "fontWeight": "700", "margin": "8px 0 0 0",
                "letterSpacing": "-0.5px", "lineHeight": "1.1",
            }),
        ]
    )


def alert_card(
    title: str,
    subtitle: str,
    time_str: str,
    severity: str = "info",
) -> html.Div:
    """Carte d'alerte avec badge de sévérité (info / warning / critical)."""
    sev_map = {
        "warning": (COLORS["warning"], COLORS["warning_soft"], "WARNING"),
        "critical": (COLORS["danger"], COLORS["danger_soft"], "CRITICAL"),
        "info": (COLORS["info"], COLORS["secondary_soft"], "INFO"),
    }
    color, soft_bg, label = sev_map.get(severity, sev_map["info"])
    return html.Div(
        className="alert-card",
        style={
            "position": "relative",
            "backgroundColor": COLORS["card_bg"],
            "padding": "16px 20px 16px 22px",
            "borderRadius": "10px",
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
                        html.P(title, style={
                            "margin": "0", "fontWeight": "600",
                            "fontSize": "0.95em", "color": COLORS["text_strong"],
                        }),
                        html.P(subtitle, style={
                            "margin": "4px 0 0 0", "fontSize": "0.85em",
                            "color": COLORS["text_dim"],
                        }),
                    ], style={"flex": "1"}),
                    html.Div(
                        style={"display": "flex", "alignItems": "center", "gap": "12px"},
                        children=[
                            html.Span(time_str, style={
                                "fontSize": "0.78em",
                                "color": COLORS["text_muted"],
                                "fontFamily": "ui-monospace, monospace",
                            }),
                            html.Span(label, style={
                                "backgroundColor": soft_bg, "color": color,
                                "padding": "4px 10px", "borderRadius": "999px",
                                "fontSize": "0.68em", "fontWeight": "700",
                                "letterSpacing": "1px",
                            }),
                        ]
                    ),
                ]
            ),
        ]
    )


def empty_state(title: str, subtitle: str | None = None, icon: str = "◌") -> html.Div:
    """Affiche un état vide centré avec icône, titre et sous-titre optionnel."""
    return html.Div(
        style={
            "textAlign": "center", "padding": "60px 40px",
            "backgroundColor": COLORS["card_bg"],
            "border": f"1px dashed {COLORS['border']}", "borderRadius": "10px",
            "color": COLORS["text_dim"],
        },
        children=[
            html.Div(icon, style={
                "fontSize": "2em", "color": COLORS["text_muted"], "marginBottom": "12px",
            }),
            html.Div(title, style={
                "fontSize": "1em", "fontWeight": "600", "color": COLORS["text_dark"],
            }),
            (html.Div(subtitle, style={"fontSize": "0.85em", "marginTop": "4px"})
             if subtitle else None),
        ]
    )
