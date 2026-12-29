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

Optional Ollama generation applies to `/api/ask`; `/api/rag/ask` remains
deterministic unless Azure is selected. Azure receives the question and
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
