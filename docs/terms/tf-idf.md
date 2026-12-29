---
title: "TF-IDF: weighing words for search"
---
# TF-IDF: weighing words for search

TF-IDF is short for **term frequency and inverse document frequency**. It is a
way to turn text into numbers so a search can rank documents that share useful
words with a question. This project uses it for local product-catalog search:
it compares the words in a question with the words in each product record.

TF-IDF is a **lexical** method: it works with words, not meanings learned from
examples. That makes it useful to understand before moving on to embedding
models, which can match related ideas even when the wording differs.

## Why not treat every word equally?

Imagine a tiny catalog with these descriptions:

| Product | Description |
|---|---|
| A | Desk organizer with pen trays |
| B | Desk lamp for reading |
| C | Laptop stand for a desk |

The word `desk` appears in all three descriptions, so it does not help much to
choose one product over another. `organizer` appears only in A, so it is more
useful for distinguishing A from the rest.

TF-IDF combines two ideas:

- **Term frequency (TF):** how often a word appears in one document. A
  document here means one searchable product record. Words that appear in a
  document can help describe it.
- **Inverse document frequency (IDF):** how rare a word is across the whole
  collection of documents. A common word gets less weight; a word found in
  only a few documents gets more.

Together, they give each document a weighted representation of its words. In
the example, a search for `desk organizer` should rank A above B and C: all
three share `desk`, but only A also contains `organizer`. This is an
illustration of the idea, not a measured score from the app.

## How the app uses it

At backend startup, the app:

1. Builds searchable text for each product from its name, description, and
   optional category.
2. Fits a `TfidfVectorizer` on those product texts. It removes English
   stop words, such as common words that usually do little to distinguish
   products, and learns the vocabulary and word weights from this catalog.
3. When a question arrives, transforms it with that same fitted vectorizer.
   The question and products are now vectors in the same word-based space.
4. Compares the question vector with each product vector using cosine
   similarity, then ranks products from higher score to lower score.

The search returns up to three products with positive scores. Equal scores
keep the products' catalog order. A score measures word-based similarity; it
is not a probability that the product is the right answer. The index lives in
memory and is rebuilt when the backend starts.

For the complete request flow and the exact implementation, see
[Follow a question through the app](../demo-module/02-question-flow.md).

## What TF-IDF can and cannot tell you

Because TF-IDF looks for words in common, it can rank a relevant product when
the question uses its wording. It may miss a match expressed with a synonym:
`sofa` and `couch`, for example, are different words to this search. It can
also return a partial match that shares words but does not answer every part
of a question.

Use a structured filter when the task is to find every record meeting an
explicit condition, such as a category or sale flag. Use TF-IDF when you want
to rank records by text overlap. A learned embedding model can represent
similar meanings with different wording, but it is a separate approach and
is not used by this search.