# Ordered multi-lens review

For "autoplan", "full review" or a request for several plan reviews at once. Run
the applicable lenses in this session. Label them as inline. If the request
or project requires an independent reviewer or an external workflow, verify
availability and permission first. A local pass cannot satisfy that requirement.
Report any missing required phase as blocked and withhold a passing verdict.

## Order

1. [Strategy and scope](strategy-and-scope.md).
2. Design, only if the plan has a user interface: information hierarchy; loading,
   empty, error and partial states; the user journey; responsive behaviour;
   accessibility (keyboard, contrast, touch targets); specific versus generic
   choices.
3. Developer experience, only if developers are the users (API, CLI, SDK,
   library): steps and time to first success, guessable names, actionable errors,
   findable docs with runnable examples, safe upgrade path, escape hatches.
4. [Engineering](methods.md), always last, so it judges the plan with the earlier
   recommendations applied.

Say which lens was skipped and why. A skipped lens is not a passed one. Finish
each lens before starting the next and carry its recommendations forward.

## Sort decisions

- **Mechanical:** one clearly right answer. Recommend it and list it briefly.
- **Taste:** reasonable options differ. Recommend one and state the alternative.
- **Direction change:** it would alter what the user asked for or rejects a
  premise. Never assume acceptance. State what they said, what you recommend,
  why, what you might be missing and the cost if you are wrong.

When principles conflict, prefer complete coverage of the requirement, reuse over
duplication, explicit over clever and the smaller change at equal coverage. Raise
a restriction only when you can name the concrete harm.

## Final brief

One response: verdict per lens, blockers first, direction changes and taste calls
as numbered choices with a recommendation, deferred and out-of-scope items,
themes that recur across lenses, and an ordered task list with acceptance checks.
The plan stays unchanged until the user approves edits.
