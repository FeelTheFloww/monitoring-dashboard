"""Thème global : couleurs, styles de cartes réutilisables."""
from __future__ import annotations

# ---------------------------------------------------------------------------
# Palette de couleurs
# ---------------------------------------------------------------------------
COLORS: dict = {
    "sidebar_bg": "#0B1929",
    "sidebar_alt": "#102236",
    "main_bg": "#F4F6FA",
    "card_bg": "#ffffff",
    "card_hover": "#fafbfd",
    "elevated": "#ffffff",
    "border": "#E5E9F0",
    "border_soft": "#EEF1F6",
    "divider": "#F0F2F6",
    "text_light": "#ffffff",
    "text_dim": "#8A94A6",
    "text_muted": "#A8B0BD",
    "text_dark": "#1F2937",
    "text_strong": "#0F172A",
    "primary": "#E91E63",
    "primary_soft": "#FCE4EC",
    "secondary": "#2196F3",
    "secondary_soft": "#E3F2FD",
    "accent": "#7C4DFF",
    "success": "#22C55E",
    "success_soft": "#E6F8EE",
    "warning": "#F59E0B",
    "warning_soft": "#FEF4E1",
    "danger": "#EF4444",
    "danger_soft": "#FDECEC",
    "info": "#0EA5E9",
    "chart_grid": "rgba(160, 174, 192, 0.18)",
    "chart_axis": "#CBD5E1",
    "glow_primary": "rgba(233, 30, 99, 0.08)",
    "glow_cyan": "rgba(33, 150, 243, 0.08)",
    "glow_warn": "rgba(245, 158, 11, 0.10)",
    "glow_danger": "rgba(239, 68, 68, 0.10)",
    "glow_success": "rgba(34, 197, 94, 0.10)",
}

# ---------------------------------------------------------------------------
# Styles réutilisables
# ---------------------------------------------------------------------------
CARD_STYLE: dict = {
    "backgroundColor": COLORS["card_bg"],
    "padding": "20px",
    "borderRadius": "10px",
    "border": f"1px solid {COLORS['border']}",
    "boxShadow": "0 1px 2px rgba(15, 23, 42, 0.04), 0 4px 12px rgba(15, 23, 42, 0.04)",
}

H4_STYLE: dict = {
    "margin": "0 0 14px 0",
    "color": COLORS["text_strong"],
    "fontSize": "0.95em",
    "fontWeight": "600",
    "letterSpacing": "0.1px",
}
