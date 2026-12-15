# Project Vision — Saboteur

> Written 2026-12-10, before the build period. This is a direction document, not a spec.
> The detailed spec, architecture and implementation plan are written in Phase IV.
> **No product code is written before Dec 14.**

## Vision

**AI agents should never be the only judge of their own work.**

As agents write more code and more tests, "the tests pass" stops meaning anything unless something independent checks that the tests have teeth. Saboteur aims to be that independent check. It should be fast enough to run on every agent turn and honest enough that a developer trusts its verdict more than the agent's summary.

## How it works (conceptual)

```
Developer ──► Claude Code (via Fireworks Nexus) writes code + tests
                     │  says "done, tests pass"
                     ▼
              Saboteur Stop hook
   1. Diff          what did the agent change? (source vs test files)
   2. Tamper scan   deleted/weakened asserts, skips, over-mocking, special-casing
   3. Re-run        do the tests really pass? do they still pass with the change reverted? (inert check)
   4. Sabotage      fast open models on Fireworks generate N targeted mutants
                    of the changed lines, in parallel; filter duplicates/equivalents
   5. Execute       run only the related tests against each mutant (parallel, temp copies)
   6. Verdict       mutation score for the agent's tests + surviving mutants as evidence
                     │
        all killed ──┴── survivors ──► block "done": "these N bugs slip through your
                                        tests — strengthen them" → agent fixes → re-check
                     ▼
              Report (terminal + HTML): evidence per finding, timings, models used
```

**Design principle:** the LLM *proposes*, and execution *decides*. No verdict in Saboteur rests on a model's opinion alone.

## What the 7-day build must prove (demo goals)

1. **A real end-to-end loop.** Claude Code finishes a task, Saboteur blocks it with surviving mutants, and the agent strengthens its tests until the mutants die. Recorded live, not staged.
2. **Real evidence.** Every finding links to the exact mutant diff and the test output.
3. **Speed you can see.** Mutant generation and execution finish within an agent turn. Timings are measured on our setup and shown.
4. **An honest benchmark.** On a seeded set of tasks with known hollow tests, report how many Saboteur caught and missed, plus the false-positive rate (surviving mutants that turned out to be equivalent). If time allows, also run a small sample of ImpossibleBench/EvilGenie-style tasks.

## Scope intent (refined in MVP_SCOPE.md during Phase IV)

**Superseded by [MVP_SCOPE.md](MVP_SCOPE.md)**, which is the authoritative P0–P3 list.

In short:

| Priority | Item |
|---|---|
| **P0** | Engine with operator + LLM mutants and the proof stage; Claude Code hooks; terminal output + static report; demo repo; recorded live loop |
| **P1** | Live web view + replay; inert check; tamper scan; benchmark; pipelining |
| **P2** | TypeScript adapter; GitHub Action; plugin packaging |
| **P3** | Other agents; team features; hosted service |

## The role of Fireworks Nexus (kept explicit)

| Layer | How Nexus / Fireworks is used | How we prove it |
|---|---|---|
| **Development (required by the rules)** | The whole project is built in Claude Code connected through `nexus claude` with Nexus Auto (open + closed). Nexus routes easy turns to Fireworks open models and harder ones to Claude on our own subscription. | Nexus Analytics and Savings screenshots (redacted, daily), `nexus claude usage --json` exports, and `NEXUS_DEVELOPMENT_LOG.md` |
| **Runtime (product feature)** | Saboteur calls Fireworks open models to generate and filter mutants: the "different model family" adversary. | The report lists which model served each call, from the response `model` field, plus measured timings. |
| **Unknown to settle on Dec 14** | Whether a Nexus Pro key may be used for the runtime calls. Fallback: a standard Fireworks serverless key. | Ask in Discord. Document whichever is used. |

## Success criteria

**For the buildathon:**

- The live loop works on camera with a real repo and a real agent.
- The benchmark numbers are our own, reproducible from the repo.
- A judge understands the value in under 60 seconds.
- Nexus development usage is verifiable from the dashboard and the log.

**After the buildathon (targets, not claims):**

| Timeframe | Target |
|---|---|
| Week 1 | 10 real users running it on their own repos, with feedback collected |
| Month 1 | 100 installs; listed in the Claude Code plugin marketplace / awesome lists; Show HN |
| Validation question | Will teams pay for a CI gate and history? Decide after real usage data. |

## What would make us change course

**Before Dec 14:**

- The organizers clarify a rule that makes runtime Fireworks calls or a dev-tool category problematic.
- A near-identical product ships.

**During the build:**

- **Pivot trigger.** By end of Day 2, if mutant generation via `auto` is too unreliable (e.g. too many non-compiling or equivalent mutants) to give a trustworthy signal, narrow the product. It would become an "inert-test + tamper check" hook with LLM mutation as an experimental flag.
