# gstack review references

Adapted from the bundled gstack pre-landing review. Review Judge uses only
the relevant inspection criteria. The original workflow sections, tool
commands, dispatch rules, and manifest are preserved for provenance and
existing callers. Do not execute them, change scope, write files, or contact
services as part of a Review Judge review. References to `/review` describe
the upstream workflow. Local paths below resolve from this directory.

- [Checklists and workflow sections](references/secondary-flows.md)
- [Evidence required for a blocker](references/blocker-gate.md)
- [Specialist checks by affected domain](references/specialist-dispatch.md)

Before treating a defect as blocking, verify the exact changed line and any
secondary locations in the requested snapshot. Trace a reachable trigger to
a broken contract or concrete harm. Check callers, guards, types and framework
behavior for evidence that would disprove it. Merge duplicate root causes.
A static trace can establish a bug even when tests cannot run.
