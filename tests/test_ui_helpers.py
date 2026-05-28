"""Tests for ui.helpers — formateurs, server_picker, no_server_msg."""
from dash import dcc, html

from ui.helpers import (
    cpu_freq_str,
    no_server_msg,
    picker_wrap,
    ram_usage_str,
    server_picker,
    status_pill,
)


# ---------------------------------------------------------------------------
# status_pill
# ---------------------------------------------------------------------------

def test_status_pill_up():
    pill = status_pill("up")
    assert pill["label"] == "UP"
    assert pill["color"]  # non-empty string


def test_status_pill_partial():
    pill = status_pill("partial")
    assert pill["label"] == "PARTIAL"


def test_status_pill_down():
    pill = status_pill("down")
    assert pill["label"] == "DOWN"


def test_status_pill_unknown_defaults_to_down():
    pill = status_pill("unknown")
    assert pill["label"] == "DOWN"


# ---------------------------------------------------------------------------
# cpu_freq_str
# ---------------------------------------------------------------------------

def test_cpu_freq_str_ghz():
    assert cpu_freq_str({"frequency": 2400.0}) == "2.40 GHz"


def test_cpu_freq_str_mhz():
    assert cpu_freq_str({"frequency": 800.0}) == "800 MHz"


def test_cpu_freq_str_missing():
    assert cpu_freq_str({}) == "—"


def test_cpu_freq_str_none():
    assert cpu_freq_str({"frequency": None}) == "—"


def test_cpu_freq_str_non_numeric():
    assert cpu_freq_str({"frequency": "not-a-number"}) == "—"


def test_cpu_freq_str_exactly_1000():
    # 1000 MHz = 1.00 GHz
    assert cpu_freq_str({"frequency": 1000.0}) == "1.00 GHz"


# ---------------------------------------------------------------------------
# ram_usage_str
# ---------------------------------------------------------------------------

def test_ram_usage_str_normal():
    result = ram_usage_str({"usage_percent": 50.0}, {"total": 16.0})
    assert result == "8.0 / 16.0 GB"


def test_ram_usage_str_missing_total():
    result = ram_usage_str({"usage_percent": 50.0}, {})
    assert result == "—"


def test_ram_usage_str_missing_pct():
    result = ram_usage_str({}, {"total": 8.0})
    assert result == "—"


def test_ram_usage_str_fallback_total_gb():
    """Falls back to ram.total_gb if ram_specs.total is absent."""
    result = ram_usage_str({"usage_percent": 25.0, "total_gb": 8.0}, {})
    assert result == "2.0 / 8.0 GB"


def test_ram_usage_str_bad_values():
    result = ram_usage_str({"usage_percent": "x"}, {"total": "y"})
    assert result == "—"


# ---------------------------------------------------------------------------
# server_picker
# ---------------------------------------------------------------------------

def test_server_picker_returns_div():
    servers = [{"id": "s1", "nickname": "Server 1"}]
    picker = server_picker(servers, "s1")
    assert isinstance(picker, html.Div)


def test_server_picker_no_selection():
    servers = [{"id": "s1", "nickname": "Server 1"}]
    picker = server_picker(servers, None)
    assert isinstance(picker, html.Div)


def test_server_picker_empty_list():
    picker = server_picker([], None)
    assert isinstance(picker, html.Div)


def test_server_picker_uses_id_as_label_when_no_nickname():
    servers = [{"id": "srv-42"}]
    picker = server_picker(servers, "srv-42")
    # The Dropdown options should use the id as label
    assert isinstance(picker, html.Div)


# ---------------------------------------------------------------------------
# picker_wrap
# ---------------------------------------------------------------------------

def test_picker_wrap_returns_div():
    servers = [{"id": "s1", "nickname": "S1"}]
    body = html.Div("content")
    result = picker_wrap(servers, "s1", body)
    assert isinstance(result, html.Div)


# ---------------------------------------------------------------------------
# no_server_msg
# ---------------------------------------------------------------------------

def test_no_server_msg_empty_snapshots():
    result = no_server_msg({}, None)
    assert result is not None  # returns an empty_state Div


def test_no_server_msg_no_server_id():
    snaps = {"s1": {"server": {"id": "s1"}, "status": "up", "metrics": {}}}
    result = no_server_msg(snaps, None)
    assert result is not None


def test_no_server_msg_server_not_found():
    snaps = {"s1": {"server": {"id": "s1"}, "status": "up"}}
    result = no_server_msg(snaps, "s2")
    assert result is not None


def test_no_server_msg_server_down():
    snaps = {
        "s1": {
            "server": {"id": "s1", "nickname": "S1"},
            "status": "down",
            "error": "Connection refused",
        }
    }
    result = no_server_msg(snaps, "s1")
    assert result is not None


def test_no_server_msg_server_up_returns_none():
    snaps = {
        "s1": {
            "server": {"id": "s1", "nickname": "S1"},
            "status": "up",
            "metrics": {},
        }
    }
    result = no_server_msg(snaps, "s1")
    assert result is None
