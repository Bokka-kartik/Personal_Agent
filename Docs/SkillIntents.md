# Choosing a skill

Match the requested output. Extra depth, a different voice or an additional checklist belongs in the same skill. Check the description, triggers, host metadata and internal callers together.

| Request | Entry | Boundary |
| --- | --- | --- |
| Review code changes | [review-judge](../.agents/skills/review-judge/SKILL.md) | Read-only findings. A whole-repository audit uses `ponytail-audit`. Applying feedback uses `receiving-code-review`. |
| Review an existing design or implementation plan | [plan-eng-review](../.agents/skills/plan-eng-review/SKILL.md) | Engineering, strategy and scope, and multi-lens passes share this entry. Prose and structure use `bmad-review`. |
| Find why software fails | [investigate-first](../.agents/skills/investigate-first/SKILL.md) | Agent run diagnosis uses `agent-introspection-debugging`. |
| Prove a fix works | [verify-and-stop](../.agents/skills/verify-and-stop/SKILL.md) | Report current evidence and gaps, including exploratory QA findings. Stop before changing code or tests. |
| Add coverage for working behavior | [add-test](../.agents/skills/add-test/SKILL.md) | Test-first implementation uses `test-driven-development`. Exploratory testing uses `verify-and-stop`. |
| Recommend a design system for a new interface | [ui-ux-pro-max](../.agents/skills/ui-ux-pro-max/SKILL.md) | Search the local catalogue for palette, typography and patterns. Use [Impeccable](../.agents/skills/impeccable/SKILL.md) for interface design or revision, [BMad UX Designer](../.agents/skills/bmad-agent-ux-designer/SKILL.md) for BMad deliverables and [Frontend Patterns](../.agents/skills/frontend-patterns/SKILL.md) for React or Next.js implementation. |
| Explore ideas | [brainstorming](../.agents/skills/brainstorming/SKILL.md) | Includes the product viability interview. A requested BMad session uses `bmad-forge-idea`. |
| Write an implementation plan | [writing-plans](../.agents/skills/writing-plans/SKILL.md) | Preparing requirements and service constraints uses `product-capability`. |
| Execute a plan | [executing-plans](../.agents/skills/executing-plans/SKILL.md) | Explicit delegation uses `subagent-driven-development`. |
| Commit changes, split them or draft a commit message | [caveman-commit](../.agents/skills/caveman-commit/SKILL.md) | Follow local commit hooks and naming conventions. Commit only when asked. Pushing and pull requests use `finishing-a-development-branch`. |
| Use terse replies | [caveman](../.agents/skills/caveman/SKILL.md) | Preserve exact technical content and full safety warnings. |
| Ship or release a version | [finishing-a-development-branch](../.agents/skills/finishing-a-development-branch/SKILL.md) | Version, changelog, checks and release PR. Publication, drafts and merging follow the repository rules. |
| Create or update a GitHub issue or PR | [finishing-a-development-branch](../.agents/skills/finishing-a-development-branch/SKILL.md) | Apply and verify sidebar metadata on authorized writes. Descriptions and reviews alone authorize no writes. |
| Audit skill additions, material changes or competing triggers | [skill-overlap-auditor](../.agents/skills/skill-overlap-auditor/SKILL.md) | Recommend what to retain, compose, extend or defer. Run alongside authoring. Changes require separate approval. |
| Create or revise a skill | [writing-skills](../.agents/skills/writing-skills/SKILL.md) | BMad module packaging uses `bmad-toolsmith`. |

## Routing examples

### Review Judge

**Request** — “Review this PR.”

**Intended route** — The user wants findings about changes introduced by this PR. [Review Judge](../.agents/skills/review-judge/SKILL.md) keeps the review read-only and checks each finding against changed lines in the PR’s exact base-to-head diff. Ask which PR if unclear.

**When to use another route** — “Review this design plan” calls for [Plan Engineering Review](../.agents/skills/plan-eng-review/SKILL.md) because the question is whether the proposed design is feasible and what could go wrong.

### Task-Fit Delegation

**Request** — “Plan a feature with an independent API-contract check.”

**Intended route** — The lead [writes the plan](../.agents/skills/writing-plans/SKILL.md). Planning alone does not authorize a launch. [Task-Fit Delegation](../.agents/skills/dispatching-parallel-agents/SKILL.md) can justify one read-only worker if permitted. Comparing client calls with a fixed schema can uncover compatibility breaks independently. The lead checks each reported mismatch against the schema.

**When to stay solo** — Keep simple, duplicate or dependent work with the lead, including checks that need a design decision first.

**Model choice** — Consider only models available on the exact approved account and authorized for the data and tools. Choose the smallest that fits the inputs and can reliably spot mismatches. If availability is unverified, launch nobody and explain why. Check locally if permitted or report the blocker. Never silently substitute another account or model.

## Runtime dependencies

BMad module manifests register workflow names and resolve their installed folders. Keep the three `bmod-*` metadata directories, the developer workflow's `bmad-code-review` ticket step and the BMad QA workflow. They depend on project-provided BMad tooling. The document standards in `bmad-facilitate` and `bmad-deep-recon` call `bmad-review` with explicit lenses. Keep these contracts when updating the imported modules.

Review Judge's deep review consults the inspection criteria under [its gstack references](../.agents/skills/review-judge/references/gstack/README.md). The imported workflow sections there are provenance only and do not authorize fixes during a read-only review.

### Retired integrations

For command warnings and edit boundaries, check [runtime safeguards](../.agents/skills/REQUIREMENTS.md#command-and-edit-safeguards). Guidance alone cannot enforce a tool restriction. An explicit request for an external gstack workflow still needs its compatible runtime, helpers, hooks and any required reviewers. Report missing phases as blocked.

For ECC-specific contributions, use [ECC contribution review](../.agents/skills/ecc-contribution-review/SKILL.md) and the target checkout’s current conventions and validation gates. The retired conventions snapshot described one upstream repository. General style questions use [Coding Standards](../.agents/skills/coding-standards/SKILL.md).

## Verifying discovery

Use a clean temporary install to check the current library. Sync preserves extra files, including retired entries from older installations. Compare paths in each host's discovery list with the repository before attributing a collision to it.

In separate fresh sessions try “review this PR”, “find why this fails”, “prove the fix works” and “review this design plan”. Record competing entries by root and the actual entry read, even if the agent needs more context to continue. Report unavailable observations as unverified. Format checks alone cannot establish selection.
