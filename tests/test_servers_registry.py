"""Unit tests for the servers registry (persisted list of monitored servers)."""
import pytest

import servers_registry


@pytest.fixture(autouse=True)
def temp_registry(tmp_path, monkeypatch):
    """Redirect the servers.json file to a temporary path for each test."""
    fake = tmp_path / "servers.json"
    monkeypatch.setattr(servers_registry, "REGISTRY_PATH", fake)
    return fake


def test_load_servers_empty():
    """An absent registry file behaves as an empty list."""
    assert servers_registry.load_servers() == []


def test_add_and_get_server():
    """add_server slugifies the nickname and get_server retrieves it."""
    srv = servers_registry.add_server("Lancelot", "http://lancelot:8000")
    assert srv["id"] == "lancelot"
    assert servers_registry.get_server("lancelot")["url"] == "http://lancelot:8000"
    assert len(servers_registry.load_servers()) == 1


def test_add_duplicate_raises():
    """Adding two servers with the same id raises ValueError."""
    servers_registry.add_server("Node", "http://node:8000")
    with pytest.raises(ValueError):
        servers_registry.add_server("Node", "http://node:8000")


def test_add_invalid_url_raises():
    """An invalid URL is rejected."""
    with pytest.raises(ValueError):
        servers_registry.add_server("Bad", "not-a-url")


def test_add_empty_nickname_raises():
    """An empty nickname is rejected."""
    with pytest.raises(ValueError):
        servers_registry.add_server("", "http://x:8000")


def test_remove_server():
    """remove_server returns True once, then False when already gone."""
    servers_registry.add_server("Temp", "http://temp:8000")
    assert servers_registry.remove_server("temp") is True
    assert servers_registry.remove_server("temp") is False


def test_update_server():
    """update_server changes fields and returns None for unknown ids."""
    servers_registry.add_server("Old", "http://old:8000")
    updated = servers_registry.update_server("old", nickname="New")
    assert updated["nickname"] == "New"
    assert servers_registry.update_server("missing", nickname="X") is None
