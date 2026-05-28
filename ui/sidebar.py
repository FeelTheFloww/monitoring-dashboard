"""Barre latérale de navigation : groupes, items, construction du composant."""
from __future__ import annotations

from dash import html

from ui.theme import COLORS

# ---------------------------------------------------------------------------
# Structure de navigation
# ---------------------------------------------------------------------------

SIDEBAR_GROUPS: list = [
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

# Liste plate de tous les IDs d'éléments de sidebar (utilisée dans les callbacks)
ALL_SECTION_IDS: list[str] = [
    item[0] for _, items in SIDEBAR_GROUPS for item in items
]


# ---------------------------------------------------------------------------
# Composants
# ---------------------------------------------------------------------------

def sidebar_item(item_id: str, label: str, icon: str) -> html.Div:
    """Un élément cliquable de la barre latérale."""
    return html.Div(
        id=item_id,
        n_clicks=0,
        className="sidebar-item",
        children=[
            html.Span(icon, style={
                "display": "inline-block", "width": "22px",
                "textAlign": "center", "marginRight": "12px",
                "fontSize": "1em",
                "color": "rgba(255, 255, 255, 0.55)",
                "transition": "color 0.2s ease",
            }),
            html.Span(label, style={"fontSize": "0.92em", "letterSpacing": "0.2px"}),
        ],
        style={
            "display": "flex", "alignItems": "center",
            "padding": "10px 14px 10px 11px",
            "color": "rgba(255, 255, 255, 0.65)",
            "cursor": "pointer", "borderRadius": "8px",
            "marginBottom": "3px", "fontWeight": "500",
            "transition": "all 0.2s ease",
            "borderLeft": "3px solid transparent",
        },
    )


def sidebar_item_style(item_id: str, active_section_id: str) -> dict:
    """Retourne le style CSS d'un item selon qu'il est actif ou non."""
    base = {
        "display": "flex", "alignItems": "center",
        "padding": "10px 14px 10px 11px", "borderRadius": "8px",
        "marginBottom": "3px", "fontWeight": "500",
        "cursor": "pointer", "transition": "all 0.2s ease",
    }
    if item_id == active_section_id:
        return {
            **base,
            "backgroundColor": COLORS["sidebar_alt"],
            "color": COLORS["text_light"],
            "borderLeft": f"3px solid {COLORS['primary']}",
            "boxShadow": "inset 0 0 0 1px rgba(255, 255, 255, 0.04)",
        }
    return {
        **base,
        "backgroundColor": "transparent",
        "color": "rgba(255, 255, 255, 0.65)",
        "borderLeft": "3px solid transparent",
    }


def build_sidebar() -> html.Div:
    """Construit la barre latérale complète (brand + nav + footer utilisateur)."""
    sections = []
    for group_title, items in SIDEBAR_GROUPS:
        sections.append(html.P(
            group_title,
            style={
                "color": "rgba(255, 255, 255, 0.40)", "fontSize": "0.66em",
                "padding": "0 14px", "margin": "16px 0 8px 0",
                "fontWeight": "600", "textTransform": "uppercase",
                "letterSpacing": "1.5px",
            }
        ))
        for item_id, label, icon in items:
            sections.append(sidebar_item(item_id, label, icon))

    return html.Div(
        style={
            "position": "fixed", "left": 0, "top": 0, "width": "248px",
            "height": "100vh", "backgroundColor": COLORS["sidebar_bg"],
            "borderRight": f"1px solid {COLORS['border']}",
            "overflowY": "auto", "overflowX": "hidden", "zIndex": 1000,
            "display": "flex", "flexDirection": "column",
        },
        children=[
            # --- Brand ---
            html.Div(
                style={
                    "padding": "26px 22px 22px 22px",
                    "borderBottom": f"2px solid {COLORS['primary']}",
                    "textAlign": "center",
                },
                children=[
                    html.H3("MONITORING SERVER", style={
                        "color": COLORS["text_light"], "margin": "0",
                        "fontSize": "1.05em", "fontWeight": "700",
                        "letterSpacing": "2.5px",
                    }),
                    html.Div("infrastructure console", style={
                        "color": "rgba(255,255,255,0.45)",
                        "fontSize": "0.66em", "letterSpacing": "1.2px",
                        "textTransform": "uppercase", "marginTop": "6px",
                    }),
                ]
            ),
            # --- Navigation ---
            html.Div(style={"padding": "10px 12px", "flex": "1"}, children=sections),
            # --- Footer utilisateur ---
            html.Div(
                style={
                    "padding": "16px 22px",
                    "borderTop": "1px solid rgba(255, 255, 255, 0.08)",
                    "display": "flex", "alignItems": "center",
                    "justifyContent": "space-between",
                },
                children=[
                    html.Div(
                        style={"display": "flex", "alignItems": "center", "gap": "10px"},
                        children=[
                            html.Div("F", style={
                                "width": "32px", "height": "32px",
                                "borderRadius": "50%",
                                "background": f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['accent']} 100%)",
                                "color": COLORS["text_light"],
                                "display": "flex", "alignItems": "center",
                                "justifyContent": "center",
                                "fontSize": "0.85em", "fontWeight": "700",
                                "boxShadow": "0 2px 6px rgba(233, 30, 99, 0.35)",
                            }),
                            html.Div([
                                html.Div("Florian", style={
                                    "color": COLORS["text_light"],
                                    "fontSize": "0.82em", "fontWeight": "600",
                                }),
                                html.Div("Admin", style={
                                    "color": "rgba(255,255,255,0.45)",
                                    "fontSize": "0.68em", "letterSpacing": "0.5px",
                                }),
                            ]),
                        ]
                    ),
                    html.Div("⎋", title="Logout", style={
                        "color": "rgba(255, 255, 255, 0.5)",
                        "cursor": "pointer", "fontSize": "1.1em",
                        "padding": "4px 8px", "borderRadius": "5px",
                    }),
                ]
            ),
        ]
    )
