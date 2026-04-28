import pandas as pd
from datetime import datetime, timedelta
import random


def generate_cpu_data(hours=1):
    """Génère des données de test pour CPU"""
    data = []
    base_time = datetime.now() - timedelta(hours=hours)
    for i in range(60 * hours):
        timestamp = base_time + timedelta(minutes=i)
        value = 20 + random.gauss(0, 15)
        value = max(0, min(100, value))
        data.append({'timestamp': timestamp, 'cpu_usage': round(value, 2)})
    return pd.DataFrame(data)


def generate_memory_data(hours=1):
    """Génère des données de test pour Memory"""
    data = []
    base_time = datetime.now() - timedelta(hours=hours)
    for i in range(60 * hours):
        timestamp = base_time + timedelta(minutes=i)
        trend = (i / (60 * hours)) * 2
        value = 8 + trend + random.gauss(0, 0.5)
        value = max(0, value)
        data.append({'timestamp': timestamp, 'memory_usage': round(value, 2)})
    return pd.DataFrame(data)


def generate_http_requests_data(hours=1):
    """Génère des données de test pour HTTP Requests"""
    data = []
    base_time = datetime.now() - timedelta(hours=hours)
    for i in range(60 * hours):
        timestamp = base_time + timedelta(minutes=i)
        base_count = 100
        peak_factor = 1 + 0.5 * (1 + random.gauss(0, 0.3))
        count = int(base_count * peak_factor + random.gauss(0, 20))
        count = max(0, count)
        data.append({'timestamp': timestamp, 'requests': count})
    return pd.DataFrame(data)


def generate_response_time_data(hours=1):
    """Génère des données de test pour Response Time"""
    data = []
    base_time = datetime.now() - timedelta(hours=hours)
    for i in range(60 * hours):
        timestamp = base_time + timedelta(minutes=i)
        value = 50 + random.gauss(0, 20)
        if random.random() < 0.1:
            value += 100
        value = max(10, value)
        data.append({'timestamp': timestamp, 'response_time': round(value, 2)})
    return pd.DataFrame(data)


# Cache les données (réutilisées pour chaque refresh)
CPU_DATA = generate_cpu_data()
MEMORY_DATA = generate_memory_data()
HTTP_DATA = generate_http_requests_data()
RESPONSE_TIME_DATA = generate_response_time_data()
