# Personal_Agent • Public edition

**Keep your agent workflows in one place. Reuse them across projects without copying project rules.**

This edition includes 106 skills for planning changes, reviewing code, verifying results and other development tasks. Describe the task and name the target project. Which skills load depends on your agent, its permissions and the project's own instructions.

The library provides guidance and supporting scripts. Your agent handles execution. Check the [runtime requirements](.agents/skills/REQUIREMENTS.md) before using workflows that need external tools or services.

**[Open interactive walkthrough](Docs/Architecture/Review.html)** · Trace a source review from the request to its evidence.
On GitHub, select **Download raw file** (the down arrow), open the saved HTML in your browser and press **Play**. From a checkout, open `Docs/Architecture/Review.html` directly. It runs offline.

## What you can ask for

| Request | What you get back |
| --- | --- |
| “Review this diff.” | Findings tied to changed lines, with no edits. |
| “Prove this fix works.” | The checks run, their results, and what remains unverified. |
| “Plan this feature.” | A scoped plan with acceptance checks. |
| “Would a second agent help?” | A reasoned decision to stay solo or delegate, with a reason and an eligible model choice when needed. |

## Example

Ask your agent to review a diff without editing files. A useful report identifies the changed line, explains how a user can encounter the problem and names any behavior the reviewer could not verify.

<a id="from-request-to-result"></a>

## How it works

For a pull request review, your agent finds the Review Judge skill, checks the target project's rules and pins the requested diff. The lead can trace the change alone or give an authorized worker an independent check. The lead verifies the evidence and reports any gaps.

```mermaid
sequenceDiagram
    actor You
    participant Agent
    participant Rules as AGENTS.md
    participant Library as Skill library
    participant Project as Target project
    You->>Agent: Describe the task
    Agent->>Rules: Read the rules
    Agent->>Library: Find the matching skill
    Library-->>Agent: SKILL.md, plus reference files if needed
    Agent->>Project: Read files and do the work
    opt Commit, push, merge or delete
        Agent->>You: Ask for approval
        You-->>Agent: Approve
    end
    Project-->>Agent: Results of checks
    Agent->>You: Report what was done and what was not checked
```

Changes to the library are logged in the [skill audit log](Docs/Audit/README.md).

[Architecture notes and sources](Docs/Architecture/README.md)

<details>
<summary>Static architecture diagram</summary>

<img src="Docs/Architecture/Overview.svg" width="580" alt="A lead agent reads the skill library and the target diff, checks any worker findings and tool results, then returns a read-only report.">
</details>

## Shared skills, local rules

Keep project rules in the project they govern. Maintain skills here in `.agents/skills/` and treat installed copies as generated files. A user-level installation can affect other projects where your agent discovers it.

## Get started

Review the skills and scripts before installing them. In PowerShell, preview the sync from the repository root, then install or refresh the library.

```powershell
.\sync-skills.ps1 -WhatIf
.\sync-skills.ps1
```

The default destination is `%USERPROFILE%\.agents\skills`. Use `-Target` to choose a different directory. Use `-Skill` to select skill entries and include shared license files, for example `-Skill review-judge,add-test`. Skills can link to sibling skills, so include those too.

The installer records what it wrote in `.sync-manifest` at the destination. If you changed a file there, it lists the file and copies nothing. Save your change, then rerun with `-Force` to overwrite. Unrelated files are kept. Sync reports previously tracked files and extra skill entries without deleting them.

[Project setup](Docs/ProjectSetup.md) · [Skill selection examples](Docs/SkillIntents.md) · [Repository rules](AGENTS.md)

## Licensing

[Third-party licenses and attribution](.agents/skills/THIRD_PARTY_NOTICES.md) travel with the installed library. Keep the notices with redistributed material. The original project files have no separate license grant in this edition.
