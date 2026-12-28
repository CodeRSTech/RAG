# LangChain + FastAPI: Learning RAG

A local-first product catalog tutorial for a Python developer learning retrieval, FastAPI, and a React frontend. **Start with [How to run](docs/how-to-run.md).**

## What works now

- A FastAPI backend uses a required PostgreSQL catalog and retrieves product excerpts using full-text search.
- A React + Vite + TypeScript + Tailwind frontend lets you ask questions, inspect sources, and filter products by category or maximum price.
- The default **extractive** mode returns matching excerpts without calling an LLM. Optional Azure OpenAI in Microsoft Foundry or local Ollama generation sends the question and retrieved excerpts to a model for an answer. Azure may incur charges.
- PostgreSQL stores normalized catalog metadata loaded from a bounded hardware JSONL slice. All root catalog endpoints query the same database.
- `POST /api/rag/ask` demonstrates up to three LangChain tool calls with an Azure OpenAI-compatible deployment. Without Azure selected, it uses deterministic local catalog tools and makes no model request.

The default import is intentionally small, and full-text search is not a semantic embedding model. It can miss relevant synonyms and does not guarantee comprehensive or correct answers. Generated answers need checking against the displayed source records; the application does not validate every generated claim.

## Guides

- [How to run](docs/how-to-run.md): PowerShell setup, PostgreSQL, bounded JSONL ingestion, optional Azure configuration, API examples, and tests.
- [Demo walkthrough](docs/demo-module/README.md): screenshots and a step-by-step explanation of the working UI, backend, search, and filters.
- [Frozen Module 0 checkpoint](checkpoints/module-0/README.md): an independently runnable copy of the initial app.
- [Module 1 checkpoint](checkpoints/module-1/README.md): an independent PostgreSQL-backed snapshot without copied dataset files.
- [Documentation site](docs/project-practices.md): local MkDocs preview and GitHub Pages publishing.
- [Agent change log](docs/agent-changelog.md): reviewable records of agent-authored changes.
- [Learning path](docs/learning-path.md): RAG, structured lookup, tool calling, and next steps.
- [Module 1 walkthrough](docs/module-1/README.md): the database-backed app and tool-calling lessons.
- [Dataset choice](docs/dataset-choice.md): the selected Kaggle dataset and its download command.
- [Model providers and costs](docs/model-providers.md): local and hosted choices, privacy, and cost controls.

The selected Kaggle dataset remains a later goal. Module 1 uses the separate `data\hardware-catalog` JSONL alternative; verify that it exists and review its terms before use. Docker remains a later learning goal.

Keep credentials local and never commit `.env`, downloaded data, or model keys. The root `.gitignore` excludes these common paths, but verify `git status --short` and staged changes before committing. Review dataset terms before redistribution. Copilot guidance lives in [`.github/copilot-instructions.md`](.github/copilot-instructions.md).
