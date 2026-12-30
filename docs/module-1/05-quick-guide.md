---
title: "5. Quick guide"
---
# 5. Quick guide

[Module index](README.md) | Previous: [Check and next](04-check-and-next.md)

## Pre-requisites

:::note[Setting up the environment]
Start PowerShell in the project root. You need **Python 3.12**, **Node.js with npm**, **a running PostgreSQL
server**, and **the hardware JSONL file**. *Review its terms before importing*. 
See [How to run](../how-to-run.md) for setup details and troubleshooting; the
`checkpoints\module-1` snapshot has its own setup.
:::

### Load the virtual environment and install dependencies

```powershell
py -3.12 -m venv .venv
python -m pip install -r requirements.txt
```

### Initialize the frontend

```powershell
Set-Location frontend
npm.cmd ci
Set-Location ..
Get-Service | Where-Object { $_.Name -match 'postgres' } | Select-Object Name, Status
```

### Start the PostgreSQL service and create a new database

```powershell
psql -h 127.0.0.1 -U postgres -d postgres -c "CREATE DATABASE rag_tutorial;"
```

:::tip[If `psql` is not on PATH]
Use its full path instead. This example is for the default PostgreSQL 19
installation, so adjust it for your installation:

```powershell
& 'C:\Program Files\PostgreSQL\19\bin\psql.exe' -h 127.0.0.1 -U postgres -d postgres -c "CREATE DATABASE rag_tutorial;"
```
:::

### Create a local `.env` file

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

The first command copies the template only if `.env` does not already exist.
The second opens your local settings in Notepad.

**Database:** Uncomment `DATABASE_URL` and replace its placeholders with your
local role, password and database. Save without sharing the URL. See
[connection setup](../how-to-run.md#2-prepare-postgresql-and-import-a-slice)
for password encoding and troubleshooting.

**Answer provider:** Set `GENERATION_PROVIDER` to one of the implemented values
below. The default, `extractive`, needs no model key. See
[Module 1 model configuration](03-ask-with-tools.md#optional-model-configuration)
for the required settings and restart steps.

| Value or option | What it does | Implemented? | Guide |
| --- | --- | --- | --- |
| `extractive` | Returns catalog excerpts without a language model. | Yes | [Choosing your provider](../model-providers.md#choosing-your-provider) |
| `gemini` | Uses Google's hosted model for both answer routes. | Yes, root app only | [Gemini](../how-to-guides/gemini.md) |
| `azure` | Uses an Azure-hosted model for both answer routes. | Yes | [Azure](../how-to-guides/azure.md) |
| `ollama` | Uses Ollama for `/api/ask`; the tool route stays local. | Yes | [Ollama](../how-to-guides/ollama.md) |
| OpenAI, Anthropic, Groq, OpenRouter | Future options; their placeholders do not enable them. | No | [Other providers](../model-providers.md#other-providers) |

Hosted providers send the question and selected catalog information to the
provider and may charge for requests. Review the guide and decide what you
are willing to share before using one. Existing shell variables override `.env`;
restart the backend after changing settings.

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
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In a second window at the project root:

```powershell
Set-Location frontend
npm.cmd run dev
```

Open the address printed by Vite, normally `http://127.0.0.1:5173`, and keep
both servers running. The catalog banner shows the database row count.

## Try it

Write a question in **Ask about products** or **Ask with catalog tools**.
For this example, enter “What kind of products are there?” in **Ask with
catalog tools** and select **Ask with tools**.

:::note[Info]
The following example used Gemini's **`gemini-3.5-flash-lite`** model in the
evolving root app. Answers depend on your imported catalog and
selected provider. The frozen Module 1 checkpoint does not support this
provider. Model availability can change; see the [setup guide](../how-to-guides/gemini.md).
Before using a hosted model, decide what you are willing to share and review
the provider's terms and costs: questions and tool results leave your machine.
:::

![Ask with catalog tools showing a question about product types and an example answer with category counts](images/ask-with-tools.png)

## How it works

For the hosted-model example above, the request follows this path:

```text
React → FastAPI → model → FastAPI → PostgreSQL
                   ↑                  |
                   └── tool result ───┘
React ← FastAPI ← model's answer
```

### 1. FastAPI chooses the provider

React sends the question as JSON to `POST /api/rag/ask`. During development,
Vite forwards `/api` requests to the local FastAPI backend. At startup, the
backend reads its provider setting; for this example, the route calls
`run_gemini()` in `backend\gemini.py`.

### 2. The model learns which tools it can request

A **tool** is a named function with defined inputs. LangChain describes these
three catalog tools to the model:

| Tool | Purpose |
| --- | --- |
| `search_catalog` | Find matching products, optionally using filters. |
| `product_details` | Find one product by ID. |
| `catalog_statistics` | Get the product count, average rating and up to ten categories. |

The backend sends the question, tool descriptions and instructions to the
model. Your API key stays on the backend; it is not sent to React.

### 3. The backend runs a requested tool

For the example question, the model **might** request `catalog_statistics`.
This is one possible exchange, not a record of a particular request:

```text
Model: Please run catalog_statistics.
Backend: Run the tool against PostgreSQL.
PostgreSQL: Return the count and top categories.
Backend: Send the tool result to the model.
Model: Write an answer using the result.
```

The model does not connect to PostgreSQL or execute SQL. The backend validates
and runs requested tools, allowing at most three calls per question. Tool
definitions are in `backend\rag.py`; database queries are in
`backend\database.py`. The final API response does not include a tool-call
trace, so it does not show which tools were requested.

### 4. React displays the answer

FastAPI returns the answer, provider and any product records collected as
sources. React displays the answer and product cards. A statistics-only answer
can have no product cards: counts and categories are not individual product
records. Generated claims and citations are not automatically verified.

**Quick check:** With the backend running, use this local endpoint to see the
kind of information `catalog_statistics` can return. It does not call the model:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/db/stats
```

## Check the API and tests

In a third PowerShell window at the project root:

The two `POST` commands use your selected provider. With Gemini or Azure
selected, they may send the question and catalog information to that provider
and incur charges. To avoid a model request, select `extractive` and restart
the backend first.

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

For optional Gemini generation in the **root app only**, follow the
[Gemini configuration and restart steps](03-ask-with-tools.md#gemini-in-the-evolving-root-app)
after reviewing data sharing and costs. Neither checkpoint has Gemini support.