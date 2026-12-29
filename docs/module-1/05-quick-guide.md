---
title: "5. Quick guide"
---
# 5. Quick guide

[Module index](README.md) | Previous: [Check and next](04-check-and-next.md)

Run the root Module 1 app locally without a model key. Start PowerShell in the
project root. You need Python 3.12, Node.js with npm, a running PostgreSQL
server, and the hardware JSONL file. Review its terms before importing. See
[How to run](../how-to-run.md) for setup details and troubleshooting; the
`checkpoints\module-1` snapshot has its own setup.

## Install and prepare

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Set-Location frontend
npm.cmd ci
Set-Location ..
Get-Service | Where-Object { $_.Name -match 'postgres' } | Select-Object Name, Status
```

Start the PostgreSQL service if it is stopped. Create a fresh database using a
role allowed to create databases. Enter its password at the prompt:

```powershell
psql -h 127.0.0.1 -U postgres -d postgres -c "CREATE DATABASE rag_tutorial;"
```

If `psql` is not on PATH, use its full path instead; this example is for the
default PostgreSQL 19 installation, so adjust it for your installation:

```powershell
& 'C:\Program Files\PostgreSQL\19\bin\psql.exe' -h 127.0.0.1 -U postgres -d postgres -c "CREATE DATABASE rag_tutorial;"
```

Use only one database-creation command. If the database already exists, choose
a fresh name instead of assuming it is empty.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

In `.env`, uncomment `DATABASE_URL` and replace its placeholders with your local
role, password and database. Save without sharing the URL. Keep
`GENERATION_PROVIDER=extractive` for the no-key path. Shell variables override
`.env`; see [connection setup](../how-to-run.md#2-prepare-postgresql-and-import-a-slice)
for password encoding and troubleshooting.

```powershell
.\.venv\Scripts\python.exe -c "import os; from dotenv import dotenv_values; print('DATABASE_URL is set:', bool(os.environ.get('DATABASE_URL', dotenv_values('.env').get('DATABASE_URL'))))"
Test-Path .\data\hardware-catalog\raw\meta_categories\meta_Tools_and_Home_Improvement.jsonl
```

Both checks should be `True`; the first does not verify connectivity. Stop and
correct them before importing:

```powershell
.\.venv\Scripts\python.exe scripts\load_jsonl_to_postgres.py --limit 200 --batch-size 50
```

Reruns upsert matching IDs without clearing old rows.

## Start the app

In one PowerShell window at the project root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In a second window at the project root:

```powershell
Set-Location frontend
npm.cmd run dev
```

Open the address printed by Vite, normally `http://127.0.0.1:5173`, and keep
both servers running. The catalog banner shows the database row count.

## Check the API and tests

In a third PowerShell window at the project root:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/catalog
Invoke-RestMethod "http://127.0.0.1:8000/api/db/products?query=tool&top_k=3"
Invoke-RestMethod http://127.0.0.1:8000/api/db/stats
$body = @{ question = "tool" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/ask -ContentType "application/json" -Body $body
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/rag/ask -ContentType "application/json" -Body $body
.\.venv\Scripts\python.exe -m pytest -q
Set-Location frontend
npm.cmd run build
Set-Location ..
```

Search results depend on the imported slice. The tests use fakes, not the live
database. For optional model providers and their privacy and cost boundaries,
see [model providers](../model-providers.md).
