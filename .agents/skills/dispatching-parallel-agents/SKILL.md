---
name: dispatching-parallel-agents
description: Use when considering delegation during planning or execution, including reviews, verification and retries. Decide whether a worker adds value and which approved account and model fit the task.
---

# Dispatching Parallel Agents

Start with the main session alone. The coordinator owns this decision throughout the task. This guidance grants no permission to delegate beyond the user's and host's instructions.

## Before any launch

1. **Define success.** State the requested outcome and what would prove it. Check existing changes, work in progress and completed results for overlap. Reuse useful work. Launch nobody for a duplicate or a finished request. For partial overlap, consider only the remaining gap.
2. **Assess benefit and risk separately.** What would a worker add? What could fail during implementation, and how can you check it safely? Resolve those questions first, especially for high-risk changes. Risk alone never justifies another session.
3. **Test independence.** Keep straightforward work and dependent steps in the main session. Planning, implementation and testing are phases of one task. Do not assign a session to each. For every proposed worker, identify a distinct work item, the expected result and a check that will verify it. If the benefit does not justify the extra work, stay solo.
4. **Minimize sessions.** Count sessions already used and proposed. Choose the fewest workers that add distinct value. If none qualify, stop here and work inline. A plan alone never authorizes a launch.

## Count sessions across the whole task

Allow at most **one additional session** beyond the main session by default. Count every native sub-agent, delegated thread, nested worker and new review, verification or retry session, even if sequential, failed or closed. Changing providers, upgrading models or restarting never resets the count. A replacement costs another session.

Before exceeding the budget, ask the user to explicitly approve **how many additional sessions and why**. Wait for that approval. Never delegate the budget decision to a worker. An explicitly approved stress test may use its own stated budget for that test only.

Only the task lead establishes the total. Keep one record across all branches, accounts, models and retries. Protect slots needed for mandatory independent review before allocating optional work.

- Serialize reservations before launching even a parallel batch. For a child allowed `n` further sessions, subtract `1 + n` from the parent's unreserved balance. Give the child only `remaining_sessions=n` and the approved purposes and constraints. Default to `n=0`. Never give siblings the same slots.
- Repeat at every depth within that allocation. A worker cannot grant itself the task default. Treat missing, invalid or unverifiable allocations as zero. Keep reservations through restarts and reconcile actual launches with the lead before releasing any proven unused slots. Never refund a launched session.
- At zero, work inline when permitted. If independence is required, return `blocked`. Report usage and blockers to the lead. A plan, a model change or fresh account capacity cannot authorize a launch.

## Choose a model only for justified work

1. **Filter first.** Intersect user, repository and host permissions with what the runtime exposes and what is authorized to receive the data (including inherited context) and use the required tools. Honor every provider, account, model, checkout and permission limit. A connected account grants no authority.
2. **Compare eligible options.** Apply the [host routing checks](references/task-fit.md) for each new child. Follow the owner's authorized account order, checking current five-hour capacity separately from session permission. On the first eligible instance, choose the lightest reliable model for the inputs, tools and risk. Respect any required model capability. Minimize expected effort and cost including retries and review. Use trusted capability and cost evidence where available. State uncertainty instead of inventing prices or rankings.
3. **Record the decision.** Before launch, tell the user the planned session total and each worker's purpose, result and check. Record the bounded task, delegation benefit, exact provider instance and model, one sentence explaining sufficiency, allowed scope and acceptance check.
4. **Target and verify.** Follow the [host checks and examples](references/task-fit.md). Explicitly target the chosen instance and model and verify both against the actual child run. Report unsupported targeting, missing evidence or mismatches. Never claim an unverified route succeeded or rely on its output.

If no option fits, explain the limitation and keep the work with the lead when safe and permitted. Otherwise report the blocker. Never silently substitute a target or switch automatically on quota failure.

Step up only for a specific unmet requirement or failed check. Reapply all limits and the remaining budget. Ask and wait for approval before expanding the allowed set or budget. Respect any restrictions the user cannot waive.

## Give the worker a bounded task

Before dispatch, distinguish the worker's starting directory from the target repository. Verify the exact checkout path, the worker's authorized access there and the intended change set. If the path, access or scope is uncertain, stop without changing Git trust, widening permissions or substituting another repository.

For an uncommitted review, specify the working-tree diff against the target checkout's verified `HEAD` (`git diff HEAD -- <paths>`). `main..HEAD` omits uncommitted changes.

Provide the relevant context, scope, constraints, explicit descendant allocation and expected evidence. Keep shared edits and dependent work together. Run only independent work in parallel. Forward no credentials. A worker may subdivide only its reserved share for approved purposes.

## Decide what to integrate

Compare each report with the requested outcome and actual changes. Weigh benefit, implementation risk and evidence. **Keep** supported improvements, **hold** uncertain proposals for missing evidence, and **drop** duplicates or changes whose risk outweighs their benefit. Deduplicate across proposals and existing work before integrating the kept changes. Run the project's required checks.

On failure, rerun the smallest affected check first. Widen the rerun only when required or after explaining why the targeted check is insufficient. Reuse the current session and stay within the approved budget.
