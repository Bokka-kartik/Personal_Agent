<!-- Modified from Caveman for the Personal Agent skill library. -->
# caveman-commit

Coherent commits with terse Conventional Commit messages. Why over what.

## What it does

Follows local hooks and defaults to Conventional Commits. Subject ≤50 chars, hard cap 72. Imperative mood. Body only when the *why* is non-obvious or there are breaking changes. No AI attribution, no "this commit does X", no emoji unless the project uses them. Body always required for breaking changes, security fixes, data migrations, and reverts — future debuggers need the context.

Splits mixed changes into commits that each work on their own, and obeys commit hooks. Commits only when you ask. Never pushes or bypasses hooks. See [splitting and hooks](references/splitting-and-hooks.md).

## How to invoke

```
/caveman-commit
```

Also triggers on phrases like "commit these changes", "split into commits", "commit message".

## Example output

Diff: new endpoint for user profile.

```
feat(api): add GET /users/:id/profile

Mobile client needs profile data without the full user payload
to reduce LTE bandwidth on cold-launch screens.

Closes #128
```

Diff: breaking API rename.

```
feat(api)!: rename /v1/orders to /v1/checkout

BREAKING CHANGE: clients on /v1/orders must migrate to /v1/checkout
before 2026-06-01. Old route returns 410 after that date.
```

## See also

- [`SKILL.md`](./SKILL.md) — full LLM-facing instructions
- [Caveman](../caveman/README.md) — reply style
