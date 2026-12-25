# Engineering review methods

Select checks that could change the recommendation. Use the plan's own success criteria and cite the evidence that resolves each question.

## Scope and alternatives

Map each promised outcome to a proposed change and an observable check. Flag requirements without owners and work that adds cost without advancing a goal. Check existing modules and public contracts for a smaller solution. When the proposal introduces a new boundary, compare it with extending the current design under the same constraints. Explain the tradeoff that matters.

## Architecture and data flow

Trace a concrete input through validation, authorization, storage, asynchronous work and the user-visible result. Identify who owns each state transition. For a risky handoff, trace what happens if the sender retries after the receiver succeeds but its acknowledgement is lost. Check duplicate handling, ordering, timeouts, partial writes and recovery.

For migrations, consider old readers with new writers and the reverse. Identify the first irreversible step, how a partial rollout is detected and whether rollback can still read the data. Check task order against these dependencies.

## Interfaces and maintainability

Compare proposed signatures, error semantics and dependency versions with real callers. Look for duplicated policy, hidden coupling and competing sources of truth. A shared abstraction should have compatible consumers and a clear owner. Point to the concrete change that would make copies diverge or force unrelated callers to change together.

## Verification

For each high-impact risk, identify a fixture, action, expected observation and failure signal. Prefer a unit test for local logic, an integration test for a boundary and an end-to-end test when the risk depends on the whole journey. For regressions, check that the proposed test would fail under the original behavior. For nondeterministic outputs, check representative examples, evaluation criteria and an acceptable error budget.

## Performance and operations

Estimate work per request at expected and peak sizes. Check repeated queries, unbounded lists, retry amplification, queue growth and cache invalidation. Compare estimates with stated limits. When numbers are missing, name a measurement that could decide the issue and label the uncertainty. Look for a useful failure signal and a recovery action.

## Calibrate findings

A blocker prevents the stated outcome or risks unacceptable damage. A material risk has a plausible trigger and meaningful impact. Keep optional improvements separate. For example, a retry concern becomes actionable when the plan permits repeated delivery, the operation has a side effect and there is no documented deduplication guarantee. If the guarantee is unknown, ask for evidence before claiming duplicate effects.
