"""Unit tests for the data module (history normalisation, demo fixtures)."""
import data


def test_history_to_df_empty():
    """An empty history yields an empty DataFrame with the right columns."""
    df = data.history_to_df([])
    assert df.empty
    assert list(df.columns) == ["timestamp", "value"]


def test_history_to_df_values():
    """history_to_df parses timestamps and casts values to float."""
    history = [
        {"timestamp": "2024-01-01T00:00:00", "value": "42"},
        {"timestamp": "2024-01-01T00:01:00", "value": 43.5},
    ]
    df = data.history_to_df(history)
    assert len(df) == 2
    assert df.iloc[0]["value"] == 42.0


def test_cpu_history_df():
    """cpu_history_df produces a 'cpu_usage' column."""
    df = data.cpu_history_df([{"timestamp": "2024-01-01T00:00:00", "value": 10}])
    assert "cpu_usage" in df.columns
    assert df.iloc[0]["cpu_usage"] == 10.0


def test_ram_history_df():
    """ram_history_df produces a 'memory_usage' column."""
    df = data.ram_history_df([{"timestamp": "2024-01-01T00:00:00", "value": 7}])
    assert "memory_usage" in df.columns
    assert df.iloc[0]["memory_usage"] == 7.0


def test_history_to_df_skips_bad_rows():
    """Invalid rows are skipped instead of raising."""
    df = data.history_to_df([{"timestamp": "bad", "value": "x"}])
    assert len(df) == 0


def test_demo_snapshot_shape():
    """demo_snapshot returns a snapshot consistent with polling output."""
    snap = data.demo_snapshot()
    assert snap["status"] == "up"
    assert "cpu" in snap["metrics"]
    assert "ram" in snap["metrics"]
    assert snap["metrics"]["cpu"]["specs"]["frequency"] > 0
