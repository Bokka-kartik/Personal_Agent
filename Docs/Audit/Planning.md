# Planning and delegation

## Session limits across handoffs
2026-12-30 · `dispatching-parallel-agents`, `bmad-agent-dev`, `bmad-build`, `bmad-build-auto`, `bmad-code-review`

[PR #5](https://github.com/Bokka-kartik/Personal_Agent/pull/5) made the lead
reserve sessions before dispatch and pass only the child's share. Mandatory
independent review blocks when unavailable. A worker can relay the user's
commit approval for the run. It cannot grant approval. The
[handoff tests](../../Scripts/test_delegation.py) check the prompts and
budget logic. Actual host routing remains unverified.

## Apply the delegation limit to imported workflows
2026-12-30 · `bmad-advanced-elicitation`, `bmad-brainstorming`, `bmad-deep-recon`, `bmad-facilitate`, `bmad-party-mode`, `bmad-review`, `bmad-toolsmith`, `diagnosing-superpowers`, `review-judge`

[The original guardrail change](https://github.com/Bokka-kartik/Personal_Agent/commit/a82657abc7914fe7d0ffd1bd0bc86c7c6d2420d6)
bounded parallel work in these instructions and supporting methods.
An inline pass cannot supply independent evidence. Host selection was not
tested.

## Product interview joined brainstorming
2026-12-30 · `office-hours` → `brainstorming` (caller `bmad-forge-idea`)

Testing a product idea is a way of exploring it. Mockups, founder profiles and
design documents were dropped. The description changed. The BMad caller
routes general viability questions to `brainstorming` before BMad setup.

## Plan writing skills joined
Before git history · `make-plan` → `writing-plans`

Likely: it gave the documentation-discovery first phase.

## Plan execution
Before git history · `do` → `executing-plans`

What `do` added is not recorded.

## Delegation skills joined
Before git history · `task-fit-delegation` → `dispatching-parallel-agents`

Likely: it gave the session budget and model choice.
