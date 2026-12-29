---
title: "2. Search and filter"
---
# 2. Search and filter

[Module index](README.md) | Previous: [Prepare and import](01-prepare-and-import.md) | Next: [Ask with tools](03-ask-with-tools.md)

Start the backend and frontend using [How to run](../how-to-run.md). The UI
banner reports the PostgreSQL catalog and its current count. If the count is
zero, import a slice and reload the page. A missing database connection or
table stops backend startup instead of selecting the Module 0 CSV.

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/catalog
Invoke-RestMethod "http://127.0.0.1:8000/api/db/products?query=tool&top_k=3"
Invoke-RestMethod http://127.0.0.1:8000/api/db/stats
```

Results depend on your imported slice; a search can legitimately return no
matches. The count identifies rows in the configured table, not proof of
their origin. PostgreSQL full-text search converts search text and query
words into searchable terms and ranks matching rows. This differs from
Module 0's TF-IDF ranking and can miss synonyms. It is not a learned embedding.

`/api/products` filters exact category and maximum price, returning at most
50 results and a total. Unknown values do not match an active filter. The
hardware source has no verified sale field: `on_sale` is removed, and an old
client sending it receives HTTP 400, not silently unfiltered results.
`/api/db/products` adds a text query and returns at most ten products.

**Check:** Compare the banner count with `/api/db/stats`; explain why that
count does not establish which dataset was imported.

Follow the matching checkpoint code in `checkpoints\module-1\backend\database.py`
and `main.py`, and `checkpoints\module-1\frontend\src\App.tsx`.
