---
name: test-driven-development
description: Use when the user or project explicitly calls for test-driven development (TDD), test-first implementation, or a red-green-refactor cycle.
---

# Test-driven development

Choose one observable behavior. For coverage of existing behavior alone use `add-test`. Diagnose an unclear failure with `investigate-first` before choosing a regression case.

Read [writing good tests](writing-good-tests.md). Identify the project's runner and the smallest command that selects the case. For a supplied plan, apply the [plan safeguards and runner guidance](references/plan-and-runner.md) before acting on it.

1. **Red.** Write one test through the public interface. Predict the failure and run it before changing production code. Confirm the intended assertion fails for the missing behavior. A setup error, skipped case or unexpected pass means the test needs investigation.
2. **Green.** Make the smallest authorized change that satisfies the test. Rerun the same command and related tests. Keep assertions intact.
3. **Refactor.** Simplify while green. Rerun after each change. Repeat for the next behavior, including relevant boundaries and errors.

For example, submit a whitespace-only email and expect a required-field error. Observe acceptance first, then handle whitespace and verify rejection while valid addresses still pass.

Report each behavior, command, observed failure and passing result, plus any gaps. Respect project coverage gates. If implementation predates the test, preserve existing work and disclose the missing red evidence.

Adapted from [Superpowers](../superpowers-LICENSE.txt).
