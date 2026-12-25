<!-- Modified from Caveman for the Personal Agent skill library. -->
# skills/caveman-learn — the Caveman Learn editing skill (Apache-2.0, public)

The consent-gated half of `caveman learn`. The analyzer (the Go proxy) **measures**
where an agent's tokens go and writes a ranked plan; this skill is what an agent
loads to **act** on that plan — proposing each fix and applying it only with the
user's per-edit yes. It is the loop-closer the learn spec §10
describes, plus the new `cavemem_offload` move.

## Layout
- `SKILL.md` — the canonical skill body (frontmatter `name: caveman-learn` + a
  trigger-phrase `description`; body = the read-plan → per-class consent loop). This
  file is the source of truth.
- `tests/skill-file.test.mjs` — asserts the canonical file is well-formed and honest
  (frontmatter present; the net-token-negative gate, the never-make-the-agent-dumber
  guard, consent-per-edit, and reversibility are all stated; no imperative for
  behavioral findings; no placeholders).

## Installation

Use the public edition's installer. Its copy of this directory includes the
tests. The [upstream CLI](https://github.com/JuliusBrussee/caveman/tree/c5fea1e0b4f1a619f1c92f0ca5faa78d746bff97)
maintains its own embedded copy and drift tests separately.

## Boundary (binding)
The skill — using the agent's own file tools — is the ONLY thing that edits a user's
config. `caveman learn apply` stays read-only (it materializes candidates), and
`caveman mem *` are mechanical store ops. The offload move enforces a net-token-negative
gate and the never-make-the-agent-dumber guard before any trim.

See [Caveman Explore](../caveman-explore/SKILL.md) for a related workflow.
