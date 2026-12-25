# Behavior checks

Adapted from [Ponytail](../../PONYTAIL-LICENSE.md) and Code Review.

- Follow the real path from input to output, including persisted state,
  failures and retries. Check every caller of a changed signature, return
  value or behavior. Look for fixes applied to only one caller.
- Check authorization, validation, injection, sensitive data handling,
  swallowed errors, races and unsafe write ordering.
- Establish expected load from docs or deployment settings. State assumptions.
  Check hot paths for per-item queries, repeated or quadratic work, unbounded
  memory and state that must be shared across processes. Respect an intentional
  `shortcut:` with a stated limit unless expected usage already crosses it.
- Identify a regression case that would actually fail. Check assertions for
  weakened coverage, skipped tests and hidden changes to acceptance criteria.
- Look for dead code, near-duplicates, speculative configuration, unnecessary
  dependencies and abstractions. Recommend simplification only when you can
  show a concrete cost and a smaller solution.
- Re-read the exact lines. Try to disprove each finding using callers, guards
  and tests. Prioritize broken behavior, unsafe access, data loss and failures
  at expected load over measured slowdowns and maintainability issues.
