"""Vue Network : métriques bytes/packets + graphiques en barres."""
from __future__ import annotations

from typing import Dict, List, Optional

import plotly.graph_objects as go
from dash import dcc, html

from ui.components import CARD_STYLE, H4_STYLE, create_chart_layout
from ui.helpers import no_server_msg, picker_wrap
from ui.theme import COLORS


def render_network_body(snap: Dict) -> html.Div:
    """Corps de la vue Network : 4 métriques + 2 graphiques en barres."""
    net = snap["metrics"].get("network", {})
    bytes_unit = net.get("bytes_unit", "GB")
    pkts_unit = net.get("packets_unit", "millions")

    def info(label: str, value: str, color: str) -> html.Div:
        return html.Div(style=CARD_STYLE, children=[
            html.P(label, style={
                "color": COLORS["text_dim"], "fontSize": "0.72em",
                "margin": "0 0 8px 0", "fontWeight": "600",
                "letterSpacing": "1px", "textTransform": "uppercase",
            }),
            html.P(value, style={
                "color": color, "fontSize": "1.2em", "fontWeight": "700", "margin": "0",
            }),
        ])

    cards = html.Div(
        style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)",
               "gap": "16px", "marginBottom": "16px"},
        children=[
            info("Bytes sent", f"{net.get('bytes_sent', 0)} {bytes_unit}", COLORS["primary"]),
            info("Bytes received", f"{net.get('bytes_recv', 0)} {bytes_unit}", COLORS["secondary"]),
            info("Packets sent", f"{net.get('packets_sent', 0)} {pkts_unit}", COLORS["warning"]),
            info("Packets received", f"{net.get('packets_recv', 0)} {pkts_unit}", COLORS["info"]),
        ]
    )

    bars = html.Div(
        style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px"},
        children=[
            html.Div(style=CARD_STYLE, children=[
                html.H4("Bytes traffic", style=H4_STYLE),
                dcc.Graph(
                    figure=go.Figure(
                        data=[go.Bar(
                            x=["Sent", "Received"],
                            y=[net.get("bytes_sent", 0), net.get("bytes_recv", 0)],
                            marker=dict(color=[COLORS["primary"], COLORS["secondary"]]),
                        )],
                        layout=create_chart_layout(
                            title_x="", title_y=f"Bytes ({bytes_unit})", height=260
                        ),
                    ),
                    config={"displayModeBar": False, "responsive": True},
                    style={"height": "300px"},
                ),
            ]),
            html.Div(style=CARD_STYLE, children=[
                html.H4("Packets traffic", style=H4_STYLE),
                dcc.Graph(
                    figure=go.Figure(
                        data=[go.Bar(
                            x=["Sent", "Received"],
                            y=[net.get("packets_sent", 0), net.get("packets_recv", 0)],
                            marker=dict(color=[COLORS["warning"], COLORS["info"]]),
                        )],
                        layout=create_chart_layout(
                            title_x="", title_y=f"Packets ({pkts_unit})", height=260
                        ),
                    ),
                    config={"displayModeBar": False, "responsive": True},
                    style={"height": "300px"},
                ),
            ]),
        ]
    )

    return html.Div([cards, bars])


def render_network(
    snapshots: Dict[str, Dict],
    selected_id: Optional[str],
    servers: List[Dict],
) -> html.Div:
    """Section 'Network' complète (avec picker serveur)."""
    err = no_server_msg(snapshots, selected_id)
    if err is not None:
        return picker_wrap(servers, selected_id, err)
    return picker_wrap(servers, selected_id, render_network_body(snapshots[selected_id]))
