"""Streamlit demo app (Databricks Apps style).

Shows the Lakebase demo data. The connection status comes from
environment variables only — the app never prints a connection string,
token, or host. When no Lakebase database is configured it shows the
local (SQLite) sample data instead, so it runs anywhere.

Run locally:  streamlit run app/app.py
On Databricks: deploy as a Databricks App (see app.yaml).
"""

from __future__ import annotations

from lakebase_demo import connection_status, run_local_demo
from lakebase_demo.config import LakebaseConfigError
from lakebase_demo.demo import run_postgres_demo


def load_sample_data() -> list[dict]:
    """Load the demo aggregates from the local (SQLite) backend."""
    return run_local_demo()


def try_lakebase_data() -> tuple[list[dict] | None, str]:
    """Try the Lakebase backend. Returns (rows, message).

    On failure the message describes the problem without leaking the
    connection string.
    """
    try:
        rows = run_postgres_demo()
    except LakebaseConfigError as exc:
        return None, f"Lakebase is not configured: {exc}"
    except RuntimeError as exc:
        return None, f"Could not load the Lakebase demo: {exc}"
    except Exception as exc:  # noqa: BLE001 - show a safe message in the UI
        return None, f"Lakebase connection failed: {type(exc).__name__}"
    return rows, "Connected to Lakebase (Postgres)."


def main() -> None:
    import streamlit as st

    st.title("Lakebase Demo")
    st.write(
        "Sample event data from a Lakebase (Postgres) table. "
        "Without a database configured, the app shows the same data "
        "from a local in-memory demo instead."
    )

    status = connection_status()
    st.info(f"Lakebase connection: {status}")

    rows: list[dict] | None = None
    if st.button("Load from Lakebase"):
        rows, message = try_lakebase_data()
        if rows is None:
            st.warning(message)
            rows = load_sample_data()
            st.caption("Showing local demo data instead.")
        else:
            st.success(message)

    if rows is None:
        rows = load_sample_data()

    st.table(rows)
    st.caption(
        "Connection details come from the LAKEBASE_DATABASE_URL "
        "environment variable only. They are never shown here."
    )


if __name__ == "__main__":
    main()
