---
title: "Dataset choice"
---
# Dataset choice

The selected dataset is [E-Commerce Products Dataset on Kaggle](https://www.kaggle.com/datasets/athulxavier/e-commerce-products-dataset), identified as `athulxavier/e-commerce-products-dataset`. The intended local destination is `data\ecommerce`. An earlier version of this document incorrectly said option 2 was selected while listing this dataset as option 3.

The download command was run, but `data\ecommerce` was not present in the checkout when this guide was drafted. Check the command's output and your working directory; the relative `-p` path is resolved from the directory in which you run the command. From this project's root, check the destination with:

```powershell
Test-Path .\data\ecommerce
```

If needed, after installing and authenticating the Kaggle CLI using [Kaggle's official instructions](https://github.com/Kaggle/kaggle-api), run the chosen command from the project root:

```powershell
kaggle datasets download -d athulxavier/e-commerce-products-dataset -p ./data/ecommerce --unzip
```

Keep Kaggle credentials local and private. Never copy a token into this repository, documentation, logs, or chat. Do not assume the download succeeded merely because the command was issued; check its output and inspect the resulting filenames and headers before designing ingestion.

For a lightweight filename listing after the directory exists:

```powershell
Get-ChildItem .\data\ecommerce -File -Recurse | Select-Object FullName, Length
```

The actual Kaggle file format and columns have not yet been verified here.
Review its license and terms before processing or redistribution. Module 1
uses the separate hardware JSONL below, not the Kaggle download; the Kaggle
dataset remains a later goal. Downloaded data and generated indexes should
stay out of Git unless explicitly approved; check `git status --short` even
though `data/` is ignored. See [How to run](how-to-run.md).

## Alternatives

These are not the selected project dataset:

- [Customer support tickets](https://huggingface.co/datasets/Tobi-Bueck/customer-support-tickets) are an alternative for a future support-focused project.
- [Amazon Reviews 2023](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023) includes product metadata. The existing `data\hardware-catalog` directory contains a separate downloaded alternative, not the Kaggle e-commerce dataset. Check its contents and terms before using it.

See the [learning path](learning-path.md) for what to do after inspecting the chosen dataset.
