# Evidence check

Use the same complete unified Git diff from which you reviewed the code.
Use a read-only diff source and keep any temporary files outside the checkout.
For a local diff, use `git -c core.quotePath=false diff --default-prefix --no-color --no-ext-diff --no-textconv`
with the exact approved range, or `--cached` for staged changes. For a PR,
verify the base and head and use the exact PR patch. Do not substitute an
unrelated worktree patch or use a known truncated diff.

Resolve `<skill-root>` to the absolute directory containing the Review Judge
`SKILL.md` you loaded. Run the [bundled checker](../scripts/check_review_evidence.py)
with `python3 "<skill-root>/scripts/check_review_evidence.py" <diff-file> -`,
not a script in the project being reviewed. Pass a JSON array on standard input,
one object per finding:
`{"path":"checkout.py","line":14,"side":"new"}`. Use `new` for an added or
changed line and `old` for a removed line. Use the path on that side of a rename.

Fix an incorrect anchor by checking the actual diff. If you can't tie a
finding to a changed line, omit it from actionable findings or explain the
verification gap separately. If the checker cannot run, say so and cross-check
the citations manually. Passing this gate verifies only the cited locations,
not whether the finding itself is true, tests passed, or the review is complete.
