---
title: "Module: How the product demo works"
---
# Module: How the product demo works

This module explains **why** the initial product demo works, rather than asking
you to build it again. It assumes you know Python, but not React, FastAPI,
retrieval, or RAG. The screenshots show the six fictional products in
**extractive** mode; no model was called for them.

The matching [Module 0 checkpoint](../checkpoint.md) preserves this stage
independently of the changing root app. Its `backend.demo:app` entry point
always uses the fictional catalog and extractive mode, ignoring provider and
catalog settings. Source links in the walkthrough point to the checkpoint at
its original commit; the maintained checkpoint can receive documented safety
or reproducibility repairs.

The first lesson starts the matching checkpoint rather than the evolving root
app. Follow the checkpoint setup before starting its servers.

## Units

1. [Run and explore the demo](01-run-and-explore.md) — see the actual interface, submit a question, and filter products.
2. [Follow a question through the app](02-question-flow.md) — React state, HTTP, Vite, FastAPI, the local index, and source cards.
3. [Understand catalog data and filters](03-catalog-and-filters.md) — startup, data validation, and deterministic lookup.
4. [Configuration, tests, and limits](04-configuration-and-tests.md) — troubleshooting and the existing optional generation boundary.
5. [Move toward Module 1](05-next-phase.md) — compare the checkpoint with the database-backed next stage.

**Module 0 scope:** the no-key demo retrieves text and displays excerpts; it
does not generate an answer with an LLM. The checkpoint's separate full app
also includes optional Azure OpenAI and Ollama paths, but this module's
examples stay in the no-key demo. LangChain and an autonomous agent are not
part of the checkpoint.

For checkpoint setup, see [Run the frozen checkpoint](../checkpoint.md).
[How to run](../how-to-run.md) describes the evolving root app. For the larger
curriculum, see the [learning path](../learning-path.md).
