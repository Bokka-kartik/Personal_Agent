# Versioned release

Prepare one versioned release from a feature branch: checks, version, changelog,
commits and a release pull request. Merging, tagging, publishing and deploying
are separate requests.

The repository's own instructions (for example `AGENTS.md`), release docs,
templates and hooks override these defaults. Where they require draft pull
requests or a maintainer's approval, those rules apply.

## 1. Preflight

- Confirm the base branch. Stop if you are on the base or default branch.
- Check for an existing pull request and for earlier release work on this branch.
  Resume it instead of bumping or publishing twice.
- Establish which uncommitted changes belong to the release. Preserve the rest.
  Stop if unrelated staged work or conflicting edits could enter the release.
- Check the exact outgoing commits and files for secrets, personal paths,
  generated artifacts and scope drift. Report sensitive matches without values.
- Verify the current base and its ancestry before testing. Fetch only when
  authorized. Integrate missing base changes only with permission for the
  integration and any merge commit. A version bump alone grants neither.
  Stop on an unavailable base, failed fetch or unresolved conflict.
- If the release adds a distributable (binary, package, image, app), check that
  users have a way to get it. Ask before adding a release pipeline. Never invent
  targets or credentials.

## 2. Check and review

Run the project's build and full test suite, plus any evaluation suite its rules
require. Review the whole diff with [Review Judge](../../review-judge/SKILL.md)
and compare it with the stated plan for missing or unplanned work. Fix only what
is in scope, then rerun. Stop on a failing or unrunnable required check and
report it. A waiver needs project permission and explicit user acceptance of
that specific risk. Never describe a waived, skipped or empty run as passing.

Trace changed paths to assertions at the affected entry points. For a regression,
observe the failing assertion before repair, compare with the base where possible
and repeat it after repair. Separate setup failures from reproduced defects.
Record the revision, command, exit status, failures, skips and coverage gaps.
Recheck the complete final diff after repairs. A required independent review
needs an eligible reviewer and evidence from that revision.

## 3. Version

- Find the project's version source and format. If there is none, skip the bump
  and the changelog heading. Never create a version file.
- If this branch already bumped it, keep that value. If version files disagree,
  stop and report.
- Choose the level from the diff: patch for fixes, minor for new capability,
  major for breaking changes. Ask before a minor or major bump.
- Check open pull requests and tags for the same number.
- Use the project's bump tool so manifests and lockfiles stay consistent.

## 4. Changelog

- Update only an existing changelog, in its existing format. Without one, put the
  release notes in the pull request body.
- List every commit on the branch and read the diff. Group by theme (Added,
  Changed, Fixed, Removed or the file's own headings).
- Lead with what a user can now do or what changed for them. Leave out internal
  tracker codes and contributor detail.
- Cross-check the entry against the commit list so no user-facing change is
  missing. Merges and fixes to work introduced on this branch need no entry.

## 5. Commit and freeze

Commit only with user authorization. Use [the commit skill](../../caveman-commit/SKILL.md) for coherent commits,
release metadata (version, changelog) last. Add no tag.

Rerun the required checks on the final content. Any later change to code, tests,
prompts or build inputs voids that evidence. Docs or release metadata edits need
their own checks rerun.

## 6. Push and open the release pull request

Do this only when the user has authorized publication. Preparing a release does
not by itself authorize it.

- Never force-push. A rejected push means the remote moved: fetch, integrate and
  return to step 2.
- Update an existing pull request rather than opening a second one.
- Follow the repository's template. State what was checked, what was not, and any
  risk the user accepted.
- Where drafts are required, create a draft, read the draft state back, and stop
  if it is not confirmed.
- Apply the [sidebar workflow](github-metadata.md).
- Do not mark it ready, request reviewers, approve, enable auto-merge or merge.

Report the version, commits, check results, gaps and the pull request URL.
