---
title: "How to run"
---
# How to run


## 1. Install dependencies

From the project root, create the environment if needed and install dependencies:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Set-Location frontend
npm.cmd ci
Set-Location ..
```

<details>
<summary>Info on running the project</summary>

These commands use terminal on Windows and start in the project root. Python 3.12 and Node.js with npm are required. The existing `.venv` is used below; npm is provided with Node.js. The root app requires a local PostgreSQL catalog and a hardware JSONL slice; no model key or cloud account is needed for extractive mode.


</details>

<details>
<summary>Info on using the virtual environment and npm</summary>

Calling the virtual environment's Python directly avoids activation and execution-policy issues. Alternatively, `.\.venv\Scripts\Activate.ps1` activates it for the current shell if your policy allows it. `npm.cmd` avoids the terminal `npm.ps1` execution-policy restriction.


</details>

## 2. Prepare PostgreSQL and import a slice

Install and start a local PostgreSQL server if needed; see the
[official PostgreSQL downloads](https://www.postgresql.org/download/).
On Windows, check the service from PowerShell:

```powershell
Get-Service | Where-Object { $_.Name -match 'postgres' } | Select-Object Name, Status
```

The installed service should be running. If it is stopped, start it using
Windows Services; if no service appears, finish PostgreSQL server setup.
pgAdmin can also create the database below, but the Python app still needs
its own connection setting.

Create a dedicated empty database. This example uses the `postgres` role and
the default local port; substitute your role if it can create databases.
Enter its password at the prompt, not in the command:

```powershell
psql -h 127.0.0.1 -U postgres -d postgres -c "CREATE DATABASE rag_tutorial;"
```

If PowerShell cannot find `psql`, use the executable in your PostgreSQL
installation instead. For example, for version 19 at the default path:

```powershell
& 'C:\Program Files\PostgreSQL\19\bin\psql.exe' -h 127.0.0.1 -U postgres -d postgres -c "CREATE DATABASE rag_tutorial;"
```

Replace `19` and the path with your installed version and location. If the
database already exists, do not assume it is empty; choose a fresh name and
use that name in the connection below. A connection-refused error means the
server is not reachable at that host and port; check that it is running and
your PostgreSQL installation's port.

From the project root, copy the template only if `.env` does not already
exist, then open it locally:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

In `.env`, remove the leading `#` from the `DATABASE_URL` example and replace
`YOUR_ROLE`, `YOUR_PASSWORD`, and, if necessary, the host, port and database
name with your local settings. Save the file. `DATABASE_URL` tells the loader
and backend which database to use. A password in a connection URL must be
[percent-encoded](https://www.postgresql.org/docs/current/libpq-connect.html#LIBPQ-CONNSTRING-URIS)
when it contains URI-reserved characters. Never commit or share the completed
URL. Existing shell environment variables override `.env`; check for an
override with `Test-Path Env:DATABASE_URL` without printing its value.

From the project root, check whether a nonempty connection setting is
available to the loader, without printing it:

```powershell
.\.venv\Scripts\python.exe -c "import os; from dotenv import dotenv_values; print('DATABASE_URL is set:', bool(os.environ.get('DATABASE_URL', dotenv_values('.env').get('DATABASE_URL'))))"
```

This checks only that a value exists, not that it is valid or reachable. If
the loader reports `provide --dsn or set DATABASE_URL`, configure the value
as above and check for a shell override. If authentication fails, check the
role, password and local PostgreSQL authentication settings without sharing
the connection URL.

The hardware JSONL is a separate alternative to the selected Kaggle dataset.
Check the file and review its terms before importing. From the project root:

```powershell
Test-Path .\data\hardware-catalog\raw\meta_categories\meta_Tools_and_Home_Improvement.jsonl
.\.venv\Scripts\python.exe scripts\load_jsonl_to_postgres.py --limit 200 --batch-size 50
```

If the file is elsewhere, provide its actual path using `--input` or set
`HARDWARE_JSONL_PATH`. The loader creates the table and indexes and upserts
bounded batches. `--limit` counts physical lines, including invalid or blank
ones; `--limit 0` explicitly streams to EOF. Reruns update matching IDs but
do not remove older records. Use a dedicated fresh database to avoid mixing
catalogs; the application does not verify record provenance.

## 3. Start the backend and frontend

Start the backend in one terminal. From the project root, run:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Start the frontend in a second terminal. From the project root, run:

```powershell
Set-Location frontend
npm.cmd run dev
```

Open the local address printed by Vite (normally `http://127.0.0.1:5173`). 
Keep both windows open. 
Vite forwards `/api` requests to the backend at `127.0.0.1:8000`. 
FastAPI's interactive endpoint documentation is at `http://127.0.0.1:8000/docs`.

<details>
<summary>Info on the backend and frontend</summary>

These servers are for local learning, not an authenticated public deployment.
The React homepage is served by Vite, not FastAPI.
Opening `http://127.0.0.1:8000/` returns HTTP 404 with `{"detail":"Not Found"}` because the backend has no `/` route.
Use the Vite address for the UI, or `/docs` on port 8000 for the API documentation.


</details>

<details>
<summary>Port 8000 is already in use?</summary>


On Windows, `WinError 10048` means another process is already listening on the requested address and port. It may be a backend you started earlier. To identify the listener in terminal:

```powershell
Get-NetTCPConnection -LocalPort 8000 -State Listen |
    Select-Object LocalAddress, LocalPort, OwningProcess
Get-Process -Id <OwningProcess>
```

Replace `<OwningProcess>` with the PID from the first command. If it is your existing backend, use it or stop it with Ctrl+C in its terminal before restarting. If it is another application, decide whether to stop it; do not terminate a process without identifying it first. You can also start the backend with `--port 8001`, but the frontend will still send API requests to port 8000 unless you change the proxy target in `frontend\vite.config.ts` and restart Vite.

If you see a startup error about a catalog, provider, or missing package, read the backend terminal error and check the configuration below. The UI displays request errors; it does not silently switch providers.


</details>

## 4. Try it

Check that the banner says **PostgreSQL catalog** and shows the imported count.
Try terms from your own slice. PostgreSQL full-text ranking differs from Module
0's TF-IDF and can miss synonyms. In extractive mode, the answer is explicitly
labeled as catalog excerpts, not generated prose; product IDs identify sources.

In **Filter products**, try an exact category or maximum price. Unknown values
do not match a filter. The first 50 results and total matching count are shown.
The old `on_sale` filter is unsupported and returns HTTP 400 if sent.

From another PowerShell window, try the API without a model:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/catalog
Invoke-RestMethod "http://127.0.0.1:8000/api/db/products?query=tool&top_k=3"
Invoke-RestMethod http://127.0.0.1:8000/api/db/stats
$body = @{ question = "tool" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/rag/ask -ContentType "application/json" -Body $body
```

An empty initialized catalog starts successfully and shows zero rows; import
and reload to use it. Missing configuration, unreachable PostgreSQL, or a
missing table prevents startup with an error. If a running database becomes
unavailable, affected endpoints return HTTP 503 rather than switching data.

<span id="optional-azure-openai-in-microsoft-foundry"></span>

### Optional model generation

Extractive mode requires no model or key. For the root app's Azure and Ollama
settings, including what Azure receives and the local-mode differences, see
[Module 1 model configuration](module-1/03-ask-with-tools.md#optional-model-configuration).
The shared [Azure](how-to-guides/azure.md) and [Ollama](how-to-guides/ollama.md)
guides explain provider setup, privacy and cost.
For a comparison of supported and future options, see
[Choosing your provider](model-providers.md#choosing-your-provider).

The root app and Module 1 checkpoint also support **Google Gemini** on both
answer routes; the Module 0 checkpoint does not. See the [Gemini guide](how-to-guides/gemini.md)
and [root-app configuration and restart steps](module-1/03-ask-with-tools.md#gemini-in-the-evolving-root-app).
No Azure configuration changes are required. Approve sending the question and
selected evidence to Google and review pricing before submitting a question.
Checking `/api/catalog` only confirms mode selection and makes no model call.

## 5. Run checks

From the project root:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
Set-Location frontend
npm.cmd run build
Set-Location ..
```

<details>
<summary>Info on the checks</summary>

Tests use synthetic JSONL and mock database and model calls; they do not read the large dataset, contact hosted providers, or verify a live deployment.
The separate [Module 0 checkpoint](checkpoint.md) has its own setup and tests.
Docker and a production deployment are not implemented.

</details>
