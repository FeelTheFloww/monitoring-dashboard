"""Tests for ui.theme — palette et styles constants."""
from ui import theme


def test_colors_keys():
    """COLORS contains all essential palette keys."""
    required = [
        "sidebar_bg", "main_bg", "card_bg", "border", "text_strong",
        "primary", "secondary", "success", "warning", "danger", "info",
    ]
    for key in required:
        assert key in theme.COLORS, f"Missing color key: {key}"


def test_colors_are_strings():
    """All color values are non-empty strings."""
    for key, val in theme.COLORS.items():
        assert isinstance(val, str) and val, f"Color '{key}' is not a non-empty string"


def test_card_style_has_required_css():
    """CARD_STYLE contains the minimum CSS properties."""
    assert "backgroundColor" in theme.CARD_STYLE
    assert "borderRadius" in theme.CARD_STYLE
    assert "boxShadow" in theme.CARD_STYLE


def test_h4_style_typography():
    """H4_STYLE defines font-weight and color."""
    assert "fontWeight" in theme.H4_STYLE
    assert "color" in theme.H4_STYLE
