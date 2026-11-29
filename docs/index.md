# Product RAG Tutorial

Learn retrieval and RAG through a local-first product catalog, starting with a
small working example rather than a framework-heavy setup.

The current app uses a fictional catalog, [TF-IDF keyword retrieval](terms/tf-idf.md), and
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

The Module 0 walkthrough links to its checkpoint's original source version,
while the run guide describes the evolving root app. A deployed site may
reflect a different revision from the current repository.
