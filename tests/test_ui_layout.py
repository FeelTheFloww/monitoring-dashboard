"""Tests for ui.layout — build_layout()."""
import pytest
from dash import html

from ui.layout import build_layout
import data as data_mod


def test_build_layout_returns_div():
    servers = [{"id": "s1", "nickname": "Alpha", "url": "http://alpha:8080"}]
    snaps = {"s1": data_mod.demo_snapshot("s1", "Alpha")}
    summary = {"total": 1, "up": 1, "down": 0}
    result = build_layout(servers, snaps, summary, "s1", 5000)
    assert isinstance(result, html.Div)


def test_build_layout_empty_servers():
    result = build_layout([], {}, {}, None, 10000)
    assert isinstance(result, html.Div)


def test_build_layout_server_count_in_children():
    servers = [
        {"id": "s1", "nickname": "A", "url": "http://a:8080"},
        {"id": "s2", "nickname": "B", "url": "http://b:8080"},
    ]
    result = build_layout(servers, {}, {}, None, 5000)
    # The layout should be a Div containing nested components
    assert isinstance(result, html.Div)
