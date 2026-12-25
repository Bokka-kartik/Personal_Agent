---
name: add-test
description: Use when adding or extending automated coverage for existing behavior, including unit, component, integration, API, browser or Playwright end-to-end tests.
---

# Add a test

Identify the behavior and the break the test should catch. For deliberate test-first implementation use `test-driven-development`. For running existing checks alone use `verify-and-stop`.

1. Inspect nearby tests, fixtures, runner configuration and CI. Match local conventions and extend existing coverage without duplication. If a harness is missing, flag the gap before adding dependencies or infrastructure.
2. Choose the cheapest layer that proves the contract. Test local rules directly, integrations at their public boundary and browser journeys with [Playwright patterns](references/playwright.md) when the project uses Playwright.
3. Name one observable outcome per test. Cover the normal path and relevant boundaries or failures. Derive expected results independently. Isolate fixtures and clean up test-owned state. Use synthetic data and sandbox external effects.
4. Run focused tests when permitted. Run the full suite only on request. Confirm discovery and inspect failures. Report the cases, files, command, results and any gaps. Leave product code unchanged. Report unexpected product failures without weakening assertions or hiding failures with retries.
