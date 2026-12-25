---
name: requesting-code-review
description: Commission a separate reviewer only when the user or an authorized workflow explicitly requests reviewer dispatch or a reviewer brief.
---

# Requesting code review

For a request to perform the review yourself, use
[Review Judge](../review-judge/SKILL.md). Do not dispatch by default.

1. Confirm the requested scope, requirements, and exact base and head or
   snapshot. Ask if ambiguous. Never infer a range from the last commit.
2. Fill in the [reviewer brief](code-reviewer.md) with the description,
   requirements and exact revisions. For an uncommitted snapshot, replace
   the range commands with the precise diff source and ensure the reviewer
   sees that snapshot. Share only the context needed for the assignment.
3. If asked for a brief, return it. If authorized to dispatch, apply
   [Dispatching Parallel Agents](../dispatching-parallel-agents/SKILL.md)
   and the project's delegation rules before giving the brief to the reviewer.
   If dispatch is unavailable, report that and return the brief.
4. Relay findings and limitations. Resolve disputed claims against evidence.
   Commissioning a review gives no permission to apply fixes or merge.
