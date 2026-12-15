# Competitor Analysis

> Research date: 2026-12-10, using web search and fetches.
> Several 2026 items come from single press or trade articles and could not be cross-verified; they are marked (unverified).
> Most incumbents do not publish prices.

## Idea #3 — AI playtester swarm for browser games

| Product | What it does | Market / pricing | Gap vs our idea |
|---|---|---|---|
| nunu.ai — https://www.ycombinator.com/launches/Jzd-nunu-ai-ai-agents-to-play-and-test-games | Vision agents play and test games from natural-language instructions; SDK; multiplayer tests | Enterprise; $6M seed, Mar 2025 (a16z speedrun, YC) | Not self-serve; not focused on web/indie |
| modl.ai — https://modl.ai/ | Upload a build; agents run tasks and report bugs with video, logs and severity; CI integration | Android/desktop; "contact us" | Web/browser not listed |
| Razer QA Companion-AI — https://www.razer.com/blog/ai-that-plays-to-test-razer-qa-companion-ai-at-gdc-2026/ | Footage analysis and test generation; autonomous agents previewed | AWS Marketplace, enterprise | Enterprise; autonomous agents still in development |
| Regression Games | Unity bots and automated QA | Unity only | No web |
| Browser Use /game-mode — https://alphasignal.ai/news/browser-use-ships-game-mode-an-ai-agent-that-builds-and-playtests-web-games.md (unverified) | Builds web games, then plays them to find bugs | Free | Tests only games it generated; no personas or reports |
| Ramen Aura Autopilot — https://www.gaming.net/ramen-aura-autopilot-open-source-ai-game-testing/ (unverified) | Open-source real-time game-testing agent | OSS | Unreal/Unity/Godot |
| Playgama MCP/Sandbox | Agents read real-player analytics and patch games | — | Uses real players' data, not AI playtesting |

**Demand evidence:**

- Indie developers struggle to find playtesters: https://gamedeveloper.com/design/the-challenge-of-finding-enough-playtesters and a GDC 2026 talk on playtesting for ultra-small teams.
- HN thread on an agentic playtest harness (Apr 2026), via https://alt-hn.vercel.app/item/47947525:
  - LLM agents are good at checking spec'd features and weak at open-ended bug discovery.
  - Real-time browser play needed a stepwise `window.game` API.
- A persona-agent case study found a real softlock and raised first-quest completion from ~40% to ~93%: https://www.weekend.com/post/ai-powered-testing-for-wits-end
- **No evidence found that indie developers pay for this.**

**Our wedge:**

- URL-in and self-serve, for web games.
- A persona swarm with comparative funnels and a stuck-point heatmap.
- An opt-in state/step hook for reliability.
- Speed and cost from Fireworks open models.

## Idea #1 — Agent usability testing for API docs

| Product | What it does | Gap |
|---|---|---|
| Netlify AXIS (OSS) — https://www.netlify.com/blog/how-we-measure-netlify-agent-experience | Runs 22 real agents against your endpoint with scenario rubrics; 0–100 score | Needs a live product; no spec-level hallucination labels |
| Gauge CLI (OSS) | Runs Claude Code/Codex/etc. in Docker against docs, SDK, CLI or MCP | Needs Docker; small community (Show HN: 40 points) |
| Armature (YC) — https://www.ycombinator.com/launches/QQc-armature-making-your-app-finally-usable-by-ai-agents | Agents against MCP servers/CLIs, failure tracing, auto-remediation | Focused on MCP/CLI |
| Fern Agent Score — https://buildwithfern.com/agent-score | 22 static checks; 225 companies scored | Static only |
| Mintlify — https://www.mintlify.com/blog/how-agents-use-documentation | 11k+ agent journeys; agent analytics on Pro tier | Tied to its own platform |
| GitBook — https://www.gitbook.com/research/docs-defect-experiment | Docs-defect experiments; "Agent score" | Tied to its own platform |

**Wedge, if chosen:**

- No infrastructure: a mock sandbox generated from OpenAPI.
- Per-call validation against the spec, to label hallucinated endpoints and fields.
- 100+ runs per task for real success rates.
- An A/B test of a doc patch.

**Risk:** docs platforms are absorbing this category.

## Idea #5 — VN household-business tax copilot

| Product | What it does | Price |
|---|---|---|
| eTax Mobile AI chatbot (government) — https://cafef.vn/9000-luot-dung-chatbot-ai-ho-tro-ke-khai-thue-188260814074833107.chn | Q&A, then suggests declaration contents; ~9,000 uses in its first two weeks | Free |
| iHanoi agentic tax assistant — https://nhandan.vn/ho-tro-ke-khai-thue-qua-ai-post931024.html | Prepares and submits returns from a voice/text description | Free (Hanoi) |
| MISA AMIS HKD — https://amis.misa.vn/44419/phan-mem-ke-toan-cho-ho-kinh-doanh-ca-the/ | "AI auto-bookkeeping per Circular 152", tax returns; imports e-invoices and Excel | 2.4–3.8M VND/year |
| Sapo — https://www.sapo.vn/cap-nhat-tinh-nang/tu-dong-lap-to-khai-01-CNKD | Auto-generates form 01/CNKD | Free for POS users |
| KiotViet — https://vcci.com.vn/tin-tuc/kiotviet-mien-phi-phan-mem-ke-toan-cho-ho-kinh-doanh | Free bookkeeping and e-invoices for its users | Free for its users |

**Gap:** every incumbent assumes sales already flow through its own POS, and the government bots ask the user to type revenue in. Nobody reconciles messy mixed sources: bank CSVs, Shopee/TikTok settlements with tax already withheld, and receipt photos.

**Context:**

- Lump-sum tax ended 1 Jan 2026.
- The exemption threshold was raised to 1B VND/year (Decree 141/2026).
- The revenue notice for households at or under 1B is due 31 Jan 2027.
- Roughly 2.5M households moved to self-declaration.

## Round 2 — Candidate A: mutation-proof "done" for coding agents

| Tool | What it does | Test tampering? | Claim check? | Mutation? | Traction / price |
|---|---|---|---|---|---|
| honestgreen — https://github.com/jussaragranja/honestgreen | Static detectors on the diff: weakened or removed asserts, skip/xfail, deleted tests, special-casing; outputs SARIF | Yes | Summary only | No | 0 stars, MIT |
| nuhuh — https://github.com/sjh9714/nuhuh | Stop hook that extracts claims, re-runs tests and blocks a false "done" | No | Yes | No | Small OSS |
| Veridict — https://github.com/venumittapalli576/veridict | CLI that re-runs tests and checks claims against git | No | Yes | No | OSS |
| TDD Guard → Probity — https://github.com/nizos/tdd-guard | PreToolUse policy engine that enforces TDD | Partial | No | No | ~2k stars |
| pragma / tampercheck / tamperguard (PyPI) | AST and diff flags | Yes | No | No | Tiny |
| DeployProof (PyPI) | Rule-based AST mutation of the git diff | No | No | Rule-based | Tiny |
| Nom Army — https://github.com/rayson-tech/nomarmy | Sandbox re-run plus revert check | Partial | Yes | Revert only | OSS |
| Critique — https://www.critique.sh | Commercial "independent finish pass" | ? | Yes | No | Price not public |
| mutahunter — https://github.com/codeintegrity-ai/mutahunter | LLM mutation testing of the whole repo; not agent- or diff-aware | No | No | Yes | ~264 stars, AGPL |
| CodeRabbit / Bugbot / Qodo / Greptile | General PR review | No dedicated detection | No | No | $24–30/seat; Bugbot ~$1–1.50/review |

**Pain evidence:**

- ImpossibleBench — https://arxiv.org/abs/2510.20270
- EvilGenie — https://arxiv.org/abs/2511.21654
- METR — https://metr.org/blog/2025-06-05-recent-reward-hacking
- A survey of 547 agent jobs: 140 inert test files, and 1 in 11 false "tests pass" claims — https://redreamality.com/blog/coding-agent-done-claims-verification-survey/
- Mocks in agent test commits (36% vs 26%) — https://arxiv.org/html/2602.00409v1

**Research backing the method:**

- Meta ACH: 73% of its tests were accepted by engineers; it also uses an LLM to detect equivalent mutants — https://arxiv.org/abs/2501.12862
- LLMorpheus — https://arxiv.org/abs/2404.09952

**Hook feasibility:**

- The Claude Code Stop hook receives `transcript_path`, `last_assistant_message` and `stop_hook_active`.
- It can block with `{"decision":"block","reason":…}`.
- Limits: a 600 s timeout and a cap of 8 consecutive blocks — https://code.claude.com/docs/en/hooks

**Gap:** no product runs LLM-generated mutants against the agent's own diff, with a different-family verifier, and loops the survivors back to the agent.

## Round 2 — Candidate C: multi-persona accessibility task agents

| Product | Agent task journeys? | Notes |
|---|---|---|
| Accessible — https://accessible.so/ | Yes, screen-reader persona only | Free tier for 1 domain; from $99/domain/month; no overlay |
| BrowserStack Screen Reader Experience Agent | Yes (beta), drives real NVDA | Screen reader only; pricing not public |
| Persona Lab (OSS) — https://github.com/gobika21/persona-lab | Yes: keyboard, screen reader, colour-blind, low-vision | Nearly identical to the idea; 0 stars |
| Deque axe (IGT, Axe Assistant, MCP) | Copilot style, not autonomous | Enterprise |
| Evinced | Flow Analyzer plus agentic fixes; screen-reader agent still a concept | Enterprise |
| Level Access + UserWay (~$98.7M acquisition), Siteimprove | Reporting and remediation agents | Enterprise |
| Fable | Human testers with disabilities | ~$4.5k per project |

**Demand:**

- 3,117 US federal ADA web suits in 2025 (+27%) — https://www.adatitleiii.com/2026/03/federal-court-website-accessibility-lawsuit-filings-bounce-back-in-2025/
- An EAA court order against Carrefour (Jun 2026) — https://www.levelaccess.com/blog/eaa-compliance-in-2026-how-enforcement-has-evolved-and-what-to-expect-next/
- Title II deadlines moved to 2027/2028.

**Technical caution:** A11y-CUA (CHI '26) shows an agent completing only 41.7% of tasks keyboard-only — https://arxiv.org/abs/2602.09310. An agent's failure therefore does not prove the site is broken.

## Round 2 — Playtest deep-dive additions

**Paid playtesting:**

- PlaytestCloud Indie Pass: $299/mo.
- BetaTesting: $23–39 per credit.
- Fiverr testers: ~$50 per gig.
- The 2023 Playtest Survey found 45% of studios spent $0 per playtest — https://gamesuserresearch.com/?p=3888

**Market:**

- itch.io page creation doubled in Aug–Oct 2025, largely from AI-made games.
- 15k+ web games launched in H1 2025.
- GMTK 2026 had 10.5k entries.

**Benchmarks:**

- VideoGameBench: best model 0.48% — https://arxiv.org/abs/2505.18134
- GBQA: 48% of injected bugs found — https://arxiv.org/abs/2604.02648
- Atlas got stuck in a browser RPG for 20+ minutes — https://arxiv.org/html/2510.26298v1

**Research converging on agent playtesting of generated browser games:**

- PlaytestArena / Play2Code — https://arxiv.org/abs/2605.28258
- Play2Evolve — https://arxiv.org/abs/2611.33457

## Speed-hackathon winners reviewed (for pattern-finding)

- ProoferX: won 3 Fireworks-linked hackathons by verifying code in docs — https://fireworks.ai/blog/triple-hackathon-winner-prooferx
- Anthropic Claude Code hackathons: CrossBeam, MedKit, Tekton, Sim Francisco — https://claude.com/blog/meet-the-winners-of-our-built-with-opus-4-6-claude-code-hackathon
- OpenAI Build Week: Second Voice, veTriage, Sentinel — https://developers.openai.com/blog/build-week-winners
- Cerebras FutureStack: VoiceGraph — https://archive.wemakedevs.org/hackathons/futurestack25/projects

## Dropped ideas (saturated)

- **#4 Contract → exploit tests:**
  - V12 by Zellic (self-serve, $10M seed; unverified)
  - Nethermind AuditAgent ($199/month Pro)
  - Octane ($6.75M seed)
  - Olympix ($4.3M seed; generates tests)
  - Cecuro (markets "executable PoC exploits")
  - Sherlock AI
  - free Pashov and PoC-writing Claude skills
  - academic systems PoCo, ReX, SmartPoC and A1
- **#2 Session flight recorder:**
  - Entire ($60M seed; OSS CLI ~5.4k stars)
  - git-ai
  - Cursor Agent Trace spec
  - claude-code-history-viewer (~2.4k stars)
  - ccusage
  - SpecStory
  - pr-narrator
  - GitHub Copilot agent session links
- **#6 Seller inbox:**
  - Pancake/Botcake (free tier, AI agent, Zalo)
  - Sapo multi-channel chat
  - HaraSocial
  - Meta Business AI, launched in Vietnam Apr 2026
  - API blockers: Facebook App Review for third-party pages; Zalo OA API only from the paid "Tăng trưởng" tier
