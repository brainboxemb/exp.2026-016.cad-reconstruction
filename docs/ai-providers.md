# AI provider experiment

Ordinary software reconstructs what the native evidence determines. AI is useful for ambiguous design intent, not numerical replay or verification.

| Provider | Mode | Policy |
| --- | --- | --- |
| manual | Copy the exact task into ChatGPT Instant or another interactive model; save the JSON reply | User chooses the service and decides whether data may be shared. No API billing or automated browser access. |
| ollama | Explicit local model through loopback /api/chat | User must install a local model and configure the server for local-only inference. Do not use cloud-backed models. |
| gemini | Future opt-in free-tier API | Not implemented. Verify eligible models, quota, data handling and billing-disabled project; do not assume an API key guarantees zero cost. |
| openai | Future explicitly authorized API | Not implemented. ChatGPT subscriptions/free UI and API billing are separate. No paid fallback. |

## Task contract

Each task contains the source hash, stable task kind and ID, relevant measured feature records and candidate parameter groups. Identical evaluated values alone are not evidence of shared intent. A proposal returns only groups of parameter IDs with a meaningful name, reason and uncertainty; empty groups are allowed. Validate membership, duplicate use, name format and candidate scope deterministically. Keep hypotheses separate from facts; no source code execution. All proposals require review.

The initial task is repeated-feature parameter grouping, one bounded task per feature family. Tasks share a schema across providers and may be exported with a standalone prompt. Later tasks may cover patterns, sketches, API selection and repair of one failure. Supply only relevant installed Forge documentation when a task actually requires API knowledge; do not send the entire API catalog for small interpretation questions.

## Execution

ai.yml defaults to disabled, manual provider and one request per invocation. Generating tasks does not call AI. Enable explicitly for a local/manual experiment; model identity must be supplied (manual identity is user-reported). Each invocation evaluates one task, with no automatic retries or paid fallback. Record the exact task and prompt digest, provider, model, input/output size, time and raw provider response where available. Do not store API credentials in the repository. CI tests the contract and task generation offline; actual model comparisons are separate evidence.

After human review, use trusted transformations or reviewed Forge source to apply accepted changes. Compare against route A with the same runtime and native verification, plus deliberate parameter edits. A schema-valid suggestion is not a geometry pass.
