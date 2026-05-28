"""Vue Top Processes : tableau des 15 processus les plus consommateurs."""
from __future__ import annotations

from typing import Dict, List, Optional

from dash import html

from ui.components import CARD_STYLE, empty_state
from ui.helpers import no_server_msg, picker_wrap
from ui.theme import COLORS


def render_processes_body(snap: Dict) -> html.Div:
    """Corps de la vue Top Processes : tableau PID/Nom/User/CPU/MEM."""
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
            style={
                "display": "grid",
                "gridTemplateColumns": "60px 1fr 100px 100px 100px",
                "gap": "12px", "alignItems": "center",
                "padding": "10px 14px",
                "borderBottom": f"1px solid {COLORS['border_soft']}",
            },
            children=[
                html.Span(p.get("pid", "?"), style={
                    "fontFamily": "ui-monospace, monospace",
                    "fontSize": "0.85em", "color": COLORS["text_muted"],
                }),
                html.Span(p.get("name", "?"), style={
                    "color": COLORS["text_strong"], "fontSize": "0.9em", "fontWeight": "500",
                }),
                html.Span(p.get("username", "—"), style={
                    "color": COLORS["text_dim"], "fontSize": "0.8em",
                }),
                html.Span(f"{cpu_pct:.1f}%", style={
                    "color": COLORS["primary"], "fontWeight": "700", "textAlign": "right",
                }),
                html.Span(f"{mem_pct:.1f}%", style={
                    "color": COLORS["secondary"], "fontWeight": "700", "textAlign": "right",
                }),
            ]
        ))

    header = html.Div(
        style={
            "display": "grid",
            "gridTemplateColumns": "60px 1fr 100px 100px 100px",
            "gap": "12px", "padding": "10px 14px",
            "backgroundColor": COLORS["main_bg"],
            "borderBottom": f"1px solid {COLORS['border']}",
            "fontSize": "0.7em", "fontWeight": "700",
            "color": COLORS["text_dim"],
            "letterSpacing": "0.8px", "textTransform": "uppercase",
        },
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


def render_processes(
    snapshots: Dict[str, Dict],
    selected_id: Optional[str],
    servers: List[Dict],
) -> html.Div:
    """Section 'Top Processes' complète (avec picker serveur)."""
    err = no_server_msg(snapshots, selected_id)
    if err is not None:
        return picker_wrap(servers, selected_id, err)
    return picker_wrap(servers, selected_id, render_processes_body(snapshots[selected_id]))
