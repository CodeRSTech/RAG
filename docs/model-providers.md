---
title: "Model providers and costs"
---
# Model providers and costs

## Choosing your provider

Start with **extractive** mode if you want to explore without an AI account or
model key: the app shows matching catalog excerpts rather than generating an
answer. A language model can instead write an answer using selected catalog
text. Choose one based on privacy, model availability, hardware, and cost:

- **Gemini:** hosted Google Developer API; supported by both answer routes in
  the evolving root app. Start with the [Gemini guide](how-to-guides/gemini.md).
- **Azure OpenAI:** hosted Azure deployment; supported by both answer routes.
  Start with the [Azure guide](how-to-guides/azure.md).
- **Ollama:** can run a model on your machine for `/api/ask`; `/api/rag/ask`
  uses deterministic local tools instead. Start with the
  [Ollama guide](how-to-guides/ollama.md) and choose a local model.

The Gemini integration is not present in the frozen checkpoints. The root
app and Module 1 checkpoint require PostgreSQL even in extractive mode.
Each module owns its configuration instructions; follow the links from the
shared provider guides. Hosted requests send questions and selected catalog
text to the provider and can incur charges. Review its terms, privacy, and
current pricing and decide what may be shared before making a request.

When Azure is selected, `/api/ask` calls Azure OpenAI chat completions directly.
The newer `/api/rag/ask` route uses LangChain's `AzureChatOpenAI` integration
with the same Azure endpoint, deployment, key, and API-version settings, then
exposes three bounded catalog tools to a chat deployment that supports tool
calling and caps the answer at 512 tokens. It does not create or call the separate
Azure AI Foundry Agent Service, which has a different hosted agent lifecycle
and API. Without `GENERATION_PROVIDER=azure`, the new route makes no model
request and uses deterministic local behavior in the frozen Module 1 snapshot.
The evolving root app additionally supports `GENERATION_PROVIDER=gemini` on
both question routes through the Gemini Developer API. Its separate
`backend/gemini.py` adapter reuses the bounded catalog tools, with at most three
tool calls, no automatic model retries, and 1,024 output tokens per response.
The Azure implementation and both checkpoints are unchanged. See the
[Gemini guide](how-to-guides/gemini.md) and
[root configuration](module-1/03-ask-with-tools.md#gemini-in-the-evolving-root-app).

## Two model jobs in RAG

- **Embeddings** can turn catalog text and questions into vectors used for similarity search. The root app instead uses PostgreSQL full-text search, not learned embeddings or remote embedding calls. Module 0 uses local TF-IDF vectors. If learned embeddings are added later, indexing can involve many calls and future questions need compatible embeddings.
- **Generation** takes the question and retrieved context and produces an answer. Its input includes the retrieved context, not just the user's question.

These can use different providers. A local vector index does not make remote embedding or generation private: the text sent in those requests still leaves your computer. Inspect a provider's data handling, retention, region, and terms before choosing it.

## Other providers

The following are **not implemented in this app** and cannot be selected with
`GENERATION_PROVIDER`. Their commented key placeholders in `.env.example` are
reserved for possible future work and may change; adding a key does not enable
an integration. These links explain the providers' own setup, not setup for
this application.

| Hosted alternative | Official setup |
| --- | --- |
| OpenAI API | [OpenAI developer quickstart](https://developers.openai.com/api/docs/quickstart/) |
| Anthropic API | [Anthropic getting started](https://platform.claude.com/docs/en/get-started) |
| Groq API | [Groq quickstart](https://console.groq.com/docs/quickstart) |
| OpenRouter API | [OpenRouter quickstart](https://openrouter.ai/docs/quickstart) |

Consumer subscriptions and API billing are separate; do not assume a chat
subscription includes API credits. These are examples, not an exhaustive
list or an implementation recommendation.

## Understand and control cost

Hosted model usage is often priced by tokens, which are pieces of text rather than exact word counts. Charges can differ for input and output tokens, model, region, deployment type, and service. Embedding the dataset and generating answers are separate workloads. Re-indexing, repeated experiments, large retrieved contexts, and errors or retries can increase usage. Azure resources used alongside a model can have their own charges.

Before making paid calls:

1. Check current pricing for your provider and model, for example [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing) or [Azure OpenAI pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/). Check availability and quotas as well; do not rely on fixed figures in a tutorial.
2. Confirm account billing, any credits and their expiration or eligibility, currency and taxes, and the difference between billing arrangements. An API account or Azure subscription may require payment setup.
3. Start with a small dataset sample and a small number of requests. Estimate cost from the provider's current rates and your expected input, output, and embedding volume; measure actual usage before scaling.
4. Configure the available budget alerts, usage limits, and quotas for the chosen account. Alerts are not necessarily hard spending caps; verify each control's behavior. Monitor billing and stop resources when appropriate.

## Credentials and next decision

Keep credentials local and out of Git, logs, screenshots, and shared prompts. Follow the provider's current authentication guidance; use environment variables or a local secrets mechanism rather than hardcoding keys. A `.env` file is sensitive; although the root `.gitignore` excludes it, always verify Git status. Never paste a Kaggle or model-provider key into documentation or chat.

Before enabling Azure generation or tool calling, agree on what data may be
transmitted and review current costs. `/api/rag/ask` sends the question and
bounded tool results to the model; the configured database and its raw JSONB
records are not sent wholesale. The app's Azure integration expects an Azure
OpenAI-compatible deployment and API; other Foundry model endpoint types are
not supported. Compare local options if you want to avoid sending catalog
text to a hosted model.
