---
name: subagent-driven-development
description: Execute an existing implementation plan with subagents only when the user explicitly requests delegated execution.
---

# Delegated plan execution

Use `executing-plans` inline by default. A plan mentioning subagents or the availability of tools does not authorize delegation. If requested delegation is unavailable, explain the limitation before changing execution methods.

## Prepare

Read the plan, spec, global constraints and repository instructions. Check existing changes and prior progress. Identify dependencies and conflicting file ownership using the [preflight checks](references/preflight.md). Follow project worktree rules before parallel work. Run dependent tasks sequentially.

Apply [Dispatching Parallel Agents](../dispatching-parallel-agents/SKILL.md) before each launch, including reviews and retries. Share one session budget across the plan. Respect the user's limits on agents, models, files and actions. Never commit or push automatically. Each action requires explicit authorization, including when assigned to a worker. Keep the same restrictions in every brief.

## Run one task

Replace `<skill-root>` with the absolute directory of this loaded `SKILL.md`. Keep the target checkout as the working directory. Never substitute a project script for a bundled helper.

1. Give the implementer one testable outcome, owned files, interfaces, constraints, docs, checks and expected results. Use the [implementer prompt](implementer-prompt.md). For numbered plans, `bash "<skill-root>/scripts/task-brief" PLAN N OUTFILE` extracts one task. Supply global context separately.
2. Require changed files, commands, actual results and concerns. Resolve missing context or blockers before advancing. Verify reports against the working changes, including new files. Use `investigate-first` for unexpected failures.
3. Check requirements and quality yourself, or use a read-only reviewer within the authorized delegation scope. For an explicitly authorized, committed range, `bash "<skill-root>/scripts/review-package" PLAN BASE HEAD` supports the [task review](task-reviewer-prompt.md) and [scoped re-review](re-review-prompt.md) templates. Uncommitted work requires inspection of the actual working changes.
4. Resolve findings, rerun affected checks and record evidence before marking the task complete. At every phase boundary, verify the checklist, check for prohibited patterns and inspect integration with earlier phases. Keep dependent work paused until required checks pass.

## Finish

[Review the combined result](references/final-review.md) against the primary goal. Use `verify-and-stop` to report outcomes, decisions, evidence and remaining risks. Leave branch and workspace management to explicit requests.
