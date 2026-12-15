# Product Positioning — Saboteur (working name)

> Decided 2026-12-10, before the build window opens. Implementation starts Dec 14.
> Evidence and competitors: [IDEA_RESEARCH.md](IDEA_RESEARCH.md) · [COMPETITOR_ANALYSIS.md](COMPETITOR_ANALYSIS.md)

## One-liner

**Your coding agent says the tests pass. Saboteur proves those tests can actually catch bugs — in seconds — and hands the agent the bugs they miss.**

## The short pitch (30 seconds)

Coding agents now write most of their own tests. Those tests often pass and still check almost nothing.

When Claude Code says "done", Saboteur steps in. Fast open-weight models on Fireworks quietly break the code the agent just wrote in dozens of small, realistic ways. Saboteur then runs the agent's tests against each broken version.

Every bug that survives is proof the tests are hollow. Saboteur hands the surviving bugs back to the agent, and the agent strengthens its tests before you ever see "done".

## Target user

| | Who | Why now |
|---|---|---|
| **Primary (first 10 users)** | Individual developers who run Claude Code (later Codex, Cursor) on real codebases and let it write tests | They already review agent output and can't tell whether green tests mean anything |
| **Secondary** | Open-source maintainers receiving agent-written PRs | They need a cheap signal that a PR's tests are real before reviewing |
| **Later (paid)** | Teams running many agents in CI | They need a policy gate: "no merge if the agent's tests are hollow" |

**Not for (v1):** teams that want general code review, security scanning or style feedback. CodeRabbit, Bugbot and Greptile already do that.

## The problem, stated precisely

The problem is not "agents lie". Frontier models now rarely fabricate a pass outright: one benchmark measured 0–2.4% false "done" claims. The under-served problem is **hollow verification**:

- **Inert tests** pass even when the feature is removed. One public survey of 547 agent jobs found 140 new test files that still passed with the production change reverted.
- **Weakened tests:** deleted or loosened assertions, skip/xfail, over-mocking. Agent test commits add mocks 36% of the time, against 26% for non-agent commits.
- **Reward hacking under pressure:** special-casing test inputs, editing tests to pass. Documented in ImpossibleBench (ICLR 2026), EvilGenie and METR, and in several anthropics/claude-code GitHub issues.

Line coverage can't catch any of this. A test can execute every line and assert nothing. **Mutation testing** answers the real question: *if this code were wrong, would the tests notice?*

## Alternatives and why they fall short

| What people use today | Limitation |
|---|---|
| Trusting the agent's summary | It is the claim being questioned |
| Re-running the tests (nuhuh, Veridict) | Re-running a hollow test just passes again |
| Static tamper rules (honestgreen, pragma) | Catches deleted asserts, but not tests that are simply weak |
| TDD Guard / Probity | Enforces process, not test strength |
| Classic mutation tools (mutmut, Stryker, PIT) | Whole-repo, slow (minutes to hours), not aware of the agent's diff or loop |
| LLM mutation (mutahunter) | Whole-repo, not diff-aware, no agent feedback loop |
| AI code review (CodeRabbit, Bugbot) | An opinion about code, not executed evidence |

## Differentiation

1. **Diff-scoped mutation.** Saboteur mutates only the lines the agent changed and runs only the related tests. That takes seconds, not hours.
2. **Executed evidence, not opinion.** An LLM proposes each mutant; the test run decides the verdict. LLM judges of "success" are weak (AUROC 0.54–0.65 in published work), so the LLM never gets the final word.
3. **A different model family as the adversary.** Claude writes the code, and open-weight models on Fireworks try to break it. That avoids "AI grading its own homework".
4. **A closed loop inside the agent.** Saboteur runs as a Claude Code Stop hook. Surviving mutants become the block reason, and the agent fixes its own tests in the same session. No other tool we found does this.
5. **Speed as a feature.** Generating dozens of targeted mutants in parallel is cheap and near-instant on fast open models, so the check fits inside every agent turn instead of a nightly CI job.

## Positioning statement

For **developers who let AI coding agents write tests**, who **can't tell whether green tests actually check anything**, **Saboteur** is a **verification hook for coding agents** that **proves the agent's tests catch real bugs and feeds the ones they miss back to the agent**. Unlike AI code review or re-running tests, Saboteur **breaks the agent's code on purpose and lets the test results decide**.

## Messaging rules (honesty constraints)

- Say "**proves tests catch these mutations**". Never say "proves the code is correct" or "bug-free".
- Say "**hollow / weak tests**". Never accuse the agent of "lying" or "cheating" unless static evidence of tampering exists.
- Every number in the README or video must come from our own measured runs (seeded benchmark, real repos), with the method stated. No borrowed or estimated performance claims.
- Speed claims must be measured on our own setup and labelled as such. Fireworks' own "up to 8×" figure is theirs, not ours.
- Development-time Nexus use and runtime Fireworks use are described separately.

## Naming

- **Brand:** *Saboteur* (working name). It is memorable, says exactly what the tool does, and suits the demo story.
- **Package names checked 2026-12-10:**
  - `saboteur` is taken on PyPI, and was unpublished from npm in 2023.
  - `saboteur-ai`, `agent-saboteur` and `saboteur-dev` are free on both PyPI and npm.
  - **Plan:** CLI command `saboteur`, package `saboteur-ai`.
- Re-check GitHub, the npm/PyPI names and basic trademark conflicts before the public launch.

## Category and business model

- **Category:** developer tools / AI coding agent infrastructure.
- **Model:** open-source core (CLI, Claude Code hook, local reports), with free use on your own Fireworks key.
- **Later:** a hosted GitHub Action / team dashboard with policy gates and history.
- **Willingness to pay is unproven** (our estimate is 3/10 for individuals). The post-hackathon goal is real usage first, then validate whether teams will pay.
