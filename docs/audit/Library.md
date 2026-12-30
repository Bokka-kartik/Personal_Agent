# Library and documentation

## 200-line limit
2026-12-30 · `agent-sort`, `coding-standards`, `eval-harness`, `fal-ai-media`, `finishing-a-development-branch`, `frontend-patterns`, `graphify`, `mle-workflow`, `receiving-code-review`, `security-review`, `ui-canvas`, `video-editing`, `x-api`

Detail moved into reference files, and the check now rejects longer skills. None
of the trimmed skills was run.

## Skills removed with no replacement
2026-12-30 · `careful`, `freeze`, `unfreeze`, `ecc-conventions`

The first three needed gstack; two lines in the project rules replace them, and
nothing enforces those. The last described another project.

## Install and approval guardrails
2026-12-30 · installer, validator, imported skills

The installer no longer overwrites local edits silently. Skills ask before
commits, merges and deletions, and no longer pre-approve any shell command.

## Documentation procedures replaced
Before git history · `living-docs-governance`, `architecture-decision-records`, `contract-first`, `loop-design-check` → `docs-governance`

Short local procedures stand in for four outside skills that are not included.

## Skill writing
Before git history · `new-skill` → `writing-skills`

What `new-skill` added is not recorded.

## Glossary method added
Before git history · `context-and-decisions`

Combines an Everything Claude Code skill with Matt Pocock's domain-modeling.
