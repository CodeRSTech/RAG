# Product RAG Tutorial

Learn retrieval and RAG through a local-first product catalog, starting with a
small working example rather than a framework-heavy setup.

The current app uses a fictional catalog, TF-IDF keyword retrieval, and
deterministic filters. Its default extractive mode does not call an LLM or
require an account. Optional Azure and Ollama generation already exist;
LangChain, learned embeddings, and agents are learning goals, not current
features.

- [Run the app](how-to-run.md) and try the no-key demo.
- [Explore Module 0](demo-module/README.md) to trace a question through the UI
  and API.
- [Run the frozen checkpoint](checkpoint.md) independently as the root app
  evolves.
- Follow the [learning path](learning-path.md) and read the
  [dataset](dataset-choice.md) and [provider](model-providers.md) guidance
  before using real data or hosted models.
- Preview the proposed [Module 1 lessons](module-1-charter.md#planned-lessons):
  compare excerpts with an optional generated recommendation and its sources.

The walkthrough's source links point to the repository's `master` branch.
They show that branch's current code, which may differ from a deployed site's
build or the frozen checkpoint.
