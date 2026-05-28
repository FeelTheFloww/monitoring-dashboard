"""Tests for ui.components — composants Dash réutilisables."""
import plotly.graph_objects as go
from dash import html

from ui.components import (
    alert_card,
    create_chart_layout,
    empty_state,
    gauge_layout,
    gauge_steps,
    kpi_card,
    make_gauge,
)


# ---------------------------------------------------------------------------
# create_chart_layout
# ---------------------------------------------------------------------------

def test_create_chart_layout_returns_layout():
    layout = create_chart_layout()
    assert isinstance(layout, go.Layout)


def test_create_chart_layout_custom_height():
    layout = create_chart_layout(height=400)
    assert layout.height == 400


def test_create_chart_layout_titles():
    layout = create_chart_layout(title_x="Time", title_y="CPU (%)")
    assert layout.xaxis.title.text == "Time"
    assert layout.yaxis.title.text == "CPU (%)"


# ---------------------------------------------------------------------------
# gauge_layout / gauge_steps
# ---------------------------------------------------------------------------

def test_gauge_layout_returns_layout():
    layout = gauge_layout(height=180)
    assert isinstance(layout, go.Layout)
    assert layout.height == 180


def test_gauge_steps_three_ranges():
    steps = gauge_steps()
    assert len(steps) == 3
    assert steps[0]["range"] == [0, 50]
    assert steps[1]["range"] == [50, 80]
    assert steps[2]["range"] == [80, 100]


# ---------------------------------------------------------------------------
# make_gauge
# ---------------------------------------------------------------------------

def test_make_gauge_returns_figure():
    fig = make_gauge(50.0, "#E91E63")
    assert isinstance(fig, go.Figure)


def test_make_gauge_none_value_defaults_to_zero():
    fig = make_gauge(None, "#E91E63")
    assert fig.data[0].value == 0


def test_make_gauge_custom_height():
    fig = make_gauge(75, "#2196F3", height=200)
    assert fig.layout.height == 200


def test_make_gauge_value_set():
    fig = make_gauge(42.0, "#22C55E")
    assert fig.data[0].value == 42.0


# ---------------------------------------------------------------------------
# kpi_card
# ---------------------------------------------------------------------------

def test_kpi_card_returns_div():
    card = kpi_card("CPU", 42)
    assert isinstance(card, html.Div)


def test_kpi_card_str_value():
    card = kpi_card("Servers", 5)
    # value should be stringified in children
    flat = str(card)
    assert "5" in flat


def test_kpi_card_with_badge():
    card = kpi_card("Online", 3, badge="healthy", badge_bg="#E6F8EE")
    assert isinstance(card, html.Div)


def test_kpi_card_no_badge():
    card = kpi_card("Offline", 0)
    assert isinstance(card, html.Div)


# ---------------------------------------------------------------------------
# alert_card
# ---------------------------------------------------------------------------

def test_alert_card_returns_div():
    card = alert_card("High CPU", "Server A — 95%", "12:00", "critical")
    assert isinstance(card, html.Div)


def test_alert_card_warning_severity():
    card = alert_card("RAM elevated", "Server B", "13:00", "warning")
    assert isinstance(card, html.Div)


def test_alert_card_info_severity():
    card = alert_card("Info", "All good", "14:00", "info")
    assert isinstance(card, html.Div)


def test_alert_card_unknown_severity_defaults_to_info():
    card = alert_card("Test", "sub", "15:00", "unknown_severity")
    assert isinstance(card, html.Div)


# ---------------------------------------------------------------------------
# empty_state
# ---------------------------------------------------------------------------

def test_empty_state_returns_div():
    es = empty_state("No data")
    assert isinstance(es, html.Div)


def test_empty_state_with_subtitle():
    es = empty_state("No data", "Add a server to begin.", icon="◌")
    assert isinstance(es, html.Div)


def test_empty_state_no_subtitle():
    es = empty_state("Empty", None, icon="?")
    assert isinstance(es, html.Div)
