---
name: caveman-commit
description: >
  Commit work: split changes into coherent commits, write messages that satisfy project hooks and
  conventions, and commit when asked. Use for "commit these changes", "split into commits",
  "commit message", /commit or /caveman-commit.
---
<!-- Modified from Caveman for the Personal Agent skill library. -->

Pick the job from the request:

| Request | Do |
| --- | --- |
| A commit message | Inspect the requested diff (staged by default) and recent subjects. Ask if the diff is missing. Output the message only. |
| How to divide changes | Propose the commits, each with its message and files. Change nothing. |
| Commit the changes | Group, check hooks, then commit. |

Read [splitting and hooks](references/splitting-and-hooks.md) before proposing a split, when the diff holds more than one concern, and before running any commit.

Follow the project's format and hooks first. If a hook requires a committer prefix, use `git config --get user.username`, falling back to `git config --get user.name`. If neither is set, ask. Never invent an identity or bypass a hook. Otherwise use the format below.

## Rules

**Subject line:**
- `<type>(<scope>): <imperative summary>` — `<scope>` optional
- Types: `feat`, `fix`, `refactor`, `perf`, `docs`, `test`, `chore`, `build`, `ci`, `style`, `revert`
- Imperative mood: "add", "fix", "remove" — not "added", "adds", "adding"
- ≤50 chars when possible, hard cap 72
- No trailing period
- Match project convention for capitalization after the colon

**Body (only if needed):**
- Skip entirely when subject is self-explanatory
- Add body only for: non-obvious *why*, breaking changes, migration notes, linked issues
- Wrap at 72 chars
- Bullets `-` not `*`
- Reference issues/PRs at end: `Closes #42`, `Refs #17`

**What NEVER goes in:**
- "This commit does X", "I", "we", "now", "currently" — the diff says what
- "As requested by..." — use Co-authored-by trailer
- "Generated with ..." or any AI attribution — unless the user's or project's rule requires an attribution trailer, then add it as a trailer
- Emoji (unless project convention requires)
- Restating the file name when scope already says it

## Examples

Diff: new endpoint for user profile with body explaining the why
- ❌ "feat: add a new endpoint to get user profile information from the database"
- ✅
  ```
  feat(api): add GET /users/:id/profile

  Mobile client needs profile data without the full user payload
  to reduce LTE bandwidth on cold-launch screens.

  Closes #128
  ```

Diff: breaking API change
- ✅
  ```
  feat(api)!: rename /v1/orders to /v1/checkout

  BREAKING CHANGE: clients on /v1/orders must migrate to /v1/checkout
  before 2026-06-01. Old route returns 410 after that date.
  ```

## Auto-Clarity

Always include body for: breaking changes, security fixes, data migrations, anything reverting a prior commit. Never compress these into subject-only — future debuggers need the context.

## Boundaries

Stages and commits only when the user asked to commit. Never pushes, amends, rebases, tags or bypasses hooks without a specific request, and never bypasses hooks at all. Opening a pull request belongs to [Finishing a Development Branch](../finishing-a-development-branch/SKILL.md). For message-only requests, output the message as a code block ready to paste. "stop caveman-commit" or "normal mode": revert to verbose commit style.
