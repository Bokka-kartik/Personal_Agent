# Project records and verification

Use the section linked by the calling skill. Work within the request and the project's approval rules. For a review, return proposals only.

## Decisions

For a costly tradeoff, find the existing architecture decision record (ADR) directory, index and format. Check for an earlier decision on the same subject. Propose the problem, constraints, alternatives, choice, consequences and supporting evidence. Identify the decision owner and leave the status proposed until they accept it. Get explicit approval before initializing a location or writing a record. If there is no convention, propose one record under `docs/decisions/`. Preserve accepted history, link superseding decisions in both directions and update the existing index.

## Lifecycle

Locate the project's rules, navigation, current status and append-only history. Map each fact to its existing source. Compare it with code, tests and maintainer decisions. Propose the smallest correction and obtain approval before creating a top-level artifact. Update stale navigation and status, append dated outcomes with evidence when the project keeps history, and check changed links. Report disagreements for resolution.

## Contracts

Find the authoritative schema, API definition or shared interface and list its consumers and providers. Agree on field semantics, errors, compatibility and migration order. If there is no contract, propose a machine-readable format and location before implementation. Change the shared definition once. Validate both accepted and rejected examples against it and run provider, consumer and integration checks. Report any untested boundary.

## Feedback

State the observable goal, initial measurement, pass threshold, allowed actions and stop condition. Choose a repeatable check and record the result before and after one bounded change. Stop on success, exhausted budget, missing permission or unsafe effects. Report the measurements and remaining uncertainty.
