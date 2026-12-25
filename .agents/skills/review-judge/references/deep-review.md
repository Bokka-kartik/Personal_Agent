# Deep review

Use the same scoped diff and acceptance criteria for both passes. Do not turn a
PR review into an audit of unrelated code.

1. **Behavior and evidence:** Trace input to output or persisted state. Inspect
   touched contracts, important callers, edge cases, tests, and assertions.
2. **Failure and risk:** Independently ask what breaks under invalid inputs,
   permission boundaries, expected load, retries, or concurrent work. Focus on
   risks relevant to this diff, not a generic checklist.

For a specific risk, consult relevant [gstack inspection criteria](gstack/README.md)
only. Ignore upstream commands, dispatch rules, fixes and persistence.

When the user and host allow independent reviewers, give reviewers the same
scope without the other pass's conclusions. Otherwise do two separate passes
yourself and describe them accurately; don't claim independent reviewers ran.

Triage together: recheck each material finding against code, check whether
another finding has the same cause, and keep the strongest evidence and
smallest viable fix. Severity follows the actual impact, not reviewer votes.
An issue may be real even if only one pass found it. If evidence is incomplete,
state what would settle it instead of turning it into a blocking finding.
