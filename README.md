# Databricks Lakebase Starter

A small starter kit from my Databricks AppQuest journey (AngelHack,
December 2026): set up the Databricks CLI, connect to a Lakebase
Postgres database, and ship a tiny app on top of it. Everything here
runs locally with no account — and nothing in this repo contains a
credential, token, workspace host, or any other secret.

## What Lakebase is

Lakebase is Databricks' managed Postgres offering: a Postgres
database that lives inside the Databricks lakehouse, so apps can read
and write operational data (users, events, app state) with plain SQL
while the same data is also available to Spark, Delta Lake, and
Databricks Apps. Think "Postgres for your app, governed like the
lakehouse" — as opposed to a separate database you have to wire up
and sync yourself.

## AppQuest status (21 December 2026)

All 5 quests submitted — each shows "Submitted — Review in progress —
Jan 31, 2027". Campaign ends Dec 31, 2026; completing all 5 earns
US$20 + Graduate badge, plus a chance at a US$750 training voucher.

- **Quest 1 — Welcome to DevHub:** submitted Dec 20, 2026.
- **Quest 2 — Explore the Platform:** submitted Dec 21, 2026.
- **Quest 3 — Lakebase:** submitted 14:12, Dec 21, 2026 — training
  *Get Started with Lakebase* 100/100 and *Lakebase App Integration
  and Management* 85/100; Databricks CLI v1.32.0 installed and
  `databricks aitools install` completed (39 skills).
- **Quest 4 — Build & Deploy Your First App:** submitted 15:13,
  Dec 21, 2026 — todo app deployed live:
  https://myfirstdatabricksapp-7474652579798504.aws.databricksapps.com
  (community post: https://community.databricks.com/t5/databricks-asia-pacific/i-built-and-deployed-my-first-databricks-app-appquest-quest-4/m-p/181087#M109).
- **Quest 5 — Customize with Lakebase + RAG:** submitted 16:46,
  Dec 21, 2026 — the Quest 4 app extended into a RAG notes app
  (markdown, tagging, pgvector RAG in Lakebase; embeddings
  databricks-gte-large-en, chat databricks-gpt-oss-20b). Demo video:
  https://youtu.be/B2sLHFjLJ5k (community post:
  https://community.databricks.com/t5/databricks-asia-pacific/quest-5-rag-notes-app-markdown-notes-rag-assistant-on-databricks/m-p/181099#M110).

Also earned Dec 21, 2026: two Databricks Academy Knowledge Badges —
*Get Started with Lakebase* and *Lakebase App Integration and
Management*.

## What's in this repo

| Path | Contents |
| --- | --- |
| `scripts/setup-databricks-cli.sh` | WSL/Ubuntu setup: apt packages, Homebrew, Databricks CLI install, then prints the interactive auth + `aitools` steps |
| `src/lakebase_demo/` | Postgres demo: creates an `app_events` table, inserts sample rows, runs an aggregate query |
| `app/app.py` | Streamlit demo app (Databricks Apps style) showing the same data |
| `app/app.yaml` | Databricks Apps config — no host or credentials in it |
| `notebooks/lakebase_pyspark_example.py` | Example PySpark aggregation job for a Databricks cluster |
| `tests/` | pytest suite |

## Install the Databricks CLI

```bash
bash scripts/setup-databricks-cli.sh
```

That installs Homebrew and the Databricks CLI on WSL/Ubuntu, then
prints the interactive steps to run yourself:

```bash
databricks auth login        # approve in the browser
databricks auth profiles     # check it worked
databricks aitools install   # pick your coding agent
databricks aitools list      # check the skills are there
```

## Run the demo — no account needed

```bash
pip install -r requirements.txt
pip install -e .
python -m lakebase_demo --local
```

```
Lakebase demo — events by type
event      count    total  average
----------------------------------
download       2     7.50     3.75
login          3     3.00     1.00
search         3     3.00     1.00
upload         2    20.50    10.25
Total events: 10

(local SQLite demo — no Databricks account used)
```

## Point it at a real Lakebase instance

```bash
export LAKEBASE_DATABASE_URL="postgres://<user>:<password>@<lakebase-host>:5432/<database>"
python -m lakebase_demo          # or: python -m lakebase_demo --postgres
```

The URL is read from the environment only. Copy `.env.example`
to `.env` for local use — `.env` is gitignored and must never be
committed.

Run the Streamlit app:

```bash
streamlit run app/app.py
```

## Tests

```bash
pytest -q
# 22 passed
```

Tests run with no Databricks credentials and no network: the demo is
exercised against in-memory SQLite, and the Postgres path is only
tested through config validation (missing env var, placeholder
values, and workspace-host/token values are all rejected).

## Security — read this

- **Never commit a token, password, workspace host, or
  `.databrickscfg`.** Tokens are short-lived and belong in your
  environment or the Databricks CLI's own auth store, not in a repo.
- This repo is grep-checked for workspace hosts, tokens, and email
  addresses before every release — see `tests/test_security.py`.
- The sample data is fictional. No real user data is in this repo.

## Limitations

- A starter / learning project, not a production setup. The demo
  table is tiny and the queries are illustrative.
- Lakebase connection details vary by workspace and by how the
  database was provisioned — check the Lakebase docs for your setup
  rather than assuming the example URL shape.
- The PySpark example needs a cluster (or a local Spark install) to
  actually run; it is included as a code example, not a tested job.

## Tech stack

Python 3.10+, psycopg (Postgres), Streamlit, Databricks CLI, pytest.
Standard library SQLite for the local demo mode.

## License

MIT — see [LICENSE](LICENSE).
