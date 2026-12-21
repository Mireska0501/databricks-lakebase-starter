"""Tests for the Streamlit app helpers (no Streamlit run needed)."""

from pathlib import Path

import app.app as streamlit_app

APP_PY = Path(__file__).resolve().parent.parent / "app" / "app.py"


def test_load_sample_data_returns_four_event_types():
    rows = streamlit_app.load_sample_data()
    assert {r["event_name"] for r in rows} == {
        "login",
        "upload",
        "download",
        "search",
    }
    assert sum(r["n_events"] for r in rows) == 10


def test_try_lakebase_data_without_config(monkeypatch):
    monkeypatch.delenv("LAKEBASE_DATABASE_URL", raising=False)
    rows, message = streamlit_app.try_lakebase_data()
    assert rows is None
    assert "not configured" in message
    # The message must never contain a connection string.
    assert "postgres://" not in message


def test_app_source_contains_no_credentials():
    source = APP_PY.read_text(encoding="utf-8")
    assert "cloud.databricks.com" not in source
    assert "DATABRICKS_TOKEN" not in source
    assert "LAKEBASE_DATABASE_URL" in source  # env var name only, no value
