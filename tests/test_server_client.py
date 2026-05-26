"""Unit tests for the HTTP client.

The client points at a closed local port, so every request fails: we check
that the fallback (default) values are returned and nothing raises.
"""
from server_client import MonitoringServerClient

client = MonitoringServerClient(base_url="http://127.0.0.1:9")


def test_make_request_returns_none_on_error():
    """A failed request returns None instead of raising."""
    assert client._make_request("/whatever") is None


def test_is_server_running_false():
    """An unreachable server is reported as not running."""
    assert client.is_server_running() is False


def test_system_info_fallback():
    """get_system_info returns the default payload when offline."""
    info = client.get_system_info()
    assert info["health"] is False
    assert info["hostname"] == "Unknown"


def test_cpu_usage_fallback():
    """get_cpu_usage returns an empty list when offline."""
    assert client.get_cpu_usage() == []


def test_cpu_specs_fallback():
    """get_cpu_specs returns default specs when offline."""
    specs = client.get_cpu_specs()
    assert specs["cores"] == 0
    assert specs["processor_name"] == "Unknown"


def test_ram_usage_fallback():
    """get_ram_usage returns a default usage when offline."""
    assert client.get_ram_usage() == {"usage": "0%"}


def test_disk_usage_fallback():
    """get_disk_usage returns default disk values when offline."""
    disk = client.get_disk_usage()
    assert disk["unit"] == "GB"
    assert disk["percent"] == 0


def test_network_traffic_fallback():
    """get_network_traffic returns default traffic values when offline."""
    net = client.get_network_traffic()
    assert net["bytes_sent"] == 0


def test_history_fallbacks():
    """History endpoints return empty lists when offline."""
    assert client.get_cpu_history() == []
    assert client.get_ram_history() == []


def test_optional_endpoints_none():
    """Optional endpoints return None when the route is unavailable."""
    assert client.get_top_processes() is None
    assert client.get_wordpress_stats() is None
