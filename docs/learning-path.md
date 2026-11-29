# Learning path

This guide explains the implemented tutorial and future learning goals. The app currently loads demo or mapped CSV data, performs local TF-IDF keyword retrieval and deterministic filtering, and optionally generates an answer with Azure or Ollama. The default extracts excerpts without an LLM. See [How to run](how-to-run.md). You can use your existing Python knowledge throughout.

Start with the illustrated [Module 0 walkthrough](demo-module/README.md) to
follow the checkpoint's code and screenshots. Then use the proposed
[Module 1 charter](module-1-charter.md) for a lesson-by-lesson path from
extractive results to an optional model-generated recommendation. Its lessons
and finish line describe work still to be completed, not a finished course.
The [next-phase page](demo-module/05-next-phase.md) connects the walkthrough
to that charter.

The independent [Module 0 checkpoint](checkpoint.md) preserves the initial app
and fictional dataset even as the root app evolves. Larger datasets are shared
outside checkpoints rather than copied into each learning stage.

## Proposed module progression

| Stage | Learner outcome | Status and boundary |
| --- | --- | --- |
| Module 0 | Run the no-key demo and trace a question through its UI, API, and local search. | [Walkthrough](demo-module/README.md) and [independent checkpoint](checkpoint.md) exist. |
| Module 1 | Compare copied catalog excerpts with a model-generated recommendation and check the answer against its sources. | [Charter and lesson sequence](module-1-charter.md) are proposed; the optional model paths already exist, but the complete learning module and its evidence checks are not yet finished. |
| Later: conversation | Explore how a shopping conversation can carry context across turns. | A possible future module; scope, storage, and behavior are undecided. The current question endpoint is single-turn. |
| Later: catalog actions | Explore bounded catalog actions initiated through the UI. | A possible future module; allowed actions, model involvement, and safeguards are undecided. Existing filters are direct, deterministic lookups, not model-directed actions. |

These are learning outcomes, not a schedule or a promise of implementation.
The topics below are a reference map rather than a required order of modules.

## Understand the problem and data

The goal is to explore answering questions about an e-commerce product catalog.
Start with the fictional catalog in Module 0. Real data is not a Module 1
prerequisite. Before using the selected download, confirm it exists as
described in [Dataset choice](dataset-choice.md), then inspect its files,
format, column names, data quality, license, and terms before designing an
importer. Do not assume it has any particular fields. Decide which fields are
useful as searchable text and which should be retained as metadata.

**Checkpoint:** Explain what a product record represents and identify a few questions the available data can actually answer. Do not assume the dataset provides inventory, current prices, or facts it does not contain.

## Learn the RAG flow

An LLM generates text from input; it does not automatically know the contents
of a local dataset. Retrieval-augmented generation (RAG) retrieves relevant
source material and supplies it to the model along with the question. For
example, the current optional generation path follows these steps:

1. **Prepare and index:** At startup, the app turns fictional product names,
   descriptions, and categories into local TF-IDF keyword vectors.
2. **Retrieve:** The app compares a question with that index and selects up to
   three matching products, retaining their IDs.
3. **Generate:** With Azure or Ollama configured, the app sends the question
   and selected product IDs, names, and descriptions to the model. If search
   finds no matches, it returns a no-match message without calling the model.
4. **Evaluate:** Compare the answer and retrieved sources, including questions
   for which the catalog lacks evidence.

Another common approach uses learned embeddings, numerical representations
produced by an embedding model, for similarity search. Those are optional:
lexical retrieval followed by generation is also RAG.

Similarity is not proof of correctness; a model can still invent details. Treat retrieved content as untrusted, preserve source references where possible, and teach the app to acknowledge missing evidence. See [model providers](model-providers.md) before choosing how to run either model.

### Three different ways to handle a question

The first two approaches are implemented in a simple form; model-directed tool calling is a future concept, not an implemented feature. The real dataset's columns still need to be inspected.

| Approach | Example | Who decides what runs? |
| --- | --- | --- |
| **Explicit one-pass RAG** | "Which products might be useful for keeping a desk organized?" The application searches for relevant product text and asks the model to answer using the retrieved products. | The application always runs the retrieval step it was programmed to run, then calls the model. The retrieval is **not** a model tool call. |
| **Structured lookup** | "Which products are on sale?" If the catalog actually has reliable sale information, the application filters those fields deterministically, using Python or a database query, and returns matching products. | The application runs the filter directly. No LLM, semantic search, or agent is needed for the lookup. If the required field is absent or unreliable, the application cannot infer a trustworthy sale list. |
| **Model-directed tool calling** | Given a suitable search tool and question, the model may request that the application search the catalog, then use the returned results in an answer. | The model proposes a tool call; the application or agent loop decides whether and how to execute it and sends the result back to the model. |

With Azure or Ollama configured, the explicit RAG path is:

```text
Question -> application searches product index -> relevant product text
         -> application sends question + retrieved text to model -> answer to check against sources
```

In this flow the application calls retrieval itself; the model sees the question and retrieved text but does not choose to call a search tool. By default, the app stops after retrieval and displays excerpts instead of calling a model, so that mode is **not** generative RAG. The implemented TF-IDF similarity search uses word overlap rather than learned semantic embeddings, and can miss synonyms. By contrast, a structured filter can return all records matching a defined condition, while a similarity search ranks relevant-looking results and is not a reliable way to find every product on sale. A filter and RAG can also be combined when a question genuinely needs both.

### What does a LangChain `@tool` do?

A tool is a callable operation exposed with a name, description, and input schema so a tool-capable model can request it. In LangChain, decorating a Python function with `@tool` wraps it as a LangChain tool. The decorator alone does **not** send it to a model, make the model choose it, or execute it.

For model-directed tool calling, the application must make the tool schemas available to a model that supports them and handle the model's response, either in its own loop or through a tool-calling agent. Conceptually:

```text
Question + available tool schemas -> model proposes a tool call
    -> application validates and executes the chosen function
    -> application sends tool result back -> model produces an answer
```

The model may instead answer without requesting a tool, or request more than one tool across a loop. The app remains responsible for validating requests, controlling which functions run, handling failures, and setting limits; the model does not directly execute your Python code. A tool can wrap retrieval, but using a tool is not required for RAG, and tool calling alone does not make an answer grounded.

Start with explicit one-pass RAG because its fixed sequence makes the retrieved products, model input, and answer easier to inspect and test separately. Once that baseline makes sense, a tool-calling example can show what changes when the model chooses whether to request an operation and the application handles the resulting loop.

**Checkpoint:** Trace one question from source record to retrieved context to answer, and explain what data would leave the machine with a cloud provider.

## Explore ingestion and retrieval

The app already creates an in-memory TF-IDF index from the demo catalog or explicitly mapped CSV. After inspecting the real dataset, try a small compatible sample first so indexing failures, duplicates, and retrieval quality are understandable. Decide on a different local index or vector store based on actual requirements rather than assuming a service is needed.

TF-IDF is a lexical vector representation, not a learned embedding model. If you later add learned embeddings, the embedding model and its index must remain compatible. Changing the model, dimensions, or text preparation can require rebuilding the index. Keep downloaded data and generated indexes out of Git unless explicitly approved.

**Checkpoint:** Given a sample query, inspect the retrieved source references and explain why they are relevant before adding answer generation.

## Explore grounded answers and evaluation

The optional Azure and Ollama paths connect a generation model to retrieved context. Retrieval and generation are separate so they can be tested independently. Try ordinary questions, irrelevant questions, and misleading or missing information. Record what works and where the answer is unsupported; generated citations are not automatically verified.

LangChain provides components for composing model, prompt, and retrieval workflows; it is a framework, not a prerequisite for understanding RAG. Introduce it when it clarifies the flow rather than hiding how the pieces connect. Its `@tool` mechanism is optional for the explicit RAG baseline described above.

**Checkpoint:** Show a grounded answer with its supporting records and an honest response when evidence is unavailable.

## Explore the FastAPI backend

FastAPI turns Python functions into HTTP endpoints and validates request and response data. Explore the implemented API's request validation, error handling, and interactive documentation using [How to run](how-to-run.md).

**Checkpoint:** Call the implemented endpoint locally and understand its request, response, and failure cases.

## Explore the client

React renders a user interface from components; TypeScript adds static types to JavaScript; Vite runs the development server and build tooling; Tailwind supplies utility classes for styling. Together they form the implemented frontend stack.

Use the interface to submit questions, display answers and sources, and observe loading and error states. The Vite development server proxies API requests to FastAPI, avoiding a separate cross-origin configuration for this local workflow.

**Checkpoint:** Ask a question from the browser and trace it through the API and retrieval flow.

## Make it repeatable, then learn Docker

Add focused tests, document actual setup and run commands, and check that another clean local environment can reproduce the workflow. Review privacy, provider costs, data licensing, and error handling. Basic SQL can be learned when a concrete persistence need arises; a SQL database is not assumed.

Docker packages an application and its runtime into an image that runs as a container. Learn it after the local workflow works; decide then whether containerizing the API, client, or supporting services is useful. Docker is not currently configured or required.

## Next phase: a focused generative example (planned)

The existing optional Azure generation path is already a basic RAG flow over
TF-IDF results. The [Module 1 charter](module-1-charter.md) prioritizes
understanding and checking that flow before deciding whether LangChain,
embeddings, or a different index add value. Preserve extractive mode as a
no-key baseline, and obtain an explicit choice before transmitting real
dataset content or making paid calls.
