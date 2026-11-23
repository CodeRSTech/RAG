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

The first hands-on hosted example will use Azure: it can turn matching product
descriptions into a simple recommendation. The default no-key demo remains
available, and a hosted call is optional. Before making one, understand what
product text and question are sent to Azure and check the deployment's current
cost and access requirements.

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

## Ollama and Azure, in brief

**Ollama** is a tool for downloading and running language models and making
them available to applications on your computer. The model generates the text;
Ollama runs the model and provides the local connection the app can call. A
local model needs disk space and computer memory and may run at different
speeds depending on your hardware. Check that the selected model itself is
local: a cloud model offered through a local-model tool can still send data
outside your computer. The current app already has an optional Ollama path.

**Azure OpenAI** runs a deployed model in Microsoft's cloud. The application
sends it the question and retrieved product context and receives generated
text in return. This is the planned first hosted exercise, not a requirement
for trying the app: Azure setup may require an account, model deployment,
access, and payment. Do not send real catalog data until you have reviewed
what leaves your computer and chosen to proceed.

In either case, the language model is the component that generates text. It
does not automatically know the catalog; the app supplies the product records
found in the retrieval step. See [Model providers and costs](model-providers.md)
and [How to run](how-to-run.md) for existing setup guidance.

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

## Before starting

Complete the [Module 0 walkthrough](demo-module/README.md): run the fictional
catalog in extractive mode and trace a question through the UI and API. You
should be comfortable reading Python; the walkthrough introduces the relevant
web and search concepts. Use [How to run](how-to-run.md) for setup and check
the selected provider and catalog if your environment has existing settings.
No Azure account, model download, or real dataset is required to follow the
core path.

## Planned lessons

This sequence is a blueprint for future learning material, not a claim that
all the lessons, examples, or checks have been written. Each step builds on the
existing app rather than requiring a rewrite.

### 1. Establish the no-key baseline

Ask `desk organizer` with the fictional catalog and inspect the answer and
source cards. The backend copies matching catalog text; it does not ask a
model to write an answer. Then try `unicorns`: the existing retrieval test
expects no matches for that question.

**Check:** Identify which words helped select a product and explain why no
match means no matching catalog text was found, not that the catalog can
answer every differently worded question. Follow the actual data flow in
[Module 0: follow a question](demo-module/02-question-flow.md).

### 2. Separate retrieval from generation

Follow the same question from the form through `/api/ask` and local TF-IDF
search. With a configured generation provider and matching products, the app
passes their IDs, names, and descriptions with the question to the model.
Without matches, it returns a no-match message without a model call.

**Check:** Draw the two paths after retrieval: formatted excerpts in
extractive mode, or a model response in Azure/Ollama mode. Explain that the
application runs search directly; the model does not choose a search tool.

### 3. Compare local and hosted models

Learn what Ollama does and how a genuinely local model differs from Azure
OpenAI. For example, Azure receives the question and the selected product
context; the local index alone does not make that request local. This lesson
can be completed without installing a model or creating an Azure account.

**Check:** Name what leaves the machine in the Azure path and identify why a
hosted call may cost money. Review [providers and costs](model-providers.md)
before deciding whether to use one.

### 4. Explore an optional recommendation

With explicit approval and an Azure deployment, follow the existing
[Azure setup](how-to-run.md#4-optional-azure-openai-in-microsoft-foundry)
using fictional data. Compare a generated recommendation with the no-key
excerpts and the same displayed sources. Live model output can vary; do not
treat a hypothetical answer as a recorded result. Skip the call and trace the
documented flow instead if Azure is unavailable or not desired.

**Check:** Explain which parts came from the catalog and which were generated.
Confirm the provider and data before calling; review current pricing and
usage controls first. Do not include credentials in notes or screenshots.

### 5. Check evidence and failures

Compare each claim in an answer with its source records. A matching product
ID is useful for finding evidence, but it does not prove that the record
supports the claim. Try an unrelated question such as `unicorns` and consider
a misleading question or unsupported detail. The current app does not
automatically validate generated citations or claims.

The existing tests cover no-match retrieval, extractive responses, and Azure
configuration and dispatch with fakes; they do not prove a live answer is
grounded. Future work should decide how to check invalid citations and
provider failures and add focused tests before claiming those checks exist.
Do not deliberately trigger a paid provider call just to explore a failure.

**Check:** Distinguish a no-match response from a provider error, and explain
what a fake-provider test can and cannot establish. See
[configuration, tests, and limits](demo-module/04-configuration-and-tests.md).

### 6. Explain and show the result

Summarize the request, retrieved records, provider choice, answer, and evidence
check in your own words. A portfolio example should identify whether it shows
the no-key path, a hypothetical answer, or a real provider response, and
describe any limitations rather than implying automatic grounding.

**Check:** Trace one question end to end and explain how another learner can
follow the core path without credentials. A live Azure demonstration is
optional, not evidence that the entire module has been verified.

## Suggested first-module finish line

Module 1 is ready to present when a learner can:

- Run the fictional-catalog app in no-key mode and explain what that mode does.
- Explain, at a basic level, what Ollama does and how local inference differs
  from sending a request to Azure.
- Understand how to optionally configure Azure for a simple product
  recommendation, and what data and possible charges are involved; a live
  Azure account is not required to complete the no-key tutorial.
- Describe what records were retrieved, what context was sent to the model,
  and what data would leave the computer for the selected provider.
- Demonstrate a no-match case and a provider failure without the app silently
  pretending generation succeeded.
- Run automated checks without calling a live model and explain what those
  tests do and do not establish.

The first hosted example is planned around Azure; whether to compare it with a
live Ollama run or introduce LangChain in this module remains open. Make the
plain retrieval-then-generation sequence clear first, and add abstractions
only when they help explain that flow. Learned embeddings, autonomous agents,
real-dataset ingestion, databases, Docker, and public deployment are not
prerequisites for this first finish line.

Before a hosted example or real catalog data is sent anywhere, review what
information leaves the computer, the provider's current terms and costs, and
the dataset's license. See [Model providers and costs](model-providers.md)
and [Dataset choice](dataset-choice.md).
