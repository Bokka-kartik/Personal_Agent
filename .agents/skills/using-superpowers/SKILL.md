---
name: using-superpowers
description: Use for questions about the installed skill catalogue, including which skills are available and how to choose or invoke one.
---

# Choosing skills

Use the user's intended outcome to match a skill description. Respect named skills and project routing rules. Read the matching entry point and only the supporting material needed for the task. A question or a straightforward change may need no specialized workflow.

| User intent | Skill |
| --- | --- |
| Explore possible directions | `brainstorming` |
| Write an implementation plan | `writing-plans` |
| Critique an existing engineering plan | `plan-eng-review` |
| Execute a plan inline | `executing-plans` |
| Explicitly delegate plan execution | `subagent-driven-development` |
| Investigate unexpected behavior | `investigate-first` |
| Verify completed work | `verify-and-stop` |

For questions about destructive command warnings or restricting and releasing an edit scope, check the [command and edit safeguards](../REQUIREMENTS.md#command-and-edit-safeguards) and the actual host policy.

These are independent choices. Explain the relevant match and how to invoke it in the user's environment. Use the optional tool mappings in `references/` only for platform-specific questions.
