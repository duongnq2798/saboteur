# Handoff: where the work stands (updated Dec 11, 2026)

> For the next Claude session, on any account. Read this file first, then `IMPLEMENTATION_PLAN.md`.
> Every date is in 2026; times are Vietnam time (UTC+7).

## The project in one line

**Saboteur** is a Claude Code Stop hook for the Fireworks Ultra-fast Buildathon (Indie track, solo).
- When the agent says "done", Saboteur plants small bugs in the Python code the agent changed and runs only the related tests.
- When a planted bug slips past the tests, it writes a test that proves the hole: the test passes on the real code and fails on the bug.
- It then blocks the agent with that feedback, so the agent strengthens its tests.

**Deadlines:**
- Official: Mon Dec 21, 07:59 UTC (14:59 VN).
- Ours: submit by **Sun Dec 20, 22:00 VN**.

## Done (Dec 10–11, planning only, no code yet)

| What | File |
|---|---|
| Design spec v2 | `docs/superpowers/specs/2026-12-10-saboteur-design.md` |
| Engine plan, Tasks 1–21 (index and three parts) | `docs/superpowers/plans/2026-12-14-saboteur-engine.md`, `-part1.md`, `-part2.md`, `-part3.md` |
| Day-by-day schedule, Dec 14–20 | `IMPLEMENTATION_PLAN.md` |
| Scope, cut order, pivot trigger | `MVP_SCOPE.md` |
| UI research (Product Hunt neighbours, galleries, rulings) | `docs/superpowers/notes/2026-12-10-ui-research.md` |
| Background research | `IDEA_RESEARCH.md`, `COMPETITOR_ANALYSIS.md`, `FIREWORKS_NEXUS_RESEARCH.md`, `PRODUCT_POSITIONING.md`, `PRODUCT_STRATEGY.md`, `PROJECT_VISION.md`, `SYSTEM_ARCHITECTURE.md` |

**Decisions already made by the user:**
- The product is Saboteur, Python and pytest first.
- Execution mode is **Subagent-driven** (superpowers:subagent-driven-development): a fresh implementer and a fresh reviewer for each task.
- Mobbin is skipped.
- `DESIGN.md` and the web plan are **not** written early. They stay on Day 3 evening (Dec 16), as scheduled.

**Last plan change (Dec 10):** the proof card shows "your code → 0 · with the bug → 5". To feed it:
- the pytest plugin keeps the first line of each failure (`TestRecord.message`, Task 5);
- `check_candidate` returns the proof's failure line on the bug, which is stored as `Proof.bug_output` (Task 15);
- the plain report prints it (Task 17).

## Next step: Mon Dec 14 morning

Follow **Day 1** in `IMPLEMENTATION_PLAN.md`:
1. The **user** redeems the Nexus coupon that arrives by email on Dec 14. Do not pay for Nexus Pro.
2. Run `nexus login`, start Claude Code with `nexus claude`, choose Nexus Auto, and note the key's expiry, which is 7 days out.
3. Answer the spec's three open questions (§12) and log the answers in `NEXUS_DEVELOPMENT_LOG.md`.
4. Run `git init` and commit the planning documents as "pre-build planning (Dec 10)". **Ask the user before creating the public GitHub repository.**
5. Engine Tasks 1–7 (Part 1), in Subagent-driven mode.

Until Dec 14: **no code, no `git init`, no commits.** Planning documents are the only work allowed.

## Rules that hold the whole week

- **Only the user** accepts terms, redeems coupons, pays, creates accounts and logs in, posts publicly and submits the entry. Claude prepares the text and files.
- **Never fabricate** Nexus usage, benchmark results or traction. Every number comes from a run.
- **Never commit** `.env`, keys or `evidence/private/`. Redact keys, billing and private prompts from screenshots.
- Don't run `nexus claude` or change `~/.claude` settings before Dec 14 without the user's approval.
- **Words on screen:** say "planted bug", "caught", "slipped through", "proven hole". Never "mutant".
- **UI:** follows the premium-product-ui skill. It must be readable by someone who doesn't code: the Story level, the safety-net metaphor and "Replay a slipped bug".
- **Language:** the user writes in Vietnamese; reply in Vietnamese.

## Judging and prizes (read from the official site on Dec 15)

- **Indie track, Open + closed weights:** 1st $11,000, 2nd $4,000, 3rd $3,000. There is also a $10K pool of extra prizes open to projects that miss the podium.
- **What judges look for:** "How well the project uses Nexus (required). Originality, ambition, and whether the build works end to end."
  - No weights are published yet.
  - "Token count, spend, and estimated savings earn no judging points."
- **How we aim for 1st place:**
  - *Use Nexus inside the product, not only to build it.* Saboteur calls `auto` at runtime with the Nexus key (probe on Dec 15: every call succeeded, and some were served by `…-ultrafast`). Say clearly that open models check the code that closed Claude wrote.
  - *Ultra-fast is the reason the loop can run.* A Stop hook has to finish fast enough not to stall the agent. Measure real latency per planted bug and per check in the bench, and put the measured numbers in the video. Never estimate them.
  - *Show the whole loop working.* The agent says "done", Saboteur blocks it with a proof, the agent strengthens its tests and passes. Record one live take.
- **Submission must include:**
  - an overview (user, problem, approach);
  - a public GitHub repository;
  - a demo video in four parts (the problem; the walkthrough, including how Nexus was used; a working demo with a real input; "My favorite feature about Fireworks Nexus is…");
  - builders, track, coding agent and model option;
  - a redacted Nexus dashboard screenshot showing models, usage and estimated savings, plus a short note on how the activity connects to the project;
  - disclosure of AI assistance and prior work.
- **Dates (Vietnam time):**
  - Dec 16, 10:00: live build.
  - Dec 17, 09:00: early demos. A good chance to get feedback.
  - Dec 18: the submission form opens.
  - Dec 19, 10:00: submission walkthrough.
  - Dec 21, 01:00: submission office hours.
  - Dec 21, 14:59: deadline.
- **Runtime key (corrected Dec 15):** `SABOTEUR_API_KEY` is the **Nexus API key**, not a serverless key.
- **Nexus for the coding agent:** scoped to this project only, through `.claude/settings.local.json` (gitignored). Never run `nexus claude` or turn on the Desktop toggle, because both apply to every project on the machine. Analytics confirmed usage on Dec 15.

## Progress log

Update this table at the end of each day, together with the one in `IMPLEMENTATION_PLAN.md`.

| Date | Done | Next |
|---|---|---|
| Dec 10 | Spec, engine plan, schedule, UI research | Wait for Dec 14 |
| Dec 11 | UI research finished (Mobbin skipped); this handoff file | Day 1 setup on Dec 14 |
