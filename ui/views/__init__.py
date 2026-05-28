"""Package ui.views — dispatcher render_section et ré-exports."""
from __future__ import annotations

from typing import Dict, List, Optional

from ui.views.alerts import render_alerts, render_errors
from ui.views.disk import render_disk
from ui.views.health import render_system_health
from ui.views.machine_details import render_machine_details
from ui.views.network import render_network
from ui.views.overview import render_overview
from ui.views.processes import render_processes
from ui.views.settings import render_settings
from ui.views.wordpress import render_wordpress


def render_section(
    section: str,
    snapshots: Dict,
    summary: Dict,
    selected_id: Optional[str],
    servers: List[Dict],
    refresh_rate_ms: int,
):
    """Dispatch vers la vue correspondant à la section active de la sidebar."""
    dispatch = {
        "overview": lambda: render_overview(snapshots, summary),
        "alerts": lambda: render_alerts(snapshots),
        "errors": lambda: render_errors(snapshots),
        "details": lambda: render_machine_details(snapshots, selected_id, servers),
        "health": lambda: render_system_health(snapshots, selected_id, servers),
        "disk": lambda: render_disk(snapshots, selected_id, servers),
        "network": lambda: render_network(snapshots, selected_id, servers),
        "processes": lambda: render_processes(snapshots, selected_id, servers),
        "wordpress": lambda: render_wordpress(snapshots, selected_id, servers),
        "settings": lambda: render_settings(servers, refresh_rate_ms),
    }
    return dispatch.get(section, dispatch["overview"])()
