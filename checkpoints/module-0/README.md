# Module 0 checkpoint

This directory is a self-contained snapshot of the initial product-catalog app:
FastAPI, React, local TF-IDF retrieval, deterministic filters, six fictional
products, and the optional Azure, Ollama, and mapped-CSV paths. It does not
import the evolving root application. The fictional CSV is the only dataset
copied here; larger future datasets belong in the shared, Git-ignored `data`
directory and must not be duplicated into checkpoints.

The snapshot is intentionally frozen for learning. Change it only to repair
reproducibility or address an important safety issue, and document any change.
It preserves Python dependency ranges and the frontend lockfile from the
snapshot; it is not guaranteed to run indefinitely as dependencies and
platforms change. The commands below target Windows PowerShell, Python 3.12,
and Node.js with npm. They require dependency downloads on the first setup.

## Set up and run the no-key demo

From the repository root, use a dedicated environment and dependencies:

```powershell
Set-Location .\checkpoints\module-0
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Set-Location frontend
npm.cmd ci
Set-Location ..
```

In the first PowerShell window, from `checkpoints\module-0`:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.demo:app --host 127.0.0.1 --port 8000
```

In a second window, from `checkpoints\module-0`:

```powershell
Set-Location frontend
npm.cmd run dev
```

Open the address printed by Vite. Check that the banner says **Demo catalog**
and **Extractive mode**; search for `desk organizer` or filter for sale products
with a maximum price of `25`. `backend.demo:app` ignores `.env`, provider and
catalog settings, and always uses the fictional catalog without model calls.
Stop each server with Ctrl+C.

The checkpoint and root app both normally use backend port 8000. Stop the root
backend before starting the checkpoint, or change both the checkpoint backend
port and its `frontend\vite.config.ts` proxy target before running them
simultaneously. Vite may choose another frontend port automatically.

## Optional configuration and checks

For the full original configuration behavior, use `backend.main:app` instead of
`backend.demo:app`. It reads only this checkpoint's `.env`, but inherited shell
variables still take precedence. Review the root
[run guide](../../docs/how-to-run.md) for CSV validation, provider setup,
privacy, and costs; paths for commands and `.env` are relative to this
checkpoint, not the root app. Copy `.env.example` to `.env` only when needed,
and never share credentials. Cloud generation sends the question and retrieved
product text to the provider and can incur charges. Obtain an explicit data and
cost decision before transmitting real data.

From `checkpoints\module-0`:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
Set-Location frontend
npm.cmd run build
Set-Location ..
```

Provider tests use fakes; they do not prove a live Azure deployment works.
