"""Registre persisté des serveurs à monitorer (servers.json, thread-safe)."""
from __future__ import annotations

import json
import logging
import re
import threading
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

REGISTRY_PATH = Path(__file__).parent / "servers.json"
_LOCK = threading.Lock()

_ID_RE = re.compile(r"^[a-zA-Z0-9_\-]{1,64}$")
_URL_RE = re.compile(r"^https?://[^\s]+$")


def _empty_registry() -> Dict:
    return {"servers": []}


def _read_unlocked() -> Dict:
    if not REGISTRY_PATH.exists():
        return _empty_registry()
    try:
        with REGISTRY_PATH.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or "servers" not in data:
            logger.warning("servers.json mal formé, reset au registre vide")
            return _empty_registry()
        return data
    except (json.JSONDecodeError, OSError) as exc:
        logger.error("Lecture servers.json impossible: %s", exc)
        return _empty_registry()


def _write_unlocked(data: Dict) -> None:
    tmp_path = REGISTRY_PATH.with_suffix(".json.tmp")
    with tmp_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    tmp_path.replace(REGISTRY_PATH)


def _validate_server(server: Dict) -> Optional[str]:
    if not isinstance(server, dict):
        return "Le serveur doit être un objet."
    sid = server.get("id", "")
    nickname = server.get("nickname", "")
    url = server.get("url", "")
    if not isinstance(sid, str) or not _ID_RE.match(sid):
        return "ID invalide (lettres, chiffres, tirets, underscore ; max 64)."
    if not isinstance(nickname, str) or not nickname.strip():
        return "Nickname requis."
    if not isinstance(url, str) or not _URL_RE.match(url.strip()):
        return "URL invalide (doit commencer par http:// ou https://)."
    return None


def load_servers() -> List[Dict]:
    with _LOCK:
        return list(_read_unlocked().get("servers", []))


def get_server(server_id: str) -> Optional[Dict]:
    for s in load_servers():
        if s.get("id") == server_id:
            return s
    return None


def add_server(nickname: str, url: str, server_id: Optional[str] = None) -> Dict:
    nickname = (nickname or "").strip()
    url = (url or "").strip()
    if server_id is None:
        slug = re.sub(r"[^a-zA-Z0-9_\-]+", "-", nickname).strip("-").lower()
        server_id = slug or f"server-{abs(hash(url)) % 10000}"
    server = {"id": server_id, "nickname": nickname, "url": url}

    err = _validate_server(server)
    if err:
        raise ValueError(err)

    with _LOCK:
        data = _read_unlocked()
        existing_ids = {s.get("id") for s in data.get("servers", [])}
        if server_id in existing_ids:
            raise ValueError(f"Un serveur avec l'ID '{server_id}' existe déjà.")
        data.setdefault("servers", []).append(server)
        _write_unlocked(data)

    logger.info("Serveur ajouté: %s (%s)", server_id, url)
    return server


def remove_server(server_id: str) -> bool:
    with _LOCK:
        data = _read_unlocked()
        before = data.get("servers", [])
        after = [s for s in before if s.get("id") != server_id]
        if len(after) == len(before):
            return False
        data["servers"] = after
        _write_unlocked(data)

    logger.info("Serveur supprimé: %s", server_id)
    return True


def update_server(server_id: str, **changes) -> Optional[Dict]:
    with _LOCK:
        data = _read_unlocked()
        for s in data.get("servers", []):
            if s.get("id") == server_id:
                for k, v in changes.items():
                    if k in ("nickname", "url") and isinstance(v, str):
                        s[k] = v.strip()
                err = _validate_server(s)
                if err:
                    raise ValueError(err)
                _write_unlocked(data)
                return dict(s)
    return None
