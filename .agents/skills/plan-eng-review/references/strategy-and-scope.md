# Strategy and scope pass

Ask whether this is the right plan at the right size, before how to build it.
Recommend only. Every scope change is the user's decision.

## Premise and leverage

- Name the real problem, the target outcome and the cost of doing nothing. Does
  the plan solve the pain or a proxy for it?
- Map each sub-problem to existing code or product. For a rebuild, say why
  extending the current path is worse.
- Compare three states: today, after this plan, and the 12-month ideal. Does the
  plan move toward the ideal or away from it?

## Alternatives

Compare the plan as written with the smallest scoped version. Add a larger
approach or rewrite only when evidence supports it. Give effort, risk, what each
reuses and what each gives up.

## Scope posture

Take the posture the user named. Otherwise recommend one with a reason tied to
the plan, and ask.

| Posture | When to recommend | What it does |
| --- | --- | --- |
| Expand | New product or system | Describe a much more valuable version for modest extra effort and offer each addition separately |
| Selective | New capability in an existing system | Harden current scope, then offer optional additions one by one |
| Hold | Fix, refactor or unclear case | Keep scope and trace failures, edge cases and tests |
| Reduce | Very wide change (over about 15 files) | Propose the minimum viable core and what to defer |

A named posture approves no particular change. Ask about each addition or cut:
add, defer or skip. Never shrink or grow scope silently. Record deferrals and
rejections with reasons under "not in scope".

## Stress questions

- Can any failure be silent? Name each error, its trigger, handler, user-visible
  result and test.
- Trace missing, empty and upstream-error inputs, not only the success path.
- What happens on double submit, navigation away, a slow link or stale state?
- How would an operator notice a problem? Is rollout and rollback planned?
- Which choice is hardest to reverse, and what will it cost in six months?
- What will the implementer be unsure about in the first hour, at integration and
  during testing? Surface those decisions now.
