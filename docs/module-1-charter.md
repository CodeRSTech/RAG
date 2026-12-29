---
title: "Module 1: a database-backed catalog RAG app"
---
# Module 1: a database-backed catalog RAG app

The [Module 1 walkthrough](module-1/README.md) explains the implemented root
application: a bounded hardware JSONL import into PostgreSQL, full-text search,
deterministic filters, and a bounded LangChain tool-calling route.

## What you will learn

1. Import a small local dataset slice without reading the full file into RAM.
2. Follow a question from React through FastAPI to bounded PostgreSQL results.
3. Compare extractive excerpts with deterministic tool routing and optional
   Azure-generated answers; inspect source IDs rather than assuming accuracy.
4. Explain data sharing, provider costs, failure modes, and what offline tests
   do and do not verify.

PostgreSQL and the local hardware file are prerequisites; a model key and paid
service are not. The hardware file is an alternative to the selected Kaggle
dataset, which remains a later goal. The Module 0 fictional CSV and its
TF-IDF behavior remain in the independent
[Module 0 checkpoint](checkpoint.md), not the root app.

The Azure tool path uses LangChain's Azure OpenAI-compatible chat integration,
not Azure AI Foundry Agent Service. Calls are optional, transmit the question
and selected retrieved text, and may incur charges. Review
[providers and costs](model-providers.md) and dataset terms before opting in.
Learned embeddings, Docker, automatic citation verification, and public
deployment are not implemented prerequisites.
