# 1. Run and explore the demo

[Module index](README.md) | Next: [Follow a question](02-question-flow.md)

## Start the backend and frontend

In the first PowerShell window, from the project root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In a second PowerShell window, from the same project root:

```powershell
Set-Location frontend
npm.cmd run dev
```

Open the local address printed by Vite (normally `http://127.0.0.1:5173`). Keep both windows open; press Ctrl+C in each to stop them. Vite forwards `/api` requests to the backend at `127.0.0.1:8000`. FastAPI's interactive endpoint documentation is at `http://127.0.0.1:8000/docs`. These servers are for local learning, not an authenticated public deployment.

The React homepage is served by Vite, not FastAPI. Opening `http://127.0.0.1:8000/` returns HTTP 404 with `{"detail":"Not Found"}` because the backend has no `/` route. Use the Vite address for the UI, or `/docs` on port 8000 for the API documentation.

### Port 8000 is already in use

On Windows, `WinError 10048` means another process is already listening on the requested address and port. It may be a backend you started earlier. To identify the listener in PowerShell:

```powershell
Get-NetTCPConnection -LocalPort 8000 -State Listen |
    Select-Object LocalAddress, LocalPort, OwningProcess
Get-Process -Id <OwningProcess>
```

Replace `<OwningProcess>` with the PID from the first command. If it is your existing backend, use it or stop it with Ctrl+C in its terminal before restarting. If it is another application, decide whether to stop it; do not terminate a process without identifying it first. You can also start the backend with `--port 8001`, but the frontend will still send API requests to port 8000 unless you change the proxy target in `frontend\vite.config.ts` and restart Vite.

If you see a startup error about a catalog, provider, or missing package, read the backend terminal error and check the configuration below. The UI displays request errors; it does not silently switch providers.



## Two local servers

If the servers are already running, use the address Vite printed in its terminal. In this session the frontend was at `http://127.0.0.1:5174/`; Vite can choose a different port if its preferred one is occupied. The browser requests the React page from Vite, while Vite forwards API requests to FastAPI on port 8000. FastAPI's `/docs` is interactive API documentation, not the React homepage.

For installing dependencies, starting both servers, stopping them, and troubleshooting ports, follow [How to run](../how-to-run.md). No Azure key is needed for the default demo. The screenshots below show the fictional demo catalog, not the selected Kaggle data.

![Initial product demo showing the six-product demo catalog in extractive mode and the question and filter forms](images/demo-start.png)

The status banner comes from the backend's catalog endpoint. Before trying these examples, confirm it reads **Demo catalog** and **Extractive mode**. This mode does not call Azure or Ollama.

## Ask about a product

Enter `desk organizer` and choose **Search and answer**. The app searches product text, then returns matching excerpts and source cards. The first result is the fictional Desk Organizer; the desk lamp also matches a word in the query.

![Question desk organizer with extractive excerpts and two retrieved source cards](images/demo-question.png)

The answer repeats whole stored product descriptions; it is not an LLM-created explanation. Each `[product-id]` points to a source card so you can inspect what was retrieved. A match is not a guarantee that a product actually satisfies every part of a question. [Follow the question](02-question-flow.md#5-how-the-extractive-answer-is-assembled) to see exactly how the backend selects and formats those lines.

## Filter instead

Set **Maximum price** to `25`, check **Only products on sale**, and choose **Apply filters**. Two fictional products match both conditions:

![Maximum price 25 and sale-only filter showing two demo product results](images/demo-filters.png)

The app compares stored fields directly. It does not interpret the request with an LLM, and it excludes products whose requested field value is unknown. The filters are independent of the question form.

**Try it:** Search for `reusable travel mug`, then try a word not present in the demo. Explain why a lexical search can return no results even when a human might know a related word.
