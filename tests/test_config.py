"""Tests for lakebase_demo.config."""

import pytest

from lakebase_demo.config import (
    LakebaseConfigError,
    connection_status,
    get_database_url,
    is_placeholder,
    scan_text_for_secrets,
    validate_database_url,
)


def test_get_database_url_missing_raises():
    with pytest.raises(LakebaseConfigError, match="not set"):
        get_database_url(env={})


def test_get_database_url_valid_passes():
    url = "postgres://user:pass@lakebase.internal:5432/appdb"
    assert get_database_url(env={"LAKEBASE_DATABASE_URL": url}) == url


def test_placeholder_values_rejected():
    for bad in (
        "postgres://<user>:<password>@<host>:5432/<database>",
        "postgres://YOUR_USER@YOUR_HOST/db",
    ):
        with pytest.raises(LakebaseConfigError, match="placeholder"):
            validate_database_url(bad)


def test_non_postgres_scheme_rejected():
    with pytest.raises(LakebaseConfigError, match="Unsupported scheme"):
        validate_database_url("mysql://user:pass@host/db")


def test_workspace_host_rejected():
    with pytest.raises(LakebaseConfigError, match="workspace host"):
        validate_database_url(
            "postgres://user:pass@dbc-abc123.cloud.databricks.com:5432/db"
        )


def test_empty_url_rejected():
    with pytest.raises(LakebaseConfigError, match="Empty"):
        validate_database_url("   ")


def test_is_placeholder():
    assert is_placeholder("postgres://<user>@<host>/db")
    assert is_placeholder("")
    assert not is_placeholder("postgres://user:pass@host:5432/db")


def test_scan_text_for_secrets():
    assert scan_text_for_secrets("all clean here") == []
    assert scan_text_for_secrets("host dbc-d5cb3ce1-4a7d") != []
    assert scan_text_for_secrets("see cloud.databricks.com for details") != []


def test_connection_status_never_leaks_url():
    status = connection_status(
        env={"LAKEBASE_DATABASE_URL": "postgres://user:secret@host:5432/db"}
    )
    assert "secret" not in status
    assert "host" not in status
    assert "configured" in status
    assert connection_status(env={}).startswith("not configured")
