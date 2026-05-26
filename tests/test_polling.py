"""Unit tests for the polling module (parsing, aggregation, snapshots)."""
import polling


def test_parse_percent_variants():
    """_parse_percent handles strings, '%' suffix, numbers and bad input."""
    assert polling._parse_percent("45.2%") == 45.2
    assert polling._parse_percent("45.2") == 45.2
    assert polling._parse_percent(45) == 45.0
    assert polling._parse_percent(None) is None
    assert polling._parse_percent("not-a-number") is None


def test_cpu_average():
    """_cpu_average returns the mean of per-core usage, or None."""
    data = [{"usage": "10"}, {"usage": "20"}, {"usage": "30"}]
    assert polling._cpu_average(data) == 20.0
    assert polling._cpu_average([]) is None
    assert polling._cpu_average([{"usage": "bad"}]) is None


def test_empty_metrics_shape():
    """_empty_metrics exposes every expected key."""
    metrics = polling._empty_metrics()
    for key in ("system", "cpu", "ram", "disk", "network", "history"):
        assert key in metrics
    assert metrics["top_processes"] is None
    assert metrics["wordpress"] is None


def test_poll_one_missing_url():
    """A server without URL yields a 'down' snapshot, never raises."""
    snap = polling._poll_one({"id": "x", "nickname": "X"})
    assert snap["status"] == "down"
    assert snap["error"] == "URL manquante"


def test_poll_one_unreachable():
    """An unreachable server yields a 'down' snapshot with an error."""
    snap = polling._poll_one({"id": "x", "nickname": "X",
                              "url": "http://127.0.0.1:9"})
    assert snap["status"] == "down"
    assert snap["error"]


def test_poll_all_servers_empty():
    """Polling an empty server list returns an empty dict."""
    assert polling.poll_all_servers([]) == {}


def test_summarize_empty():
    """summarize on no snapshots returns zeroed counters."""
    summary = polling.summarize({})
    assert summary["total"] == 0
    assert summary["up"] == 0
    assert summary["avg_cpu"] is None


def test_summarize_counts():
    """summarize counts up/down servers and critical/warning thresholds."""
    snapshots = {
        "a": {"status": "down", "server": {"nickname": "A"}, "metrics": {}},
        "b": {"status": "up", "server": {"nickname": "B"},
              "metrics": {"cpu": {"usage_avg": 95.0},
                          "ram": {"usage_percent": 40.0}}},
        "c": {"status": "up", "server": {"nickname": "C"},
              "metrics": {"cpu": {"usage_avg": 75.0},
                          "ram": {"usage_percent": 50.0}}},
    }
    summary = polling.summarize(snapshots)
    assert summary["total"] == 3
    assert summary["up"] == 2
    assert summary["down"] == 1
    assert summary["critical"] >= 1
    assert summary["warning"] >= 1
    assert summary["avg_cpu"] is not None
