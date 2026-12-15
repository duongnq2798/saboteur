# Product Strategy — Saboteur

> Companion to the design spec: [docs/superpowers/specs/2026-12-10-saboteur-design.md](docs/superpowers/specs/2026-12-10-saboteur-design.md).
> Positioning: [PRODUCT_POSITIONING.md](PRODUCT_POSITIONING.md).

## Vision

AI agents should never be the only judge of their own work. Saboteur is the independent check that tells a developer whether "the tests pass" means anything. It is fast enough to run on every agent turn and evidence-backed enough to trust.

## Primary use case

A developer asks Claude Code to implement or fix something. The agent edits code and tests, then says it is done.

- **Today:** the developer either trusts the summary or reads every test.
- **With Saboteur:** before the agent hands back, Saboteur proves whether the tests catch realistic bugs in the changed code. If they don't, the agent strengthens them in the same session.

## Target user

Individual developers running Claude Code on real Python codebases who let the agent write tests. See the user tiers in PRODUCT_POSITIONING.md.

## User journey (v1)

| Step | Moment | What the user experiences |
|---|---|---|
| 1 | **Discover** | Show HN / r/ClaudeAI / plugin list: "Your agent's tests pass. Do they catch anything?" |
| 2 | **Install** | `uvx saboteur-ai init`. Saboteur shows exactly what it will add to `.claude/settings.json` and `saboteur.toml`, then asks to confirm. Set `SABOTEUR_API_KEY`. |
| 3 | **First value** | The next time Claude Code finishes a coding task, a one-line status appears with a live link. Small changes take under a minute. |
| 4 | **Aha** | The hook blocks: "your tests miss 3 proven bugs…". The agent adds the missing tests by itself, and the next round passes. |
| 5 | **Trust** | The user opens the run and sees original / mutant / proof test side by side. |
| 6 | **Habit** | It runs silently on every turn and only speaks up when it has evidence. |
| 7 | **Share** | The user sends a report link or runs `saboteur check --base main` on an agent PR. |

## Core workflow (the one polished, demo-able loop)

**Claude Code (via Nexus) finishes a task → Stop hook → scope → baseline → mutate → execute → prove → block with feedback → agent fixes tests → re-check → pass.**

It is visible live in the web view and replayable.

## Success metrics

| Phase | Metric | Target | Notes |
|---|---|---|---|
| Buildathon | Live loop recorded unedited on a real repo | 1 run | Must work, not be staged |
| Buildathon | Benchmark | Detection rate and false-block rate on pre-registered labels | Report whatever we measure, good or bad |
| Buildathon | Time to verdict, small change | < 60 s (target) | Measured, then published |
| Post-event wk 1 | Developers running it on their own repos | 10 | Collect feedback issues |
| Post-event mo 1 | Installs / stars | 100 / meaningful | Listing and Show HN |
| Ongoing | Share of runs where the agent strengthened tests after a block | Track (local, opt-in only) | The core value signal |

## Business model

**Open-source core.** Users bring their own Fireworks key.

**Later options, to validate with real users:**
- A hosted GitHub Action and team dashboard: policy gates, history, org-wide trends.
- A per-seat or per-check price for teams running agents in CI.

Willingness to pay is unproven. Usage comes first.

## Prioritisation summary

See [MVP_SCOPE.md](MVP_SCOPE.md) for P0–P3 and the definition of done.

## Strategic risks

1. **Absorption by review platforms** (CodeRabbit, Bugbot) or agent vendors.
   - **Response:** be the best at evidence (proof-carrying), stay agent-agnostic, and build a public benchmark reputation.
2. **Frontier models improving at writing good tests.**
   - **Response:** the product's value is independent verification, which matters more, not less, as autonomy grows.
3. **Cost and latency concerns.**
   - **Response:** adaptive budget, cache, measured timings, and fast open models.
