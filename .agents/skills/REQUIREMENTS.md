# Runtime requirements

The installer copies files only. Resolve paths from the selected skill directory. Check the target project's instructions and permissions before executing tools. If a required tool, permission or integration is missing, stop that part and report what is needed. Never install software, invoke another agent or contact a service on the strength of a skill file alone.

| Workflow | What to check first |
| --- | --- |
| Local checks | Use Python 3.11+ with PyYAML 6.0.3 for the repository validator. Git and Bash support the helper tests. Node.js with the built-in test runner runs the Caveman tests. Use PowerShell for the installer. |
| Unix launchers | Keep Git execute bits and LF endings. Check `test -x` on the installed launcher. Use Bash for Bash scripts and POSIX sh for Impeccable. Invoke Python and JavaScript files through their interpreters. The gstack hook wrappers also need Bun and the matching upstream runtime. |
| BMad | Use a configured target project, Python 3.11+, PyYAML and Jinja2. Follow [setup](bmad/SKILL.md) for project configuration. Check the chosen workflow's provider and CLI requirements before starting. |
| ECC | The governance routes use [local methods](docs-governance/references/handoffs.md). Host compatibility linting specifically needs Node.js and a separate [ECC source checkout](https://github.com/affaan-m/ECC/tree/8dd2c326a81e62179c5afeb4b39ae60275b98cd8) with its dependencies. Other ECC roles and technology-specific suggestions in the MLE tables are optional external resources. Use project-native checks when available. |
| Caveman | Explore, Learn and Optimize depend on the applicable Caveman tools or their output. Live opportunity queries require an authenticated CLI and permission to access the service. Without supported observations, stop. |
| Impeccable | Supply a compatible engine via `IMPECCABLE_BIN` or an existing installation. The launcher may download a versioned binary on first use. Without download approval or an available engine, use the documented manual context fallback. |
| [UI/UX Pro Max](ui-ux-pro-max/SKILL.md) | Use Python 3.11+ with the standard library for local search and design tokens. File exports are optional. Opening a generated preview can request remote fonts. |
| Services and developer tools | Check the relevant project toolchain, provider access and account permissions before live search, media generation, model evaluation, browser testing or Git hosting operations. Never include account details in reports. |

## gstack

Autoplan, Office Hours, Plan CEO Review, QA and Ship use the [upstream gstack runtime](https://github.com/garrytan/gstack/tree/9380a2d0dd29cc24e96f8164be5e88f1a4bd7202) in `~/.claude/skills/gstack`. Check Bash, Bun, executable helpers, matching preambles and host hook support before enabling these workflows. Check each additional helper or section before its phase. QA needs a browser runtime for browser work. Ship needs a configured target repository, its test tools and an authorized hosting CLI for remote steps. A degraded preamble cannot replace a mandatory helper.

Autoplan needs the matching gstack review sections and hooks. UI work requires the external `plan-design-review` reviewer and developer tooling requires `plan-devex-review`. Stop a required phase if its reviewer is unavailable. For a standalone engineering assessment, use [Engineering plan review](plan-eng-review/SKILL.md). It does not complete an Autoplan phase. The [local evidence review](review-judge/SKILL.md) also works independently of the optional gstack runtime.
