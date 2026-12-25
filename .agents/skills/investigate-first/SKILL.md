---
name: investigate-first
description: Use when diagnosing a bug, failed build or test, intermittent behavior, performance regression, or unexpected result with an uncertain cause.
---

# Investigate first

1. **Reproduce.** Separate observation from inference. Record the smallest failing input, steps, environment, expected result and actual error. For intermittent failures, record frequency and conditions.
2. **Trace.** Compare a known-good run with the failing run. Follow inputs and state across boundaries to the first divergence. Check recent changes. Keep sensitive values out of traces.
3. **Test one hypothesis at a time.** State the suspected cause, supporting evidence and a prediction that could disprove it. Vary one factor with the cheapest safe probe. If contradicted, revisit the trace.

Stop at a demonstrated cause or a precise blocker. Report evidence and remaining uncertainty. Diagnosis alone authorizes no edits.

If a fix is authorized and the cause confirmed, first observe a failing regression test or repeatable reproduction. Correct the cause minimally, rerun the same case and nearby checks, and report before/after evidence. After three failed fixes, revisit the design before another attempt.

For harder cases see [tracing and test pollution](references/root-cause-tracing.md), [timing](references/condition-based-waiting.md) or [layered validation](references/defense-in-depth.md).

Adapted from [Superpowers](../superpowers-LICENSE.txt).
