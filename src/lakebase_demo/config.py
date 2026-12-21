"""Configuration for the Lakebase demo.

All connection details come from environment variables. Nothing is
hardcoded here: no workspace host, no token, no password, no email.
"""

from __future__ import annotations

import os
import re

DATABASE_URL_ENV = "LAKEBASE_DATABASE_URL"

# Patterns that must never appear in a committed config value.
_FORBIDDEN_PATTERNS = (
    re.compile(r"cloud\.databricks\.com", re.IGNORECASE),
    re.compile(r"\bdbc-[a-z0-9-]+\b", re.IGNORECASE),
    re.compile(r"\bdapi[a-f0-9]{20,}\b", re.IGNORECASE),
)


class LakebaseConfigError(ValueError):
    """Raised when the Lakebase configuration is missing or unsafe."""


def is_placeholder(value: str) -> bool:
    """True if a value is clearly a placeholder, not a real connection string."""
    lowered = value.strip().lower()
    return (
        not lowered
        or "<" in value
        or ">" in value
        or "your_" in lowered
        or "changeme" in lowered
        or "placeholder" in lowered
    )


def scan_text_for_secrets(text: str) -> list[str]:
    """Return a list of forbidden patterns found in ``text`` (empty = clean)."""
    found = []
    for pattern in _FORBIDDEN_PATTERNS:
        if pattern.search(text):
            found.append(pattern.pattern)
    return found


def validate_database_url(url: str) -> str:
    """Validate a database URL. Returns it unchanged, or raises.

    Rejects placeholders, non-Postgres schemes, and any value that
    smuggles in a Databricks workspace host or a raw API token.
    """
    if not url or not url.strip():
        raise LakebaseConfigError(
            "Empty database URL. Set LAKEBASE_DATABASE_URL to a Postgres "
            "connection string, or run the demo with --local instead."
        )
    url = url.strip()
    if is_placeholder(url):
        raise LakebaseConfigError(
            "LAKEBASE_DATABASE_URL looks like a placeholder "
            f"({url!r}). Replace it with a real Postgres connection string, "
            "or run the demo with --local instead."
        )
    findings = scan_text_for_secrets(url)
    if findings:
        raise LakebaseConfigError(
            "LAKEBASE_DATABASE_URL contains something that looks like a "
            f"workspace host or token ({findings}). Never put a Databricks "
            "workspace host or API token in a database URL."
        )
    scheme = url.split("://", 1)[0].lower()
    if scheme not in ("postgres", "postgresql"):
        raise LakebaseConfigError(
            f"Unsupported scheme {scheme!r}: LAKEBASE_DATABASE_URL must be a "
            "Postgres connection string (postgres:// or postgresql://)."
        )
    return url


def get_database_url(env: dict | None = None) -> str:
    """Read and validate LAKEBASE_DATABASE_URL from the environment."""
    source = os.environ if env is None else env
    url = source.get(DATABASE_URL_ENV)
    if url is None:
        raise LakebaseConfigError(
            "LAKEBASE_DATABASE_URL is not set. Either set it to your "
            "Lakebase Postgres connection string, or run the demo with "
            "--local (no account needed)."
        )
    return validate_database_url(url)


def connection_status(env: dict | None = None) -> str:
    """Human-readable connection status. Never prints the URL itself."""
    source = os.environ if env is None else env
    url = source.get(DATABASE_URL_ENV)
    if url is None:
        return "not configured (LAKEBASE_DATABASE_URL is not set)"
    if is_placeholder(url):
        return "placeholder value — replace with a real connection string"
    try:
        validate_database_url(url)
    except LakebaseConfigError as exc:
        return f"invalid: {exc}"
    return "configured (Postgres URL present; value not shown)"
