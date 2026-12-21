"""Lakebase demo: a small Postgres workload that also runs locally.

The demo creates a tiny ``app_events`` table, inserts a fixed set of
sample rows, and runs an aggregate query. Two backends are supported:

- ``--local``: an in-memory SQLite database. No Databricks account,
  no network, no credentials needed.
- Postgres (default): connects to the Lakebase Postgres instance named
  by the ``LAKEBASE_DATABASE_URL`` environment variable, via psycopg.
  The connection string is read from the environment only — never from
  a file in this repo.
"""

from __future__ import annotations

import sqlite3

from .config import get_database_url

TABLE_SQL = """
CREATE TABLE IF NOT EXISTS app_events (
    id INTEGER PRIMARY KEY,
    event_name TEXT NOT NULL,
    user_id TEXT NOT NULL,
    value REAL NOT NULL
)
"""

# Fixed sample data, so the demo is deterministic.
SAMPLE_EVENTS: list[tuple[int, str, str, float]] = [
    (1, "login", "user-01", 1.0),
    (2, "login", "user-02", 1.0),
    (3, "login", "user-01", 1.0),
    (4, "upload", "user-01", 12.5),
    (5, "upload", "user-03", 8.0),
    (6, "download", "user-02", 4.5),
    (7, "download", "user-02", 3.0),
    (8, "search", "user-03", 1.0),
    (9, "search", "user-01", 1.0),
    (10, "search", "user-02", 1.0),
]

AGGREGATE_SQL = """
SELECT event_name, COUNT(*) AS n_events, SUM(value) AS total_value,
       AVG(value) AS avg_value
FROM app_events
GROUP BY event_name
ORDER BY event_name
"""


def _placeholder(dialect: str) -> str:
    if dialect == "sqlite":
        return "?"
    if dialect == "postgres":
        return "%s"
    raise ValueError(f"unknown dialect {dialect!r}")


def create_schema(conn, dialect: str) -> None:
    """Create the app_events table (idempotent)."""
    conn.execute(TABLE_SQL)
    conn.commit()


def insert_sample_events(conn, dialect: str) -> int:
    """Insert the fixed sample rows. Returns the number inserted."""
    ph = _placeholder(dialect)
    sql = (
        f"INSERT INTO app_events (id, event_name, user_id, value) "
        f"VALUES ({ph}, {ph}, {ph}, {ph})"
    )
    conn.executemany(sql, SAMPLE_EVENTS)
    conn.commit()
    return len(SAMPLE_EVENTS)


def aggregate_by_event(conn, dialect: str) -> list[dict]:
    """Aggregate events by name. Returns one dict per event type."""
    rows = conn.execute(AGGREGATE_SQL).fetchall()
    return [
        {
            "event_name": row[0],
            "n_events": row[1],
            "total_value": float(row[2]),
            "avg_value": float(row[3]),
        }
        for row in rows
    ]


def run_demo(conn, dialect: str) -> list[dict]:
    """Run the full demo flow on an open connection."""
    create_schema(conn, dialect)
    insert_sample_events(conn, dialect)
    return aggregate_by_event(conn, dialect)


def run_local_demo() -> list[dict]:
    """Run the demo against an in-memory SQLite database."""
    conn = sqlite3.connect(":memory:")
    try:
        return run_demo(conn, "sqlite")
    finally:
        conn.close()


def run_postgres_demo(url: str | None = None) -> list[dict]:
    """Run the demo against Lakebase Postgres.

    The URL comes from LAKEBASE_DATABASE_URL unless passed explicitly
    (tests pass it explicitly; real use reads the environment).
    Requires psycopg to be installed.
    """
    if url is None:
        url = get_database_url()
    try:
        import psycopg
    except ImportError as exc:  # pragma: no cover - import guard
        raise RuntimeError(
            "psycopg is not installed. Run: pip install -r requirements.txt"
        ) from exc
    conn = psycopg.connect(url)
    try:
        return run_demo(conn, "postgres")
    finally:
        conn.close()


def format_results(rows: list[dict]) -> str:
    """Render aggregate rows as a plain-text table."""
    lines = [
        "Lakebase demo — events by type",
        f"{'event':<10} {'count':>5} {'total':>8} {'average':>8}",
        "-" * 34,
    ]
    for row in rows:
        lines.append(
            f"{row['event_name']:<10} {row['n_events']:>5} "
            f"{row['total_value']:>8.2f} {row['avg_value']:>8.2f}"
        )
    lines.append(f"Total events: {sum(r['n_events'] for r in rows)}")
    return "\n".join(lines)
