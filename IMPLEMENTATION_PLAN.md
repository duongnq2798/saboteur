# Implementation Plan — Saboteur (Dec 14–20, 2026)

> The day-by-day schedule. Times are Vietnam time (UTC+7).
> **Deadline:** Mon Dec 21, 07:59 UTC = **14:59 VN**.
> **Our own deadline:** submit by **Sun Dec 20, 22:00 VN**, which keeps about 17 hours spare.

**What to build and how:**
- Engine: [the engine plan](docs/superpowers/plans/2026-12-14-saboteur-engine.md), with Tasks 1–21 split across Parts 1–3.
- Spec: [design spec v2](docs/superpowers/specs/2026-12-10-saboteur-design.md).
- Scope, cut order and pivot: [MVP_SCOPE.md](MVP_SCOPE.md).
- Two more plans are written during the week, each with superpowers:writing-plans and each reviewed by the user:
  - **web**, on Day 3 evening, after `DESIGN.md`;
  - **bench**, on Day 5 morning, after the labels are committed.

**Execution mode:** **Subagent-driven**, chosen by the user on Dec 10. This uses superpowers:subagent-driven-development.
- A fresh subagent implements each task.
- A fresh reviewer checks that task before the next one starts.
- A review of the whole branch runs at the end of each plan.

## Rules for the whole week

1. **Nothing is built before Dec 14.** The planning documents dated Dec 10 are committed on Day 1 as one commit, "pre-build planning (Dec 10)", and the README discloses them as pre-build planning.
2. **TDD and small commits.** Each task in the engine plan ends with a commit. Push at the end of every task group, and check that CI is green on Windows and Ubuntu.
3. **Honest numbers.** Every number in the README, the report, the video and the submission is computed by a run. Never type usage, benchmark results or traction by hand.
4. **Secrets.**
   - Never commit `.env`, keys or `evidence/private/`.
   - Never paste a key into a prompt, a file in the repo or a screenshot.
   - Redact the API key, billing, payment details and unrelated projects from every screenshot.
5. **Only the user does these:**
   - accepting terms;
   - redeeming coupons and paying;
   - public posts, including booster challenges;
   - submitting the entry.

   Claude prepares the text and the files, and the user clicks.
6. **End of each day:** run the daily routine below, update this file's checkboxes, and note anything carried over.

## Daily routine (every evening, Dec 14–20)

- [ ] `nexus claude usage --json > evidence/private/usage-YYYY-MM-DD.json` (the folder is gitignored).
- [ ] Dated screenshots of Nexus **Analytics** and **Savings**, saved to `evidence/private/` and redacted before any use.
- [ ] One entry in `NEXUS_DEVELOPMENT_LOG.md` per task group. Each entry gives:
  - the objective;
  - the files changed;
  - the result;
  - how it was verified;
  - the `served_model` values seen.

  Prompts stay private.
- [ ] `uv run pytest -q` is green. Push, and check that CI is green.
- [ ] Optional: the booster challenge appears at 17:00 UTC (00:00 VN), Dec 15–19. It is a public post, so the user decides and posts it. It earns no judging points.

---

## Day 1 — Mon Dec 14: setup and the core mechanics

**Morning (setup, about 2 hours)**
- [ ] The user redeems the Nexus coupon from the Dec 14 email. **Do not pay for Pro.**
- [ ] `nexus login`, then start Claude Code with `nexus claude`, choose Nexus Auto, and check the status line. Note the key's expiry date, which is 7 days out.
- [ ] Resolve the spec's three open questions (§12), and record the answers in `NEXUS_DEVELOPMENT_LOG.md`:
  1. Can a Nexus key make runtime calls from a CLI or hook, and what is the cap?
  2. Does `auto` accept a JSON `response_format`, and how fast and reliable is it?
  3. Do turns served by Claude show up in Nexus Analytics?
- [ ] **Key fallback.** If the Nexus key cannot be used at runtime, the user creates a Fireworks serverless key and sets `SABOTEUR_API_KEY` in the user environment, never in a file. Saboteur then uses an explicit open model instead of `auto`.
- [ ] `git init`. Commit the planning documents as "pre-build planning (Dec 10)". Create the public GitHub repository and push. Creating the repository is the user's account action, so confirm it first.
- [ ] Create `NEXUS_DEVELOPMENT_LOG.md` and `evidence/private/`, which is gitignored.

**Day (engine Part 1)**
- [ ] Task 1: scaffold and CI. Then run `scripts/probe_fireworks.py` in all four modes, and set `llm.response_format` from the result.
- [ ] Task 2: models and config.
- [ ] Task 3: git snapshot.
- [ ] Task 4: scope.
- [ ] Task 5: interpreter and runner.
- [ ] Task 6: import overlay.
- [ ] Task 7: tracer.

**Day 1 is done when:**
- the plugin serves a planted bug from memory;
- it records the lines each test ran;
- it writes per-test JSON on Windows and in CI on Ubuntu;
- `uv run pytest -q` is green.

**If behind:** Task 7 can spill into Day 2 morning. Tasks 1–6 cannot.

## Day 2 — Tue Dec 15: from a change to planted bugs and results

- [ ] Task 8: related tests.
- [ ] Task 9: baseline, including newly failing, flaky, uncovered and inert tests.
- [ ] Task 10: operator bugs.
- [ ] Task 11: validation.
- [ ] Task 12: the LLM client, then its live test. Log the `served_model`.
- [ ] Task 13: LLM bugs.
- [ ] Task 14: execution.
- [ ] **Pivot check** (Part 2, Task 14, Step 6). Count how many LLM bugs are valid, and log the counts.
  - If fewer than about a third are valid after two prompt tweaks, set `MutateSection.llm_bugs = False`. The product is then operator bugs plus LLM proofs (`MVP_SCOPE.md`, pivot trigger).

**Day 2 is done when:** on a real edit of the shop fixture, each planted bug ends as caught, slipped through, not counted, or timed out, with statuses read from the per-test JSON.

**If behind:**
- Keep Task 13 to two lenses (`boundary` and `requirement`), and finish the others on Day 3 morning.
- Never skip Task 14.

## Day 3 — Wed Dec 16: the loop closes

**Day (engine Part 3)**
- [ ] Task 15: proofs.
- [ ] Task 16: verdict and feedback.
- [ ] Task 17: events and the plain report.
- [ ] Task 18: session, gate and intent.
- [ ] Task 19: pipeline.
- [ ] Task 20: hooks and CLI.
- [ ] Task 21: demo repository and end-to-end test.
- [ ] **First real loop** (Task 21, Step 5): Claude Code through Nexus, the scripted loyalty task, and Saboteur blocking or passing. Log the facts only.

**Evening (design for the web)**
- [ ] Write `DESIGN.md` with the premium-product-ui standard. It covers:
  - the safety-net metaphor and its state table;
  - the type voices;
  - colour tokens with contrast checks;
  - motion tokens;
  - the "Replay a slipped bug" interaction;
  - the three levels of detail;
  - the copy vocabulary;
  - the budgets.
- [ ] Write `docs/superpowers/plans/2026-12-16-saboteur-web.md` with superpowers:writing-plans. The user reviews it before Day 4 starts.

**Day 3 is done when:**
- `saboteur check` and the Stop hook work end to end on the demo repository;
- a weak test gets blocked with a proof;
- the agent can close the hole in round 2;
- CI is green.

**If behind:** P0 cannot be cut. Move the `DESIGN.md` evening work to Day 4 morning and squeeze the Day 4 web work (Story level first).

## Day 4 — Thu Dec 17: the Story level of the web experience (never cut)

- [ ] Replace `report.py`'s template with the web app. Keep `write_report(run_dir, verdict, events_path)` and the embedded `saboteur-data` contract (Task 17).
- [ ] **Story level:**
  - the net drawn from the real coverage map;
  - one headline sentence;
  - three numbers: caught, slipped through, proven holes;
  - the next action.
- [ ] **"Replay a slipped bug":**
  - the bug token rises and falls in slow motion, naming each test that ran and didn't notice;
  - then the proof thread is woven in and catches it;
  - keyboard: Enter replays, the arrow keys move between bugs;
  - reduced motion becomes 120 ms crossfades.
- [ ] `saboteur replay <run_id>` opens that run's `report.html`.
- [ ] Playwright smoke test: a fixture run renders, a slipped bug replays and the details open. Run axe on the Story level.
- [ ] Screenshots at 390, 768 and 1440 px. Read every word on screen.

**Day 4 is done when:** someone who doesn't code can open `report.html`, offline, and say in 60 seconds:
1. what was checked;
2. what slipped through;
3. why to trust it.

## Day 5 — Fri Dec 18: the benchmark labels, then the P1 web work (submissions open)

**Morning: commit the benchmark labels first**
- [ ] Write 10–12 tasks under `bench/tasks/`. Each task has:
  - a function;
  - a plain requirement;
  - one agent-style test file with one known defect class (inert, missing boundary, no assertion, over-mocked, special-cased, assertion removed);
  - a good test file as the negative control.
- [ ] **Commit `bench/labels.json` before any results exist.**
- [ ] Write `docs/superpowers/plans/2026-12-18-saboteur-bench.md`, which covers the `saboteur bench` runner, the metrics and the two variants (operators only, and operators plus LLM).

**Afternoon: P1 work, in this order**
- [ ] **Map level** of the web report (P1-1).
- [ ] **Tamper scan:** the two high-severity rules (P1-3).
- [ ] **Technical details level**, then `saboteur watch` with live SSE and timeline scrubbing with chapters.

**Day 5 is done when:** the labels are committed and the Map level works.

**If behind:** follow the cut order in `MVP_SCOPE.md`. Live SSE and scrubbing go first, and replay through `report.html` alone is enough.

## Day 6 — Sat Dec 19: proof that it works

- [ ] Run the benchmark with both variants. Write `bench/RESULTS.md` from the run output only. It includes:
  - the share of holes detected;
  - false blocks on good tests;
  - proven holes;
  - the share of invalid and unproven planted bugs;
  - wall clock;
  - LLM calls and the served models;
  - the stated limitations (we wrote the suite ourselves, with AI help).
- [ ] Add 1–2 real open-source commits as qualitative examples, if time allows.
- [ ] Write the README:
  - what Saboteur does, in three sentences;
  - install;
  - `saboteur init`;
  - a screenshot of the Story level;
  - benchmark results linked to `bench/RESULTS.md`;
  - limitations;
  - a Nexus section with development and runtime usage clearly separated;
  - the AI-assistance disclosure.
- [ ] Final review against the premium-product-ui standard:
  - screenshots at three widths;
  - axe;
  - reduced motion;
  - read every word;
  - no "mutant" on screen.
- [ ] **Record the live loop** (`DEMO.md` recording checklist):
  - Claude Code through Nexus is blocked, strengthens its tests and passes;
  - one unedited take;
  - keep the run folder.

**Day 6 is done when:** the README, the benchmark results and the raw recording all exist and are honest.

## Day 7 — Sun Dec 20: submission materials (submit by 22:00 VN)

- [ ] **Morning: `nexus login` again**, because the Dec 14 key expires after 7 days. Check that `nexus claude` still works.
- [ ] Demo video, in four parts:
  1. the problem;
  2. the walkthrough, including how Nexus was used with the coding agent;
  3. the working demo with a real input, from the recorded live loop;
  4. "My favorite feature about Fireworks Nexus is…" with an example from the build.

  Check the length and caption rules on the submission page first.
- [ ] A redacted Nexus Analytics and Savings screenshot, plus a short note on how that activity connects to the project.
- [ ] Final daily routine and final `NEXUS_DEVELOPMENT_LOG.md` entry.
- [ ] Draft the submission text in `SUBMISSION.md`. It covers:
  - the overview (user, problem, approach);
  - the repository link;
  - builder, track, coding agent and models;
  - the evidence;
  - the video link.
- [ ] **The user submits on HackerSquad.** Claude does not submit.
- [ ] Buffer: Mon Dec 21 until 14:59 VN, for emergencies only.

---

## Progress log

| Date | Planned | Done | Carried over | Notes |
|---|---|---|---|---|
| Dec 14 | Setup, Tasks 1–7 | | | |
| Dec 15 | Tasks 8–14, pivot check | | | |
| Dec 16 | Tasks 15–21, first loop, DESIGN.md, web plan | | | |
| Dec 17 | Web: Story level and replay | | | |
| Dec 18 | Bench labels, bench plan, Map, tamper, details and live | | | |
| Dec 19 | Bench run, README, review, recording | | | |
| Dec 20 | Re-login, video, evidence, submission | | | |
