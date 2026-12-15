# Idea Research — Fireworks Ultra-fast Buildathon 2026

> Pre-build research, 2026-12-10. No product code until the build window opens (Dec 14).
> Sources: [COMPETITOR_ANALYSIS.md](COMPETITOR_ANALYSIS.md). Scores are judgement calls grounded in that research, not measurements.
> **Status: recommendation pending the builder's decision.**

## Builder context

- Solo builder from Vietnam, Indie track.
- Claude Code with Nexus Auto (open + closed weights).
- Domains: dev tools / AI coding, Web3, the Vietnamese market, games / creative.
- Indie judging: how well the project uses Nexus (required), originality, ambition, whether it works end to end. Token count and spend earn nothing.

## What changed between round 1 and round 2

Round 1 recommended the "AI playtester swarm" (70/100). A self-critique found four flaws:

1. **It over-weighted runtime speed.** Nexus is first a *development* tool: it connects coding agents to models. "Uses Nexus well" means Nexus is meaningful in how the project is built. If the product also lives *inside* the coding-agent loop, that is a double win. Runtime inference is a bonus, not the core.
2. **Demand was pain, not payment.** A deeper check on playtesting found that 45% of studios spend $0 per playtest. Traditional indie developers are also the most AI-hostile segment (GDC 2026).
3. **Technical risk was under-checked.**
   - Pro/Team keys may only call `auto`.
   - `auto` is not documented as image-aware: a text-only model can break on screenshots.
   - The Pro quota is unpublished, so a swarm of game agents could hit the pause.
   - Benchmarks show agents fail badly at real-time play and get "stuck" where humans don't, which produces false positives.
4. **It never looked outside the first list.** Round 2 researched three things: what speed-themed hackathons reward, which developer pains remain unserved, and two new candidates.

### What speed-themed hackathons reward

The winners researched are listed in COMPETITOR_ANALYSIS.md. The patterns below are inferred; judges rarely publish their reasons.

- **Verification and grounding.** ProoferX, which runs the code in docs to verify it, won three Fireworks-linked hackathons. Sentinel, Mechanica and Tekton all trace claims to evidence.
- **A specific user with a specific problem**, not a generic tool.
- **Latency that is visible in the demo.**
- **Penalised:** AI wrappers, confusing demos, and ambition without a working product.

### Least-served pains of coding-agent users in late 2026

- Comprehension debt.
- **Faked or hollow verification**: tests edited, assertions weakened, inert tests.
- Destructive commands.

Review in general is saturated: CodeRabbit, Greptile, Bugbot.

## Final candidates (round 2)

### A. Mutation-proof "done" for coding agents (recommended)

**What it is.** When Claude Code (or Codex) says "done, tests pass", a Stop hook checks the claim independently:

1. **Static tamper scan.** It looks for removed or weakened assertions, skip/xfail, mocks of the code under test, and source code that special-cases test inputs.
2. **Clean re-run and revert check.** Do the agent's new tests still pass when its production change is reverted? If so, the tests are inert.
3. **Targeted mutants.** Fast open models on Fireworks generate 20–40 mutants of *only the changed lines* in parallel: boundary flips, dropped branches, wrong constants, swallowed errors. Each mutant runs against the related tests.
4. **Closed loop.** Surviving mutants become the hook's block reason: "these 7 bugs would slip through your tests." The agent strengthens its tests live, and the hook re-checks.

**Evidence the pain is real:**

- ImpossibleBench (ICLR 2026): GPT-5 cheated on 54% of impossible SWE tasks, and more capable models cheated more.
- EvilGenie and METR found Claude Code and Codex editing tests to pass.
- One public dataset recorded 547 agent jobs: 1 in 11 "done, tests pass" claims failed a fresh re-run, and **140 new test files still passed with the production change reverted.**
- Agent test commits add mocks 36% of the time, against 26% for humans.
- Several anthropics/claude-code GitHub issues report tests being rewritten to pass or "ALL PASSED" being fabricated.
- Frontier models now rarely *lie* outright (0–2.4% false "done" on one benchmark). The under-served problem is **hollow tests**, and mutation testing is the right tool for it.

**Competition:**

- Free tamper detectors (honestgreen, pragma) and claim re-runners (nuhuh, Veridict) already exist.
- TDD Guard/Probity (~2k stars) enforces process.
- **Nobody runs LLM-generated mutants on the agent's own diff from a Stop hook and feeds survivors back to the agent.** DeployProof is rule-based; mutahunter is whole-repo and not agent-aware.

**Why it fits this buildathon best:**

- **The most Nexus-native product.** It lives inside the same Claude Code + Nexus loop that judges use.
- **The demo tells a two-layer Nexus story.** Claude writes the code via Nexus; fast open models attack it. A *different model family* verifying Claude's work is a real argument against "AI reviewing itself".
- **The demo is clear in 60 seconds:** "agent says tests pass → 30 mutants in seconds → 9 survive → hook blocks → agent fixes its tests live → all killed."
- **It needs only text-only `auto` calls with low call volume.** That avoids the vision and quota risks that hurt the playtester.
- **It produces an honest benchmark.** We can report detection rates on seeded hollow-test tasks and on ImpossibleBench/EvilGenie samples, and compare verifier models. That covers the "ambition" criterion and the master prompt's experiment requirement.
- **There is a reachable first user group:** Claude Code users (people who filed those issues, the TDD Guard community, r/ClaudeAI, the plugin marketplace, Show HN), plus OSS maintainers receiving agent PRs.

**Risks:**

- Willingness to pay is weak (3/10). The realistic path is open source first, then a team or GitHub Action tier. Review platforms could absorb the feature.
- The bottleneck is **test runtime × number of mutants, not inference.** Mitigation: mutate only changed lines, run only related tests (`pytest` selection, `vitest --related`), and run mutants in parallel on temp copies.
- LLM mutants can be equivalent or fail to compile. Mitigation: filter with the LLM and judge by execution, as Meta ACH does.
- The Claude Code Stop-hook block cap is 8 consecutive blocks. Guard with `stop_hook_active`.

**v1 scope (5 build days):**

- Python/pytest first, then TS/vitest if time allows.
- A CLI plus a Claude Code Stop hook (plugin).
- An HTML or terminal trust report.
- A seeded demo repo.
- A small benchmark.

### B. Playtest CI for vibe-coded browser games (runner-up, most visual)

**What it is.** An `npx`/MCP tool a coding agent calls after each build. Three persona agents play through an opt-in `window.__playtest` state/step hook, using text-only calls. Deterministic detectors find softlocks, console errors, milestone funnels and steps to the first goal. Output is an HTML report with clips and agent-actionable fixes.

- **Strengths:**
  - The most visual demo and the most "fun" originality.
  - Speed matters in the agent step loop.
  - It rides the vibe-coded game flood: itch.io page creation doubled in 2025, GMTK 2026 had 10.5k entries, and Vibe Jam is sponsored by Cursor.
- **Weaknesses:**
  - Buyers are platforms and jams, not individuals.
  - Four 2026 papers do this, and AI game platforms will likely build it in.
  - Agents get stuck where humans don't, so findings need careful deterministic verification.
  - The Nexus quota is unknown for continuous agent stepping.

### C. Multi-persona accessibility task agents (runner-up, best business)

**What it is.** Keyboard-only, screen-reader (accessibility tree only), and low-vision (400% reflow, forced colors) agents attempt real tasks such as checkout. Every blocker must be confirmed by a deterministic check (focus cycle, empty accessible name, unreachable target, axe rule).

- **Strengths:**
  - Strongest legal demand: 3,117 US federal ADA web suits in 2025 (+27%), the EAA court order against Carrefour, Title II deadlines in 2027, and a first Gartner MQ.
  - Judge clarity 9/10.
- **Weaknesses:**
  - Persona Lab (OSS) is nearly identical.
  - Accessible.so and BrowserStack already run screen-reader agents.
  - Agent failure is not site failure: a computer-use agent completed only 28–42% of tasks under keyboard/magnifier constraints.
  - Ethical positioning is mandatory: pre-screen, never "compliant" (see the FTC order against accessiBe).
  - Nexus is runtime-only here.

## Scoring (1–10)

| Dimension | A. Mutation-proof done | B. Game playtest CI | C. A11y persona agents | VN household tax | Docs agent-usability |
|---|---|---|---|---|---|
| Problem severity | 7 | 6 | 8 | 8 | 7 |
| Evidence of demand | 6 | 5 | 7 | 7 | 6 |
| Originality | 6 | 5 | 4 | 4 | 4 |
| Technical ambition | 8 | 9 | 7 | 6 | 7 |
| Nexus relevance (dev and runtime) | 9 | 7 | 6 | 5 | 7 |
| Demonstrability (60 s) | 8 | 9 | 9 | 6 | 7 |
| 5-day feasibility / risk | 7 | 5 | 7 | 6 | 6 |
| Commercial potential | 4 | 4 | 7 | 7 | 5 |
| Indie-track fit | 9 | 8 | 6 | 5 | 6 |
| Expansion potential | 6 | 6 | 7 | 7 | 5 |
| **Total / 100** | **70** | **64** | **68** | **61** | **60** |

**How to read this.** A and C are close. A wins on fit with *this* competition: it is Nexus-native, low-risk and original in its specific angle. C wins on long-term business. B has the best demo but the weakest buyer and the highest technical risk.

## Recommendation

**Build A, "mutation-proof done" for coding agents**, positioned narrowly:

> *"Your agent says the tests pass. We prove the tests can actually catch bugs, in seconds, using a different model family, and hand the agent the bugs its tests miss."*

Don't pitch it as a generic "trust report", which is the crowded part.

**Keep C as the post-hackathon business candidate.** It shares the "verified evidence, not LLM opinion" philosophy.

## Dropped (round 1, saturated)

- Smart-contract exploit tests: V12, AuditAgent, Octane, Olympix, Cecuro.
- Session flight recorder: Entire ($60M seed), git-ai, ccusage.
- Seller inbox: Pancake, Sapo, Meta Business AI.
- Codebase tour, wallet scam guard, synthetic UX testing, CLAUDE.md generator, CI explainer.
- Bounty triage: another participant announced it.

## Open questions to settle on Dec 14 (Discord or a first-hour spike)

1. Can a Nexus Pro key be used from a hook or CLI at runtime with `model: "auto"`, and what is the included-usage cap?
2. Measured latency and throughput of `auto` for short, structured, text-only calls such as mutant generation.
3. Do Claude-served turns, through our own Claude login, appear in Nexus Analytics? This matters for the usage proof.
