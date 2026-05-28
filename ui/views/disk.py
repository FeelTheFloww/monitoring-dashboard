"""Vue Disk Usage : métriques + graphique en anneau."""
from __future__ import annotations

from typing import Dict, List, Optional

import plotly.graph_objects as go
from dash import dcc, html

from ui.components import CARD_STYLE, H4_STYLE, empty_state
from ui.helpers import no_server_msg, picker_wrap
from ui.theme import COLORS


def render_disk_body(snap: Dict) -> html.Div:
    """Corps de la vue Disk : cartes total/utilisé/libre/% + camembert."""
    disk = snap["metrics"].get("disk", {})
    unit = disk.get("unit", "GB")

    def info(label: str, value: str, color: str | None = None) -> html.Div:
        return html.Div(style=CARD_STYLE, children=[
            html.P(label, style={
                "color": COLORS["text_dim"], "fontSize": "0.72em",
                "margin": "0 0 8px 0", "fontWeight": "600",
                "letterSpacing": "1px", "textTransform": "uppercase",
            }),
            html.P(value, style={
                "color": color or COLORS["text_strong"],
                "fontSize": "1.3em", "fontWeight": "700", "margin": "0",
            }),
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
                    hovertemplate="<b>%{label}</b><br>%{value:.1f} " + unit + "<extra></extra>",
                )],
                layout=go.Layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color=COLORS["text_dark"], size=12, family="Inter, sans-serif"),
                    height=320, margin=dict(l=20, r=20, t=20, b=20),
                    showlegend=False,
                )
            ),
            config={"displayModeBar": False, "responsive": True},
            style={"height": "360px"},
        ),
    ])

    return html.Div([cards, pie])


def render_disk(
    snapshots: Dict[str, Dict],
    selected_id: Optional[str],
    servers: List[Dict],
) -> html.Div:
    """Section 'Disk Usage' complète (avec picker serveur)."""
    err = no_server_msg(snapshots, selected_id)
    if err is not None:
        return picker_wrap(servers, selected_id, err)
    return picker_wrap(servers, selected_id, render_disk_body(snapshots[selected_id]))
