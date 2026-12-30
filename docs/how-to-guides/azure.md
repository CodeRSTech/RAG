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

## Find the deployment name and API version

These are separate settings: the **deployment name** identifies the model
deployment you created, while the **API version** selects the Azure REST API
contract the client will use. Do not copy the model's catalog name into the
deployment setting unless that is also the deployment's actual name.

1. In the Azure portal or Foundry portal, open the resource/project where the
   model was deployed and find its model deployment list. Copy the deployment
   name shown for the deployed chat model. The exact menu labels can change;
   Microsoft's [resource and deployment guide](https://learn.microsoft.com/en-us/azure/ai-services/openai/how-to/create-resource)
   describes the current portal flow. Make sure this deployment belongs to
   the resource that supplies the endpoint you configure.
2. Confirm the deployment supports chat completions. For `/api/rag/ask`, it
   must additionally support tool calling. The deployment name alone does not
   prove either capability.
3. Find the API version in Microsoft's
   [Azure OpenAI REST API reference](https://learn.microsoft.com/en-us/azure/ai-services/openai/reference).
   Choose a version documented for the chat-completions operation and
   compatible with the deployment; copy its exact version string. This is not
   the model's release/version label. There is no single version guaranteed
   to work for every resource and deployment.
4. The app uses Azure OpenAI-compatible chat completions (`AzureOpenAI` for
   `/api/ask` and LangChain `AzureChatOpenAI` for `/api/rag/ask`). Use the
   endpoint format documented for that integration and the same resource as
   the deployment. A generic Foundry project or model-inference endpoint is
   not interchangeable just because it is an HTTPS URL. In particular, verify
   an endpoint shown for a Foundry project against the chat-completions
   integration before placing it in this app's `AZURE_OPENAI_ENDPOINT`.

The root `.env.example` contains an API-version example, not a guarantee that
the version is still supported by your resource. For this app's exact variable
names and restart steps, use [Module 1 model configuration](../module-1/03-ask-with-tools.md#optional-model-configuration).
Changing `.env` does not update an already-running backend. Also,
`GET /api/catalog` reports the selected mode but does not test whether Azure
can reach the deployment; the first generation request does that.

Other Foundry endpoint types and Foundry Agent Service are not automatically
interchangeable with Azure OpenAI chat completions. Microsoft's
[chat-completions documentation](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/chatgpt)
explains its current API; match your module's integration and supported API
version rather than assuming every example uses the same client.

If a request fails, check access, region, quota, endpoint, deployment and API
version without sharing credentials or request contents. Start with a small
number of requests and monitor actual usage; alerts are not necessarily hard
spending limits. See [model providers and costs](../model-providers.md).
