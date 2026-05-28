"""Vues Alerts & Events et Error Management."""
from __future__ import annotations

from typing import Dict, List

from dash import html

from ui.components import alert_card, empty_state
from ui.theme import COLORS


# ---------------------------------------------------------------------------
# Calcul des alertes
# ---------------------------------------------------------------------------

def _compute_alerts(snapshots: Dict[str, Dict]) -> List[Dict]:
    """Parcourt les snapshots et génère une liste d'alertes actives."""
    alerts = []
    for sid, snap in (snapshots or {}).items():
        name = snap["server"].get("nickname") or sid
        status = snap.get("status")
        ts = (snap.get("polled_at") or "")[11:19]

        if status == "down":
            alerts.append({
                "title": "Server unreachable",
                "subtitle": f"{name} — {snap.get('error') or 'no response'}",
                "time": ts,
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
                            "time": ts, "severity": "critical"})
        elif cpu is not None and cpu > 70:
            alerts.append({"title": "Elevated CPU usage",
                            "subtitle": f"{name} — CPU at {cpu:.1f}%",
                            "time": ts, "severity": "warning"})

        if ram is not None and ram > 90:
            alerts.append({"title": "RAM threshold exceeded",
                            "subtitle": f"{name} — RAM at {ram:.1f}%",
                            "time": ts, "severity": "critical"})
        elif ram is not None and ram > 70:
            alerts.append({"title": "RAM usage elevated",
                            "subtitle": f"{name} — RAM at {ram:.1f}%",
                            "time": ts, "severity": "warning"})

        if disk is not None and disk > 90:
            alerts.append({"title": "Disk nearly full",
                            "subtitle": f"{name} — disk at {disk:.1f}%",
                            "time": ts, "severity": "warning"})

    return alerts


# ---------------------------------------------------------------------------
# Vues
# ---------------------------------------------------------------------------

def render_alerts(snapshots: Dict[str, Dict]) -> html.Div:
    """Section 'Alerts & Events' : liste les alertes actives sur tous les serveurs."""
    alerts = _compute_alerts(snapshots)
    title = html.H3("Alerts & events", style={
        "marginBottom": "18px", "color": COLORS["text_strong"],
        "fontSize": "1.15em", "fontWeight": "600",
    })
    if not alerts:
        return html.Div([title, empty_state("All systems nominal",
                                             "No active alerts on monitored servers.", icon="✓")])
    return html.Div([
        title,
        html.Div(
            style={"display": "flex", "flexDirection": "column", "gap": "10px"},
            children=[
                alert_card(a["title"], a["subtitle"], a["time"], a["severity"])
                for a in alerts
            ]
        )
    ])


def render_errors(snapshots: Dict[str, Dict]) -> html.Div:
    """Section 'Error Management' : liste les serveurs en erreur de connexion."""
    items = []
    for sid, snap in (snapshots or {}).items():
        if snap.get("status") == "down" and snap.get("error"):
            items.append(alert_card(
                f"Server '{snap['server'].get('nickname', sid)}' down",
                snap.get("error", "Unknown error"),
                (snap.get("polled_at") or "")[11:19],
                "critical",
            ))

    title = html.H3("Error management", style={
        "marginBottom": "18px", "color": COLORS["text_strong"],
        "fontSize": "1.15em", "fontWeight": "600",
    })
    if not items:
        return html.Div([title, empty_state("No errors detected",
                                             "Connection errors will appear here.", icon="✓")])
    return html.Div([
        title,
        html.Div(style={"display": "flex", "flexDirection": "column", "gap": "10px"},
                 children=items),
    ])
