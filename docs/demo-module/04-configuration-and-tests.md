# 4. Configuration, tests, and limits

[Module index](README.md) | Previous: [Catalog and filters](03-catalog-and-filters.md) | Next: [Moving to Module 1](05-next-phase.md)

## Modes and configuration

The checkpoint's no-key `backend.demo:app` always uses extractive mode and
ignores provider and catalog configuration. Its separate full
`backend.main:app` defaults to `GENERATION_PROVIDER=extractive`, where it
returns excerpts and makes no generation-model call. The full app also supports
`azure` and `ollama`: after retrieval, it passes the question and up to three
product IDs, names, and descriptions to the selected model. Azure uses an Azure
OpenAI-compatible chat-completions deployment; other Foundry endpoint types
need different integration. Ollama requests the server at `127.0.0.1:11434`,
but the chosen model itself must also be local to avoid a remote call.

The full checkpoint app loads its own optional `.env` at startup through `python-dotenv`; already-set environment variables take precedence. [`generation_provider`](https://github.com/CodeRSTech/RAG_Tutorial/blob/35747a507fab21663db54e8d6c48d6357a0a864a/checkpoints/module-0/backend/main.py) checks the selected mode and required values. Do not copy real keys into documentation, chat, source, or screenshots. `.env` is sensitive even if ignored by Git. Never change provider settings merely to follow the demo screenshots. For setup, privacy, pricing, and credential guidance see [checkpoint setup](../checkpoint.md), [How to run](../how-to-run.md), and [Model providers](../model-providers.md).

## Errors and limitations

| What you see | Meaning and next check |
| --- | --- |
| Frontend cannot connect or shows an error | Check both server terminals and the Vite URL and proxy target. The backend `/` is not a homepage; use `/docs` for API documentation. |
| Backend fails at startup | Check the terminal for missing provider settings or a CSV path, header, mapping, or data validation error. Do not print or share secrets. |
| No matching catalog text | TF-IDF found no positive word-overlap score; try wording from the product description. It does not infer synonyms or prove absence. |
| A filter is disabled or rejected | Its field is not mapped for that catalog. Empty values are unknown, not automatically false or zero. |
| Azure/Ollama returns an error | Check the corresponding local server or Azure deployment, access and configuration. The app reports an error instead of silently falling back. Do not paste credentials or full requests into reports. |

The app keeps the index and catalog in memory and is aimed at small data; it is not a production security or scaling design. Treat retrieved text as untrusted. Optional LLM answers can hallucinate; source cards show retrieved records, but the application does not validate generated citations or claims. Dataset licensing and permission matter before redistribution or sending content remotely.

## What the tests check

[`tests/test_app.py`](https://github.com/CodeRSTech/RAG_Tutorial/blob/35747a507fab21663db54e8d6c48d6357a0a864a/checkpoints/module-0/tests/test_app.py) covers retrieval and no-match behavior, extractive responses and sources, structured filters and invalid input, CSV mapping and validation, and Azure configuration and dispatch with fakes. The Azure tests do **not** call Azure or prove that a live deployment is configured correctly. There is no browser-automation test suite in the project.

To check the matching stage, run the commands in the [checkpoint README](https://github.com/CodeRSTech/RAG_Tutorial/blob/35747a507fab21663db54e8d6c48d6357a0a864a/checkpoints/module-0/README.md#optional-configuration-and-checks). The frontend build also runs TypeScript checks. The screenshots in this module document one real browser session, not a substitute for automated frontend tests.
