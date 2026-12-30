# Testing and debugging

## Preserve regression evidence
2026-12-30 · `verify-and-stop`

[Exploratory testing](../../.agents/skills/verify-and-stop/references/exploratory-testing.md)
retains the original report and calls for replay against the requested build.
Repairs stay separate from verification. No live browser replay was performed.

## Exploratory testing joined proof
2026-12-30 · `qa` → `verify-and-stop`

Testing an app and proving a claim both report evidence. It now reports bugs and
does not fix them. The description changed.

## Proof skills joined
Before git history · `verification-before-completion`, `verification-loop` → `verify-and-stop`

Likely: the first gave "no success claim without fresh evidence", the second the
acceptance checklist.

## Test-first skills joined
Before git history · `tdd-workflow` → `test-driven-development`

The base comes from Superpowers. Plan safeguards and test-runner choice come
from the Everything Claude Code workflow.

## Browser testing joined test writing
Before git history · `e2e-testing` → `add-test`

It gave the Playwright reference.

## Debugging skill renamed
Before git history · `systematic-debugging` → `investigate-first`

A rename of the Superpowers skill. No second skill found in it.
