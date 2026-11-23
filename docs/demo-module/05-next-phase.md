# 5. Next phase: minimal generative RAG with Azure and LangChain

[Module index](README.md) | Previous: [Configuration and tests](04-configuration-and-tests.md)

This is a **proposal**, not functionality completed by this documentation. Keep the existing extractive demo as the default and preserve its no-key workflow. Work in small stages and make a deliberate decision before adding cloud calls or dependencies.

## Starting point

The app already offers optional Azure OpenAI-compatible and Ollama generation using the existing TF-IDF retrieval. When enabled, this is a basic retrieval-augmented generation flow: it supplies retrieved context to a model. It is not yet a LangChain implementation, and live Azure behavior and generated citation correctness have not been established by the automated tests. The default screenshots use extraction only.

## Proposed stages and checkpoints

1. **Agree on the learning slice.** Use the fictional sample first; define a few answerable questions and no-answer cases, and retain source identifiers. Choose what constitutes an acceptable answer and citation before implementation.
2. **Choose and assess retrieval.** Compare the existing TF-IDF baseline with a small embedding-based approach using the same sample questions. Decide whether embeddings should run locally or on Azure, whether an in-memory or persisted local index is useful, and what to do when no relevant source is found. Embeddings are optional for RAG; use them if their behavior adds value.
3. **Choose a generation deployment.** Identify an Azure OpenAI-compatible endpoint, deployment, supported API version, region, access and quota; compare current costs before enabling it. Check whether a separate embedding deployment is needed *if* hosted embeddings are selected. Keep credentials local and the default demo usable without them.
4. **Introduce LangChain deliberately.** Map existing components to documents with metadata, a retriever, a prompt, and a model interface. Use an explicit single retrieval-then-generation sequence first; avoid an autonomous agent and `@tool` calls until the baseline is understood. Explain each new abstraction and keep the provider boundary visible.
5. **Make evidence inspectable.** Decide on source IDs and citation format, how to check citations against returned sources, and how to handle unsupported answers. Treat source text as untrusted; prompt instructions alone are not a security guarantee.
6. **Test and evaluate before broadening data.** Add deterministic unit tests with mocked provider responses for retrieval, no-answer cases, citation validation, and errors. Compare retrieved records and answers for the agreed questions. Only after explicit approval and cost review, run a small live Azure smoke test; document that it can incur charges. Then inspect real dataset schema and license before considering ingestion.

## Open decisions before implementation

- **Embeddings and index:** keep lexical retrieval, use local embeddings, or use a hosted embedding deployment? Which local index and persistence behavior? Model choice, preprocessing, vector dimensions, and index version determine compatibility; changing them can require rebuilding the index.
- **Azure:** which supported deployment, endpoint, API version, region, and quota? What budget and alerts are available? Alerts may not enforce a hard cap; verify actual controls. Check current [Azure pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) and [provider guidance](../model-providers.md) rather than assuming credits.
- **Data and privacy:** which questions and source fields may leave the machine? Hosted embeddings can send catalog text during indexing; hosted generation sends the question and retrieved context. No real data should be sent until the user explicitly chooses this after reviewing provider terms.
- **Citations:** which identifiers are stable, and should invalid or unsupported citations cause a refusal, warning, or another response? Evaluate both retrieval relevance and whether the answer follows the evidence.

Docker, a large production database, autonomous agents, and cloud infrastructure beyond the chosen minimal model service are not prerequisites for this phase.
