# Skill audit log

How the skills came to be combined, one file per type of work. The
[skill index](../SkillIndex.md) lists what exists now.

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

- Use a new combination of heading and date across the log. On the next
  line write the date, a middle dot and each affected skill name in backticks.
- Record every changed skill folder, including body, metadata and support
  changes. For renames and consolidations include both old and new names.
  Describe the evidence and remaining limits in the following paragraph.
- The overlap check compares records with the Git baseline. Moving an old
  entry or editing its explanation does not count. Once the log exists,
  removing this README fails the check.
- **Before git history** means the date is unknown.
- **Likely** means it was worked out from names or matching files, and nothing
  states it.
