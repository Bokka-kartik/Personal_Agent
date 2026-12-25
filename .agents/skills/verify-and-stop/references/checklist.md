# Broader verification checklist

Adapted from the Everything Claude Code verification loop (MIT).

Select only checks relevant to the request and project policy. Use the project's existing commands in check mode. Avoid auto-fix, snapshot updates, installs and pipelines that hide failures.

| Claim | What to check |
| --- | --- |
| Build | Run the configured build for the requested target and confirm the expected output. |
| Types and lint | Run each configured check separately. Record diagnostics and any exclusions. |
| Tests | Check discovery, pass, fail, skip and retry counts. Compare measured coverage against the project's thresholds when required. |
| Security | Use authorized checks with redacted output. Never collect credentials or expose sensitive values in reports. |
| Scope | Compare the actual change set to the requested base and acceptance criteria. Account for staged, unstaged and new files in a worktree. |

## Target acceptance

Local checks, review, merge and release alone cannot establish deployed behavior. Do not access production or make external changes without authorization.

For each requested environment record the target, installed version if known, check and evidence. Mark an executed check verified or failed. If unperformed, name the missing access or prerequisite and next permitted check. For local-only work, target acceptance is inapplicable.

For example, a successful local build with no staging access leaves the staging smoke test unperformed.
