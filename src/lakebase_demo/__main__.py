"""CLI entry point: python -m lakebase_demo [--local | --postgres]."""

from __future__ import annotations

import argparse
import sys

from .config import LakebaseConfigError, get_database_url
from .demo import format_results, run_local_demo, run_postgres_demo


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lakebase_demo",
        description="Lakebase (Postgres) demo. --local needs no account; "
        "the default Postgres mode needs LAKEBASE_DATABASE_URL.",
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--local",
        action="store_true",
        help="Run against an in-memory SQLite database (no account needed).",
    )
    group.add_argument(
        "--postgres",
        action="store_true",
        help="Run against Lakebase Postgres via LAKEBASE_DATABASE_URL.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.local:
            rows = run_local_demo()
            print(format_results(rows))
            print("\n(local SQLite demo — no Databricks account used)")
        else:
            # Default (and --postgres): validate first, for a clear error
            # when the env var is missing instead of a psycopg traceback.
            url = get_database_url()
            rows = run_postgres_demo(url)
            print(format_results(rows))
            print("\n(Lakebase Postgres demo — connection string from "
            "LAKEBASE_DATABASE_URL)")
    except LakebaseConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
