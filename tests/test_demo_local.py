"""Tests for the local (SQLite) demo mode and the CLI."""

import sqlite3

import pytest

from lakebase_demo.__main__ import main
from lakebase_demo.demo import (
    SAMPLE_EVENTS,
    aggregate_by_event,
    create_schema,
    format_results,
    insert_sample_events,
    run_demo,
    run_local_demo,
)


def test_local_demo_returns_expected_aggregates():
    rows = run_local_demo()
    by_name = {r["event_name"]: r for r in rows}
    assert set(by_name) == {"login", "upload", "download", "search"}
    assert by_name["login"]["n_events"] == 3
    assert by_name["login"]["total_value"] == pytest.approx(3.0)
    assert by_name["upload"]["n_events"] == 2
    assert by_name["upload"]["total_value"] == pytest.approx(20.5)
    assert by_name["download"]["avg_value"] == pytest.approx(3.75)
    assert sum(r["n_events"] for r in rows) == len(SAMPLE_EVENTS) == 10


def test_run_demo_is_idempotent_on_schema():
    conn = sqlite3.connect(":memory:")
    try:
        create_schema(conn, "sqlite")
        create_schema(conn, "sqlite")  # second call must not fail
        assert insert_sample_events(conn, "sqlite") == 10
        assert len(aggregate_by_event(conn, "sqlite")) == 4
    finally:
        conn.close()


def test_format_results_shows_table_and_total():
    text = format_results(run_local_demo())
    assert "download" in text and "login" in text
    assert "Total events: 10" in text


def test_cli_local_exits_zero_and_prints_table(capsys):
    assert main(["--local"]) == 0
    out = capsys.readouterr().out
    assert "Lakebase demo" in out
    assert "Total events: 10" in out


def test_cli_without_env_var_fails_cleanly(monkeypatch, capsys):
    monkeypatch.delenv("LAKEBASE_DATABASE_URL", raising=False)
    assert main([]) == 2
    err = capsys.readouterr().err
    assert "LAKEBASE_DATABASE_URL" in err
    assert "Traceback" not in err


def test_cli_with_placeholder_env_var_fails_cleanly(monkeypatch, capsys):
    monkeypatch.setenv("LAKEBASE_DATABASE_URL", "postgres://<user>@<host>/db")
    assert main(["--postgres"]) == 2
    assert "placeholder" in capsys.readouterr().err
