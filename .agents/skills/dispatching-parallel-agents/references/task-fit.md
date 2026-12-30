# Targeting and checking a worker

Check that the host can pin and verify both the instance and the model before sending work. If either capability is missing, report the limitation and keep the task inline if permitted.

## Choose a route for a new child

Keep the running parent on its account while it has capacity. On exhaustion, stop and report the limit. Never rotate a running session or bypass service limits. A necessary new child can use a different instance within the same authorized session budget.

1. Use only the owner's ordered list of authorized, already configured provider-instance aliases. A pinned account is a one-item list. Check each exact instance for the approved data, tools, model and child support. Never add a connected account to the list yourself.
2. Consult a trusted host report for the current five-hour window before dispatch. Report available used and remaining figures with the window and observation time when supplied. Mark missing figures unknown. Never infer capacity from tokens, a model list, a parent session or a worker's claim. Keep credentials and private account details out of prompts and reports.
3. Select the first eligible instance with confirmed remaining capacity. Advance only on confirmed unavailability or exhaustion within the owner's allowed order. Missing, stale or ambiguous evidence, unsupported targeting or an unverifiable route stops selection. Explain the gap and work inline, or return `blocked` for mandatory independence. A failed launch counts even if a different account could retry.

The [offline reference](../scripts/delegation.py) models this decision. The host owns the task record and serializes calls to `Budget.reserve`. Initialize each allocation once from its unreserved balance. Supply the approved order and a map from alias to `Instance(model, available, remaining_5h, current)`. Use a percentage from the current window. Only a trusted host can attest freshness, eligibility and the ability to pin and verify. Pass `Decision.remaining_sessions` into the child prompt on `launch`. The helper neither reads accounts nor starts sessions.

For example, the host reports the parent's remaining allowance at 12%, then 9%. One authorized child can still use the first eligible preferred instance, even if a later backup has more capacity. With one slot left the child receives zero. An exhausted preferred instance permits the authorized backup. An unknown reading permits neither.

## Check the host

An instance catalogue alone supplies no five-hour allowance. Without a separate trusted reading, report quota-aware routing unavailable. Do not claim automatic selection.

- **T3** — Use `orchestrator_capabilities` to resolve the account label to one exact provider instance ID and an advertised model ID on that instance. Search if the list is truncated. Check child and cross-provider support as applicable. Stop if ambiguous or unavailable. When permitted, set both `target.providerInstanceId` and `target.model` on `delegate_task`. After completion, use `task_status` for that task and child run. Compare `providerInstanceId` and `executedModel` with the recorded choice. The requested `model` alone cannot confirm execution.
- **Other hosts** — Use supported equivalents for discovery, explicit targeting and actual run evidence. Treat missing or mismatched evidence as unverified and report the discrepancy. Never infer the account from the provider name.

## Offline decision cases

Each row is a separate task. IDs and models are illustrative. Assume the approved catalogue and prior checks show that `small` is cheaper and reliable on short fixture comparisons, while only `large` fits the full migration trace. Each proposed worker adds one session to the lead. All scopes are read-only.

| Situation | Decision and reason | Acceptance check |
| --- | --- | --- |
| Plan a label change and its dependent snapshot update | Lead only. The edit determines the snapshot, so a handoff adds nothing. | Compare the rendered label with the updated snapshot. |
| One provider permits both models on `a-main` | Use `a-main` / `small` to independently audit the export fixtures while the lead implements import. The fixed schema and short inputs make discrepancies easy to check. | Replay each reported mismatch with the schema validator and reconcile the fixture count. |
| Same options, independent rollback review | Reserve `a-main` / `large` for tracing the migration and rollback together. Missing a dependency could lose data and the complete trace exceeds the smaller model's context. | Replay the proposed failure sequence on a disposable fixture and compare restored rows. |
| User pins another instance for review on the same provider | Retain the lead. Resolve the approved alias to `review` / `small` for a second look at the filter diff. The isolated refresh regression has a focused test. | Confirm the executed pair and reproduce the reported selection state with the refresh test. |
| Provider A leads, provider B authorized for public schema only | Use `b-docs` / `schema-reader` for an independent compatibility report on the two public schemas. It supports the required comparison tool. Send no private history. | Reproduce each breaking change with the local compatibility checker. |
| The pinned reviewer is absent or out of quota | Report the blocked review. Another connected account cannot satisfy the request. | No substitute launch or claim of review. |
| Only A is allowed and only B has the required tool | Exclude B even if cheaper. Run the check locally if the lead has authorized access, otherwise report the missing tool. | No data reaches B. |
| First reviewer failed a check and a stronger replacement would help | The failed session counts. Recheck inline or wait for explicit approval for one more session and its purpose. | No second launch without approval. |
