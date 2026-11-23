# LangChain + FastAPI: Learning RAG

A local-first product catalog tutorial for a Python developer learning retrieval, FastAPI, and a React frontend. **Start with [How to run](docs/how-to-run.md).**

## What works now

- A FastAPI backend loads a small, fictional demo catalog or an explicitly mapped CSV, builds a local TF-IDF keyword index, and retrieves product excerpts.
- A React + Vite + TypeScript + Tailwind frontend lets you ask questions, inspect sources, and filter products by category, maximum price, or sale status where those fields are available.
- The default **extractive** mode returns matching excerpts without calling an LLM. Optional Azure OpenAI in Microsoft Foundry or local Ollama generation sends the question and retrieved excerpts to a model for an answer. Azure may incur charges.
- No autonomous agent or LangChain tool calling is implemented. The app directly executes retrieval and deterministic filters. See the [learning path](docs/learning-path.md) for the distinction.

The sample is intentionally small, and the lexical index is not a semantic embedding model. It can miss relevant synonyms and does not guarantee comprehensive or correct answers. Generated answers and citations need checking against the displayed sources.

## Guides

- [How to run](docs/how-to-run.md): PowerShell setup, examples, optional Azure and CSV configuration, and tests.
- [Demo walkthrough](docs/demo-module/README.md): screenshots and a step-by-step explanation of the working UI, backend, search, and filters.
- [Frozen Module 0 checkpoint](checkpoints/module-0/README.md): an independently runnable copy of the initial app.
- [Documentation site](docs/project-practices.md): local MkDocs preview and GitHub Pages publishing.
- [Agent change log](docs/agent-changelog.md): reviewable records of agent-authored changes.
- [Learning path](docs/learning-path.md): RAG, structured lookup, tool calling, and next steps.
- [Module 1 charter](docs/module-1-charter.md): the proposed beginner-friendly path to an inspectable LLM-backed answer.
- [Dataset choice](docs/dataset-choice.md): the selected Kaggle dataset and its download command.
- [Model providers and costs](docs/model-providers.md): local and hosted choices, privacy, and cost controls.

The selected Kaggle dataset was not present at `data\ecommerce` when inspected; the demo catalog makes the app usable without it. The separate `data\hardware-catalog` is an alternative dataset. Docker remains a later learning goal.

Keep credentials local and never commit `.env`, downloaded data, or model keys. The root `.gitignore` excludes these common paths, but verify `git status --short` and staged changes before committing. Review dataset terms before redistribution. Copilot guidance lives in [`.github/copilot-instructions.md`](.github/copilot-instructions.md).
