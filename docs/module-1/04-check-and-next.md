---
title: "4. Check evidence and boundaries"
---
# 4. Check evidence and boundaries

[Module index](README.md) | Previous: [Ask with tools](03-ask-with-tools.md) | Next: [Quick guide](05-quick-guide.md)

Product IDs in an answer help you find displayed source records. They do not
prove that a generated claim is supported. Compare the claim with its source;
the application does not automatically validate citations. Catalog text is
untrusted data, even when a model is asked not to follow instructions in it.

From the repository root, run the offline backend tests and frontend build:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
Set-Location frontend
npm.cmd run build
Set-Location ..
```

Tests use small synthetic input and database/model fakes. They need no live
PostgreSQL, Azure, Ollama or large dataset, and do not prove that your local
database or a hosted deployment works. A live local database smoke test is a
separate check. See [How to run](../how-to-run.md) for troubleshooting.

**Check:** Explain the difference between a no-match answer, a database
failure, and a model-provider failure. Revisit
[Module 0](../demo-module/README.md) to compare the historical in-memory
search with this database-backed version.
