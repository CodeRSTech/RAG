# 3. Catalog data and deterministic filters

[Module index](README.md) | Previous: [Question flow](02-question-flow.md) | Next: [Configuration and tests](04-configuration-and-tests.md)

## What is loaded at startup?

[`backend/main.py`](https://github.com/CodeRSTech/RAG_Tutorial/blob/master/backend/main.py) creates the app with a FastAPI **lifespan**: code that runs when the server starts and stops. On startup it loads optional local environment settings, selects the generation mode, loads the catalog, and constructs the search index. The frontend can inspect the resulting label, field availability, and mode using `GET /api/catalog`.

[`backend/catalog.py`](https://github.com/CodeRSTech/RAG_Tutorial/blob/master/backend/catalog.py) uses [`backend/demo_products.csv`](https://github.com/CodeRSTech/RAG_Tutorial/blob/master/backend/demo_products.csv) when no custom CSV is configured. Those six records are fictional and intentionally small. A `Product` has an ID, name, description, optional category, price, and sale flag. This is the app's internal model, **not** a claim about the selected Kaggle dataset's columns.

An explicitly mapped custom CSV is also supported. The loader checks the header, required names and descriptions, IDs, numeric non-negative prices, and recognizable sale flags. It reports invalid input at startup rather than guessing. Optional missing values remain unknown; without an ID mapping, row-based IDs can change when rows are reordered. Follow [How to run](../how-to-run.md) to inspect and map real CSV headers before trying this.

## Follow a filter

In [`frontend/src/App.tsx`](https://github.com/CodeRSTech/RAG_Tutorial/blob/master/frontend/src/App.tsx), the filter form builds URL query parameters only for values supplied, for example:

```text
GET /api/products?max_price=25&on_sale=true
```

Vite proxies that request to the `products` handler in [`backend/main.py`](https://github.com/CodeRSTech/RAG_Tutorial/blob/master/backend/main.py). FastAPI parses the boolean and non-negative decimal; the handler checks whether the requested fields are mapped. It filters category using case-insensitive exact comparison, sale using the actual boolean, and price using a maximum-inclusive comparison. When a requested value is unknown, the product does not match that condition.

The response contains the first 50 matching products and the total matching count. React updates its `products` state and renders the cards. An unmapped field causes an HTTP 400; invalid inputs such as a negative price cause HTTP 422. No query is sent to an LLM, no semantic search is performed, and these filters are not LangChain `@tool` calls.

## Why use both approaches?

The question `desk organizer` benefits from ranked text matches. By contrast, "on sale and at most 25" is an exact condition when reliable fields exist. Similarity search is not a reliable way to return **all** records matching an exact condition. Neither approach can invent a sale field when the input data lacks one.

**Checkpoint:** In the screenshot's two filtered results, identify each condition that both products satisfy. Then trace the query parameter names from the React form to the FastAPI function.
