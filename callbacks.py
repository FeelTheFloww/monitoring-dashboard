"""Callbacks Dash — toute la logique réactive de l'application."""
from __future__ import annotations

from dash import ALL, Input, Output, State, callback, ctx, html, no_update

from polling import poll_all_servers, summarize
from servers_registry import add_server, load_servers, remove_server
from ui.sidebar import ALL_SECTION_IDS, sidebar_item_style
from ui.theme import COLORS
from ui.views import render_section

DEFAULT_REFRESH_MS = 5000


# ---------------------------------------------------------------------------
# 1) Polling périodique des serveurs
# ---------------------------------------------------------------------------

@callback(
    Output("snapshots-store", "data"),
    Output("summary-store", "data"),
    Output("servers-store", "data"),
    Output("header-servers-count", "children"),
    Input("poll-interval", "n_intervals"),
)
def on_poll(_n: int):
    """Rafraîchit les snapshots, le résumé et le compteur de serveurs."""
    servers = load_servers()
    snaps = poll_all_servers(servers)
    summary = summarize(snaps)
    return snaps, summary, servers, f"{len(servers)} servers"


# ---------------------------------------------------------------------------
# 2) Sélection d'une section dans la sidebar
# ---------------------------------------------------------------------------

_SECTION_MAP = {
    "section-overview": "overview",
    "section-alerts": "alerts",
    "section-errors": "errors",
    "section-details": "details",
    "section-health": "health",
    "section-disk": "disk",
    "section-network": "network",
    "section-processes": "processes",
    "section-wordpress": "wordpress",
    "section-settings": "settings",
}


@callback(
    Output("current-section", "data"),
    [Input(sec_id, "n_clicks") for sec_id in ALL_SECTION_IDS],
    State("current-section", "data"),
    prevent_initial_call=False,
)
def on_section_click(*args):
    """Met à jour la section active quand l'utilisateur clique dans la sidebar."""
    if not ctx.triggered:
        return "overview"
    trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]
    return _SECTION_MAP.get(trigger_id, args[-1] or "overview")


# ---------------------------------------------------------------------------
# 3) Styles des items sidebar (actif / inactif)
# ---------------------------------------------------------------------------

@callback(
    [Output(sid, "style") for sid in ALL_SECTION_IDS],
    Input("current-section", "data"),
)
def style_sidebar(current_section_key: str | None):
    """Applique le style actif/inactif sur chaque item de la barre latérale."""
    active = f"section-{current_section_key}" if current_section_key else "section-overview"
    return [sidebar_item_style(sid, active) for sid in ALL_SECTION_IDS]


# ---------------------------------------------------------------------------
# 4) Rendu principal de la zone de contenu
# ---------------------------------------------------------------------------

@callback(
    Output("main-content", "children"),
    Input("current-section", "data"),
    Input("snapshots-store", "data"),
    Input("summary-store", "data"),
    Input("selected-server", "data"),
    Input("servers-store", "data"),
    State("refresh-rate-store", "data"),
)
def render_main(
    section: str | None,
    snapshots: dict | None,
    summary: dict | None,
    selected_id: str | None,
    servers: list | None,
    refresh_rate: int | None,
):
    """Délègue le rendu de la section active."""
    return render_section(
        section or "overview",
        snapshots or {},
        summary or {},
        selected_id,
        servers or [],
        refresh_rate or DEFAULT_REFRESH_MS,
    )


# ---------------------------------------------------------------------------
# 5) Synchronisation du serveur sélectionné via le picker dropdown
# ---------------------------------------------------------------------------

@callback(
    Output("selected-server", "data", allow_duplicate=True),
    Input("server-picker", "value"),
    prevent_initial_call=True,
)
def on_picker_change(value: str | None):
    """Propage le choix du dropdown vers le store 'selected-server'."""
    return value or no_update


# ---------------------------------------------------------------------------
# 6) Clic sur une card Overview → sélectionner + naviguer vers Machine Details
# ---------------------------------------------------------------------------

@callback(
    Output("selected-server", "data", allow_duplicate=True),
    Output("current-section", "data", allow_duplicate=True),
    Input({"type": "server-card", "index": ALL}, "n_clicks"),
    prevent_initial_call=True,
)
def on_card_click(_clicks):
    """Navigue vers Machine Details quand on clique une card serveur."""
    if not ctx.triggered_id or not any(_clicks):
        return no_update, no_update
    sid = ctx.triggered_id.get("index") if isinstance(ctx.triggered_id, dict) else None
    if not sid:
        return no_update, no_update
    return sid, "details"


# ---------------------------------------------------------------------------
# 7) Mise à jour du taux de rafraîchissement
# ---------------------------------------------------------------------------

@callback(
    Output("poll-interval", "interval"),
    Output("refresh-rate-store", "data"),
    Input("refresh-rate-radio", "value"),
    prevent_initial_call=True,
)
def on_refresh_change(value: int | None):
    """Applique le nouveau taux de rafraîchissement sélectionné."""
    if value is None:
        return no_update, no_update
    return value, value


# ---------------------------------------------------------------------------
# 8a) Ajout d'un serveur par URL
# ---------------------------------------------------------------------------

@callback(
    Output("servers-store", "data", allow_duplicate=True),
    Output("add-server-feedback", "children"),
    Output("add-server-nickname", "value"),
    Output("add-server-url", "value"),
    Input("add-server-btn", "n_clicks"),
    State("add-server-nickname", "value"),
    State("add-server-url", "value"),
    prevent_initial_call=True,
)
def on_add_server(n_clicks: int, nickname: str | None, url: str | None):
    """Ajoute un serveur à la liste via son URL."""
    if not n_clicks:
        return no_update, "", no_update, no_update
    try:
        add_server(nickname=nickname or "", url=url or "")
    except ValueError as exc:
        return (no_update,
                html.Span(f"✕ {exc}", style={"color": COLORS["danger"]}),
                no_update, no_update)
    return (load_servers(),
            html.Span(f"✓ '{nickname}' added.", style={"color": COLORS["success"]}),
            "", "")


# ---------------------------------------------------------------------------
# 8b) Déploiement SSH + ajout automatique
# ---------------------------------------------------------------------------

@callback(
    Output("servers-store", "data", allow_duplicate=True),
    Output("add-server-feedback", "children", allow_duplicate=True),
    Input("deploy-server-btn", "n_clicks"),
    State("add-server-nickname", "value"),
    State("ssh-host", "value"),
    State("ssh-port", "value"),
    State("ssh-user", "value"),
    State("ssh-password", "value"),
    State("ssh-agent-port", "value"),
    State("ssh-log-path", "value"),
    prevent_initial_call=True,
)
def on_deploy_server(
    n_clicks: int,
    nickname: str | None,
    host: str | None,
    port: int | None,
    user: str | None,
    password: str | None,
    agent_port: int | None,
    log_path: str | None,
):
    """Déploie l'agent de monitoring via SSH et ajoute le serveur automatiquement."""
    if not n_clicks:
        return no_update, no_update

    from ssh_deploy import DeployConfig, DeployError, deploy

    missing = [
        f for f, v in [("Nickname", nickname), ("SSH Host", host),
                       ("Username", user), ("Password", password)]
        if not v
    ]
    if missing:
        return (no_update,
                html.Span(f"✕ Champs manquants : {', '.join(missing)}",
                          style={"color": COLORS["danger"]}))

    cfg = DeployConfig(
        hostname=host.strip(),
        ssh_port=int(port or 22),
        username=user.strip(),
        password=password,
        nickname=nickname.strip(),
        agent_port=int(agent_port or 8080),
        log_path=(log_path or "/var/log/apache2/other_vhosts_access.log").strip(),
    )

    try:
        agent_url = deploy(cfg)
        add_server(nickname=nickname.strip(), url=agent_url)
    except DeployError as exc:
        return no_update, html.Span(f"✕ {exc}", style={"color": COLORS["danger"]})
    except ValueError as exc:
        return no_update, html.Span(f"✕ {exc}", style={"color": COLORS["danger"]})

    return (load_servers(),
            html.Span(f"✓ '{nickname}' déployé et ajouté ({agent_url})",
                      style={"color": COLORS["success"]}))


# ---------------------------------------------------------------------------
# 9) Suppression d'un serveur
# ---------------------------------------------------------------------------

@callback(
    Output("servers-store", "data", allow_duplicate=True),
    Input({"type": "remove-server-btn", "index": ALL}, "n_clicks"),
    prevent_initial_call=True,
)
def on_remove_server(_clicks):
    """Supprime un serveur de la liste."""
    if not ctx.triggered_id or not any(_clicks):
        return no_update
    sid = ctx.triggered_id.get("index") if isinstance(ctx.triggered_id, dict) else None
    if not sid:
        return no_update
    remove_server(sid)
    return load_servers()
