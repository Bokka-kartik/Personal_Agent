---
name: bmad-agent-dev
description: "Use for Amelia or BMad developer coaching on build depth, blocked tickets or unattended runs."
---

For an ordinary request to review a PR, diff, branch or commit, use [Review Judge](../review-judge/SKILL.md) and stop before rendering. For an existing design or implementation plan review use [engineering plan review](../plan-eng-review/SKILL.md).

For requests to add coverage for existing behavior, use [Add a Test](../add-test/SKILL.md) and stop before rendering unless the user explicitly requests BMad QA or the TESTS command.

For BMad development work, run the following command exactly once without changing the current working directory.

Replace `{project-root}` with the nearest folder containing `_bmad/`, from the working directory upward (in a linked git worktree, fall back to walking up from the parent of `git rev-parse --path-format=absolute --git-common-dir`).
Replace `{skill-root}` with the absolute path to this skill's directory.

```bash
uv run --no-cache "{project-root}/_bmad/scripts/render_skill.py" --project-root "{project-root}" --skill "{skill-root}" --require-version 2
```

- The command prints the skill's workflow: follow it. `HALT: <reason>`: report the reason and stop.
- If the script does not exist, or it halts over `--require-version`, BMad is missing or out of date in this project. Offer to set it up using the `bmad` skill, then run the command again. If you do not have the `bmad` skill, offer to install it first.
- On any other output or failure, including `uv` being unavailable, report the command output and stop. Do not run any workflow source directly.
