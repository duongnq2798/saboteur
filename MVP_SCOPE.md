# MVP Scope — Saboteur (build window Dec 14–20, 2026)

> One complete, polished loop beats ten partial features.
> **Spec:** [docs/superpowers/specs/2026-12-10-saboteur-design.md](docs/superpowers/specs/2026-12-10-saboteur-design.md) (v2).
> This file is the authoritative P0–P3 list.

## P0: must ship

| # | Item | Done when |
|---|---|---|
| P0-1 | `gate` and the session snapshot | The check runs only when the agent claims it is done and the changeset has changed. The base is a temp-index `write-tree`. Rounds are counted per user request. |
| P0-2 | `scope` | Diff against the base: functions changed, including `<module>` blocks; test and source files classified; CRLF safe. |
| P0-3 | Plugin: overlay, tracer and per-test JSON | The mutated module loads (editable and `src` layouts); the self-check works; tests map to the lines they cover; run on Windows and Linux. |
| P0-4 | `baseline` | The project interpreter is validated; isolation flags are set; newly failing tests (via the base overlay) are found, with a short-circuit; flaky, uncovered and **inert** checks work. |
| P0-5 | Operator mutants and validation | Each mutant lies inside the changed lines, parses, is not trivial, introduces no undefined names, and is not a duplicate. |
| P0-6 | LLM mutants through Fireworks (`auto`) | One batched call per lens; JSON is validated; budget and cache work; the serving model is recorded. |
| P0-7 | Parallel execution | Statuses are read from the per-test JSON: killed, survived, invalid, not_exercised, timeout. |
| P0-8 | `prove` | Proof acceptance rules per spec §5.6; safety gate; the proof runs isolated in a temp directory. |
| P0-9 | `verdict`, feedback and round convergence | Decision table per spec §5.7; block and `systemMessage` output. |
| P0-10 | Hooks and `init` | Stop and SessionStart hooks; fail-open; settings merged; absolute path to the executable. |
| P0-11 | Event log, terminal output and `report.html` at the **Story** level | A person who doesn't code can read the run: the net, the headline, "replay a slipped bug". |
| P0-12 | Demo repo | A small, realistic Python project plus a scripted agent task. |
| P0-13 | Live loop recorded | Claude Code via Nexus is blocked, fixes its tests, and passes, recorded unedited. |

## P1: high-impact (once P0 works end to end)

| # | Item | Done when |
|---|---|---|
| P1-1 | Web: **Map** and **Technical details** levels, live mode (`watch`, SSE), timeline scrubbing with chapters | Spec §5.12 |
| P1-2 | Hollow-Test Bench v1 | 10–12 tasks; labels committed before results; results table; operators-only vs +LLM |
| P1-3 | Tamper scan | The two high-severity rules |
| P1-4 | Possible-bug finding | Warn only |
| P1-5 | Pipelined stages | Measured wall clock vs sequential sum |
| P1-6 | Test-aware vs blind ablation | Run in the benchmark |

## P2: only if time remains

- Copy-mode fallback.
- `sitecustomize` overlay for subprocesses.
- Proof tests that can use project fixtures.
- Medium-severity tamper rules.
- TS/vitest adapter.
- GitHub Action.
- Claude Code plugin packaging.

## P3: after the hackathon

- Codex and Cursor hooks.
- Team dashboard and policy gates.
- History and trends.
- Hosted service.
- More languages.

## Out of scope for the build

- Accounts, auth and billing.
- Any hosted backend.
- General code review.
- Security scanning.
- Auto-editing the user's tests.

## Cut order if behind schedule

Cut from the top of this list first:

1. P2 (all of it).
2. P1-6 ablation.
3. P1-4 possible-bug finding.
4. P1-5 pipelining.
5. P1-3 tamper: keep only the "added skip" rule.
6. P1-1: keep the Map level; drop live SSE and scrubbing, so replay is `report.html` only.

**Never cut:**
- P0.
- The Story level of the web experience.
- The recorded live loop.
- An honest benchmark, even a small one.
- Nexus usage evidence.

## Pivot trigger (end of Day 2)

If LLM mutants from `auto` are mostly invalid or unproven, the LLM path becomes an experimental flag. Saboteur then ships as:

- newly failing tests;
- inert tests;
- uncovered lines;
- operator mutants, each with a proof.

The loop, the report and the benchmark stay as they are.
