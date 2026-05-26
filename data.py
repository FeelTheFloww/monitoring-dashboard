"""Normalisation des historiques serveur en DataFrames + fixtures de démo."""
from __future__ import annotations

import random
from datetime import datetime, timedelta
from typing import Dict, List

import pandas as pd


def history_to_df(history: List[Dict], value_col: str = "value", target_col: str = "value") -> pd.DataFrame:
    if not history:
        return pd.DataFrame(columns=["timestamp", target_col])

    rows = []
    for point in history:
        try:
            rows.append({
                "timestamp": pd.to_datetime(point.get("timestamp")),
                target_col: float(point.get(value_col, 0)),
            })
        except (TypeError, ValueError):
            continue
    return pd.DataFrame(rows)


def cpu_history_df(history: List[Dict]) -> pd.DataFrame:
    return history_to_df(history, value_col="value", target_col="cpu_usage")


def ram_history_df(history: List[Dict]) -> pd.DataFrame:
    return history_to_df(history, value_col="value", target_col="memory_usage")


def _demo_cpu_history(hours: int = 1) -> pd.DataFrame:
    base = datetime.now() - timedelta(hours=hours)
    rows = []
    for i in range(60 * hours):
        value = max(0.0, min(100.0, 20 + random.gauss(0, 15)))
        rows.append({
            "timestamp": base + timedelta(minutes=i),
            "cpu_usage": round(value, 2),
        })
    return pd.DataFrame(rows)


def _demo_ram_history(hours: int = 1) -> pd.DataFrame:
    base = datetime.now() - timedelta(hours=hours)
    rows = []
    for i in range(60 * hours):
        trend = (i / (60 * hours)) * 2
        value = max(0.0, 8 + trend + random.gauss(0, 0.5))
        rows.append({
            "timestamp": base + timedelta(minutes=i),
            "memory_usage": round(value, 2),
        })
    return pd.DataFrame(rows)


def demo_snapshot(server_id: str = "demo", nickname: str = "Demo server") -> Dict:
    return {
        "server": {"id": server_id, "nickname": nickname, "url": "http://demo"},
        "status": "up",
        "metrics": {
            "system": {"nickname": nickname, "hostname": "demo.local", "ip": "127.0.0.1", "health": True},
            "cpu": {
                "usage_avg": 42.0,
                "per_core": [{"id": 0, "usage": "42.0"}, {"id": 1, "usage": "39.5"}],
                "cores": 2,
                "specs": {"processor_name": "Demo CPU @ 2.4GHz", "cores": 2, "frequency": 2400.0},
            },
            "ram": {
                "usage_percent": 56.0,
                "total_gb": 8,
                "specs": {"frequency": 2666.0, "total": 8.0},
            },
            "disk": {"total": 500, "used": 220, "free": 280, "percent": 44.0, "unit": "GB"},
            "network": {
                "bytes_sent": 1000, "bytes_recv": 2000,
                "packets_sent": 5000, "packets_recv": 10000,
                "bytes_unit": "GB", "packets_unit": "millions",
            },
            "history": {"cpu": [], "ram": []},
            "top_processes": None,
            "wordpress": None,
        },
        "error": None,
        "polled_at": datetime.utcnow().isoformat() + "Z",
    }
