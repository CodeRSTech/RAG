---
title: "3. Ask with tools"
---
# 3. Ask with tools

[Module index](README.md) | Previous: [Search and filter](02-search-and-filter.md) | Next: [Check and next](04-check-and-next.md)

The one-pass `/api/ask` route searches PostgreSQL first and returns at most
three source records. In extractive mode it copies matching excerpts; no
model generates an answer. Try a word that occurs in your imported products:

```powershell
$body = @{ question = "tool" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/ask -ContentType "application/json" -Body $body
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/rag/ask -ContentType "application/json" -Body $body
```

The second route uses a *tool*: a named function with defined inputs. In
default local mode a deterministic router selects search, ID lookup, or
overall statistics; it makes no model request. The optional Azure path gives
LangChain tool schemas to an Azure OpenAI-compatible chat deployment. The model
may request tools, but the backend validates and executes them, limiting
execution to three calls. Each search returns at most ten records.

The paragraphs and provider configuration below also describe the independently
configured Module 1 checkpoint, refreshed to include
[Gemini](#gemini-in-the-evolving-root-app).

Optional Ollama generation applies to `/api/ask`; `/api/rag/ask` remains
deterministic unless Azure or Gemini is selected. Azure receives the question and
selected context or tool results, may incur charges, and requires a deliberate
decision to share real catalog content. Review
[providers and costs](../model-providers.md) before opting in. The integration
is not Azure AI Foundry Agent Service.

## Optional model configuration

No model setup is needed for the default local path. To opt in, first review
the shared [Azure](../how-to-guides/azure.md) or [Ollama](../how-to-guides/ollama.md)
guide. Azure can charge for requests. `/api/ask` sends the question and up to
three product IDs, names and descriptions; `/api/rag/ask` sends the question
and bounded tool results, which can include product fields or aggregate
statistics. Decide what data may leave your computer before enabling Azure.

For the root app, open the root `.env` you prepared in
[Prepare and import](01-prepare-and-import.md):

```powershell
notepad .env
```

For the independently configured `checkpoints\module-1` snapshot, use **its
own** `.env` instead; it does not read the root file. After following the
checkpoint README for its database setup, open that file from the repository
root with `notepad .\checkpoints\module-1\.env`.

In the chosen file, edit the existing lines for **one** option. For Azure, use
your own endpoint, key, deployment name and supported API version:

```dotenv
GENERATION_PROVIDER=azure
AZURE_OPENAI_ENDPOINT=https://YOUR-RESOURCE.openai.azure.com/
AZURE_OPENAI_API_KEY=YOUR_API_KEY
AZURE_OPENAI_DEPLOYMENT=YOUR_DEPLOYMENT_NAME
AZURE_OPENAI_API_VERSION=YOUR_SUPPORTED_API_VERSION
```

Do not leave the deployment placeholder in place. Copy the deployment's
actual name from the Azure/Foundry resource's deployment list; it may differ
from the model name. Choose an API version documented for Azure OpenAI chat
completions and supported by that resource. The version in `.env.example` is
only an example, not a promise that it works for your deployment. See the
[Azure guide](../how-to-guides/azure.md#find-the-deployment-name-and-api-version)
for where to look and an endpoint compatibility check. For `/api/rag/ask`, the
deployment must also support tool calling.

For Ollama, select an installed **local** model instead:

```dotenv
GENERATION_PROVIDER=ollama
OLLAMA_MODEL=YOUR_LOCAL_MODEL
```

Save the file locally and restart the corresponding backend. Existing shell
variables override `.env`. To return to no-key mode, set
`GENERATION_PROVIDER=extractive`, remove or change any shell override, and
restart. Never share credentials or the completed file.

For more on LangChain and tools, see the
[official learning resources](../how-to-guides/learning-resources.md).

**Check:** Identify which component chooses the operation in local and Azure
tool modes, and what would leave your machine in Azure mode.

The matching checkpoint tool implementation is
`checkpoints\module-1\backend\rag.py`.

## Gemini in the evolving root app

**Implemented in the root app and Module 1 checkpoint:** Gemini can generate
answers for both `/api/ask` and `/api/rag/ask`. Module 0 does not support it.
Gemini's provider adapter is `backend/gemini.py`;
it reuses the bounded catalog tools defined in `backend/rag.py`.

First review the [Gemini guide](../how-to-guides/gemini.md) for key/model
selection, data handling, pricing, and quotas. Make a deliberate choice to
send your question and retrieved evidence to Google before using these routes.
The one-pass route sends up to three IDs, names, and descriptions. The tool
route sends the question, tool descriptions, and bounded product fields or
aggregate statistics; it can make several model requests per question.

From the **repository root** in PowerShell, update dependencies and open your
existing root configuration without overwriting it:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

For the Module 1 checkpoint instead, first follow its README setup, then run
the same commands from `checkpoints\module-1`. Its virtual environment and
`.env` are separate from the root app's.

Edit the provider line and add or update these two Gemini settings locally:

```dotenv
GENERATION_PROVIDER=gemini
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
GEMINI_MODEL=YOUR_AVAILABLE_CHAT_MODEL_ID
```

Use the exact available model ID from Google AI Studio/model documentation;
choose one supporting text generation and function calling. No default model
is assumed. Keep your existing `DATABASE_URL`: PostgreSQL is still required.
Azure settings can remain in the file; they are not validated or used when
Gemini is selected. Never share the completed file or put the key in React.

Stop the chosen backend with Ctrl+C in its terminal. In that same
terminal at the chosen app's directory, remove any provider override **if you want
the `.env` choice to apply**, then restart:

```powershell
Remove-Item Env:GENERATION_PROVIDER -ErrorAction SilentlyContinue
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Existing shell/IDE variables override `.env`, including Gemini key/model
settings. Remove stale overrides in the launching environment without printing
their values. A frontend restart is unnecessary; reload its page for the new
banner. In a separate PowerShell terminal, this read-only check contacts only
your local backend (not Google):

```powershell
(Invoke-RestMethod http://127.0.0.1:8000/api/catalog).mode
```

Expect `gemini` and a **Google Gemini generation enabled** banner. This checks
mode selection, not Google connectivity. **Only after approving the sharing
and possible charges**, submit one small question through **Search and answer**
or **Ask with tools**. Use words from your imported slice. The former skips
the model when search finds no matches; the latter always contacts the selected
model, even if it later finds no evidence.

Both Gemini routes return HTTP 502 on a model failure rather than falling back
to Azure or a local answer; database failures return 503. Tool mode permits at
most three validated catalog calls and rejects answers without tool evidence.
Generated citations are not automatically verified. Restore
`GENERATION_PROVIDER=extractive` and restart to return to the no-model path.
