---
title: "Product RAG Tutorial"
---
# Product RAG Tutorial

Learn retrieval and RAG through a local-first product catalog, starting with a
small working example rather than a framework-heavy setup.

The root app uses a required PostgreSQL catalog, a bounded JSONL loader, and
extractive mode as its no-model-key baseline. It also supports LangChain tool calling through an Azure
OpenAI-compatible deployment. Without Azure, the new tool route uses
deterministic local behavior; the original `/api/ask` route still supports
optional Azure and Ollama generation. Learned embeddings and hosted agent
services are not required.

- [Run the app](how-to-run.md) and try the PostgreSQL-backed no-key path.
- [Explore Module 0](demo-module/README.md) to trace a question through the UI
  and API.
- [Run the frozen checkpoint](checkpoint.md) independently as the root app
  evolves.
- Follow the [learning path](learning-path.md) and read the
  [dataset](dataset-choice.md) and [provider](model-providers.md) guidance
  before using real data or hosted models.
- Explore the implemented app flows in the [Module 1 lessons](module-1/README.md):
  compare excerpts, SQL results, and bounded tool-calling answers with their sources.
- Browse the [shared how-to guides](how-to-guides/documentation-server.md) and
  [official learning resources](how-to-guides/learning-resources.md).

The Module 0 walkthrough links to its checkpoint's original source version,
while the run guide describes the evolving root app. A deployed site may
reflect a different revision from the current repository.
