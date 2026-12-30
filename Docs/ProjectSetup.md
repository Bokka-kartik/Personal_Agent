# Project setup

Run the [installer](../sync-skills.ps1) to sync the library to the current user's `.agents/skills` directory. A custom `-Target` keeps the installation separate. The script copies skill folders, supporting scripts and [license notices](../.agents/skills/THIRD_PARTY_NOTICES.md). It refuses symbolic links, reparse points and hard-linked files. It preserves unrelated files. It skips excluded names and, in a git checkout, ignored files, and prints what it skipped. Use an empty destination for an exact installation. Keep passwords, keys and personal data outside the source directory. File name filters cannot detect sensitive content inside ordinary documents.

- The installer records each file it wrote in `.sync-manifest` in the target. A later run skips identical files and checks planned destinations again after confirmation. Avoid editing during sync. A failure during copying can leave a partial refresh.
- If a target file differs from the library and is not an unchanged earlier install, the run lists it and copies nothing. `-Force` overwrites these files. An install made before the manifest existed may need `-Force` once, so check the list first.
- Sync reports previously recorded files missing from the source and extra skill entries, including those from before the first manifest. It leaves them in place. Check for local work before retiring an old entry. An invalid or conflicting `.sync-manifest` stops the sync even with `-Force`.
- `-Skill name1,name2` copies the requested skills, top-level files and shared licenses and notices. Other folders can contain attribution files without an installed skill entry. Skills link to sibling skills, so include the ones they link to.
- `-WhatIf` creates nothing and lists the files that would be overwritten.

## Use the same skill library across clients

Check which directories your agent searches. If it uses a different location, pass that directory to `-Target`. Preview with `-WhatIf` first. Open a fresh session, inspect the discovered skills, then try a narrow task and verify which entry the agent actually read.

Some skills call separately installed tools, including BMad project tooling and browser integrations. Review their setup, external requests and permissions before use. The sync script only copies files.

## Review and branch workflow

1. Use [Review Judge](../.agents/skills/review-judge/SKILL.md) for code changes. Keep reviews read-only over the requested diff and validate findings against changed lines with [the evidence check](../.agents/skills/review-judge/references/evidence-check.md). See the [intent catalogue](SkillIntents.md) for plan review, diagnosis, proof and other boundaries.
2. Follow your project's branch naming conventions. Use [Caveman Commit](../.agents/skills/caveman-commit/SKILL.md) to split changes, write messages that satisfy the project's hooks and commit when asked.

## Parallel agent worktrees

This is agent guidance. Enforcement depends on the host. It applies in another project only when its coordinator loads the guidance. Installing the skill alone does not activate it.

Before launching a worker, apply [Dispatching Parallel Agents](../.agents/skills/dispatching-parallel-agents/SKILL.md), even for sequential handoffs. Define the outcome and proof, reuse completed or overlapping work, and launch nobody for a duplicate. Weigh benefit separately from implementation risk. Identify possible failures and safe checks before deciding whether help would add value.

Default to the main session alone. Keep straightforward or dependent work there. Before dispatch, tell the user the planned session count and each worker's distinct task, expected result and check. The ordinary budget is the main session plus at most one worker **over the entire task**. A finished worker still counts. Get explicit user approval for the number and purpose of any extra sessions before launching them.

1. **Scope the work.** Run only independent tasks in parallel. Follow [Using Git Worktrees](../.agents/skills/using-git-worktrees/SKILL.md). Verify the target repository and starting commit, then record each worker's branch, worktree path, and scope. Use the host’s worktree controls when it manages the checkout.
2. **Integrate on one branch.** Based on benefit, risk and evidence, mark each proposal keep, hold or drop. Deduplicate before integrating only the kept changes on one feature branch in the target repository. Review the combined diff and run the project's checks. On failure, rerun the smallest affected check first. Widen the rerun only if required or after explaining what that check misses. Stay within the approved session budget.

   Follow [Finishing a Development Branch](../.agents/skills/finishing-a-development-branch/SKILL.md) to prepare one integration PR when authorized. Keep all worker worktrees while the PR is open or any contribution remains unaccounted for. Merging into the default branch requires explicit approval.
3. **Verify what landed.** Confirm that the integration PR merged into the intended branch. Compare each worker's changes with the resulting diff on that branch. A squash merge can change commit IDs, so commit ancestry alone cannot establish what landed.

   Before marking merged work complete, prepare a cleanup receipt listing exact stale branch names and worktree paths/HEADs; merged-PR evidence (including tree/diff evidence for squash merges); staged, unstaged, untracked, and ignored state; locks; active, unsettled, or pinned sessions; open PRs; and estimated space. Keep dirty, ignored/untracked, locked, session- or PR-backed, or unique/unproven work. Obtain explicit approval separately for local worktree/branch deletion and remote branch deletion. Never delete automatically, force-remove, or prune.
4. **Check before removal.** After verifying the merge, remove only worktrees created for this task and only with permission from both the host and the user. Leave pre-existing worktrees alone.
   - Confirm there are no active sessions, locks, or open PRs that depend on the worktree or branch.
   - Check for unmerged work, staged or unstaged changes, untracked files, and ignored files that may exist only there. If any check fails or is uncertain, keep the worktree and explain why.
   - Use the host's normal removal controls or run `git worktree remove` from outside the worktree. Never force removal or delete a worktree with a filesystem command. Deleting remote branches requires separate authorization.
5. **Report the outcome.** Name the integration branch, list tests and results, and say which worktrees you removed or retained and why.

## Skill checks in pull requests

Keep reusable instructions in `.agents/skills/<name>/SKILL.md`. Use lowercase kebab-case for the folder and `name`, a nonempty YAML `description` that explains when to use the skill, and a nonempty instruction body of 200 lines or fewer in total. Keep templates and examples under other filenames because hosts can discover nested entries. Put scope and restrictions near the start of a skill. Keep project-specific restrictions in that project's `AGENTS.md`.

The **Skill checks** workflow validates every skill entry with `Scripts/check_skills.py`, runs the `Scripts/test_*.py` unit tests (for the skill validator, catalogue and review evidence checker), and previews (`-WhatIf`) and smoke-tests the PowerShell installer in a temporary directory. The smoke test verifies installed folder counts and `SKILL.md` hashes, confirms `review-judge/scripts/check_review_evidence.py` syncs with a matching hash and runs `--help`, and checks that re-running `sync-skills.ps1` preserves unrelated local files. The workflow also runs the installed documentation audit. Its orphan check covers both `docs/` and `Docs/`. It does not judge writing quality. A restriction written in a skill guides the agent; it does not make a file read-only. Enforce hard no-edit rules with filesystem permissions or a separate changed-path check for an explicitly defined scope.

To run the format check locally, use Python 3.11 or newer with `PyYAML==6.0.3` installed, then run `python Scripts/check_skills.py` from the repository root.

### Screening changes

Run `python Scripts/check_skills.py --overlap-base origin/main` from the
repository root with a verified baseline. Use the common ancestor for a
diverged branch. The comparison includes committed, staged, unstaged and
non-ignored untracked skill files. Any change inside a skill folder flags
its owner, including support-only changes. Check changes to external
callers and the intent guide separately. The plain command checks format only.

The same comparison requires a [new dated audit entry](Audit/README.md)
for each changed skill folder, including support-only edits and both names
of a renamed skill. The check verifies record identity and named skills.
Reviewers still verify evidence, intent and any lost capabilities.

The workflow compares the PR merge checkout to its base commit, pushes to
main to their previous tip, and manual runs to the supplied revision
(default `HEAD^`, the last commit's parent). An unavailable revision fails
the requested screen. Read the candidate blocks in the validation log.
Text similarities and optional trigger, output and method labels suggest
comparisons. They can miss synonyms or flag unrelated work.

Follow the [Skill Overlap Auditor](../.agents/skills/skill-overlap-auditor/SKILL.md)
for the semantic decision on every addition and material edit. CI runs
only the offline screen. A passing check leaves semantic review pending.
Installing the library copies the auditor instructions. The Git comparison
is a repository check and requires this checkout.
