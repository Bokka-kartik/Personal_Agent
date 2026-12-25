---
name: writing-skills
description: Create or revise a reusable agent skill, or check which prompts select it in fresh sessions.
---

# Writing skills

1. Describe one ordinary request, the expected deliverable and a near miss. Compare existing descriptions, triggers, host metadata and callers. Extend the owner of the same job instead of adding a competing entry.
2. Try the prompts before editing. Record the choices offered and the file actually read. Capture a concrete failure or missing capability.
3. Use the project's canonical skills root. Create only `<lowercase-kebab-name>/SKILL.md` there. Match the folder in YAML `name`, and state the task and when to select it in `description`. Keep examples and templates in ordinary files. Avoid discovery mirrors.
4. Put scope, safety limits, steps, output and stop conditions up front. Keep instructions portable. Link supporting files, preserve licenses and check any affected callers.
5. Validate the entry and exercise its instructions. Repeat the prompts in fresh sessions, including a close alternative and a case where no skill applies. Report missing evidence. Leave installation and commits to explicit requests.

See [discovery](references/discovery.md) for wording and [authoring and pressure tests](references/authoring.md) for examples and the full checklist.
