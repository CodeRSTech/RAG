# How to run


## 1. Install dependencies

From the project root, create the environment if needed and install dependencies:

```terminal
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Set-Location frontend
npm.cmd ci
Set-Location ..
```

??? info "Info on running the project"
    These commands use terminal on Windows and start in the project root. Python 3.12 and Node.js with npm are required. The existing `.venv` is used below; npm is provided with Node.js. The root app requires a local PostgreSQL catalog and a hardware JSONL slice; no model key or cloud account is needed for extractive mode.

??? info "Info on using the virtual environment and npm"
    Calling the virtual environment's Python directly avoids activation and execution-policy issues. Alternatively, `.\.venv\Scripts\Activate.ps1` activates it for the current shell if your policy allows it. `npm.cmd` avoids the terminal `npm.ps1` execution-policy restriction.

## 2. Prepare PostgreSQL and import a slice

Start a local PostgreSQL server and create a dedicated empty database for
Module 1 using your existing PostgreSQL setup. If PostgreSQL is not installed,
see the [official PostgreSQL downloads](https://www.postgresql.org/download/).
For example, if `psql` is on
PATH and your local role permits database creation:

```powershell
psql -U postgres -c "CREATE DATABASE rag_tutorial;"
```

Copy `.env.example` to `.env` if needed, then set `DATABASE_URL` there to your
local PostgreSQL connection URL. Use your actual local role and database;
never commit or share the URL if it contains a password. Shell environment
variables take precedence over `.env`. Avoid putting passwords into shell
history; see PostgreSQL's authentication documentation for local options.
For example, `postgresql://YOUR_ROLE@127.0.0.1:5432/rag_tutorial` omits a
password; replace the role and use an appropriate local authentication method.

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

```terminal
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Start the frontend in a second terminal. From the project root, run:

```terminal
Set-Location frontend
npm.cmd run dev
```

Open the local address printed by Vite (normally `http://127.0.0.1:5173`). 
Keep both windows open. 
Vite forwards `/api` requests to the backend at `127.0.0.1:8000`. 
FastAPI's interactive endpoint documentation is at `http://127.0.0.1:8000/docs`.

??? info "Info on the backend and frontend"
    These servers are for local learning, not an authenticated public deployment.
    The React homepage is served by Vite, not FastAPI. 
    Opening `http://127.0.0.1:8000/` returns HTTP 404 with `{"detail":"Not Found"}` because the backend has no `/` route. 
    Use the Vite address for the UI, or `/docs` on port 8000 for the API documentation.

??? warning "Port 8000 is already in use?"

    On Windows, `WinError 10048` means another process is already listening on the requested address and port. It may be a backend you started earlier. To identify the listener in terminal:
    
    ```terminal
    Get-NetTCPConnection -LocalPort 8000 -State Listen |
        Select-Object LocalAddress, LocalPort, OwningProcess
    Get-Process -Id <OwningProcess>
    ```
    
    Replace `<OwningProcess>` with the PID from the first command. If it is your existing backend, use it or stop it with Ctrl+C in its terminal before restarting. If it is another application, decide whether to stop it; do not terminate a process without identifying it first. You can also start the backend with `--port 8001`, but the frontend will still send API requests to port 8000 unless you change the proxy target in `frontend\vite.config.ts` and restart Vite.
    
    If you see a startup error about a catalog, provider, or missing package, read the backend terminal error and check the configuration below. The UI displays request errors; it does not silently switch providers.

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

### Optional Azure OpenAI in Microsoft Foundry

??? example "Optional: Azure OpenAI in Microsoft Foundry"

    You can keep using extractive mode with no Azure key. For generated answers, create an Azure resource and deploy a model that supports Azure OpenAI chat completions. A Foundry project alone does not necessarily mean a compatible model deployment is ready. Follow the [Microsoft Azure OpenAI documentation](https://learn.microsoft.com/en-us/azure/ai-services/openai/overview) for current deployment, endpoint, API-version, region, access, and quota details.
    
    If you have not already created `.env`, copy the placeholder template from
    the project root. Do not overwrite an existing configuration:
    
    ```terminal
    if (-not (Test-Path .env)) { Copy-Item .env.example .env }
    ```
    
    Edit `.env` **locally**, replacing placeholders with your resource endpoint, API key, deployment name (not necessarily the model name), and an API version supported by your deployment:
    
    ```dotenv
    GENERATION_PROVIDER=azure
    AZURE_OPENAI_ENDPOINT=https://YOUR-RESOURCE.openai.azure.com/
    AZURE_OPENAI_API_KEY=YOUR_API_KEY
    AZURE_OPENAI_DEPLOYMENT=YOUR_DEPLOYMENT_NAME
    AZURE_OPENAI_API_VERSION=2024-10-21
    ```
    
    The version shown is an example, not a guarantee of support for every deployment; check current Microsoft guidance. Restart the backend after changes. On startup, `python-dotenv` reads the root `.env` into the backend process; existing environment variables take precedence. The frontend never needs the key. `GENERATION_PROVIDER=extractive` restores no-key mode; remove or change any overriding shell environment variable as needed.
    
    **Privacy and cost:** The existing `/api/ask` route sends the question and up to three retrieved product names, descriptions, and IDs to Azure. The `/api/rag/ask` route sends the question and only the bounded results returned by its tools. Review the data and provider terms before using real catalog data. Calls may be billed; check current pricing, deployment quotas, credits, and budget alerts in [Model providers and costs](model-providers.md). Keep `.env` private, never share it or commit it, and rotate a key in Azure if it is exposed. `.gitignore` excludes `.env`, but check Git status before committing. The app requires the Azure OpenAI-compatible endpoint and chat-completions API; other Foundry endpoint types need a different integration.
    
    Alternatively, if you have installed and started Ollama and downloaded a suitable local model, set `GENERATION_PROVIDER=ollama` and `OLLAMA_MODEL` to that model's name in `.env`, then restart the backend. Requests go to `127.0.0.1:11434`; choose a local model, not an Ollama cloud model, for local inference.

## 5. Run checks

From the project root:

```terminal
.\.venv\Scripts\python.exe -m pytest -q
Set-Location frontend
npm.cmd run build
Set-Location ..
```

??? info "Info on the checks"
    Tests use synthetic JSONL and mock database and Azure calls; they do not read the large dataset, contact Azure, or verify a live deployment.
    The separate [Module 0 checkpoint](checkpoint.md) has its own setup and tests.
    Docker and a production deployment are not implemented.
