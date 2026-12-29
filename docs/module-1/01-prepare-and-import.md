---
title: "1. Prepare and import"
---
# 1. Prepare and import

[Module index](README.md) | Next: [Search and filter](02-search-and-filter.md)

## What goes into the database?

JSONL means one JSON value per line. The hardware catalog file is large, so
the loader reads one physical line at a time and keeps only one configured
batch of normalized records. For each usable object, `parent_asin` is its
stable ID; title, searchable text, category, price and ratings are normalized
when available. The original object is stored in PostgreSQL as `raw_json`.
Invalid or missing optional numbers are unknown, not invented.

Before running the import, follow **Install dependencies** and **Prepare
PostgreSQL and import a slice** in [How to run](../how-to-run.md). In order,
install the project dependencies, start PostgreSQL, create a **dedicated
empty database**, and set `DATABASE_URL` in the root `.env` to that database.
The guide shows how to check the connection setting without printing it and
what to do if `psql` is not on PATH. pgAdmin can create the database, but it
does not configure the Python app.

Do not share the completed connection URL. Existing shell variables override
`.env`. The loader creates the table and indexes if needed; it does not clear
rows already in that database. Use a fresh database to avoid mixing datasets.

From the project root, check the dataset and import at most 200 lines:

```powershell
Test-Path .\data\hardware-catalog\raw\meta_categories\meta_Tools_and_Home_Improvement.jsonl
.\.venv\Scripts\python.exe scripts\load_jsonl_to_postgres.py --limit 200 --batch-size 50
```

The first command should return `True`; otherwise locate the file and pass
its actual path with `--input` or configure `HARDWARE_JSONL_PATH`. The loader
uses `DATABASE_URL` from the shell or root `.env`; the error `provide --dsn
or set DATABASE_URL` means that setting is missing. It reports counts and
skipped lines, not product contents. The limit includes malformed and blank
lines; `--limit 0` explicitly streams to EOF and is not the routine exercise.
Each batch is committed independently. Repeating the import upserts matching
IDs but does not delete records from earlier imports.

**Check:** Explain why 200 lines may produce fewer than 200 rows, and why an
upsert is not the same as clearing and reloading the database.

The matching checkpoint's code is in `checkpoints\module-1\backend\jsonl_catalog.py`,
`jsonl_ingest.py`, and `scripts\load_jsonl_to_postgres.py`.
