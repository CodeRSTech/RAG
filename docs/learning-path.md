---
title: "Learning path"
---
# Learning path

This guide explains the implemented tutorial and future learning goals. The
root app uses PostgreSQL full-text retrieval and deterministic filters over a
bounded hardware JSONL import, with optional Azure or Ollama generation.
Module 1 also has a LangChain tool-calling route and a deterministic no-key
fallback. See [How to run](how-to-run.md).

Start with the illustrated [Module 0 walkthrough](demo-module/README.md) to
follow the checkpoint's code and screenshots. Then use the proposed
[Module 1 walkthrough](module-1/README.md) for the database-backed path from
extractive results to optional model-generated answers.
The [next-phase page](demo-module/05-next-phase.md) connects the walkthrough
to that charter.

The independent [Module 0 checkpoint](checkpoint.md) preserves the initial app
and fictional dataset even as the root app evolves. Larger datasets are shared
outside checkpoints rather than copied into each learning stage.

## Proposed module progression

| Stage | Learner outcome | Status and boundary |
| --- | --- | --- |
| Module 0 | Run the no-key demo and trace a question through its UI, API, and local search. | [Walkthrough](demo-module/README.md) and [independent checkpoint](checkpoint.md) exist. |
| Module 1 | Compare catalog excerpts, SQL results, and bounded tool answers against their sources. | The [walkthrough](module-1/README.md) covers the root app; live answer correctness is not verified automatically. |
| Later: conversation | Explore how a shopping conversation can carry context across turns. | A possible future module; scope, storage, and behavior are undecided. The current question endpoint is single-turn. |
| Later: catalog actions | Explore bounded catalog actions initiated through the UI. | A possible future module; allowed actions, model involvement, and safeguards are undecided. Existing filters are direct, deterministic lookups, not model-directed actions. |

These are learning outcomes, not a schedule or a promise of implementation.
The topics below are a reference map rather than a required order of modules.

## Understand the problem and data

The goal is to explore answering questions about an e-commerce product catalog.
Start with the fictional catalog in Module 0. Module 1 requires a local slice
of the hardware JSONL. Before using the selected Kaggle download later, confirm it exists as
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

1. **Prepare and index:** The loader stores normalized hardware records and
   creates PostgreSQL full-text and filter indexes.
2. **Retrieve:** The app searches PostgreSQL and selects up to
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

All three approaches have a root-app example. Each uses the required
`catalog_products` table. The source schema was inspected from one line, but
dataset licensing and broader data quality need review before a full import.

| Approach | Example | Who decides what runs? |
| --- | --- | --- |
| **Explicit one-pass RAG** | "Which products might be useful for keeping a desk organized?" The application searches for relevant product text and asks the model to answer using the retrieved products. | The application always runs the retrieval step it was programmed to run, then calls the model. The retrieval is **not** a model tool call. |
| **Structured lookup** | Filter products by a maximum price. | The application runs a SQL filter directly. Unknown prices are excluded; sale filtering is not supported. |
| **Model-directed tool calling** | The Azure path for `/api/rag/ask` can request catalog search, product detail, or statistics tools, up to three calls per question. | The model proposes a tool call; the backend validates and executes only the defined Python functions, then returns their results. |

With Azure configured, the tool-calling path is:

```text
Question -> Azure model requests a catalog tool -> backend validates and executes SQL lookup
         -> tool result returns to model (up to three calls) -> answer and source records to inspect
```

This differs from `/api/ask`, where the application always runs PostgreSQL
retrieval itself and optionally passes selected text to Azure or Ollama. When
Azure is not selected, `/api/rag/ask` uses a deterministic local operation;
it does not pretend an LLM chose a tool or generated prose. PostgreSQL full-text
search and Module 0 TF-IDF are lexical approaches, not learned embeddings.

### What does a LangChain `@tool` do?

A tool is a callable operation exposed with a name, description, and input schema so a tool-capable model can request it. In LangChain, decorating a Python function with `@tool` wraps it as a LangChain tool. The decorator alone does **not** send it to a model, make the model choose it, or execute it.

For model-directed tool calling, the application must make tool schemas available to a model that supports them and handle the model's response. The implemented `/api/rag/ask` path uses LangChain's Azure chat model integration and a small bounded loop:

```text
Question + available tool schemas -> model proposes a tool call
    -> application validates and executes the chosen function
    -> application sends tool result back -> model produces an answer
```

The model may answer without requesting a tool, or request more than one tool across a loop. The app remains responsible for validating requests, controlling which functions run, handling failures, and setting limits; the model does not directly execute Python or SQL. This implementation permits at most three tool calls, then asks for a final answer without exposing more tools. A tool can wrap retrieval, but tool calling alone does not make an answer grounded.

Start with explicit one-pass RAG because its fixed sequence makes retrieved products, model input, and answer easier to inspect and test separately. Then compare it with the bounded tool route to see what changes when a model can request operations. Returned rows are source evidence to inspect; citations and claims in generated text are not independently validated.

**Checkpoint:** Trace one question from source record to retrieved context to answer, and explain what data would leave the machine with a cloud provider.

## Explore ingestion and retrieval

Module 0 creates an in-memory TF-IDF index. The Module 1 JSONL loader reads a
limited number of physical lines by default, normalizes product fields, and
commits bounded batches to PostgreSQL. Blank or malformed lines are skipped
and summarized; `--limit 0` deliberately streams the full file but never
materializes it in memory. Review the license before a larger import.

TF-IDF is a lexical vector representation, not a learned embedding model. If you later add learned embeddings, the embedding model and its index must remain compatible. Changing the model, dimensions, or text preparation can require rebuilding the index. Keep downloaded data and generated indexes out of Git unless explicitly approved.

**Checkpoint:** Given a sample query, inspect the retrieved source references and explain why they are relevant before adding answer generation.

## Explore grounded answers and evaluation

The optional Azure and Ollama paths on `/api/ask` connect a generation model to retrieved context. The separate `/api/rag/ask` route offers LangChain tools to Azure and limits execution to three calls; its local fallback uses deterministic routing instead of generation. Retrieval and generation are separate so they can be tested independently. Try ordinary questions, irrelevant questions, and misleading or missing information. Record what works and where the answer is unsupported; generated citations are not automatically verified.

LangChain provides components for composing model, prompt, and retrieval workflows; it is a framework, not a prerequisite for understanding RAG. The current tool route uses its `@tool` mechanism, while the explicit `/api/ask` baseline does not.

**Checkpoint:** Show a grounded answer with its supporting records and an honest response when evidence is unavailable.

## Explore the FastAPI backend

FastAPI turns Python functions into HTTP endpoints and validates request and response data. Explore the implemented API's request validation, error handling, and interactive documentation using [How to run](how-to-run.md).

**Checkpoint:** Call the implemented endpoint locally and understand its request, response, and failure cases.

## Explore the client

React renders a user interface from components; TypeScript adds static types to JavaScript; Vite runs the development server and build tooling; Tailwind supplies utility classes for styling. Together they form the implemented frontend stack.

Use the interface to submit questions, display answers and sources, and observe loading and error states. The Vite development server proxies API requests to FastAPI, avoiding a separate cross-origin configuration for this local workflow.

**Checkpoint:** Ask a question from the browser and trace it through the API and retrieval flow.

## Make it repeatable, then learn Docker

Add focused tests, document actual setup and run commands, and check that another clean local environment can reproduce the workflow. Review privacy, provider costs, data licensing, and error handling. PostgreSQL is required for the root app, but no model key is required.

Docker packages an application and its runtime into an image that runs as a container. Learn it after the local workflow works; decide then whether containerizing the API, client, or supporting services is useful. Docker is not currently configured or required.

## Compare the explicit and tool-calling paths

The optional Azure generation path is a basic RAG flow over PostgreSQL search
results. The `/api/rag/ask` route adds a bounded LangChain tool loop over the
same database. The [Module 1 charter](module-1-charter.md) explains the
implemented boundaries.
Preserve extractive/local mode as a no-key baseline, and obtain an explicit
choice before transmitting real dataset content or making paid calls.
