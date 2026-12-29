---
title: "5. Moving from Module 0 to Module 1"
---
# 5. Moving from Module 0 to Module 1

[Module index](README.md) | Previous: [Configuration and tests](04-configuration-and-tests.md)

Module 0 searches a small fictional catalog in memory and shows matching
excerpts. [Module 1](../module-1/README.md) instead streams a small slice of a
hardware JSONL file into PostgreSQL, queries that database, and introduces
bounded catalog tools. The root app requires PostgreSQL; this historical
checkpoint remains independent and uses the fictional CSV.

The default Module 1 path needs no model key. Optional Ollama and Azure
generation are separate from retrieval. Before sending real catalog text to a
hosted model, review the data, dataset terms, and current provider costs.
Returned sources help inspection but do not automatically prove a generated
claim is correct.

**Check:** Explain one difference between Module 0 TF-IDF and Module 1
PostgreSQL retrieval, then start the [Module 1 walkthrough](../module-1/README.md).
