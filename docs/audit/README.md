# Skill audit log

How the skills came to be combined, one file per type of work. The
[skill index](../skill-index.md) lists what exists now.

| File | Covers |
| --- | --- |
| [Git.md](Git.md) | Commits, branches, releases |
| [Review.md](Review.md) | Code and plan review |
| [Testing.md](Testing.md) | Testing, debugging, proof |
| [Planning.md](Planning.md) | Ideas, plans, delegation |
| [Research.md](Research.md) | Research and markets |
| [Build.md](Build.md) | Backend and design |
| [Output.md](Output.md) | How the agent writes |
| [BMad.md](BMad.md) | Combinations made by BMad's authors |
| [Library.md](Library.md) | Skill management, documentation, library-wide changes |

## Adding an entry

Put it in the file for its type of work, newest first:

```markdown
## Short heading
YYYY-MM-DD · `skill-name`

What was combined or changed, why, and anything lost or untested.
```

- Name every skill in backticks. The check fails if an added, removed or
  re-described skill is not named in an entry.
- **Before git history** means the date is unknown.
- **Likely** means it was worked out from names or matching files, and nothing
  states it.
