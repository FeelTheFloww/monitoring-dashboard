"""Tests for all ui.views — rendu des sections du dashboard."""
import pytest
from dash import html

import data as data_mod
from ui.views import render_section
from ui.views.alerts import _compute_alerts, render_alerts, render_errors
from ui.views.disk import render_disk, render_disk_body
from ui.views.health import render_system_health, render_system_health_body
from ui.views.machine_details import render_machine_details
from ui.views.network import render_network, render_network_body
from ui.views.overview import render_overview
from ui.views.processes import render_processes, render_processes_body
from ui.views.settings import render_settings
from ui.views.wordpress import render_wordpress, render_wordpress_body


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def snap():
    """Snapshot complet d'un serveur fictif (statut UP)."""
    return data_mod.demo_snapshot("srv-1", "Test Server")


@pytest.fixture
def snapshots(snap):
    return {"srv-1": snap}


@pytest.fixture
def servers():
    return [{"id": "srv-1", "nickname": "Test Server", "url": "http://test:8080"}]


@pytest.fixture
def summary():
    return {"total": 1, "up": 1, "down": 0, "warning": 0, "critical": 0, "avg_cpu": 42.0}


# ---------------------------------------------------------------------------
# Overview
# ---------------------------------------------------------------------------

def test_render_overview_returns_div(snapshots, summary):
    result = render_overview(snapshots, summary)
    assert isinstance(result, html.Div)


def test_render_overview_empty_snapshots(summary):
    result = render_overview({}, summary)
    assert isinstance(result, html.Div)


def test_render_overview_multiple_servers(summary):
    snaps = {
        "s1": data_mod.demo_snapshot("s1", "Alpha"),
        "s2": data_mod.demo_snapshot("s2", "Beta"),
    }
    result = render_overview(snaps, summary)
    assert isinstance(result, html.Div)


# ---------------------------------------------------------------------------
# Alerts & Errors
# ---------------------------------------------------------------------------

def test_render_alerts_no_alerts():
    snap = data_mod.demo_snapshot()
    result = render_alerts({"s": snap})
    assert isinstance(result, html.Div)


def test_render_alerts_empty_snapshots():
    result = render_alerts({})
    assert isinstance(result, html.Div)


def test_render_errors_no_errors():
    snap = data_mod.demo_snapshot()
    result = render_errors({"s": snap})
    assert isinstance(result, html.Div)


def test_render_errors_empty():
    result = render_errors({})
    assert isinstance(result, html.Div)


def test_compute_alerts_down_server():
    snap = data_mod.demo_snapshot("x", "X")
    snap["status"] = "down"
    snap["error"] = "Connection refused"
    alerts = _compute_alerts({"x": snap})
    assert any(a["severity"] == "critical" for a in alerts)


def test_compute_alerts_high_cpu():
    snap = data_mod.demo_snapshot()
    snap["metrics"]["cpu"]["usage_avg"] = 95.0
    alerts = _compute_alerts({"s": snap})
    assert any("CPU" in a["title"] for a in alerts)


def test_compute_alerts_warning_cpu():
    snap = data_mod.demo_snapshot()
    snap["metrics"]["cpu"]["usage_avg"] = 75.0
    alerts = _compute_alerts({"s": snap})
    assert any(a["severity"] == "warning" for a in alerts)


def test_compute_alerts_high_ram():
    snap = data_mod.demo_snapshot()
    snap["metrics"]["ram"]["usage_percent"] = 92.0
    alerts = _compute_alerts({"s": snap})
    assert any("RAM" in a["title"] for a in alerts)


def test_compute_alerts_warning_ram():
    snap = data_mod.demo_snapshot()
    snap["metrics"]["ram"]["usage_percent"] = 75.0
    alerts = _compute_alerts({"s": snap})
    assert any(a["severity"] == "warning" for a in alerts)


def test_compute_alerts_high_disk():
    snap = data_mod.demo_snapshot()
    snap["metrics"]["disk"]["percent"] = 93.0
    alerts = _compute_alerts({"s": snap})
    assert any("Disk" in a["title"] or "disk" in a["subtitle"] for a in alerts)


def test_compute_alerts_nominal():
    snap = data_mod.demo_snapshot()
    alerts = _compute_alerts({"s": snap})
    # 42% CPU, 56% RAM, 44% disk — no alert expected
    assert alerts == []


def test_render_alerts_with_critical(snapshots):
    snap = data_mod.demo_snapshot()
    snap["status"] = "down"
    snap["error"] = "Timeout"
    result = render_alerts({"x": snap})
    assert isinstance(result, html.Div)


def test_render_errors_with_down_server():
    snap = data_mod.demo_snapshot()
    snap["status"] = "down"
    snap["error"] = "Unreachable"
    result = render_errors({"x": snap})
    assert isinstance(result, html.Div)


# ---------------------------------------------------------------------------
# System Health
# ---------------------------------------------------------------------------

def test_render_system_health_body_returns_div(snap):
    result = render_system_health_body(snap)
    assert isinstance(result, html.Div)


def test_render_system_health_with_server(snapshots, servers):
    result = render_system_health(snapshots, "srv-1", servers)
    assert isinstance(result, html.Div)


def test_render_system_health_no_server_selected(snapshots, servers):
    result = render_system_health(snapshots, None, servers)
    assert isinstance(result, html.Div)


def test_render_system_health_empty_snapshots(servers):
    result = render_system_health({}, "srv-1", servers)
    assert isinstance(result, html.Div)


def test_render_system_health_down_server(servers):
    snap = data_mod.demo_snapshot("s2", "S2")
    snap["status"] = "down"
    snap["error"] = "Unreachable"
    result = render_system_health({"s2": snap}, "s2", servers)
    assert isinstance(result, html.Div)


def test_render_system_health_with_history(servers):
    """History charts render when data is present."""
    snap = data_mod.demo_snapshot("srv-h", "H")
    snap["metrics"]["history"]["cpu"] = [
        {"timestamp": "2024-01-01T00:00:00", "value": 30},
        {"timestamp": "2024-01-01T00:01:00", "value": 35},
    ]
    snap["metrics"]["history"]["ram"] = [
        {"timestamp": "2024-01-01T00:00:00", "value": 50},
    ]
    result = render_system_health({"srv-h": snap}, "srv-h", [{"id": "srv-h", "nickname": "H"}])
    assert isinstance(result, html.Div)


# ---------------------------------------------------------------------------
# Disk
# ---------------------------------------------------------------------------

def test_render_disk_body_returns_div(snap):
    result = render_disk_body(snap)
    assert isinstance(result, html.Div)


def test_render_disk_with_server(snapshots, servers):
    result = render_disk(snapshots, "srv-1", servers)
    assert isinstance(result, html.Div)


def test_render_disk_empty_snapshots(servers):
    result = render_disk({}, "srv-1", servers)
    assert isinstance(result, html.Div)


# ---------------------------------------------------------------------------
# Network
# ---------------------------------------------------------------------------

def test_render_network_body_returns_div(snap):
    result = render_network_body(snap)
    assert isinstance(result, html.Div)


def test_render_network_with_server(snapshots, servers):
    result = render_network(snapshots, "srv-1", servers)
    assert isinstance(result, html.Div)


def test_render_network_empty_snapshots(servers):
    result = render_network({}, "srv-1", servers)
    assert isinstance(result, html.Div)


# ---------------------------------------------------------------------------
# Top Processes
# ---------------------------------------------------------------------------

def test_render_processes_body_no_endpoint(snap):
    """None means endpoint not available."""
    snap["metrics"]["top_processes"] = None
    result = render_processes_body(snap)
    assert isinstance(result, html.Div)


def test_render_processes_body_empty_list(snap):
    snap["metrics"]["top_processes"] = []
    result = render_processes_body(snap)
    assert isinstance(result, html.Div)


def test_render_processes_body_with_data(snap):
    snap["metrics"]["top_processes"] = [
        {"pid": 1, "name": "python", "username": "root",
         "cpu_percent": 5.2, "memory_percent": 1.3},
        {"pid": 2, "name": "nginx", "username": "www-data",
         "cpu_percent": 0.1, "memory_percent": 0.5},
    ]
    result = render_processes_body(snap)
    assert isinstance(result, html.Div)


def test_render_processes_with_server(snapshots, servers):
    result = render_processes(snapshots, "srv-1", servers)
    assert isinstance(result, html.Div)


def test_render_processes_empty_snapshots(servers):
    result = render_processes({}, "srv-1", servers)
    assert isinstance(result, html.Div)


# ---------------------------------------------------------------------------
# Wordpress
# ---------------------------------------------------------------------------

def test_render_wordpress_body_no_endpoint(snap):
    """None means endpoint not available."""
    snap["metrics"]["wordpress"] = None
    result = render_wordpress_body(snap)
    assert isinstance(result, html.Div)


def test_render_wordpress_body_with_data(snap):
    snap["metrics"]["wordpress"] = {
        "UNIQUE_IPS": 42,
        "ERROR": 3,
        "INFO": 100,
        "TOP_IPS": [["1.2.3.4", 20], ["5.6.7.8", 10]],
        "TOP_PAGES": [["/index.php", 50], ["/wp-admin", 10]],
        "LAST_ERRORS": ["404 /missing", "500 /crash"],
    }
    result = render_wordpress_body(snap)
    assert isinstance(result, html.Div)


def test_render_wordpress_body_empty_top_pages(snap):
    snap["metrics"]["wordpress"] = {
        "UNIQUE_IPS": 0, "ERROR": 0, "INFO": 0,
        "TOP_IPS": [], "TOP_PAGES": [], "LAST_ERRORS": [],
    }
    result = render_wordpress_body(snap)
    assert isinstance(result, html.Div)


def test_render_wordpress_with_server(snapshots, servers):
    result = render_wordpress(snapshots, "srv-1", servers)
    assert isinstance(result, html.Div)


def test_render_wordpress_empty_snapshots(servers):
    result = render_wordpress({}, "srv-1", servers)
    assert isinstance(result, html.Div)


# ---------------------------------------------------------------------------
# Machine Details
# ---------------------------------------------------------------------------

def test_render_machine_details_returns_div(snapshots, servers):
    result = render_machine_details(snapshots, "srv-1", servers)
    assert isinstance(result, html.Div)


def test_render_machine_details_no_server(snapshots, servers):
    result = render_machine_details(snapshots, None, servers)
    assert isinstance(result, html.Div)


def test_render_machine_details_empty_snapshots(servers):
    result = render_machine_details({}, "srv-1", servers)
    assert isinstance(result, html.Div)


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

def test_render_settings_returns_div():
    servers = [{"id": "s1", "nickname": "Alpha", "url": "http://alpha:8080"}]
    result = render_settings(servers, 5000)
    assert isinstance(result, html.Div)


def test_render_settings_no_servers():
    result = render_settings([], 5000)
    assert isinstance(result, html.Div)


def test_render_settings_multiple_servers():
    servers = [
        {"id": "s1", "nickname": "A", "url": "http://a:8080"},
        {"id": "s2", "nickname": "B", "url": "http://b:8080"},
    ]
    result = render_settings(servers, 10000)
    assert isinstance(result, html.Div)


# ---------------------------------------------------------------------------
# render_section dispatcher
# ---------------------------------------------------------------------------

def test_render_section_overview(snapshots, summary, servers):
    result = render_section("overview", snapshots, summary, "srv-1", servers, 5000)
    assert isinstance(result, html.Div)


def test_render_section_alerts(snapshots, summary, servers):
    result = render_section("alerts", snapshots, summary, "srv-1", servers, 5000)
    assert isinstance(result, html.Div)


def test_render_section_errors(snapshots, summary, servers):
    result = render_section("errors", snapshots, summary, "srv-1", servers, 5000)
    assert isinstance(result, html.Div)


def test_render_section_health(snapshots, summary, servers):
    result = render_section("health", snapshots, summary, "srv-1", servers, 5000)
    assert isinstance(result, html.Div)


def test_render_section_disk(snapshots, summary, servers):
    result = render_section("disk", snapshots, summary, "srv-1", servers, 5000)
    assert isinstance(result, html.Div)


def test_render_section_network(snapshots, summary, servers):
    result = render_section("network", snapshots, summary, "srv-1", servers, 5000)
    assert isinstance(result, html.Div)


def test_render_section_processes(snapshots, summary, servers):
    result = render_section("processes", snapshots, summary, "srv-1", servers, 5000)
    assert isinstance(result, html.Div)


def test_render_section_wordpress(snapshots, summary, servers):
    result = render_section("wordpress", snapshots, summary, "srv-1", servers, 5000)
    assert isinstance(result, html.Div)


def test_render_section_settings(snapshots, summary, servers):
    result = render_section("settings", snapshots, summary, "srv-1", servers, 5000)
    assert isinstance(result, html.Div)


def test_render_section_details(snapshots, summary, servers):
    result = render_section("details", snapshots, summary, "srv-1", servers, 5000)
    assert isinstance(result, html.Div)


def test_render_section_unknown_falls_back_to_overview(snapshots, summary, servers):
    result = render_section("nonexistent", snapshots, summary, "srv-1", servers, 5000)
    assert isinstance(result, html.Div)
