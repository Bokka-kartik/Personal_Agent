# Fresh-reader review

Adapted from the method in Google's
[elephant-goldfish-model](https://github.com/google/elephant-goldfish-model)
(Apache-2.0), rewritten in our own words. The writer of a design holds context
that the document may not. A reader without that context shows what is missing.

## Who reads

The reader must not have seen the conversation that produced the design.

- If you wrote or helped write it, give it to one fresh session, within the
  session budget and [delegation checks](../../dispatching-parallel-agents/SKILL.md). Say so before launching. Pass only the document, the files it
  references and these instructions. No summary, no hints, no expected findings.
- If you have not seen that conversation, you are the fresh reader.
- If neither is possible, ask the user to run this in a new chat. Do not call a
  review by the writer a fresh-reader review.

## Pass 1: restate

Before judging, the reader states from the document alone:

1. What is being proposed, and why.
2. How the existing system works, as far as the document says.
3. What it could not work out.

Show this to the user. A wrong or vague restatement is a finding about the
document: fix that first, or review the rest knowing it.

## Pass 2: criticise

Check in this order, and stop to report if an earlier one fails badly:

1. **Direction.** Is this the right problem? Is there a much simpler way?
2. **Design.** Do the parts, data flow and failure handling hold together?
3. **Buildable.** Could someone implement it without asking the author? Check
   named files, interfaces and behaviour against the code where you can.

Rank each finding **Blocker**, **Major** or **Nit**. Every Blocker and Major
cites a document section or a file and line that the lead can check, or is
marked `unverified`.

## Finish

The lead checks each citation, then reports what survives. The review stays
read-only. After the user approves edits and they are made, allow one re-check within the remaining session budget.
A review of a design does not replace code review or tests.
