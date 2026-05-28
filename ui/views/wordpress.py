"""Vue Wordpress : stats de logs Apache/WordPress (IPs, pages, erreurs)."""
from __future__ import annotations

from typing import Dict, List, Optional

from dash import html

from ui.components import CARD_STYLE, H4_STYLE, empty_state, kpi_card
from ui.helpers import no_server_msg, picker_wrap
from ui.theme import COLORS


def _small_table(title: str, rows: list) -> html.Div:
    """Tableau compact à deux colonnes (clé / valeur)."""
    if not rows:
        return html.Div(style=CARD_STYLE, children=[
            html.H4(title, style=H4_STYLE),
            empty_state("No data", icon="—"),
        ])
    return html.Div(style=CARD_STYLE, children=[
        html.H4(title, style=H4_STYLE),
        html.Div(
            style={"display": "flex", "flexDirection": "column", "gap": "0"},
            children=[
                html.Div(
                    style={
                        "display": "flex", "justifyContent": "space-between",
                        "padding": "8px 0",
                        "borderBottom": f"1px solid {COLORS['border_soft']}"
                                        if i < len(rows) - 1 else "none",
                    },
                    children=[
                        html.Span(str(r[0]), style={
                            "color": COLORS["text_dark"],
                            "fontFamily": "ui-monospace, monospace",
                            "fontSize": "0.85em",
                        }),
                        html.Span(str(r[1]), style={
                            "color": COLORS["primary"], "fontWeight": "700", "fontSize": "0.9em",
                        }),
                    ]
                ) for i, r in enumerate(rows[:10])
            ]
        )
    ])


def render_wordpress_body(snap: Dict) -> html.Div:
    """Corps de la vue Wordpress : KPIs + top IPs/pages + dernières erreurs."""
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

    most_viewed = (
        (top_pages[0][0] if isinstance(top_pages[0], (list, tuple)) else top_pages[0])
        if top_pages else "—"
    )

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
            kpi_card("Most viewed", most_viewed, COLORS["primary"], COLORS["primary"],
                     None, COLORS["primary_soft"]) if top_pages
            else kpi_card("Most viewed", "—", COLORS["text_muted"], COLORS["secondary"], None),
        ]
    )

    last_errors_card = html.Div(style=CARD_STYLE, children=[
        html.H4("Last errors", style=H4_STYLE),
        empty_state("No recent errors", icon="✓") if not last_errors else
        html.Div([
            html.Div(
                str(err),
                style={
                    "padding": "8px 0", "fontSize": "0.85em",
                    "color": COLORS["text_dark"],
                    "fontFamily": "ui-monospace, monospace",
                    "borderBottom": f"1px solid {COLORS['border_soft']}"
                                    if i < len(last_errors) - 1 else "none",
                }
            ) for i, err in enumerate(last_errors[:5])
        ])
    ])

    tables_row = html.Div(
        style={"display": "grid", "gridTemplateColumns": "1fr 1fr 1fr", "gap": "16px"},
        children=[
            _small_table("Top IPs", top_ips),
            _small_table("Top pages", top_pages),
            last_errors_card,
        ]
    )

    return html.Div([kpis, tables_row])


def render_wordpress(
    snapshots: Dict[str, Dict],
    selected_id: Optional[str],
    servers: List[Dict],
) -> html.Div:
    """Section 'Wordpress' complète (avec picker serveur)."""
    err = no_server_msg(snapshots, selected_id)
    if err is not None:
        return picker_wrap(servers, selected_id, err)
    return picker_wrap(servers, selected_id, render_wordpress_body(snapshots[selected_id]))
