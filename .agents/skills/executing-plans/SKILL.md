---
name: executing-plans
description: Carry out an existing implementation plan inline by default, including resuming a partially completed plan.
---

# Executing plans

Work in the current session. Only use `subagent-driven-development` when the user explicitly requests delegated execution. A recommendation inside the plan does not authorize delegation, commits or pushes.

1. **Establish the baseline.** Read the selected plan, linked spec, constraints and project instructions. Check the current changes and any prior progress against the actual files. Preserve unrelated work. Identify the first unmet task and its dependencies. Ask for the plan if the target is unclear.
2. **Implement one task at a time.** Confirm unfamiliar APIs against the cited docs and local examples. Follow the task's tests and steps, comparing actual output with expected behavior. For a mismatch, check the assumption against the spec and use `investigate-first` for unexpected behavior. Record justified deviations. Pause dependent work on unresolved conflicts.
3. **Verify each phase before advancing.** Run its checklist, search for the specific forbidden patterns, and inspect the changes for scope, correctness and test coverage. Fix failures and rerun the checks. Record changed files, commands, outcomes, unresolved gaps and the next task. A skipped or failing required check leaves the phase open.
4. **Verify the outcome.** Exercise the original goal across phases and run relevant regression checks. Use `verify-and-stop` to report evidence, deviations and remaining blockers. Commit or push only when explicitly requested for that action.

## Optional helpers

Replace `<skill-root>` with the absolute directory of this loaded `SKILL.md`. Keep the target checkout as the working directory. Never substitute a project script for a bundled helper.

For numbered plans in a Git checkout, `bash "<skill-root>/scripts/task-start" PLAN N` extracts the task and records the starting revision. Read global constraints separately. `bash "<skill-root>/scripts/task-done" PLAN N BASE -- COMMAND ARGS...` records a passing command and revision range. Use it only when that range covers the work and all other checks passed. For uncommitted changes, track the actual files and results directly.
