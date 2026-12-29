---
title: "Set up Azure OpenAI"
---
# Set up Azure OpenAI

Azure OpenAI can host a language model that writes an answer from the context
an application sends it. It is optional: this tutorial's no-key paths do not
need an Azure account.

## Before using Azure

Requests can incur charges, and prompts and retrieved catalog data leave your
computer. Decide what data may be shared before making a request. Review the
provider's data handling, region, retention and terms, and check current
[Azure OpenAI pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/),
quotas, billing and available budget controls. An account or subscription
does not guarantee free usage or access to a particular model.

## Prepare a deployment

1. Follow Microsoft's guide to
   [create an Azure OpenAI resource and deploy a model](https://learn.microsoft.com/en-us/azure/ai-services/openai/how-to/create-resource).
   That guide currently describes the Foundry **classic** portal; consult its
   links if you use the newer portal.
2. Select an Azure OpenAI-compatible chat-completions deployment. If the task
   uses model-directed tools, the deployment must also support tool calling.
   A Foundry project alone does not ensure a compatible deployment exists.
3. Keep the resource endpoint, deployment name, supported API version and
   authentication details available locally. A deployment name is the name
   you chose for the deployment, not necessarily the model name.
4. Follow your module's own configuration instructions to connect its app.
   Keep keys out of Git, chat, logs and screenshots. Rotate an exposed key.

Other Foundry endpoint types and Foundry Agent Service are not automatically
interchangeable with Azure OpenAI chat completions. Microsoft's
[chat-completions documentation](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/chatgpt)
explains its current API; match your module's integration and supported API
version rather than assuming every example uses the same client.

If a request fails, check access, region, quota, endpoint, deployment and API
version without sharing credentials or request contents. Start with a small
number of requests and monitor actual usage; alerts are not necessarily hard
spending limits. See [model providers and costs](../model-providers.md).
