---
name: bmad-code-review
description: Internal BMad ticket workflow only. Use for an explicit BMad handoff to triage and record findings against a ticket or its implementation plan, with authorized follow-up actions.
---

Before rendering, require an explicit BMad ticket workflow with permission
to record findings. For ordinary or read-only code review, use
[Review Judge](../review-judge/SKILL.md) and stop here. If a read-only
request specifically requires this workflow, explain that even `no-code`
can write plan, prompt and deferred-work files. Do not start it.
A diff or PR can supply evidence for a ticket but cannot activate this workflow.

Run the following command exactly once without changing the current working directory.

Replace `{project-root}` with the nearest folder containing `_bmad/`, from the working directory upward (in a linked git worktree, fall back to walking up from the parent of `git rev-parse --path-format=absolute --git-common-dir`).
Replace `{skill-root}` with the absolute path to this skill's directory.

If the invocation asks for a `quick` or `thorough` review, append `--set workflow.review=<value>` to the command.
If code changes are not authorized or the invocation asks for `no-code`, append `--set workflow.fixes=handoff` to the command.

If the invocation is clearly non-interactive -- it says not to ask questions, or a bot, a CI job or another workflow is running the review -- append `--set workflow.interactive=false`. When in doubt, don't.

```bash
uv run --no-cache "{project-root}/_bmad/scripts/render_skill.py" --project-root "{project-root}" --skill "{skill-root}" --require-version 2
```

- The command prints the skill's workflow: follow it. `HALT: <reason>`: report the reason and stop.
- If the script does not exist, or it halts over `--require-version`, BMad is missing or out of date in this project. Offer to set it up using the `bmad` skill, then run the command again. If you do not have the `bmad` skill, offer to install it first.
- On any other output or failure, including `uv` being unavailable, report the command output and stop. Do not run any workflow source directly.
