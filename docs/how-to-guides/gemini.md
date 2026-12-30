---
title: "Set up Google Gemini"
---
# Set up Google Gemini

Google's **Gemini Developer API** lets the application ask a hosted language
model to write answers. The root app and Module 1 checkpoint support it on both
question routes. The Module 0 checkpoint does not. Azure configuration
is separate; you do not need to repair or delete it to choose Gemini.

## Before enabling requests

The question and selected catalog evidence leave your machine and go to Google.
`/api/ask` sends up to three product IDs, names, and descriptions.
`/api/rag/ask` sends tool descriptions, the question, and bounded results from
catalog searches, product detail, or aggregate statistics. It does not upload
the whole database or its original JSON objects. Treat catalog text as data;
check generated claims against sources rather than trusting citations alone.

Make an explicit choice that this data may be shared **before** sending a
question with Gemini selected. Check dataset permissions and Google's current
[API terms and data-use policies](https://ai.google.dev/gemini-api/terms).
Handling can differ between unpaid and paid services; do not assume the same
privacy rules apply to both. Do not send sensitive data based on a free-tier
assumption.

Requests may be billed. Review [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing)
and [rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) for your
project and model. A consumer Gemini subscription does not guarantee API
credits. Start with one deliberate question and monitor usage. Budget alerts
are not necessarily hard spending caps. The app disables automatic model
retries, limits output to 1,024 tokens per model response, and permits at most
three tool calls. One tool question can still make several model requests;
these limits are not a monetary budget or a total request timeout.

## Find the key and model ID

1. Use [Google AI Studio](https://aistudio.google.com/) and Google's
   [API-key instructions](https://ai.google.dev/gemini-api/docs/api-key) to
   create or manage a key for the Developer API. Keep it only in local backend
   configuration, not the frontend, Git, chat, logs, or screenshots. Rotate a
   key if it has been exposed.
2. Select a model available to your project from the
   [Gemini model documentation](https://ai.google.dev/gemini-api/docs/models).
   Copy its exact **model ID**, not a display label. There is deliberately no
   hardcoded model default: availability and model retirement change.
3. Confirm text-generation support and, for **Ask with tools**,
   [function-calling support](https://ai.google.dev/gemini-api/docs/function-calling).
   Function calling means the model requests a named operation and the
   application validates and runs it; the model does not directly execute SQL.
4. Follow [Module 1: Gemini in the evolving root app](../module-1/03-ask-with-tools.md#gemini-in-the-evolving-root-app)
   for the actual environment variables, restart, and checks, including the
   separate Module 1 checkpoint configuration.

This integration uses LangChain's `ChatGoogleGenerativeAI` with the Google
Gen AI SDK and explicitly selects the Developer API, not Vertex AI or an Azure
endpoint. It does not use Google Search grounding or upload a file/index.

## Read errors without exposing credentials

| Symptom | Next check |
| --- | --- |
| Startup names a missing Gemini setting | Configure both key and model ID in the chosen app's `.env`; restart its backend. |
| Catalog mode still shows another provider | Check shell/IDE environment overrides and that the intended backend was restarted. |
| HTTP 502: Gemini request failed | Check API key restrictions, model access/retirement, project quota/billing, and network. Do not paste raw SDK errors or request contents into reports. |
| HTTP 502: no answer text | A safety block or output limit may have prevented text; check the selected model's requirements and try a permitted small question. |
| HTTP 502: no evidence or invalid tool arguments | The model did not use an allowed tool correctly; this is reported rather than silently switching providers. |
| HTTP 503 | The local PostgreSQL catalog is unavailable; this is separate from the model provider. |

Offline tests check dispatch and limits with fake responses, not live model
access or answer quality. Selecting Gemini in the catalog banner confirms the
configuration choice only. It does not verify connectivity to Google.
