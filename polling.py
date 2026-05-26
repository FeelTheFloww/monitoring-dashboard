"""Polling parallèle multi-serveurs."""
from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import Dict, List, Optional

from server_client import MonitoringServerClient
from servers_registry import load_servers

logger = logging.getLogger(__name__)

_MAX_WORKERS = 8
_PER_SERVER_TIMEOUT = 6


def _empty_metrics() -> Dict:
    return {
        "system": {"nickname": "?", "hostname": "?", "ip": "?", "health": False},
        "cpu": {"usage_avg": None, "cores": 0, "specs": {}},
        "ram": {"usage_percent": None, "total_gb": 0, "specs": {}},
        "disk": {},
        "network": {},
        "history": {"cpu": [], "ram": []},
        "top_processes": None,
        "wordpress": None,
    }


def _parse_percent(value) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value).strip().rstrip("%"))
    except (ValueError, TypeError):
        return None


def _cpu_average(cpu_usage_list: List[Dict]) -> Optional[float]:
    if not cpu_usage_list:
        return None
    values = []
    for entry in cpu_usage_list:
        v = _parse_percent(entry.get("usage"))
        if v is not None:
            values.append(v)
    if not values:
        return None
    return round(sum(values) / len(values), 2)


def _poll_one(server: Dict) -> Dict:
    server_id = server.get("id", "?")
    server_url = server.get("url", "")
    snapshot = {
        "server": server,
        "status": "down",
        "metrics": _empty_metrics(),
        "error": None,
        "polled_at": datetime.utcnow().isoformat() + "Z",
    }

    if not server_url:
        snapshot["error"] = "URL manquante"
        return snapshot

    client = MonitoringServerClient(base_url=server_url)

    if not client.is_server_running():
        snapshot["error"] = "Server unreachable"
        return snapshot

    snapshot["status"] = "up"

    try:
        system = client.get_system_info()
        snapshot["metrics"]["system"] = system or snapshot["metrics"]["system"]

        cpu_usage_list = client.get_cpu_usage()
        cpu_specs = client.get_cpu_specs()
        snapshot["metrics"]["cpu"] = {
            "usage_avg": _cpu_average(cpu_usage_list),
            "per_core": cpu_usage_list,
            "cores": client.get_cpu_cores_count() or cpu_specs.get("cores", 0),
            "specs": cpu_specs,
        }

        ram_usage = client.get_ram_usage()
        ram_specs = client.get_ram_specs()
        snapshot["metrics"]["ram"] = {
            "usage_percent": _parse_percent((ram_usage or {}).get("usage")),
            "total_gb": ram_specs.get("total") or client.get_ram_giga(),
            "specs": ram_specs,
        }

        snapshot["metrics"]["disk"] = client.get_disk_usage() or {}
        snapshot["metrics"]["network"] = client.get_network_traffic() or {}

        snapshot["metrics"]["history"] = {
            "cpu": client.get_cpu_history(limit=60, minutes=60),
            "ram": client.get_ram_history(limit=60, minutes=60),
        }

        snapshot["metrics"]["top_processes"] = client.get_top_processes(limit=10, sort_by="cpu")
        snapshot["metrics"]["wordpress"] = client.get_wordpress_stats()

    except Exception as exc:  # pragma: no cover
        logger.exception("Erreur de poll pour %s: %s", server_id, exc)
        snapshot["status"] = "partial"
        snapshot["error"] = f"Partial: {exc.__class__.__name__}"

    return snapshot


def poll_all_servers(servers: Optional[List[Dict]] = None) -> Dict[str, Dict]:
    if servers is None:
        servers = load_servers()

    results: Dict[str, Dict] = {}
    if not servers:
        return results

    with ThreadPoolExecutor(max_workers=min(_MAX_WORKERS, max(1, len(servers)))) as pool:
        future_to_server = {pool.submit(_poll_one, srv): srv for srv in servers}
        for future in as_completed(future_to_server, timeout=_PER_SERVER_TIMEOUT * 2):
            srv = future_to_server[future]
            sid = srv.get("id", "?")
            try:
                results[sid] = future.result(timeout=_PER_SERVER_TIMEOUT)
            except Exception as exc:
                logger.warning("Polling timeout/erreur pour %s: %s", sid, exc)
                results[sid] = {
                    "server": srv,
                    "status": "down",
                    "metrics": _empty_metrics(),
                    "error": str(exc.__class__.__name__),
                    "polled_at": datetime.utcnow().isoformat() + "Z",
                }
    return results


def summarize(snapshots: Dict[str, Dict]) -> Dict:
    total = len(snapshots)
    up = down = warning = critical = 0
    cpu_vals: List[float] = []
    ram_vals: List[float] = []

    for snap in snapshots.values():
        status = snap.get("status")
        m = snap.get("metrics", {})
        if status == "down":
            down += 1
            critical += 1
            continue
        up += 1
        cpu = (m.get("cpu") or {}).get("usage_avg")
        ram = (m.get("ram") or {}).get("usage_percent")
        if cpu is not None:
            cpu_vals.append(cpu)
        if ram is not None:
            ram_vals.append(ram)
        is_warn = (cpu is not None and cpu > 70) or (ram is not None and ram > 70)
        is_crit = (cpu is not None and cpu > 90) or (ram is not None and ram > 90)
        if is_crit:
            critical += 1
        elif is_warn:
            warning += 1

    def _avg(values: List[float]) -> Optional[float]:
        return round(sum(values) / len(values), 2) if values else None

    return {
        "total": total,
        "up": up,
        "down": down,
        "warning": warning,
        "critical": critical,
        "avg_cpu": _avg(cpu_vals),
        "avg_ram": _avg(ram_vals),
    }
