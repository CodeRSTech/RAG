---
title: "2. Follow a question through the app"
---
# 2. Follow a question through the app

[Module index](README.md) | Previous: [Run and explore](01-run-and-explore.md) | Next: [Catalog and filters](03-catalog-and-filters.md)

The examples here describe Module 0's **extractive** mode; use the
[checkpoint](../checkpoint.md) to run that stage. A web application has two
separate programs: the frontend runs in the browser, and the backend runs as a
Python server. They exchange HTTP requests and JSON responses.

```mermaid
flowchart LR
    A["Browser: React form and state"] -->|"POST /api/ask<br/>{question: desk organizer}"| B["Vite development proxy"]
    B --> C["FastAPI"]
    C --> D["ProductSearch<br/>TF-IDF index"]
    D -->|"Matching demo products"| C
    C -->|"JSON: extractive text + product sources"| A
    A --> E["Render answer and source cards"]
```

## 1. React captures the question

In [`frontend/src/App.tsx`](https://github.com/CodeRSTech/RAG_Tutorial/blob/35747a507fab21663db54e8d6c48d6357a0a864a/checkpoints/module-0/frontend/src/App.tsx), `useState` holds the question, answer, busy state, and errors. A React component is a function that describes what to render; when state changes, React updates the page. The input's `value` is tied to `question`, and `onChange` updates it.

The form's `ask` handler prevents a normal page reload, sets the busy state, and uses `fetch` through the local `request` helper to POST JSON to `/api/ask`. The helper checks whether the response succeeded; if not, it extracts a readable error when possible. A successful response updates `answer`, so React displays the text and passes its `sources` to `ProductCards`.

The TypeScript `Product` and `Answer` types describe the response shape to the frontend compiler. They are not runtime validation of the server's JSON; FastAPI's backend models are separate.

## 2. Vite forwards the request

[`frontend/vite.config.ts`](https://github.com/CodeRSTech/RAG_Tutorial/blob/35747a507fab21663db54e8d6c48d6357a0a864a/checkpoints/module-0/frontend/vite.config.ts) maps paths beginning `/api` to `http://127.0.0.1:8000`. The browser makes a same-origin request to Vite, and Vite's **development proxy** forwards it to FastAPI. The browser's Vite port can be 5174 while the backend still listens on 8000. This proxy is a development setup, not an authentication or production deployment solution.

## 3. FastAPI validates and routes it

In [`backend/main.py`](https://github.com/CodeRSTech/RAG_Tutorial/blob/35747a507fab21663db54e8d6c48d6357a0a864a/checkpoints/module-0/backend/main.py), the `Question` Pydantic model requires a string with 1 to 500 characters. The `/api/ask` handler additionally strips whitespace and rejects a blank question. Invalid input results in HTTP 422 rather than a successful-looking answer.

At startup, the app stores the loaded catalog and a `ProductSearch` instance in `app.state`. The handler calls `request.app.state.search.retrieve(question)`; the application, not an LLM, decides to run retrieval. It receives up to three products with positive scores.

## 4. Search the local index

[`backend/search.py`](https://github.com/CodeRSTech/RAG_Tutorial/blob/35747a507fab21663db54e8d6c48d6357a0a864a/checkpoints/module-0/backend/search.py) creates searchable text by joining each product's name, description, and optional category. `TfidfVectorizer(stop_words="english")` turns the catalog's words into numerical vectors: words that occur often in one product but less often across the catalog can carry more weight. It transforms the question with the **same fitted vocabulary**, then uses a dot product of normalized vectors as cosine similarity. Higher scores rank first; ties retain catalog order, and zero-score products are excluded.

This is **lexical** retrieval: it matches words, not meanings learned by an embedding model. It can miss synonyms or choose a partial match. The index is held in memory and rebuilt at backend startup; there is no persisted vector database.

## 5. How the extractive answer is assembled

The "Answer (extractive)" heading can sound like an LLM wrote a response. It did not: **the backend formats existing catalog text**. Follow the screenshot's `desk organizer` example:

1. FastAPI validates the submitted string and strips leading and trailing whitespace. A blank result is rejected. It passes the cleaned question to `ProductSearch.retrieve`.
2. The search transforms the question using the vocabulary and TF-IDF weights fitted to the product text at startup. It compares that query vector with each product vector using cosine similarity. Higher scores come first; ties retain the original catalog order.
3. Search discards products with scores of zero or less, then returns at most three matches. For `desk organizer` in the fictional demo, the screenshot shows Desk Organizer first and Adjustable Desk Lamp second: both share searchable words with the query. No numerical scores are displayed or needed to format the answer.
4. In [`backend/main.py`](https://github.com/CodeRSTech/RAG_Tutorial/blob/35747a507fab21663db54e8d6c48d6357a0a864a/checkpoints/module-0/backend/main.py), the extractive branch starts with the literal header `Matching catalog excerpts (not an LLM-generated answer):`. For **each** retrieved product, it appends a newline followed by `[product ID] name: description`.

For example, the first product becomes this line in the answer:

```text
[desk-organizer] Desk Organizer: Wooden desk organizer with compartments for pens and office supplies
```

The description is the **entire stored description**, not a generated summary or necessarily only the matching phrase. It is called an excerpt because it is selected catalog content, but this implementation does not find and cut out a sentence or a substring within the description. It makes no LLM call in extractive mode. Matching words help select a product; they do not prove that the copied text answers every part of the question.

The API response has separate `answer`, `mode`, and `sources` fields. `answer` is the formatted text above; `sources` contains the selected product records. React renders the answer string under **Answer (extractive)** and independently renders the records as **Retrieved sources** cards, including their IDs and any available category, price, or sale flag. The IDs connect the two displays; they are not proof that the result is correct.

If no product has a positive similarity score, the backend returns `No matching catalog text was found. Try different product terms.` and an empty `sources` list instead of the header and product lines. The frontend therefore has no source cards to show. This says the search found no matching catalog text, not that an answer definitely does not exist.

## 6. Compare excerpts with an LLM-generated answer

Imagine asking `desk organizer` with the same demo catalog and the same retrieval results. In the checkpoint's configurable `backend.main:app`, the application runs the same TF-IDF search **before** choosing what to do with those products. The no-key `backend.demo:app` always takes the extractive branch:

```text
Question -> TF-IDF retrieval -> matched products
                                  |-> extractive: format catalog text directly
                                  |-> Azure or Ollama: send question + context to model -> generated prose
```

In the screenshot, **extractive mode actually returns** the header and these lines (shown here in full):

```text
Matching catalog excerpts (not an LLM-generated answer):
[desk-organizer] Desk Organizer: Wooden desk organizer with compartments for pens and office supplies
[desk-lamp] Adjustable Desk Lamp: LED desk lamp with adjustable brightness for reading and office work
```

The backend copies each retrieved product's ID, name, and full stored description into a fixed format. It does not interpret the question or write new prose.

With an optional Azure or Ollama model configured, the app would instead send the cleaned question and retrieved IDs, names, and descriptions as context, and ask the model to answer using that context and cite product IDs. For illustration, a model **might** respond:

> The Desk Organizer has compartments for pens and office supplies. [desk-organizer]

**This is a hypothetical example, not an actual provider response.** It paraphrases the organizer description and omits the material and the desk lamp; a real model could word the answer differently, combine details, omit different information, or invent an unsupported claim or citation. For example, the source says nothing about the organizer's dimensions, so a claim about its size would need evidence and should not be accepted just because it sounds plausible.

In both modes, check the separate **Retrieved sources** cards: verify that each cited ID exists there and that the cited text supports each claim. The current app does not automatically verify generated citations or claims. A high retrieval rank or a polished generated answer is not proof of relevance or correctness. Azure and Ollama were **not** used in the screenshots; lexical retrieval followed by model generation is also a form of RAG, and learned embeddings are optional.

**Trace it yourself:** Open the frontend file and locate `ask`, then find `/api/ask` in the backend and `retrieve` in the search file. Identify where the answer and source cards are rendered. For React, Vite and FastAPI background, see the [official learning resources](../how-to-guides/learning-resources.md).
