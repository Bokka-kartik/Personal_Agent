# From request to result

[Open the sequence](Review.html) · [View the architecture](Overview.svg)

Select a component to inspect its role and source. **Play** follows each transfer and **Pause** holds its position. With reduced motion enabled, follow the highlighted arrow and the sender and recipient named beneath it.

Open `Review.html` locally in a browser. On GitHub, use **Download raw file** first. The HTML contains the full simulation. It reads no repository, starts no agents and makes no network requests. Select a numbered step or use Tab and Enter or Space. **Step** advances once, **Reset** returns to the start of the selected path and **Play** becomes **Pause** during playback.

## Where the work happens

The public library supplies instructions and scripts. A host discovers skills, interprets the request and controls access to tools, files and workers. The target is the project the user named. In this example the library itself is also the subject of the review.

The source snapshot is [`32a85c6ab012c5448ce9c30d695d2260e2ff72d0`](https://github.com/Bokka-kartik/Personal_Agent/tree/32a85c6ab012c5448ce9c30d695d2260e2ff72d0). The table links follow your checkout. The worked example links to its historical revision.

| Boundary | What to inspect |
| --- | --- |
| Discovery | [`sync-skills.ps1`](../../sync-skills.ps1) copies the contents of `.agents/skills/` to a chosen directory. Hosts may also discover the project copy directly. [`Docs/SkillIntents.md`](../SkillIntents.md) explains how to choose a workflow. |
| Review scope | [`AGENTS.md`](../../AGENTS.md) sets this project's rules. [`.agents/skills/review-judge/SKILL.md`](../../.agents/skills/review-judge/SKILL.md) calls for an exact diff, read-only inspection and findings tied to changed lines. |
| Delegation | [`.agents/skills/dispatching-parallel-agents/SKILL.md`](../../.agents/skills/dispatching-parallel-agents/SKILL.md) covers existing work, independent value, risk, permissions and session limits. The lead verifies the selected worker and checks its result. |
| Tools | [`.agents/skills/REQUIREMENTS.md`](../../.agents/skills/REQUIREMENTS.md) lists external prerequisites. [`check_review_evidence.py`](../../.agents/skills/review-judge/scripts/check_review_evidence.py) checks a path, line number and side against a unified diff. The lead still has to establish the actual behavior. |
| Missing checker | [`.agents/skills/review-judge/references/evidence-check.md`](../../.agents/skills/review-judge/references/evidence-check.md) allows a manual check against that same patch with the limitation disclosed. A missing or incomplete patch would leave the review blocked. |

## Can an unknown revision pass the overlap check?

The simulation uses the [change that added `--overlap-base`](https://github.com/Bokka-kartik/Personal_Agent/compare/573287b0a0d7f3baab0c847617bb5843fcf67c86...3c0dc6240feb16edc571f52713b67b532f72e165). It illustrates one review question. The conversations, delegation and tool availability are examples.

1. **Solo.** Follow [`scripts/check_skills.py`](https://github.com/Bokka-kartik/Personal_Agent/blob/3c0dc6240feb16edc571f52713b67b532f72e165/scripts/check_skills.py#L101-L106) into [`scripts/skill_overlap.py`](https://github.com/Bokka-kartik/Personal_Agent/blob/3c0dc6240feb16edc571f52713b67b532f72e165/scripts/skill_overlap.py#L44-L55). If Git cannot resolve the revision, the helper raises `ValueError`. The caller reports that the screen is unavailable and exits with status 1.
2. **Delegated.** While the lead traces the code, a permitted worker checks [`scripts/test_skill_overlap.py`](https://github.com/Bokka-kartik/Personal_Agent/blob/3c0dc6240feb16edc571f52713b67b532f72e165/scripts/test_skill_overlap.py#L181-L185) for independent coverage. The lead verifies that `test_unavailable_and_invalid_are_not_success` expects status 1 for `missing-revision` and rejects a misleading “No changed skills” result.
3. **Tool unavailable.** Locate the added `return 1` at `scripts/check_skills.py:106` on the new side manually. Report that the automated line check did not run. Reading the test and running it are separate claims.

To maintain the example, edit the labeled groups in `Overview.svg` and the scenario steps in `Review.html` directly. Recheck the linked files and line numbers when changing the source snapshot.
