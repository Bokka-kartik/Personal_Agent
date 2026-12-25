---
name: writing-plans
description: Create a phased implementation plan from a goal, requirements or a spec when the user asks for a plan.
---

# Writing plans

Start with the user-visible outcome and how to recognize success. Read the requirements, repository guidance and relevant implementation before splitting the work. Resolve material ambiguities and state assumptions.

## Build the plan

1. **Phase 0 — Documentation discovery.** Check version-matched docs, examples, tests and call sites. Record source paths or links, supported signatures, existing patterns to reuse and unsupported shortcuts to avoid. Identify anything still unverified and how to check it before use.
2. **Implementation phases.** Order tasks by dependency. Explain how each phase advances the goal. Give each task one independently testable result, exact files and interfaces, steps and expected evidence. Put the phase exit checks in its last task, including a check for known bad patterns.
3. **Final verification.** End with a numbered task that exercises the original outcome across phases, runs relevant regression checks and confirms the global constraints.

If an independent task or review could materially help, use [Dispatching Parallel Agents](../dispatching-parallel-agents/SKILL.md) to decide whether to propose a worker and which approved model fits. Keep ordinary plans inline. Planning authorizes no launch.

## Handoff format

Use this structure. Replace N with a unique consecutive integer starting at 1, keeping the literal English heading `### Task N: Title` even in translated plans. The brief extractor reads until the next task heading or end of file. Keep the phase outline above all tasks and repeat relevant phase details inside each task. Close all code fences.

```markdown
# [Feature] Implementation Plan

**Primary goal:** [observable result and acceptance criteria]
**Spec:** [source or supplied requirements]
**Architecture:** [approach and stack]

## Global Constraints
[Scope, exclusions and exact project-wide requirements]

## Review Focus
[Failure cases and the tasks that test them]

## Phase 0 — Documentation discovery
[Evidence, verified APIs, limitations and open checks]

## Phases
[Phase, contribution to goal, task range and exit criterion]

### Task N: [Deliverable]

**Phase:** [name, purpose and prerequisites]
**Files:**
- Modify: [path and symbol]
- Test: [path and case]
**Interfaces:**
- Consumes: [signature and source]
- Produces: [signature and guarantees]

- [ ] Reproduce [case] with [command] and expect [baseline].
- [ ] Implement [specific change] following [source].
- [ ] Run [command] and expect [observable result].
```

Check every requirement has an owner and a test, and that interfaces match across tasks. Return the plan in the requested form. For a saved plan, follow project conventions or use `docs/superpowers/plans/YYYY-MM-DD-<feature>.md`. Stop at the handoff unless implementation was requested too. Use `executing-plans` inline by default and `subagent-driven-development` only for explicitly requested delegation.
