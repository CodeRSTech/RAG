---
title: "Set up Ollama"
---
# Set up Ollama

Ollama can run a language model on your computer. This is optional: the
tutorial's extractive paths work without installing a model.

## Prepare a local model

1. Check the [Windows requirements and installation guidance](https://docs.ollama.com/windows),
   then install and start Ollama if your machine is suitable.
2. Follow the [Ollama quickstart](https://docs.ollama.com/quickstart) to choose
   and download a model that runs locally. Downloads use network bandwidth
   and disk space; inference uses local memory and computing resources.
   Ollama also offers cloud models, so verify your choice is local before
   sending it any data.
3. In PowerShell, check which models are installed:

   ```powershell
   ollama list
   ```

4. Use the installed model's name in your module's own configuration. Ollama
   on Windows normally serves its API at `http://localhost:11434`; keep it
   running while the application uses it.

If the application cannot connect, check that Ollama is running, the model
name matches an installed local model, and the application's expected port is
available. Local inference avoids per-request cloud charges, but hardware,
storage, electricity and download costs still matter. See
[model providers and costs](../model-providers.md).
