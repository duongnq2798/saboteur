# Fireworks Nexus — Research Notes

> Pre-build research for the Fireworks Ultra-fast Buildathon 2026 (build window Dec 14–20, 2026).
> Researched 2026-12-10 from official sources only. Every section lists its sources.
> Anything marked **NOT FOUND** was not stated in official docs at the time of reading — do not assume it.
> Docs change; re-check the linked pages on Dec 14 before acting.

---

## 1. What Nexus is

Nexus is Fireworks' product for using **Nexus Auto** (a per-turn model router) inside the coding tools you already use: Claude Code, Codex/ChatGPT, Cursor, OpenCode, Pi, VS Code, Copilot, and more. It has its own app at `nexus.fireworks.ai` with Pro / Team / Enterprise plans. **A Nexus account is separate from a Fireworks platform account.**

The official description has three parts:

1. **Nexus CLI** connects your tools.
2. **Nexus Auto** picks a model for each new turn, with cache awareness.
3. **Nexus settings** enforce spend limits.

### Request flow

```
Claude Code ──(settings rewritten by Nexus CLI)──► api.fireworks.ai/inference
                                                      │
                                                 Nexus Auto (model id: "auto")
                                                ┌─────┴──────────────────────┐
                                   Fireworks open models          Anthropic / OpenAI models
                               (Kimi, GLM, DeepSeek, …)       (billed to YOUR own login/key)
```

- **No local proxy.** The CLI "rewrites your harness settings to call Fireworks." The one exception is Claude Desktop, which runs a small helper.
- **Zero Data Retention on every plan.**
  - Not stored: prompts, responses, code, tool calls.
  - Kept, then de-identified after 30 days: service metadata (token counts, harness, serving model, routing scores).

Sources: https://docs.fireworks.ai/nexus · https://docs.fireworks.ai/nexus/cli · https://docs.fireworks.ai/nexus/data-security · https://nexus.fireworks.ai

---

## 2. Nexus CLI

The CLI is open source (https://github.com/fw-ai-external/nexus-cli) and was formerly called "FireConnect". Its config lives in `~/.nexus`. Latest release at time of reading: **0.12.2 (2026-11-26)**.

**Install.** The docs require Node.js 22+ and bash. On Windows, **run it from Git Bash; PowerShell breaks the script's line endings.**

```bash
curl -fsSL https://nexus.fireworks.ai/install.sh | bash
```

**Sign in:**

```bash
nexus login
```

- You choose the Nexus account, then sign in through the browser.
- The key is stored in the OS keychain.
- **Browser-login keys expire after 7 days.** Re-run `nexus login` mid-week.

**Key commands:**

| Command | Purpose |
|---|---|
| `nexus claude` | Connect Claude Code (snapshots its settings first) |
| `nexus claude status` | Show provider, key source and model |
| `nexus claude off` | Restore the original Claude Code settings |
| `nexus status [--json]` | Sign-in state and all connected harnesses |
| `nexus auto` | Show Auto's providers and saved keys |
| `nexus auto --providers fireworks` / `nexus auto --reset` | Switch open-only routing on / off (machine-wide) |
| `nexus claude usage [--days 7] [--json\|--plain]` | Local session cost meter; exportable |
| `nexus claude demo` | Race two models on one prompt |
| `nexus model list` | Browse model IDs |
| `nexus update` / `nexus uninstall` / `nexus logout` | Maintenance |

Sources: https://docs.fireworks.ai/nexus/cli · https://docs.fireworks.ai/nexus/cli-reference · https://docs.fireworks.ai/nexus/quickstart · https://docs.fireworks.ai/nexus/release-notes

---

## 3. Connecting Claude Code

### Recommended setup (official)

```bash
curl -fsSL https://nexus.fireworks.ai/install.sh | bash
nexus login
nexus claude
```

Then:

1. Start a **new** Claude Code session.
2. Pick **Nexus Auto** in `/model`.
3. Verify with `nexus claude status`.
4. To undo, run `nexus claude off`.

- The Fireworks catalog only appears in `/model` on **Claude Code 2.1.242 or later**. This machine has **2.1.328**, so that requirement is met.
- `nexus claude` edits `~/.claude/settings.json` and `~/.claude.json` and keeps a backup under `~/.nexus/`. The settings it writes, as documented:
  - `ANTHROPIC_BASE_URL=https://api.fireworks.ai/inference`
  - The Fireworks key, sent in `ANTHROPIC_CUSTOM_HEADERS` as `X-Fireworks-Api-Key`, so the Claude login stays available for Anthropic turns
  - `ENABLE_TOOL_SEARCH=true`
  - `"model": "auto[1m]"`
  - A Nexus status line
- You can pin specific tiers or subagents, e.g. `nexus claude --sonnet deepseek-flash-latest --subagent deepseek-flash-latest`. However, **Pro and Team plans may only call `auto`**: naming an open model directly returns HTTP 403. Pinning is effectively Enterprise-only.
- **Not supported:** Claude Code on the web and other cloud sessions. Use the local CLI or desktop app.

### Closed-model turns in Claude Code

"Nexus uses the sign-in the tool already has. You don't need a Provider Key for Anthropic turns in Claude Code." Anthropic turns therefore run on the user's **own Claude subscription**. Fireworks plan usage only covers turns served by Fireworks open models.

Sources: https://docs.fireworks.ai/nexus/harnesses/claude-code · https://docs.fireworks.ai/nexus/auto · https://docs.fireworks.ai/nexus/plans

---

## 4. Nexus Auto routing

- **One model ID: `auto`.** For each new user turn, Auto "predicts which available model will handle it well at the lowest cost." That model then serves the whole turn, including its tool calls.
- **Routing logic:**
  - Easy turns go to Fireworks open models.
  - Harder turns can go to Anthropic or OpenAI models on your own account.
  - Auto weighs cache hits, since cached input is half price.
  - It respects the harness's effort setting.
- **Which models Auto can use depends on the credentials you provide:**

| Credentials present | Models Auto can use |
|---|---|
| Fireworks key only | Open models only |
| + Anthropic credential (Claude Code login counts) | Open models + Anthropic |
| + OpenAI credential | Open models + OpenAI |

- **Supported models listed in the docs:**
  - Anthropic: `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-fable-5-1`
  - OpenAI: `gpt-6.1-sol`, `gpt-6-astra`, `gpt-6-luna`
  - Fireworks: `kimi-k3`, `kimi-k3-fast`, `glm-5p3`, `glm-5p3-fast`, `glm-5p3-flash`, `deepseek-v4p1-flash`
- **Text-only models:** `glm-latest` and `glm-fast-latest` (GLM 5.3) accept text only. **An image sent to a text-only model in Claude Code can break the session.** Recover with `/rewind`.

### The two registration model options

The registration form offered two options:

- "Nexus Auto — Open and closed weights" (**our choice**)
- "Nexus Auto — Open weights only"

The docs don't use these exact labels. The documented equivalents:

- **Open + closed** is the default behaviour with Claude Code signed in.
- **Open only** is `nexus auto --providers fireworks`, then rerun `nexus claude`.

Sources: https://docs.fireworks.ai/nexus/auto · https://docs.fireworks.ai/nexus/open-models · https://fireworks.ai/product/nexus

---

## 5. Ultra-fast

- Ultra-fast is a Fireworks Serverless mode. "Ultra-fast variants aim for 3-6x generation speed (up to 8x for agentic coding tasks)… not a different model and the quality of the model remains the same."
- Current Ultra-fast models: DeepSeek V4.1 Flash 1017 (GA) and Kimi K3.1 Pro (Preview).
- The buildathon site claims "Ultra-fast models generate code up to 8× faster" (56 s vs 12 s on one hard coding problem). That is **Fireworks' own comparison, not ours.**
- **Buildathon booster:** Ultra-fast is enabled per account by completing daily booster challenges (see §9). It applies to **eligible open-weight calls** only.
- Which Nexus plans include Ultra-fast, and whether `auto` uses it automatically: **NOT FOUND** in the docs.

Sources: https://docs.fireworks.ai/serverless/serverless-modes · https://ultra-fast-buildathon.fireworks.ai/get-ultra-fast

---

## 6. Usage tracking — and how we'll produce submission evidence

| Where | What it shows |
|---|---|
| Claude Code status line (added by `nexus claude`) | Session cost by model, cache share, the model that served the last `auto` turn, tokens/sec, key-expiry warning |
| `nexus claude usage --json` / `--plain` | Local per-session meter (uncached / cached / write / cache% / out); **exportable** |
| Analytics — https://nexus.fireworks.ai/routing | Usage by model / user / API key; cost by model. Closed-model cost is a list-price estimate, not a charge. |
| Savings — https://nexus.fireworks.ai/savings | Total saved vs Claude Opus 5.5 at list price, cache hit rate, "Spend vs Opus 5.5" chart |
| API `POST /v1/accounts/$ACCOUNT_ID/usageSavings:query` | Daily rows by model; `"scope": "SELF"` works for members; available on Pro/Team/Enterprise |

The submission guide asks for exactly what these dashboards show: models used, usage or spend during the build window, and estimated savings. It also wants a note on how the Nexus activity connects to the project.

Plan for the evidence:

1. Take a dated screenshot of Analytics and Savings **every evening, Dec 14–20**, not only at the end.
2. Export `nexus claude usage --json` daily into a private folder **outside the public repo**.
3. Keep `NEXUS_DEVELOPMENT_LOG.md` in the repo: per task, the objective, the files changed, the result and how it was verified. Keep prompts private.
4. Redact the API key, billing and payment details, and unrelated projects before submitting the proof. **Never send an API key as proof.**

Sources: https://docs.fireworks.ai/nexus/metrics · https://docs.fireworks.ai/nexus/estimated-savings · https://docs.fireworks.ai/api-reference/query-usage-savings · https://ultra-fast-buildathon.fireworks.ai/rules

---

## 7. Plans & pricing

| | Pro | Team | Enterprise |
|---|---|---|---|
| Price | $8 / month | $10 / seat / month | Usage-based |
| Models | Nexus Auto + your own Claude/ChatGPT | Same as Pro | + direct open-model access |
| Cap | Included usage on a rolling window plus a monthly reset; **turns pause at the cap** | More per seat | Spend limits (HTTP 402 when hit) |

- The exact included-usage amounts and window lengths are **NOT FOUND**; the plans page renders client-side.
- **Buildathon perk:** everyone who registers gets "7 days of Nexus Pro free, or $40 in credits if you already have a Nexus account."
- The registration email says **approved builders receive a coupon code and redemption instructions on Dec 14.** → **Do not pay for Pro.**

Sources: https://docs.fireworks.ai/nexus/plans · https://docs.fireworks.ai/nexus/usage-limits · https://ultra-fast-buildathon.fireworks.ai/

---

## 8. Runtime use inside the product (optional)

The same endpoints work from application code with a Fireworks key (`fw_...`):

| API | Base URL |
|---|---|
| Anthropic Messages | `https://api.fireworks.ai/inference` |
| OpenAI Chat Completions / Responses | `https://api.fireworks.ai/inference/v1` |

```python
from openai import OpenAI
client = OpenAI(api_key="YOUR_FIREWORKS_API_KEY", base_url="https://api.fireworks.ai/inference/v1")
r = client.chat.completions.create(model="auto", messages=[{"role": "user", "content": "Say pong in one word."}])
print(r.model, r.choices[0].message.content)   # r.model = the model that actually served the turn
```

- A Nexus key works for inference but **not** for platform features such as deployments or fine-tuning.
- On Pro/Team, only `model="auto"` is accepted.
- Whether a Nexus Pro key can call the full `…-ultrafast` router IDs is **NOT FOUND**.

**Decision rule (from the master prompt):** only add runtime inference if the product genuinely needs it. Keep development-time and runtime usage clearly separated in the README and the video.

Sources: https://docs.fireworks.ai/nexus/apis-and-sdks · https://docs.fireworks.ai/serverless/serverless-modes

---

## 9. Competition rules that affect how we use Nexus

From https://ultra-fast-buildathon.fireworks.ai/rules, `/what-to-submit`, `/waiver` and `/get-ultra-fast`, read 2026-12-10.

### Verified usage and judging

- **Verified Nexus use is required for prize eligibility.** "Signup or subscription activation alone is insufficient." The project must use Nexus "for meaningful work on the submitted project", and the entry must explain how.
- **The usage must come from the same email you registered with** (duongnq27.98@gmail.com). An uncorrected mismatch makes the entry ineligible for awards.
- **Token count, spend and estimated savings earn no judging points.** Neither do posting about the event or booster challenges. Don't inflate usage.
- **Judging:**
  - Indie track: Nexus use (required), originality, ambition, and whether it works end to end.
  - Final weights are still **pending**.

### Project timing, eligibility and conduct

- **The project must start on/after Mon Dec 14.** Projects completed before then are ineligible. Credit any prior work and third-party code.
- **Disclose material AI assistance.** Fabricated usage, results or evidence → disqualification.
- **Eligibility:** open worldwide except sanctioned regions; Vietnam is not excluded. You must also be able to use Nexus and your model providers from where you build. Final eligible locations for prizes are still to be published.

### Submission (opens Fri Dec 18 on HackerSquad)

**Due Mon Dec 21 07:59 UTC = 14:59 Vietnam time.**

- Project overview: user, problem, approach.
- Public GitHub repository.
- Every builder, track, coding agent and model option.
- Redacted Nexus dashboard screenshot showing models, usage/spend and estimated savings, plus a note on how the activity connects to the project.
- **Demo video**, in four parts:
  1. The problem
  2. Walkthrough, including how Nexus was used with the coding agent
  3. A working demo with a real input
  4. The line "My favorite feature about Fireworks Nexus is…" plus an example from the build

  Length and caption rules are still pending.

### Booster challenges (optional)

- **Dec 15–19:** one challenge a day, posted at 17:00 UTC (= 00:00 Vietnam time).
- Complete it as a LinkedIn or X post, then submit the link and a screenshot on `/get-ultra-fast`.
- Reviews start at 23:00 UTC daily. Approval enables Ultra-fast on eligible open-weight calls.

### Schedule (UTC)

| Date | Event |
|---|---|
| Mon Dec 14 | Nexus access and coupons go out; live kickoff |
| Tue Dec 15, 17:00 | Live build stream on Discord |
| Wed Dec 16 | Early demos, office hours |
| Thu Dec 17 | Rest day |
| Fri Dec 18 | Submissions open; 17:00 showcase and walkthrough |
| Sat Dec 19 | Self-paced build and demo prep |
| Sun Dec 20 | Submission office hours |
| Mon Dec 21, 07:59 | Submissions due |

---

## 10. Setup checklist for Dec 14 (this Windows machine)

Current state:

- Node v24.12.0 (docs need 22+)
- Git Bash 5.2
- Claude Code 2.1.328 (docs need 2.1.242+)
- Nexus CLI **not installed** yet (`~/.nexus` absent)

Steps:

1. Wait for the approval and coupon email, then redeem the coupon on the **same** Nexus account (duongnq27.98@gmail.com). Confirm the account email in the Nexus account menu.
2. Open **Git Bash** (not PowerShell) and run `curl -fsSL https://nexus.fireworks.ai/install.sh | bash`.
3. Run `nexus login` and choose the Nexus account.
4. Run `nexus claude`. It rewrites `~/.claude/settings.json`; a backup is kept and `nexus claude off` restores it.
5. Start a **new** Claude Code session, pick **Nexus Auto** in `/model`, and check `nexus claude status`.
6. Make a smoke-test turn. Confirm the status line shows the serving model, then confirm it appears in https://nexus.fireworks.ai/routing.
7. Set a calendar reminder for **Dec 20** to re-run `nexus login` (7-day key expiry).
8. Avoid pasting images into Claude Code when a turn may route to GLM (text-only). Describe screenshots in text, or use `/rewind` if it breaks.

**Note:** sessions run *before* `nexus claude` (including this research session) do **not** go through Nexus and do not count as Nexus usage.

---

## 11. Open questions — ask in Discord (#nexus / #office-hours)

1. Confirm that Claude Code turns served by Anthropic models via our own Claude login show up in the Nexus Analytics dashboard as usage, so the proof covers both open and closed turns.
2. Does `auto` automatically use Ultra-fast variants once the booster is approved, or must they be selected?
3. Included usage on the Pro coupon: what are the window and cap? What happens if we hit it mid-build?
4. Can a Pro key call `auto` from the product's runtime code, or should runtime use a separate Fireworks platform key?
5. Final judging weights, video length limits, and prize eligibility for Vietnam.
