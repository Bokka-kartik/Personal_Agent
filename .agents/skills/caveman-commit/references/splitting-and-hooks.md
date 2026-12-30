# Splitting changes and obeying commit hooks

## Inventory before grouping

1. Read `git status` and both the staged and unstaged diffs, including new files.
2. Treat what is already staged as the user's choice. Ask before adding to it or
   unstaging it.
3. Leave out secrets, local settings, build output and unrelated scratch files.
   Name what you left out.
4. On a protected or default branch, ask which branch to use.

## Group into coherent commits

One commit answers one "why". Each commit must build and pass its relevant
checks on its own.

- Keep a behaviour change together with its tests, configuration, migration and
  the docs that describe it.
- Separate pure refactors, renames and formatting from behaviour changes.
- Separate unrelated fixes, dependency upgrades and standalone docs.
- Keep a test-only or docs-only change separate when it does not depend on new
  behaviour.
- Order by dependency: foundations first, then their callers, then cleanup.
- Keep a small, single-purpose change as one commit. Do not split by file type
  or directory just to raise the count.
- Split hunks within one file only when each result is complete and verified.

State the plan before acting: each commit's message and file list. When the
grouping is a real judgement call, ask.

For example, a rename needed by a bug fix becomes two commits: the refactor with
every caller updated, then the fix with its regression test.

## Find the rules that bind this repository

Check before writing any message:

| Source | Where to look |
| --- | --- |
| Active hooks directory | `git config --get core.hooksPath`, otherwise `git rev-parse --git-path hooks` |
| Husky | `.husky/`, `package.json` (`husky`, `prepare`) |
| Commit message linting | `commitlint.config.*`, `.commitlintrc*`, `package.json` (`commitlint`) |
| Other hook managers | `lefthook.yml`, `.pre-commit-config.yaml`, `lint-staged` settings |
| Written convention | `AGENTS.md`, `CONTRIBUTING.md`, `.gitmessage`, `git config --get commit.template` |
| Practice | `git log --format=%s -20` |

Read the hook scripts to learn the required types, scopes, ticket IDs, prefixes,
lengths and trailers. Enforced rules win over written ones, which win over
habit, which wins over the defaults in this skill. If a required ticket ID or
prefix cannot be established, ask.

## Commit, only when asked

A request to commit authorizes commits. It does not authorize push, amend,
rebase, tags or branch deletion. A request for a message authorizes none.

For each group in order:

1. Stage its exact paths. Avoid `git add -A` when anything must stay out.
2. Check `git diff --cached` against the plan.
3. Run the relevant checks on the content being committed, and say what could
   not be checked.
4. Commit with the message, from a file when it has a body.

Never use `--no-verify`, change `core.hooksPath`, disable a hook or edit a lint
rule to get a commit through. When a hook fails, read its output and fix the
message or the in-scope cause. A hook that rewrites files leaves changes to
review and stage again. If the fix is outside the request, stop and report.

Finish with the commit subjects and hashes, and anything left uncommitted.
