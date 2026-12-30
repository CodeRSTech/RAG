# LangChain + FastAPI: Learning RAG

A local-first product catalog tutorial for a Python developer learning retrieval, FastAPI, and a React frontend. **Start with [How to run](docs/how-to-run.md).**

## What works now

- A FastAPI backend uses a required PostgreSQL catalog and retrieves product excerpts using full-text search.
- A React + Vite + TypeScript + Tailwind frontend lets you ask questions, inspect sources, and filter products by category or maximum price.
- The default **extractive** mode returns matching excerpts without calling an LLM. Optional Azure OpenAI in Microsoft Foundry or local Ollama generation sends the question and retrieved excerpts to a model for an answer. Azure may incur charges.
- PostgreSQL stores normalized catalog metadata loaded from a bounded hardware JSONL slice. All root catalog endpoints query the same database.
- `POST /api/rag/ask` demonstrates up to three LangChain tool calls with an Azure OpenAI-compatible deployment or the Gemini Developer API. With neither hosted provider selected, it uses deterministic local catalog tools and makes no model request.
- Google Gemini is an optional **root-app-only** provider for both answer routes. Follow the [Gemini guide](docs/how-to-guides/gemini.md) and [configuration/restart steps](docs/module-1/03-ask-with-tools.md#gemini-in-the-evolving-root-app). It sends the question and selected evidence to Google and may incur charges. The Azure implementation and frozen checkpoints are unchanged; direct OpenAI and Anthropic API adapters are not implemented.

The default import is intentionally small, and full-text search is not a semantic embedding model. It can miss relevant synonyms and does not guarantee comprehensive or correct answers. Generated answers need checking against the displayed source records; the application does not validate every generated claim.

## Guides

- [How to run](docs/how-to-run.md): PowerShell setup, PostgreSQL, bounded JSONL ingestion, API examples, and tests.
- [Demo walkthrough](docs/demo-module/README.md): screenshots and a step-by-step explanation of the working UI, backend, search, and filters.
- [Frozen Module 0 checkpoint](checkpoints/module-0/README.md): an independently runnable copy of the initial app.
- [Module 1 checkpoint](checkpoints/module-1/README.md): an independent PostgreSQL-backed snapshot without copied dataset files.
- [Documentation site](docs/project-practices.md): local Starlight preview and GitHub Pages publishing.
- [Agent change log](docs/agent-changelog.md): reviewable records of agent-authored changes.
- [Learning path](docs/learning-path.md): RAG, structured lookup, tool calling, and next steps.
- [Module 1 walkthrough](docs/module-1/README.md): the database-backed app and tool-calling lessons.
- [Module 1 quick guide](docs/module-1/05-quick-guide.md): the local no-key commands in order.
- [Dataset choice](docs/dataset-choice.md): the selected Kaggle dataset and its download command.
- [Choosing your provider](docs/model-providers.md): supported and future options, setup links, privacy, and cost controls.
- [How-to Guides](docs/how-to-guides/documentation-server.md): shared documentation-server and model-provider guidance.
- [Official learning resources](docs/how-to-guides/learning-resources.md): external tutorials and documentation.

## Run documentation locally

With Node.js 24 and npm installed, run from the repository root in Windows
PowerShell:

```powershell
Set-Location docs-site
npm.cmd ci
npm.cmd run dev
```

Open the URL printed by Astro, normally `http://localhost:4321/RAG_Tutorial/`.
Stop the server with Ctrl+C. See [Run the documentation locally](docs/how-to-guides/documentation-server.md)
for details; the site no longer uses `mkdocs serve`.

The selected Kaggle dataset remains a later goal. Module 1 uses the separate `data\hardware-catalog` JSONL alternative; verify that it exists and review its terms before use. Docker remains a later learning goal.

Keep credentials local and never commit `.env`, downloaded data, or model keys. The root `.gitignore` excludes these common paths, but verify `git status --short` and staged changes before committing. Review dataset terms before redistribution. Copilot guidance lives in [`.github/copilot-instructions.md`](.github/copilot-instructions.md).
