---
title: "Frozen Module 0 checkpoint"
---
# Frozen Module 0 checkpoint

The later independent Module 1 snapshot is in `checkpoints\module-1`; its
README explains separate PostgreSQL setup and an external hardware JSONL path.
It does not contain the dataset or a database.

The repository contains a separate
[`checkpoints\module-0`](https://github.com/CodeRSTech/RAG_Tutorial/tree/master/checkpoints/module-0)
copy of the initial full app and its six fictional products. It includes the
original optional providers and CSV mapping, but does not import the evolving
root app. See its
[README](https://github.com/CodeRSTech/RAG_Tutorial/blob/master/checkpoints/module-0/README.md)
for complete setup, configuration, tests, and limitations.

From the repository root in Windows terminal, create a separate environment:

```powershell
Set-Location .\checkpoints\module-0
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Set-Location frontend
npm.cmd ci
Set-Location ..
```

In the checkpoint directory, start the no-key backend:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.demo:app --host 127.0.0.1 --port 8000
```

In a second window, start the frontend from
`checkpoints\module-0\frontend` with `npm.cmd run dev`. The safe entry point
ignores `.env` and inherited provider and catalog settings. Stop any root
backend using port 8000 first; see the checkpoint README for alternatives.

The checkpoint is maintained as a snapshot, not automatically synchronized
with root changes. Python dependency ranges and evolving toolchains mean that
long-term reproducibility is not guaranteed. Only the tiny fictional demo data
is copied: future large datasets stay in the shared, Git-ignored `data`
directory, and must be inspected and licensed before use.

The checkpoint README's link to the root run guide describes the evolving
Module 1 app, not the checkpoint's CSV configuration. For the historical
full app, consult its own `.env.example` and source; its no-key entry point
above needs no additional settings.
