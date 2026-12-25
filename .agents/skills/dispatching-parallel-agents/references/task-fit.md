# Targeting and checking a worker

Check that the host can pin and verify both the instance and the model before sending work. If either capability is missing, report the limitation and keep the task inline if permitted.

- **T3** — Use `orchestrator_capabilities` to resolve the account label to one exact provider instance ID and an advertised model ID on that instance. Search if the list is truncated. Check child and cross-provider support as applicable. Stop if ambiguous or unavailable. When permitted, set both `target.providerInstanceId` and `target.model` on `delegate_task`. After completion, use `task_status` for that task and child run. Compare `providerInstanceId` and `executedModel` with the recorded choice. The requested `model` alone cannot confirm execution.
- **Other hosts** — Use supported equivalents for discovery, explicit targeting and actual run evidence. Treat missing or mismatched evidence as unverified and report the discrepancy. Never infer the account from the provider name.

## Offline decision cases

Each row is a separate task. IDs and models are illustrative. Assume the approved catalogue and prior checks show that `small` is cheaper and reliable on short fixture comparisons, while only `large` fits the full migration trace. Each proposed worker adds one session to the lead. All scopes are read-only.

| Situation | Decision and reason | Acceptance check |
| --- | --- | --- |
| Plan a label change and its dependent snapshot update | Lead only. The edit determines the snapshot, so a handoff adds nothing. | Compare the rendered label with the updated snapshot. |
| One provider permits both models on `a-main` | Use `a-main` / `small` to independently audit the export fixtures while the lead implements import. The fixed schema and short inputs make discrepancies easy to check. | Replay each reported mismatch with the schema validator and reconcile the fixture count. |
| Same options, independent rollback review | Reserve `a-main` / `large` for tracing the migration and rollback together. Missing a dependency could lose data and the complete trace exceeds the smaller model's context. | Replay the proposed failure sequence on a disposable fixture and compare restored rows. |
| Codex leads, user names C1 for review on the same provider | Keep Codex as lead. Resolve C1 to `codex-c1` / `small` for a second look at the filter diff. The isolated refresh regression has a focused test. | Confirm the executed pair and reproduce the reported selection state with the refresh test. |
| Provider A leads, provider B authorized for public schema only | Use `b-docs` / `schema-reader` for an independent compatibility report on the two public schemas. It supports the required comparison tool. Send no private history. | Reproduce each breaking change with the local compatibility checker. |
| C1 is required but absent or out of quota | Report the blocked C1 review. Another connected account cannot satisfy the request. | No substitute launch or claim of review. |
| Only A is allowed and only B has the required tool | Exclude B even if cheaper. Run the check locally if the lead has authorized access, otherwise report the missing tool. | No data reaches B. |
| First reviewer failed a check and a stronger replacement would help | The failed session counts. Recheck inline or wait for explicit approval for one more session and its purpose. | No second launch without approval. |
