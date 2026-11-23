# Module: How the product demo works

The app is already running: this module explains **why** it works, rather than asking you to build it again. It assumes you know Python, but not React, FastAPI, retrieval, or RAG. The screenshots were captured from the running app with its six fictional products and **extractive** mode enabled; no model was called for them.

## Units

1. [Run and explore the demo](01-run-and-explore.md) — see the actual interface, submit a question, and filter products.
2. [Follow a question through the app](02-question-flow.md) — React state, HTTP, Vite, FastAPI, the local index, and source cards.
3. [Understand catalog data and filters](03-catalog-and-filters.md) — startup, data validation, and deterministic lookup.
4. [Configuration, tests, and limits](04-configuration-and-tests.md) — troubleshooting and the existing optional generation boundary.
5. [Plan the next RAG phase](05-next-phase.md) — a proposed minimal Azure and LangChain learning path, with decisions left open.

**Current scope:** the default demo retrieves text and displays excerpts; it does not generate an answer with an LLM. Optional Azure OpenAI and Ollama generation code already exists, but this module's examples stay in the no-key demo. LangChain and an autonomous agent are not part of the current application.

For exact setup commands, see [How to run](../how-to-run.md). For the larger curriculum, see the [learning path](../learning-path.md).
