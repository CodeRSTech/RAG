---
title: "Module 1: a PostgreSQL-backed product catalog"
---
# Module 1: a PostgreSQL-backed product catalog

In this module you will import a small slice of a hardware-product JSONL file,
query it through PostgreSQL, and compare retrieved excerpts with the results
of bounded catalog tools. PostgreSQL is a database server: it stores rows
separately from the Python process and answers SQL queries.

The root app and the independently runnable `checkpoints\module-1` snapshot
represent this stage; see the checkpoint's README for its separate setup.
Unlike the
[Module 0 checkpoint](../checkpoint.md), it requires PostgreSQL and does not
load the fictional CSV. The hardware catalog is an alternative to the
[selected Kaggle dataset](../dataset-choice.md), which remains a later goal.
Have the local JSONL and review its license and terms before importing it.
No hosted account or model key is needed for the default extractive path.

1. [Prepare and import](01-prepare-and-import.md): configure a dedicated database and stream a small slice.
2. [Search and filter](02-search-and-filter.md): follow PostgreSQL results through the API and UI.
3. [Ask with tools](03-ask-with-tools.md): compare deterministic and model-directed operations.
4. [Check evidence and boundaries](04-check-and-next.md): inspect results and know what the tests prove.
5. [Quick guide](05-quick-guide.md): run the local no-key workflow in order.

Start with [Prepare and import](01-prepare-and-import.md). See
[How to run](../how-to-run.md) for full setup and troubleshooting.
The checkpoint is a snapshot rather than an automatically updated copy; source
links can be pinned to an immutable commit after this stage is committed.
