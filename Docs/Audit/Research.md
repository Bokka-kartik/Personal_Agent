# Research

## Restore the scoring prerequisites
2026-12-30 · `market-research`

The [scoring stage](../../.agents/skills/market-research/references/benchmark-scoring.md)
also needs a positioning brief when selected directly. Unsupported scores
stay open. The report stage stops on missing evidence. No live benchmark
was run.

## Keep graph extraction local by default
2026-12-30 · `graphify`

[PR #5](https://github.com/Bokka-kartik/Personal_Agent/pull/5) separates
dependency detection from installation and requires permission for the
service and inputs. Code-only runs skip semantic caches. Missing token
measurements stay unavailable. No external service was exercised here.

## Competitor study in one skill
2026-12-30 · `competitive-platform-analysis`, `benchmark-methodology`, `competitive-report-structure` → `market-research` (caller `brand-discovery`)

They were three steps of one study. Worked examples and the large scoring table
were dropped. The description changed. The `brand-discovery` caller now
hands the positioning brief to `market-research`.

## Exa search joined research
2026-12-30 · `exa-search` → `deep-research`

Exa is one tool for research. The description changed.
