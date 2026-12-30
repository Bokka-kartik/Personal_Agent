# Runtime requirements

The installer copies files only. Resolve paths from the selected skill directory. Check the target project's instructions and permissions before executing tools. If a required tool, permission or integration is missing, stop that part and report what is needed. Never install software, invoke another agent or contact a service on the strength of a skill file alone.

| Workflow | What to check first |
| --- | --- |
| Local checks | Use Python 3.11+ with PyYAML 6.0.3 for the repository validator. Git and Bash support the helper tests. Node.js with the built-in test runner runs the Caveman tests. Use PowerShell for the installer. |
| Unix launchers | Keep Git execute bits and LF endings. Check `test -x` on the installed launcher. Use Bash for Bash scripts and POSIX sh for Impeccable. Invoke Python and JavaScript files through their interpreters. |
| BMad | Use a configured target project, Python 3.11+, PyYAML and Jinja2. Rendered workflows also need `uv` and the project’s compatible `_bmad/scripts/render_skill.py`. Follow [setup](bmad/SKILL.md) for project configuration. Check the chosen workflow's provider and CLI requirements before starting. |
| ECC | The governance routes use [local methods](docs-governance/references/handoffs.md). Host compatibility linting specifically needs Node.js and a separate [ECC source checkout](https://github.com/affaan-m/ECC/tree/8dd2c326a81e62179c5afeb4b39ae60275b98cd8) with its dependencies. Other ECC roles and technology-specific suggestions in the MLE tables are optional external resources. Use project-native checks when available. |
| Caveman | Explore, Learn and Optimize depend on the applicable Caveman tools or their output. Live opportunity queries require an authenticated CLI and permission to access the service. Without supported observations, stop. |
| Graphify | Use an existing Python environment with `graphifyy` and the tools for the requested export. External processing requires permission for the service and inputs. |
| Impeccable | Supply a compatible engine via `IMPECCABLE_BIN` or an existing installation. The launcher may download a versioned binary on first use. Without download approval or an available engine, use the documented manual context fallback. |
| [UI/UX Pro Max](ui-ux-pro-max/SKILL.md) | Use Python 3.11+ with the standard library for local search and design tokens. File exports are optional. Opening a generated preview can request remote fonts. |
| Services and developer tools | Check the relevant project toolchain, provider access and account permissions before live search, media generation, model evaluation, browser testing or Git hosting operations. Never include account details in reports. |

## Command and edit safeguards

The old gstack `careful`, `freeze` and `unfreeze` integrations used host hooks
and shared state. Sync registers no hooks and clears no existing restrictions.

- Before a destructive operation, inspect the complete command, including
  chained commands, aliases and nested shells. Name the affected paths,
  refs or resources and wait for approval. Stop on an unresolved target.
  Refuse recursive removal of a filesystem root, home or system directory,
  disk wipes and forced updates to the default branch.
- When edits are restricted, resolve the physical root and destination,
  including linked parents and the nearest existing ancestor of a new file.
  Check path components so a sibling with the same prefix stays outside.
  Apply the same scope to shell writes and notebooks. Stop on uncertainty.
- For enforced protection, verify a host policy or a compatible external
  [gstack runtime](https://github.com/garrytan/gstack/tree/9380a2d0dd29cc24e96f8164be5e88f1a4bd7202).
  Its checks require Bash, a JSON parser, shared state and lock helpers, and
  host support for the relevant pre-tool hooks. Confirm the active policy
  using synthetic inputs without executing destructive commands. Verify a
  dangerous command prompts or is denied, an inside edit is allowed and an
  outside edit is denied. Report unverified or uncovered tools. If enforcement
  is required and unavailable, stop before the affected action.
- Set or clear a persistent boundary only on explicit request using the
  runtime’s `freeze/bin/freeze-state.sh` with `set` and the approved path or
  `clear`. Verify the resulting scope. Leave busy or unexpected state and locks
  intact. Clearing one boundary grants no permission beyond the user’s scope.
