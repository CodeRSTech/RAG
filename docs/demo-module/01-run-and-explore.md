---
title: "1. Get started with Ollama on local machine"
---
# 1. Get started with Ollama on local machine

[Module index](README.md) | Next: [Follow a question](02-question-flow.md)

## Start the Backend + Frontend

Run both servers from `checkpoints\module-0`, each in its own terminal window.
They are intended for local learning, not an authenticated public deployment.
First complete the separate environment and frontend dependency setup in
[Run the frozen checkpoint](../checkpoint.md).

Start the backend using:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.demo:app --host 127.0.0.1 --port 8000
```

Start the frontend in a second terminal using:

```powershell
Set-Location frontend
npm.cmd run dev
```

<details open>
<summary>Which address should I open?</summary>


Open the local address printed by Vite (normally
`http://127.0.0.1:5173`). Vite serves the React interface and forwards
`/api` requests to FastAPI at `127.0.0.1:8000`. If port 5173 is occupied,
Vite may print a different port; use the address it prints.

FastAPI's interactive API documentation is at
`http://127.0.0.1:8000/docs`. The backend does not serve the React
homepage, so opening `http://127.0.0.1:8000/` returns HTTP 404.


</details>

<details>
<summary>Port 8000 is already in use</summary>


On Windows, `WinError 10048` means another process is already listening on
the requested address and port. Identify it before deciding whether to
stop it:

```powershell
Get-NetTCPConnection -LocalPort 8000 -State Listen |
    Select-Object LocalAddress, LocalPort, OwningProcess
Get-Process -Id <OwningProcess>
```

Replace `<OwningProcess>` with the PID shown by the first command. If the
listener is your existing backend, use it or stop it with Ctrl+C in its
terminal. Do not terminate an unidentified process. You can run FastAPI on
port 8001, but Vite will still proxy to port 8000 unless you update
`frontend\vite.config.ts` and restart Vite.


</details>

For dependency installation, stopping the servers, and other troubleshooting,
see the [checkpoint guide](../checkpoint.md). No Azure key is needed for the default
demo. The screenshots below show the fictional demo catalog, not the selected
Kaggle data.

If startup fails, check the backend terminal for catalog, provider, or missing
package errors. The UI displays request errors; it does not silently switch
providers.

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

<details open>
<summary>Try it</summary>

Search for `reusable travel mug`, then try a word not present in the demo. Explain why a lexical search can return no results even when a human might know a related word.

</details>
