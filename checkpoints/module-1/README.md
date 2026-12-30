# Module 1 checkpoint

This directory is an independent snapshot of the PostgreSQL-backed Module 1
application. It has its own backend, frontend, loader, tests, and dependency
manifests; it does not import the evolving root app. It does not contain a
dataset, database, generated index, or credentials.

The root [Module 1 walkthrough](../../docs/module-1/README.md) explains the
flow. This snapshot is intended to preserve its stage; dependency ranges and
toolchains may still change, so indefinite reproducibility is not guaranteed.
It was refreshed to include the root app's Gemini provider; it remains
independently configured and will not update automatically.

## Setup on Windows

Install Python 3.12, Node.js, and PostgreSQL. From the repository root:

```powershell
Set-Location .\checkpoints\module-1
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Set-Location frontend
npm.cmd ci
Set-Location ..
Copy-Item .env.example .env
```

Create a dedicated empty local PostgreSQL database for this checkpoint. Set
`DATABASE_URL` in the checkpoint's `.env`, using your own local credentials
or authentication method. Do not copy a password into documentation or commit
the `.env` file. Shell variables override `.env`. Use a separate database
from the root app to prevent accidental mixing; the loader never clears it.

The dataset remains outside this snapshot. Verify that the hardware file is
present and review its terms, then import a bounded slice from the checkpoint
directory:

```powershell
Test-Path ..\..\data\hardware-catalog\raw\meta_categories\meta_Tools_and_Home_Improvement.jsonl
.\.venv\Scripts\python.exe scripts\load_jsonl_to_postgres.py --input ..\..\data\hardware-catalog\raw\meta_categories\meta_Tools_and_Home_Improvement.jsonl --limit 200 --batch-size 50
```

Use the actual path with `--input` if the file is elsewhere. The limit counts
physical lines; each batch is committed independently and reruns upsert IDs
without deleting other rows. `--limit 0` streams to EOF only when explicitly
chosen. Missing configuration, an unreachable database, or an uninitialized
table prevents startup. An initialized empty catalog is allowed.

## Run and check

From `checkpoints\module-1`, start the backend:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In another window, from `checkpoints\module-1\frontend`, run `npm.cmd run dev`
and open Vite's printed address. Stop another backend using port 8000 first
or configure both the backend port and the Vite proxy. The default extractive
provider does not call a model. Azure, Gemini, and Ollama are optional; Azure
and Gemini send questions and bounded product context to a hosted provider and
can incur charges. Review dataset terms and costs before opting in. For Gemini,
follow the [configuration steps](../../docs/module-1/03-ask-with-tools.md#gemini-in-the-evolving-root-app)
using this checkpoint's own directory, virtual environment, and `.env` file.

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/catalog
$body = @{ question = "tool" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/rag/ask -ContentType "application/json" -Body $body
```

From the checkpoint directory, run the offline checks:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
Set-Location frontend
npm.cmd run build
Set-Location ..
```

Tests use synthetic data and fake database/model calls; they do not prove a
live PostgreSQL, Azure, or Gemini configuration works.
