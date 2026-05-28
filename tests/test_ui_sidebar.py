"""Tests for ui.sidebar — navigation groups, items, build_sidebar."""
from dash import html

from ui.sidebar import (
    ALL_SECTION_IDS,
    SIDEBAR_GROUPS,
    build_sidebar,
    sidebar_item,
    sidebar_item_style,
)


# ---------------------------------------------------------------------------
# Structure de navigation
# ---------------------------------------------------------------------------

def test_sidebar_groups_not_empty():
    assert len(SIDEBAR_GROUPS) > 0


def test_all_section_ids_not_empty():
    assert len(ALL_SECTION_IDS) > 0


def test_all_section_ids_start_with_section():
    for sid in ALL_SECTION_IDS:
        assert sid.startswith("section-"), f"ID '{sid}' does not start with 'section-'"


def test_sidebar_groups_cover_key_sections():
    flat_ids = ALL_SECTION_IDS
    for expected in ["section-overview", "section-health", "section-settings"]:
        assert expected in flat_ids


# ---------------------------------------------------------------------------
# sidebar_item
# ---------------------------------------------------------------------------

def test_sidebar_item_returns_div():
    item = sidebar_item("section-overview", "Overview", "▦")
    assert isinstance(item, html.Div)


def test_sidebar_item_has_correct_id():
    item = sidebar_item("section-overview", "Overview", "▦")
    assert item.id == "section-overview"


def test_sidebar_item_n_clicks_zero():
    item = sidebar_item("section-health", "Health", "◉")
    assert item.n_clicks == 0


# ---------------------------------------------------------------------------
# sidebar_item_style
# ---------------------------------------------------------------------------

def test_sidebar_item_style_active():
    style = sidebar_item_style("section-overview", "section-overview")
    assert "backgroundColor" in style
    assert "borderLeft" in style
    # Active item has a primary border
    assert "transparent" not in style["borderLeft"]


def test_sidebar_item_style_inactive():
    style = sidebar_item_style("section-health", "section-overview")
    assert "transparent" in style["borderLeft"]


def test_sidebar_item_style_returns_dict():
    style = sidebar_item_style("section-disk", "section-network")
    assert isinstance(style, dict)


# ---------------------------------------------------------------------------
# build_sidebar
# ---------------------------------------------------------------------------

def test_build_sidebar_returns_div():
    sidebar = build_sidebar()
    assert isinstance(sidebar, html.Div)


def test_build_sidebar_has_children():
    sidebar = build_sidebar()
    assert sidebar.children is not None and len(sidebar.children) > 0
