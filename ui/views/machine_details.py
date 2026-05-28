"""Vue Machine Details : synthèse complète d'un serveur (santé + disk + réseau + processus + WP)."""
from __future__ import annotations

from typing import Dict, List, Optional

from dash import html

from ui.components import H4_STYLE
from ui.helpers import no_server_msg, picker_wrap, status_pill
from ui.theme import COLORS
from ui.views.disk import render_disk_body
from ui.views.health import render_system_health_body
from ui.views.network import render_network_body
from ui.views.processes import render_processes_body
from ui.views.wordpress import render_wordpress_body

_HR = html.Hr(style={
    "margin": "24px 0", "border": "none",
    "borderTop": f"1px solid {COLORS['border']}",
})


def render_machine_details(
    snapshots: Dict[str, Dict],
    selected_id: Optional[str],
    servers: List[Dict],
) -> html.Div:
    """
    Section 'Machine Details' : regroupe toutes les vues per-server
    (santé système, disque, réseau, processus, Wordpress) en une page.
    """
    err = no_server_msg(snapshots, selected_id)
    if err is not None:
        return picker_wrap(servers, selected_id, err)

    snap = snapshots[selected_id]
    nickname = snap["server"].get("nickname") or selected_id
    pill = status_pill(snap.get("status", "down"))

    title = html.Div(
        style={"display": "flex", "alignItems": "center",
               "justifyContent": "space-between", "margin": "4px 0 14px 0"},
        children=[
            html.H3(f"Machine details — {nickname}", style={
                "margin": "0", "color": COLORS["text_strong"],
                "fontSize": "1.15em", "fontWeight": "600",
            }),
            html.Span(pill["label"], style={
                "fontSize": "0.7em", "fontWeight": "700",
                "padding": "4px 12px", "borderRadius": "999px",
                "backgroundColor": pill["bg"], "color": pill["color"],
                "letterSpacing": "1px",
            }),
        ]
    )

    return picker_wrap(servers, selected_id, html.Div([
        title,
        html.Div(render_system_health_body(snap)),
        _HR,
        html.H4("Disk usage", style={**H4_STYLE, "fontSize": "1em", "marginBottom": "12px"}),
        render_disk_body(snap),
        _HR,
        html.H4("Network traffic", style={**H4_STYLE, "fontSize": "1em", "marginBottom": "12px"}),
        render_network_body(snap),
        _HR,
        html.H4("Top processes", style={**H4_STYLE, "fontSize": "1em", "marginBottom": "12px"}),
        render_processes_body(snap),
        _HR,
        html.H4("Wordpress logs", style={**H4_STYLE, "fontSize": "1em", "marginBottom": "12px"}),
        render_wordpress_body(snap),
    ]))
