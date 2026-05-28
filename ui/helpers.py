"""Utilitaires partagés entre les vues : picker serveur, messages d'état, formateurs."""
from __future__ import annotations

from typing import Dict, List, Optional

from dash import dcc, html

from ui.components import empty_state
from ui.theme import COLORS


# ---------------------------------------------------------------------------
# Statut d'un serveur (pill colorée)
# ---------------------------------------------------------------------------

def status_pill(status: str) -> dict:
    """Retourne un dict {color, bg, label} selon le statut du serveur."""
    if status == "up":
        return {"color": COLORS["success"], "bg": COLORS["success_soft"], "label": "UP"}
    if status == "partial":
        return {"color": COLORS["warning"], "bg": COLORS["warning_soft"], "label": "PARTIAL"}
    return {"color": COLORS["danger"], "bg": COLORS["danger_soft"], "label": "DOWN"}


# ---------------------------------------------------------------------------
# Formateurs de métriques
# ---------------------------------------------------------------------------

def processor_name_str(cpu_specs: Dict) -> str:
    """
    Retourne le nom du processeur, ou '—' si l'agent renvoie une chaîne vide.
    Dans un container Linux, `platform.processor()` renvoie souvent "" donc
    on traite la chaîne vide comme une valeur manquante.
    """
    name = (cpu_specs.get("processor_name") or "").strip()
    return name or "—"


def cpu_freq_str(cpu_specs: Dict) -> str:
    """
    Formate la fréquence CPU en MHz ou GHz.

    L'unité de la valeur reçue dépend de l'agent :
      - L'agent v1 renvoie des MHz bruts (ex. 2400.0 → "2.40 GHz").
      - L'agent actuel divise par 1000 et renvoie des GHz (ex. 3.006 → "3.01 GHz").
    On détecte l'unité par l'ordre de grandeur :
      - freq >= 100 → c'est en MHz (les CPU réels ne montent jamais à 100 GHz).
      - freq <  100 → c'est en GHz (les CPU réels ne descendent pas à 100 MHz).
    """
    freq = cpu_specs.get("frequency")
    if not freq:
        return "—"
    try:
        freq = float(freq)
    except (TypeError, ValueError):
        return "—"
    if freq >= 100:
        # Valeur en MHz.
        if freq >= 1000:
            return f"{freq / 1000:.2f} GHz"
        return f"{freq:.0f} MHz"
    # Valeur en GHz.
    return f"{freq:.2f} GHz"


def ram_usage_str(ram: Dict, ram_specs: Dict) -> str:
    """Retourne la chaîne 'X.X / Y.Y GB' d'utilisation RAM."""
    total = ram_specs.get("total") or ram.get("total_gb")
    pct = ram.get("usage_percent")
    if total is None or pct is None:
        return "—"
    try:
        total = float(total)
        used = total * float(pct) / 100.0
    except (TypeError, ValueError):
        return "—"
    return f"{used:.1f} / {total:.1f} GB"


# ---------------------------------------------------------------------------
# Sélecteur de serveur (dropdown réutilisé dans chaque section per-server)
# ---------------------------------------------------------------------------

def server_picker(servers: List[Dict], selected_id: Optional[str]) -> html.Div:
    """Dropdown de sélection de serveur avec son label."""
    options = [
        {"label": s.get("nickname") or s.get("id"), "value": s.get("id")}
        for s in servers
    ]
    return html.Div(
        style={"display": "flex", "alignItems": "center", "gap": "12px",
               "marginBottom": "20px"},
        children=[
            html.Label("Server:", style={
                "color": COLORS["text_dim"], "fontSize": "0.78em",
                "fontWeight": "600", "letterSpacing": "0.6px",
                "textTransform": "uppercase",
            }),
            dcc.Dropdown(
                id="server-picker",
                options=options,
                value=selected_id,
                clearable=False,
                searchable=False,
                style={"width": "260px", "fontSize": "0.9em"},
            ),
        ]
    )


def picker_wrap(servers: List[Dict], selected_id: Optional[str], body) -> html.Div:
    """Enveloppe un contenu de vue avec le picker de serveur en haut."""
    return html.Div([server_picker(servers, selected_id), body])


# ---------------------------------------------------------------------------
# Messages d'état manquant / erreur pour les vues per-server
# ---------------------------------------------------------------------------

def no_server_msg(
    snapshots: Dict[str, Dict],
    server_id: Optional[str],
) -> html.Div | None:
    """
    Retourne un composant d'état vide si la vue ne peut pas s'afficher,
    None sinon (le contenu peut être rendu normalement).
    """
    if not snapshots:
        return empty_state(
            "No servers configured",
            "Add a server in Settings to begin.",
            icon="◌",
        )
    if not server_id:
        return empty_state(
            "Select a server",
            "Use the dropdown above or click a card in Overview.",
            icon="⌖",
        )
    snap = snapshots.get(server_id)
    if not snap:
        return empty_state(
            "Server not found",
            "It may have been removed from Settings.",
            icon="?",
        )
    if snap.get("status") == "down":
        return empty_state(
            f"Server '{snap['server'].get('nickname', server_id)}' is unreachable",
            snap.get("error") or "No response within the timeout.",
            icon="✕",
        )
    return None
