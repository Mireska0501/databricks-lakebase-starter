"""Security tests: no credential, token, host, or email in the repo.

Scans every non-test file in the project (the tests themselves contain
the forbidden patterns as test data, so tests/ is excluded from the
scan). A failure here means a secret leaked into the repo.
"""

import py_compile
from pathlib import Path

from lakebase_demo.config import scan_text_for_secrets

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".venv", "__pycache__", ".pytest_cache", ".git", "tests"}
FORBIDDEN_LITERALS = ("ye.ykhaung", "AppQuest-Q3")


def _repo_files():
    for path in sorted(ROOT.rglob("*")):
        if path.is_file() and not any(part in SKIP_DIRS for part in path.parts):
            yield path


def test_no_secrets_in_repo_files():
    offenders = []
    for path in _repo_files():
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        findings = scan_text_for_secrets(text)
        bad_literals = [lit for lit in FORBIDDEN_LITERALS if lit in text]
        if findings or bad_literals:
            offenders.append((str(path.relative_to(ROOT)), findings, bad_literals))
    assert offenders == [], f"secrets found in repo files: {offenders}"


def test_env_example_has_no_real_values():
    text = (ROOT / ".env.example").read_text(encoding="utf-8")
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        key, _, value = stripped.partition("=")
        assert value == "", f".env.example sets a real value for {key}: {value!r}"


def test_gitignore_covers_credentials():
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for entry in (".env", ".databrickscfg", ".databricks/"):
        assert entry in ignored, f".gitignore is missing {entry}"


def test_notebook_and_app_config_are_clean_and_valid():
    notebook = ROOT / "notebooks" / "lakebase_pyspark_example.py"
    py_compile.compile(str(notebook), doraise=True)
    text = notebook.read_text(encoding="utf-8")
    assert scan_text_for_secrets(text) == []
    assert "cloud.databricks.com" not in text
    assert "<catalog>" in text  # path is a placeholder, not a real location

    app_yaml = (ROOT / "app" / "app.yaml").read_text(encoding="utf-8")
    assert scan_text_for_secrets(app_yaml) == []
    assert "DATABRICKS_TOKEN" not in app_yaml
    assert "token:" not in app_yaml.lower()
    assert "token =" not in app_yaml.lower()
