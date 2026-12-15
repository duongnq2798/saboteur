# Saboteur Engine Implementation Plan (Days 1–3)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the Saboteur engine. It is a Claude Code Stop hook, plus a `saboteur check` CLI. When an agent says it is done with a Python change, the engine:
- plants bugs in the changed code;
- runs the related tests against each planted bug;
- proves each bug that slipped through with a generated test;
- blocks the agent with plain feedback.

**Architecture:** One async pipeline: gate → scope → baseline (+ inert check) → mutate → execute → prove → verdict.
- Every pytest child process runs with a zero-dependency plugin (`saboteur_plugin`). The plugin:
  - serves planted bugs from memory through a `sys.meta_path` overlay, so files on disk are never touched;
  - records per-test coverage;
  - writes a per-test JSON report that every decision reads.
- The LLM (Fireworks `auto` through the OpenAI SDK) is used for two things: planting realistic bugs, one call per lens, and writing proof tests.
- Each run appends events to a JSONL log and ends with a `summary.json` and a self-contained `report.html`.

**Tech Stack:** Python ≥ 3.11 (the plugin alone supports 3.9+), pydantic 2, openai ≥ 1.40, typer, rich, pytest, git, and uv as the dev tool.

**Spec:** `docs/superpowers/specs/2026-12-10-saboteur-design.md` (v2). Scope and cut order: `MVP_SCOPE.md`. Day-by-day schedule: `IMPLEMENTATION_PLAN.md`.

**Plan files.** This plan is split so that each file stays readable:
- this index: the header, the constraints, the review focus, the file map and the task list;
- [Part 1 — Day 1, Tasks 1–7](2026-12-14-saboteur-engine-part1.md): scaffold, models, git snapshot, scope, runner, overlay, tracer;
- [Part 2 — Day 2, Tasks 8–14](2026-12-14-saboteur-engine-part2.md): related tests, baseline, operators, validation, LLM client, LLM bugs, execution;
- [Part 3 — Day 3, Tasks 15–21](2026-12-14-saboteur-engine-part3.md): proofs, verdict, events and report, gate/intent/session, pipeline, hook and CLI, demo repository.

The web experience (Day 3 evening to Day 5) gets its own plan, written after `DESIGN.md`. The benchmark (Days 5–6) gets its own plan too, written once the bench labels are committed.

## Global Constraints

Every task's requirements include this section.

**Platforms and environment**
- Saboteur requires Python ≥ 3.11. `src/saboteur/_plugin/saboteur_plugin.py` must run on Python **3.9+** with **zero dependencies** beyond pytest: no `X | Y` at runtime, no `match`, no third-party imports.
- Development is on Windows 10. CI runs on `windows-latest` and `ubuntu-latest`. Every path is built with `pathlib`. Every path comparison goes through `saboteur.paths.norm()`, which is `os.path.normcase(os.path.realpath(...))`.
- UTF-8 everywhere. Every `open` / `read_text` / `write_text` passes `encoding="utf-8"`. Every file Saboteur writes uses `newline="\n"`. The CLI reconfigures stdout to UTF-8.

**pytest child processes**
- Every pytest child process gets these isolation flags, exactly:
  `-p no:cacheprovider -p no:randomly -o addopts= -p saboteur_plugin --continue-on-collection-errors --rootdir=<root>`.
  The last flag was added on 2026-12-10: without it, one broken test file stops the whole session.
- Every child environment sets `PYTHONHASHSEED`, `PYTHONIOENCODING=utf-8`, `PYTHONUTF8=1` and `PYTHONDONTWRITEBYTECODE=1`.
- Every child environment drops `PYTEST_ADDOPTS` and `PYTEST_PLUGINS`, and prepends the plugin directory to `PYTHONPATH` with `os.pathsep`.
- On timeout, the whole process tree is killed: `taskkill /T /F /PID` on Windows, `os.killpg` elsewhere. Children start in a new process group (`CREATE_NEW_PROCESS_GROUP` on Windows, `start_new_session=True` elsewhere).
- A mutant run times out after `max(10 s, 3 × baseline test wall time)`. The internal time budget is `time_budget_s = 300`. The Stop hook timeout in the settings is `600`.

**Hooks**
- The SessionStart hook **prints nothing**.
- The Stop hook always exits 0. It prints one of:
  - `{"decision":"block","reason":…}`;
  - `{"systemMessage":…}`;
  - nothing.
- Every internal error becomes a `systemMessage` plus `.saboteur/last-error.log`. It never blocks.
- The block feedback ends with this exact sentence: `Strengthen the tests; don't change the source just to defeat this check. Full report: <path>`.
- The Stop hook config carries `"statusMessage": "Saboteur is testing the tests…"`.
- `saboteur init` writes `.claude/settings.local.json` by default, or `settings.json` with `--shared`, using the absolute path of the executable.

**User-facing words** (terminal output, `systemMessage`, feedback and the report):
- Use these terms: "planted bug", "caught", "slipped through", "N of M", "proven hole", "we couldn't show this matters".
- Never show the word "mutant" to a person. Code identifiers may use it.

**Honesty and safety**
- Every number shown is computed from a run. Nothing is typed by hand.
- Secret-like files (`.env*`, `*secret*`, `*credential*`, `*.pem`, `*.key`) never enter a changeset or a prompt.
- Event logs redact anything that looks like a key.
- Tests never touch the network, except tests marked `live`, which are deselected by default.

**LLM defaults** (spec §6):
- `model = "auto"`
- `base_url = "https://api.fireworks.ai/inference/v1"`
- key from `SABOTEUR_API_KEY`, falling back to `FIREWORKS_API_KEY`
- `max_calls = 60`, `prove_reserve = 0.4`
- `concurrency = 8`, `timeout_s = 30`
- cache on

**Tests**
- Test helpers live in `tests/helpers.py`. Tests that need a project interpreter use `helpers.project_python()`.
- Async code is tested with `asyncio.run(...)`, with no pytest-asyncio.
- Run tests with `uv run pytest <path> -v`.

**Commits**
- Commit after every task with a Conventional Commit message ending in:
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
- Never commit `.env`, keys or `.saboteur/`.

## Review Focus

These five cases are implied by the spec but easy to miss. Each one has a test in the task that owns the code:

1. **The project interpreter has no pytest** (or the configured path is not Python). The check is skipped with a plain reason and never blocks. Tests: Task 5 `test_configured_interpreter_without_pytest_gives_none`; Task 19 `test_missing_interpreter_skips_with_reason`.
2. **Non-ASCII text before an operator on the same line** (Vietnamese text, emoji). Planted bugs land on the right characters, and every mutated file still parses. Test: Task 10 `test_offsets_survive_non_ascii_text`.
3. **The agent's last message ends with a question, or claims nothing.** The Stop hook does nothing: no run, no output. Tests: Task 18 `test_question_or_no_claim_skips`; Task 20 `test_stop_hook_ignores_a_question`.
4. **A test imports a symbol through a package re-export** (`from shop import shipping`, where `shop/__init__.py` imports `shop.pricing`). That test is found as related to a change in `shop/pricing.py`. Test: Task 8 `test_package_reexport_makes_test_related`.
5. **A planted bug or a test hangs, or spawns a child that hangs.** The run ends as `timeout` within the limit, and no process survives. Tests: Task 5 `test_timeout_kills_the_whole_tree`; Task 14 `test_hanging_bug_times_out`.

## File map

```
pyproject.toml                       # Task 1
.github/workflows/ci.yml             # Task 1
scripts/probe_fireworks.py           # Task 1 (Day-1 probe, run by hand)
scripts/demo_setup.py                # Task 21
examples/demo-shop/…                 # Task 21
DEMO.md                              # Task 21
src/saboteur/
  __init__.py  __main__.py           # Task 1
  paths.py  models.py  config.py     # Task 2
  gitsnap.py                         # Task 3
  scope.py                           # Task 4
  pyenv.py  runner.py                # Task 5
  _plugin/saboteur_plugin.py         # Tasks 5 (report), 6 (overlay), 7 (tracer)
  related.py                         # Task 8
  baseline.py                        # Task 9
  mutate/__init__.py textedit.py operators.py   # Task 10
  mutate/validate.py                 # Task 11
  llm.py                             # Task 12
  mutate/llm_mutants.py              # Task 13
  execute.py                         # Task 14
  prove.py                           # Task 15
  verdict.py                         # Task 16
  events.py  report.py               # Task 17
  session.py  gate.py  intent.py     # Task 18
  pipeline.py                        # Task 19
  hook.py  cli.py                    # Task 20
tests/
  helpers.py                         # Tasks 3, 4, 5 (grows)
  test_<module>.py                   # one per task
```

## Task list

| # | Task | Day | Part |
|---|---|---|---|
| 1 | Scaffold, CI, Fireworks probe script | 1 | [1](2026-12-14-saboteur-engine-part1.md#task-1-scaffold-ci-fireworks-probe) |
| 2 | Paths, models, config | 1 | [1](2026-12-14-saboteur-engine-part1.md#task-2-paths-models-config) |
| 3 | Git snapshot (temp index, pin, diff) | 1 | [1](2026-12-14-saboteur-engine-part1.md#task-3-git-snapshot) |
| 4 | Scope: classify files, changed functions, changeset | 1 | [1](2026-12-14-saboteur-engine-part1.md#task-4-scope) |
| 5 | Interpreter detection, runner, plugin report | 1 | [1](2026-12-14-saboteur-engine-part1.md#task-5-interpreter-runner-plugin-report) |
| 6 | Plugin overlay (planted bugs from memory) | 1 | [1](2026-12-14-saboteur-engine-part1.md#task-6-plugin-overlay) |
| 7 | Plugin tracer (per-test lines, import-time lines) | 1 | [1](2026-12-14-saboteur-engine-part1.md#task-7-plugin-tracer) |
| 8 | Related tests (import closure) | 2 | [2](2026-12-14-saboteur-engine-part2.md#task-8-related-tests) |
| 9 | Baseline: flaky, newly failing, inert, uncovered, killers | 2 | [2](2026-12-14-saboteur-engine-part2.md#task-9-baseline) |
| 10 | Text edits and operator bugs | 2 | [2](2026-12-14-saboteur-engine-part2.md#task-10-text-edits-and-operator-bugs) |
| 11 | Bug validation | 2 | [2](2026-12-14-saboteur-engine-part2.md#task-11-bug-validation) |
| 12 | LLM client (budget, cache, JSON repair) | 2 | [2](2026-12-14-saboteur-engine-part2.md#task-12-llm-client) |
| 13 | LLM planted bugs (one call per lens) | 2 | [2](2026-12-14-saboteur-engine-part2.md#task-13-llm-planted-bugs) |
| 14 | Execution and classification | 2 | [2](2026-12-14-saboteur-engine-part2.md#task-14-execution) |
| 15 | Proofs | 3 | [3](2026-12-14-saboteur-engine-part3.md#task-15-proofs) |
| 16 | Verdict and feedback | 3 | [3](2026-12-14-saboteur-engine-part3.md#task-16-verdict-and-feedback) |
| 17 | Events and the plain report | 3 | [3](2026-12-14-saboteur-engine-part3.md#task-17-events-and-plain-report) |
| 18 | Session state, gate, intent | 3 | [3](2026-12-14-saboteur-engine-part3.md#task-18-session-gate-intent) |
| 19 | Pipeline | 3 | [3](2026-12-14-saboteur-engine-part3.md#task-19-pipeline) |
| 20 | Hooks and CLI (`init`, `check`, `hook`) | 3 | [3](2026-12-14-saboteur-engine-part3.md#task-20-hooks-and-cli) |
| 21 | Demo repository and first real loop | 3 | [3](2026-12-14-saboteur-engine-part3.md#task-21-demo-repository-and-first-real-loop) |

**Day-2 pivot check** (Part 2, Task 14, Step 6: a self-contained script on a scratch repository): if fewer than about a third of the LLM planted bugs come out `valid` after two prompt tweaks, follow `MVP_SCOPE.md` §Pivot. Set the default of `MutateSection.llm_bugs` to `False`. Keep newly failing tests, inert tests, uncovered lines and operator bugs with proofs. Keep the LLM only for proofs.
