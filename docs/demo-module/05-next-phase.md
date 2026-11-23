# 5. Moving from Module 0 to Module 1

[Module index](README.md) | Previous: [Configuration and tests](04-configuration-and-tests.md)

In Module 0, the no-key demo searched a fictional product catalog and displayed
matching text. The proposed next outcome is to understand what changes when
the same retrieved products are supplied to a language model for a
recommendation, and to check that recommendation against the sources.

The root app already has optional Azure OpenAI-compatible and Ollama generation
paths over its local TF-IDF search. The complete Module 1 lessons and evidence
checks are **not yet implemented**; a test double is not a live-provider
demonstration. Start with the [Module 1 charter](../module-1-charter.md) for
the prerequisites, planned lessons, checkpoints, and finish line.

## What stays in the first slice

- Keep the fictional catalog and no-key extractive mode available. Understand
  the existing retrieval-then-generation sequence before adding abstractions.
- Explain Ollama as a local-model option. The first proposed hosted exercise
  uses Azure, but a live account and call are optional for the core path.
- Compare returned answers with retrieved records. The app does not currently
  validate generated citations or claims automatically.
- Before a hosted call, decide what may leave the machine and review current
  access, usage controls, and charges. Obtain an explicit choice before paid
  calls or sending real dataset content. See [model providers and costs](../model-providers.md).

## Decisions for later

LangChain, learned embeddings, and a different index are not prerequisites for
this first outcome. Decide whether they help after the existing flow is clear.
If learned embeddings are introduced, model choice, preprocessing, vector
dimensions, and index version affect compatibility and may require an index
rebuild.

Citation format and the application's response to invalid or unsupported
citations also need a deliberate decision before implementation. Prompting a
model to treat catalog text as data does not guarantee that it will do so.
Review dataset schema, licensing, and privacy before expanding beyond the
fictional sample. Docker, a production database, autonomous agents, and public
deployment are not prerequisites.

**Check:** Explain the difference between the existing optional generation
path and the proposed learning module, then choose a first lesson from the
[charter](../module-1-charter.md#planned-lessons).
