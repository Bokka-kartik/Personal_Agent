---
name: verify-and-stop
description: Use when validating existing work, running acceptance checks, doing exploratory QA of an app, API or CLI without fixing it, or about to claim a task is complete, a bug is fixed, or a check passes.
---

# Verify and stop

Verification only. Do not write tests, change code or configuration, update snapshots, or apply fixes.

For QA, "test this app", bug hunting or worst-case data, read [exploratory testing](references/exploratory-testing.md) first. It reports defects and never fixes them.

1. Map each claim to the smallest existing check that proves it. For a bug, replay the original failure. For a regression test, distinguish a passing run from evidence it previously failed.
2. Run the full selected command **fresh** against the final state. Read the complete output, exit code, failure and skip counts. Confirm the intended cases actually ran. Prior runs, partial logs and another agent's assertions cannot establish success.
3. Claim success only for outcomes the fresh evidence confirms. Report each command, decisive evidence and status (pass, fail, unavailable or blocked). State gaps and the next permitted check. Keep target acceptance separate from local results. Never access production or change external state without authorization.

Stop when the requested proof is complete or blocked. Use the [broader checklist](references/checklist.md) only for wider acceptance criteria or required project gates.

Evidence gate adapted from [Superpowers](../superpowers-LICENSE.txt).
