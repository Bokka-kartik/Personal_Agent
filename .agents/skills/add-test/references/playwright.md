# Playwright patterns

Adapted from Everything Claude Code E2E testing patterns (MIT).

## Exercise the visible contract

Reuse the project's base URL, fixtures and browser projects. Confirm the target is an approved test environment. Give each test its own data and browser context. Prefer roles, accessible names and labels, then stable test IDs. Use a page object for repeated interactions when the suite already uses that pattern.

For a catalog fixture containing a single matching item, assert the result a user can see.

```ts
import { test, expect } from '@playwright/test'

test('search narrows the catalog to the matching item', async ({ page }) => {
  await page.goto('/items')
  await page.getByRole('searchbox').fill('Blue mug')
  await page.getByRole('button', { name: 'Search' }).click()

  const results = page.getByRole('list', { name: 'Results' })
  await expect(results.getByRole('listitem')).toHaveText(['Blue mug'])
})
```

For a separate no-match case, assert the visible empty state. Let locators and web assertions wait for readiness. If a response itself matters, register the response wait before the triggering action, match the specific request, then await it. Avoid sleeps and global network-idle checks.

## Intermittent failures and CI

- Run the selected case alone and alongside its neighbors. With the local runner, use `--repeat-each=10 --retries=0` to measure reproducibility. Compare worker counts to isolate shared state.
- Inspect the first failing action and the corresponding UI state. For unexplained failures use `investigate-first`. Record retry-only passes as flaky. Follow existing quarantine policy and report skipped cases.
- Reuse the configured server and browser matrix. In CI, guard against focused-only runs. Follow project retention limits for failure traces, screenshots, videos and reports. Keep sensitive data out of artifacts and never publish them without authorization.
- Report browser, failing step, expected and actual outcomes, repeat counts and permitted artifact locations.

## Critical flows

Use mocked providers and isolated test accounts for wallets, payments or trades. Verify the sandbox independently before any confirmation. If uncertain, stop before submitting. Never use live funds, real credentials or production. Check preview values, success and rejection states without real transactions.
