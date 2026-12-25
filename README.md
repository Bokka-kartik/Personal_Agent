# Personal_Agent • Public edition

**Keep your agent workflows in one place. Reuse them across projects without copying project rules.**

This edition includes 118 skills for planning changes, reviewing code, verifying results and other development tasks. Describe the task and name the target project. Which skills load depends on your agent, its permissions and the project's own instructions.

The library provides guidance and supporting scripts. Your agent handles execution. Check the [runtime requirements](.agents/skills/REQUIREMENTS.md) before using workflows that need external tools or services.

## What you can ask for

| Request | What you get back |
| --- | --- |
| “Review this diff.” | Findings tied to changed lines, with no edits. |
| “Prove this fix works.” | The checks run, their results, and what remains unverified. |
| “Plan this feature.” | A scoped plan with acceptance checks. |
| “Would a second agent help?” | A reasoned decision to stay solo or delegate, with a reason and an eligible model choice when needed. |

## Example

Ask your agent to review a diff without editing files. A useful report identifies the changed line, explains how a user can encounter the problem and names any behavior the reviewer could not verify.

## From request to result

```mermaid
sequenceDiagram
    actor User
    participant Agent as Coding agent
    participant Skills as Personal_Agent
    participant Repo as Target repository
    participant Worker as Optional worker
    User->>Agent: Describe the task and target
    Agent->>Skills: Load the relevant workflow
    Agent->>Repo: Check project rules, checkout, and scope
    alt An authorised worker adds value
        Agent->>Worker: Delegate bounded work using the chosen model
        Worker-->>Agent: Return findings or changes
        Agent->>Repo: Verify the worker result
    else The lead can do the work directly
        Agent->>Repo: Work within the approved scope
    end
    Agent-->>User: Return the result, evidence, and remaining gaps
```

## Shared skills, local rules

Keep project rules in the project they govern. Maintain skills here in `.agents/skills/` and treat installed copies as generated files. A user-level installation can affect other projects where your agent discovers it.

## Get started

Review the skills and scripts before installing them. In PowerShell, preview the sync from the repository root, then install or refresh the library.

```powershell
.\sync-skills.ps1 -WhatIf
.\sync-skills.ps1
```

The default destination is `%USERPROFILE%\.agents\skills`. Use `-Target` to choose a different directory. Sync updates matching files and preserves unrelated files at the destination.

[Project setup](docs/project-setup.md) · [Skill selection examples](docs/skill-intents.md) · [Repository rules](AGENTS.md)

## Licensing

[Third-party licenses and attribution](.agents/skills/THIRD_PARTY_NOTICES.md) travel with the installed library. Keep the notices with redistributed material. The original project files have no separate license grant in this edition.
