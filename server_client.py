"""Client HTTP pour interroger un agent de monitoring."""
import logging
from typing import Dict, List, Optional

import requests

logger = logging.getLogger(__name__)


class MonitoringServerClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.timeout = 5

    def _make_request(self, endpoint: str) -> Optional[Dict]:
        try:
            url = f"{self.base_url}{endpoint}"
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            logger.warning(f"Impossible de connecter au serveur: {self.base_url}")
            return None
        except requests.exceptions.Timeout:
            logger.warning(f"Timeout lors de l'appel à {endpoint}")
            return None
        except Exception as e:
            logger.error(f"Erreur lors de l'appel à {endpoint}: {e}")
            return None

    def get_system_info(self) -> Dict:
        data = self._make_request("/metrics/v1/system/info")
        return data or {
            "nickname": "Unknown",
            "hostname": "Unknown",
            "ip": "0.0.0.0",
            "health": False
        }

    def get_cpu_usage(self) -> List[Dict]:
        data = self._make_request("/metrics/v1/cpu/usage")
        if isinstance(data, list):
            return data
        return []

    def get_cpu_cores_count(self) -> int:
        data = self._make_request("/metrics/v1/cpu/core")
        return data.get("number", 0) if data else 0

    def get_cpu_specs(self) -> Dict:
        data = self._make_request("/metrics/v1/cpu/specs")
        return data or {
            "processor_name": "Unknown",
            "cores": 0,
            "frequency": 0.0,
        }

    def get_cpu_history(self, limit: int = 100, minutes: int = 60) -> List[Dict]:
        data = self._make_request(f"/metrics/v1/cpu/history?limit={limit}&minutes={minutes}")
        if data and "data" in data:
            return data["data"]
        return []

    def get_ram_usage(self) -> Dict:
        data = self._make_request("/metrics/v1/ram/usage")
        return data or {"usage": "0%"}

    def get_ram_giga(self) -> int:
        data = self._make_request("/metrics/v1/ram/giga")
        return data.get("number", 0) if data else 0

    def get_ram_specs(self) -> Dict:
        data = self._make_request("/metrics/v1/ram/specs")
        return data or {
            "frequency": 0.0,
            "total": 0.0,
        }

    def get_ram_history(self, limit: int = 100, minutes: int = 60) -> List[Dict]:
        data = self._make_request(f"/metrics/v1/ram/history?limit={limit}&minutes={minutes}")
        if data and "data" in data:
            return data["data"]
        return []

    def get_disk_usage(self) -> Dict:
        data = self._make_request("/metrics/v1/disk/usage")
        return data or {
            "total": 0,
            "used": 0,
            "free": 0,
            "percent": 0,
            "unit": "GB"
        }

    def get_network_traffic(self) -> Dict:
        data = self._make_request("/metrics/v1/network/traffic")
        return data or {
            "bytes_sent": 0,
            "bytes_recv": 0,
            "packets_sent": 0,
            "packets_recv": 0,
            "bytes_unit": "GB",
            "packets_unit": "millions"
        }

    def get_top_processes(self, limit: int = 10, sort_by: str = "cpu") -> Optional[List[Dict]]:
        data = self._make_request(
            f"/metrics/v1/processes/top?limit={limit}&sort={sort_by}"
        )
        if data is None:
            return None
        if isinstance(data, list):
            return data
        if isinstance(data, dict) and "processes" in data:
            return data["processes"]
        return None

    def get_wordpress_stats(self) -> Optional[Dict]:
        for endpoint in (
            "/metrics/v1/wordpress/stats",
            "/logs/wordpress/stats",
        ):
            data = self._make_request(endpoint)
            if data is not None:
                return data
        return None

    def is_server_running(self) -> bool:
        try:
            response = requests.get(f"{self.base_url}/health", timeout=2)
            return response.status_code == 200
        except requests.RequestException:
            return False
