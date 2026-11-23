# Module 1: a small app that answers with an LLM

**Status: proposed.** This is a learning and implementation target, not a
claim that every step below is already complete. The current app already has
an optional model-backed path; this module should make that path understandable,
testable, and useful as a portfolio demonstration.

## What you will build and learn

Starting from a question such as *"Which products might help organize a desk?"*,
the app will find relevant product descriptions, give those descriptions to a
language model, and show its answer alongside the product records it used.
The existing React page will send the question to the FastAPI backend and show
the answer and sources returned by the API.

The flow has two distinct steps:

1. **Retrieve:** the application searches the product catalog and selects
   records that may help answer the question. Today it uses local TF-IDF
   keyword matching, so it can miss related words.
2. **Generate:** when a model provider is configured, the application sends
   the question and selected records to that model and receives generated
   text. Without a configured model, extractive mode shows the matching
   excerpts instead.

Together, retrieval followed by generation is a basic form of
**retrieval-augmented generation (RAG)**. Retrieval helps supply relevant
catalog information, but does not guarantee that the model's answer or
citations are correct. Readers should compare each answer with the displayed
source records.

## What already exists

The root app already includes:

- A FastAPI API and a React, Vite, TypeScript, and Tailwind client.
- A small fictional catalog, plus an explicitly mapped CSV option.
- Local TF-IDF retrieval, deterministic product filters, and source records in
  the API response.
- Extractive mode by default, plus optional Azure OpenAI-compatible and Ollama
  generation paths.
- Tests for retrieval, CSV validation, filters, and the Azure boundary using
  test doubles.

The default path requires no model, account, key, downloaded dataset, or paid
service. Provider tests use fakes; they do not prove that a live provider is
configured or that generated answers are correct. The app does not currently
check generated citations against the returned sources. See the [walkthrough](demo-module/README.md)
and [run guide](how-to-run.md) for what works today.

## Suggested learning sequence

1. **Run the no-key demo.** Ask a question, inspect the retrieved records, and
   try a question that has no matching words. First understand what the app
   does before changing the search method.
2. **Trace the request.** Follow the question from the React form to the
   FastAPI endpoint, through local retrieval, and back to the answer and
   sources. Learn that the application runs retrieval; the model does not
   choose a search tool in this design.
3. **Enable generation with fictional data.** Choose either a model running
   locally with Ollama or an approved hosted option. Compare the extractive
   result with generated text. Keep the no-key path working.
4. **Check the evidence.** Try answerable, unrelated, and misleading
   questions. Add tests for useful answers, no matching records, provider
   errors, and whether any cited product IDs belong to the returned sources.
   A source ID existing is not by itself proof that every answer claim is
   supported.
5. **Explain the result.** Document the data flow, configuration, privacy and
   cost boundaries, limitations, and the checks you ran. Show a short example
   with the answer and its source records; label any live-provider
   demonstration accurately.

## Suggested first-module finish line

Module 1 is ready to present when a learner can:

- Run the fictional-catalog app in no-key mode and explain what that mode does.
- Enable one model-backed path and see a generated answer beside its returned
  sources, without requiring the reader to pay for a hosted model.
- Describe what records were retrieved, what context was sent to the model,
  and what data would leave the computer for the selected provider.
- Demonstrate a no-match case and a provider failure without the app silently
  pretending generation succeeded.
- Run automated checks without calling a live model and explain what those
  tests do and do not establish.

The exact model/provider example and whether LangChain is used for the first
version remain implementation decisions. A good teaching order is to make the
plain retrieval-then-generation sequence clear first, then compare a small
LangChain version if it helps explain the same flow. Learned embeddings,
autonomous agents, real-dataset ingestion, databases, Docker, and public
deployment are not prerequisites for this first finish line.

Before a hosted example or real catalog data is sent anywhere, review what
information leaves the computer, the provider's current terms and costs, and
the dataset's license. See [Model providers and costs](model-providers.md)
and [Dataset choice](dataset-choice.md).
