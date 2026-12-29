---
title: "Model providers and costs"
---
# Model providers and costs

Azure AI Foundry is the intended hosted option, but the app also runs without an account or key using extractive local retrieval. Optional Azure OpenAI-compatible generation and local Ollama generation are implemented; compare the options based on hardware, quality, privacy, and budget. Running the application and storing its data locally does not require the model itself to run locally. See the shared [Azure](how-to-guides/azure.md) and [Ollama](how-to-guides/ollama.md) guides, then follow the configuration in your module.

The original `/api/ask` route calls Azure OpenAI chat completions directly.
The newer `/api/rag/ask` route uses LangChain's `AzureChatOpenAI` integration
with the same Azure endpoint, deployment, key, and API-version settings, then
exposes three bounded catalog tools to a chat deployment that supports tool
calling and caps the answer at 512 tokens. It does not create or call the separate
Azure AI Foundry Agent Service, which has a different hosted agent lifecycle
and API. Without `GENERATION_PROVIDER=azure`, the new route makes no model
request and uses deterministic local behavior.

## Two model jobs in RAG

- **Embeddings** can turn catalog text and questions into vectors used for similarity search. The root app instead uses PostgreSQL full-text search, not learned embeddings or remote embedding calls. Module 0 uses local TF-IDF vectors. If learned embeddings are added later, indexing can involve many calls and future questions need compatible embeddings.
- **Generation** takes the question and retrieved context and produces an answer. Its input includes the retrieved context, not just the user's question.

These can use different providers. A local vector index does not make remote embedding or generation private: the text sent in those requests still leaves your computer. Inspect a provider's data handling, retention, region, and terms before choosing it.

## Options to compare

| Option | How it works | Main tradeoffs |
| --- | --- | --- |
| Local models, for example [Ollama](https://ollama.com/) | Run supported models on your own machine; choose local embedding and generation models as needed. | No per-request cloud API fee for local inference, but model downloads, disk space, memory, electricity, hardware capability, and speed matter. Quality and supported models vary. Ollama can also offer cloud models, so verify that the chosen model and requests are local. |
| [OpenAI API](https://platform.openai.com/docs/overview) | Send model requests directly to OpenAI using an API account and credentials. | Easy access to hosted models without running them locally, but requests send data to the provider and can incur usage charges. ChatGPT subscriptions and API billing are separate; do not assume a ChatGPT plan covers API calls. |
| [Azure OpenAI](https://learn.microsoft.com/en-us/azure/ai-services/openai/overview) | Use supported OpenAI models through an Azure resource and model deployment. | Fits an existing Azure account, but model availability, region, quota, access, configuration, and pricing depend on the subscription and deployment. An Azure subscription alone does not guarantee free usage or access to a particular model. |

These are examples, not an exhaustive list or an implementation recommendation. Azure is worth comparing if its total cost and availability are suitable; it is not assumed to be cheaper. A local generation model can be paired with cloud embeddings or vice versa, but each remote component has its own cost and data-sharing implications.

## Understand and control cost

Hosted model usage is often priced by tokens, which are pieces of text rather than exact word counts. Charges can differ for input and output tokens, model, region, deployment type, and service. Embedding the dataset and generating answers are separate workloads. Re-indexing, repeated experiments, large retrieved contexts, and errors or retries can increase usage. Azure resources used alongside a model can have their own charges.

Before making paid calls:

1. Check the current [OpenAI API pricing](https://developers.openai.com/api/docs/pricing/) or [Azure OpenAI pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/), including the exact model and deployment. Check current availability and quotas as well; do not rely on fixed figures in a tutorial.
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
