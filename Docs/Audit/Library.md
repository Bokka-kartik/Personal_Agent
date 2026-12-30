# Library and documentation

## Audit coverage and document discovery
2026-12-30 · `skill-overlap-auditor`, `docs-governance`

The auditor reports missing records and the implementer writes them. The
[audit tests](../../Scripts/test_audit_log.py) cover historical mentions,
missing metadata and support-only edits. The orphan check covers both
`Docs` and `docs` in [public install tests](../../Scripts/test_public_install.py).
These checks cannot verify historical claims or judge the quality of a record.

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

[The installer changes in #5](https://github.com/Bokka-kartik/Personal_Agent/commit/4b72279c9a3d84634311909d93e01aa71ecc3181)
check for local edits and revalidate files before replacement. The
[installer tests](../../Scripts/test_sync_skills.py) cover late edits, hard
links, malformed manifests and shared notices. Explicit `-Force` can overwrite
local edits. The checks do not make the entire batch atomic.

The [validator tests](../../Scripts/test_check_skills.py) cover unrestricted
Bash declarations, including spaces and mixed lists. Narrow commands can
still be allowed. Written approval rules depend on the host for enforcement.

## Commit approval in local workflows
2026-12-30 · `using-git-worktrees`, `using-superpowers`, `dmux-workflows`, `bmod-method`

Worktree setup, sandbox guidance, pane orchestration and BMad migration
instructions now require user approval for commits. The migration excludes
pre-existing edits. These workflows were reviewed as text, without live runs.

## Documentation procedures replaced
Before git history · `living-docs-governance`, `architecture-decision-records`, `contract-first`, `loop-design-check` → `docs-governance`

Short local procedures stand in for four outside skills that are not included.

## Skill writing
Before git history · `new-skill` → `writing-skills`

What `new-skill` added is not recorded.

## Glossary method added
Before git history · `context-and-decisions`

Combines an Everything Claude Code skill with Matt Pocock's domain-modeling.
