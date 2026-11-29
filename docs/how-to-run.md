# How to run

??? info "These commands use terminal on Windows and start in the project root. Python 3.12 and Node.js with npm are required. The existing `.venv` is used below; npm is provided with Node.js. The application uses fictional demo products by default; no model, cloud account, credentials, or downloaded Kaggle data are needed for that mode."

## 1. Install dependencies

From the project root, create the environment if needed and install dependencies:

```terminal
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Set-Location frontend
npm.cmd ci
Set-Location ..
```

??? info "Calling the virtual environment's Python directly avoids activation and execution-policy issues. Alternatively, `.\.venv\Scripts\Activate.ps1` activates it for the current shell if your policy allows it. `npm.cmd` avoids the terminal `npm.ps1` execution-policy restriction."

## 2. Start the backend and frontend

Start the backend in one terminal. From the project root, run:

```terminal
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Start the frontend in a second terminal. From the project root, run:

```terminal
Set-Location frontend
npm.cmd run dev
```

Open the local address printed by Vite (normally `http://127.0.0.1:5173`). Keep both windows open; press Ctrl+C in each to stop them. Vite forwards `/api` requests to the backend at `127.0.0.1:8000`. FastAPI's interactive endpoint documentation is at `http://127.0.0.1:8000/docs`. These servers are for local learning, not an authenticated public deployment.

The React homepage is served by Vite, not FastAPI. Opening `http://127.0.0.1:8000/` returns HTTP 404 with `{"detail":"Not Found"}` because the backend has no `/` route. Use the Vite address for the UI, or `/docs` on port 8000 for the API documentation.

???+ warning "Port 8000 is already in use"

    On Windows, `WinError 10048` means another process is already listening on the requested address and port. It may be a backend you started earlier. To identify the listener in terminal:
    
    ```terminal
    Get-NetTCPConnection -LocalPort 8000 -State Listen |
        Select-Object LocalAddress, LocalPort, OwningProcess
    Get-Process -Id <OwningProcess>
    ```
    
    Replace `<OwningProcess>` with the PID from the first command. If it is your existing backend, use it or stop it with Ctrl+C in its terminal before restarting. If it is another application, decide whether to stop it; do not terminate a process without identifying it first. You can also start the backend with `--port 8001`, but the frontend will still send API requests to port 8000 unless you change the proxy target in `frontend\vite.config.ts` and restart Vite.
    
    If you see a startup error about a catalog, provider, or missing package, read the backend terminal error and check the configuration below. The UI displays request errors; it does not silently switch providers.

## 3. Try it

Ask questions such as **"Which products help organize my desk?"**, **"Is there a reusable travel mug?"**, or **"Which backpack has a laptop compartment?"** The default index ranks overlapping words, so rephrase if it finds no matching terms. In extractive mode, the "answer" is explicitly labeled as catalog excerpts, not generated prose; the displayed product IDs identify the sources.

In **Filter products**, try category `Office`, maximum price `25`, or the sale checkbox. Filters are exact conditions over available fields, not model-directed tools. Unknown values do not match a filter. The first 50 results and the total matching count are shown.

## 4. Optional: Azure OpenAI in Microsoft Foundry

You can keep using extractive mode with no Azure key. For generated answers, create an Azure resource and deploy a model that supports Azure OpenAI chat completions. A Foundry project alone does not necessarily mean a compatible model deployment is ready. Follow the [Microsoft Azure OpenAI documentation](https://learn.microsoft.com/en-us/azure/ai-services/openai/overview) for current deployment, endpoint, API-version, region, access, and quota details.

Copy the placeholder template from the project root:

```terminal
Copy-Item .env.example .env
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

**Privacy and cost:** Azure receives the question and up to three retrieved product names, descriptions, and IDs for each matching question. Review the data and provider terms before using real catalog data. Calls may be billed; check current pricing, deployment quotas, credits, and budget alerts in [Model providers and costs](model-providers.md). Keep `.env` private, never share it or commit it, and rotate a key in Azure if it is exposed. `.gitignore` excludes `.env`, but check Git status before committing. The app requires the Azure OpenAI-compatible endpoint and chat-completions API; other Foundry endpoint types need a different integration.

Alternatively, if you have installed and started Ollama and downloaded a suitable local model, set `GENERATION_PROVIDER=ollama` and `OLLAMA_MODEL` to that model's name in `.env`, then restart the backend. Requests go to `127.0.0.1:11434`; choose a local model, not an Ollama cloud model, for local inference.

## 5. Optional: use your CSV

The chosen Kaggle download was not present at `data\ecommerce` when inspected. See [Dataset choice](dataset-choice.md) to check or download it. List filenames and inspect only the CSV header before mapping fields; for a single CSV file, for example:

```terminal
Get-Content .\data\ecommerce\YOUR_FILE.csv -TotalCount 1
```

Replace `YOUR_FILE.csv` with the actual filename. The following **example mapping** uses placeholder column names, not claims about the Kaggle schema. Choose real header names and a real CSV path after inspection. Put the mapping in `.env` or set the variables in the backend shell:

```dotenv
CATALOG_CSV=data/ecommerce/YOUR_FILE.csv
CATALOG_COLUMN_NAME=YOUR_NAME_COLUMN
CATALOG_COLUMN_DESCRIPTION=YOUR_DESCRIPTION_COLUMN
# Optional, only if these columns exist and have compatible values:
CATALOG_COLUMN_ID=YOUR_ID_COLUMN
CATALOG_COLUMN_CATEGORY=YOUR_CATEGORY_COLUMN
CATALOG_COLUMN_PRICE=YOUR_PRICE_COLUMN
CATALOG_COLUMN_ON_SALE=YOUR_SALE_COLUMN
```

Remove unused optional mapping lines rather than leaving placeholders. Paths are relative to the backend's current working directory (the project root in the commands above). CSV must have a unique header, UTF-8 encoding, and nonempty name and description in each row. Mapped IDs must be unique and nonempty; without an ID column, row numbers are used and can change if the file changes. Prices must be plain non-negative numbers without currency symbols; sale flags accept true/false, yes/no, or 1/0 (case-insensitive). Empty optional values are unknown, not false. The app reports invalid data at startup; it does not guess schemas or automatically convert dataset formats.

Restart the backend after changing the file or mapping. Delete the `CATALOG_*` settings to return to the demo. This simple in-memory index is intended for small datasets and may be slow or use substantial memory for a large Kaggle file. Review dataset terms before sharing or sending data remotely.

## 6. Run checks

From the project root:

```terminal
.\.venv\Scripts\python.exe -m pytest -q
Set-Location frontend
npm.cmd run build
Set-Location ..
```

Tests use the demo catalog and mock the Azure generation boundary; they do not call Azure or verify a live deployment. The separate [Module 0 checkpoint](checkpoint.md) has its own setup and tests. Docker and a production deployment are not implemented.
