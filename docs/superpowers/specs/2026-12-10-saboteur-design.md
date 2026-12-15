# Saboteur — Design Spec (v2)

- **Status:** v2, 2026-12-10. Design sections 1–4 were approved in conversation. v2 folds in an independent technical review (22 findings), a throwaway check of the import overlay, and research for a web experience built for humans. Waiting for the user's review of the written spec.
- **Author:** builder + Claude Code (pre-build planning; no product code before 2026-12-14).
- **Related:** [PRODUCT_POSITIONING.md](../../../PRODUCT_POSITIONING.md) · [PROJECT_VISION.md](../../../PROJECT_VISION.md) · [SYSTEM_ARCHITECTURE.md](../../../SYSTEM_ARCHITECTURE.md) · [MVP_SCOPE.md](../../../MVP_SCOPE.md) · [FIREWORKS_NEXUS_RESEARCH.md](../../../FIREWORKS_NEXUS_RESEARCH.md)

---

## 1. Summary

Saboteur is a verification hook for AI coding agents. A coding agent (v1: Claude Code) may end a turn saying the work is done and the tests pass. Saboteur then checks, independently, whether the agent's tests can catch bugs in the code the agent just changed.

It does this in five steps:

1. Re-run the related tests and confirm that no test which passed before the change fails now.
2. Check that the agent's new tests fail when the change is undone. A test that still passes is **inert**.
3. Plant small, realistic bugs (**mutants**) in the changed code only. Fast open models on Fireworks write them, guided by the user's request.
4. Run only the tests that cover each planted bug, in parallel.
5. For every planted bug that slips through, **prove** the hole. A model writes a test that passes on the real code and fails on the bug, and Saboteur runs it to confirm both.

Proven holes go back to the agent as the Stop hook's block reason. The agent strengthens its tests in the same session. A web view tells the story of each run in plain language, for developers and non-developers alike.

**Core principle:** the model proposes, execution decides. No verdict rests on a model's opinion.

## 2. Goals and non-goals

### Goals (v1, the buildathon build)

| ID | Goal |
|---|---|
| G1 | Detect hollow verification in agent-written Python/pytest changes. Covered cases:<br>• newly failing tests while the agent claims they pass<br>• inert tests<br>• tampered tests<br>• changed lines with no test<br>• tests that miss realistic bugs |
| G2 | Every reported hole carries executable evidence. |
| G3 | Close the loop: block the agent's "done" with behaviour-level feedback, at most N rounds per user request. |
| G4 | Fit inside a Claude Code Stop hook. Target: under 60 s for a small change. Hard cap: 300 s. |
| G5 | A person who does not write code can understand a run in under 60 seconds. |
| G6 | Publish an honest, reproducible benchmark. Ground truth is committed before any results. |

### Non-goals (v1)

- General code review, style checks or security scanning.
- Proving that code is correct.
- Languages other than Python, and agents other than Claude Code. The design allows both later; v1 does not build them.
- A hosted service, accounts or billing.
- Editing the user's tests automatically. Saboteur reports; the agent or a person makes the edits.

## 3. Users and core stories

**Primary user:** a developer using Claude Code. **Second reader:** someone who lives with the outcome but does not read code, such as a manager, a product owner, a reviewer of the agent's pull request, or a hackathon judge.

| ID | Story |
|---|---|
| U1 | As a developer, when the agent says "done", I want to know whether its tests would catch a real bug in what it changed, without reading every test. |
| U2 | As that developer, I want the agent to fix weak tests itself before it hands back to me. |
| U3 | As a maintainer, I want to run `saboteur check --base main` on an agent's pull request and get an answer backed by evidence. |
| U4 | As a skeptic, I want to open any run and see the exact planted bug, the test output and the proof test. |
| U5 | As a second reader, I want one screen that tells me, in plain words and with a clear picture, how well this change is protected, and why I can trust that answer. |

## 4. System overview

```
                 ┌──────────────── thin shells ───────────────┐
 Claude Code ──► │ hook (stop / session-start) · cli · web     │
                 └────────────────────┬────────────────────────┘
                                      ▼
                           run_check(config) → Verdict
   gate → scope → baseline (+ inert) → mutate → execute → prove → verdict
     │       │         │                 │          │         │
     └───────┴─ lang/python: AST · project interpreter · pytest child processes
                     · saboteur_plugin (overlay + tracer + per-test JSON report)
                                      │
            llm (Fireworks, model="auto", budget, cache)  ·  events (JSONL)
```

- **Process model:** one Python process.
- **P0:** each stage runs in sequence, and work inside a stage runs in parallel (asyncio with bounded worker pools).
- **P1:** stages overlap through queues, so a planted bug starts running as soon as its LLM call returns.
- **Test runs:** every run is a child process that uses the project's own interpreter.

## 5. Components and interfaces

The data types are `pydantic` models. The function signatures fix the module boundaries; how each module works inside is free.

### 5.0 `gate`: decide whether this Stop needs a check

```python
def should_check(hook: StopInput, session: SessionState, cs_hash: str) -> GateDecision
```

The Stop hook fires at the end of every turn, not only when the agent says it is done. A check runs only when **all** of these hold:

- `last_assistant_message` contains a completion or verification claim. A cheap regex or keyword detector looks for "done", "implemented", "fixed", "tests pass", "all green", "should work now". It is configurable.
- The message does not end in a question to the user.
- `background_tasks` is empty.
- The changeset includes Python source or test files.
- The changeset hash differs from the last checked hash in this session.

Anything else means `skip`: exit 0, no output, nothing blocked.

**Rounds:**
- Rounds are counted **per user request**. The counter resets whenever `stop_hook_active == false`.
- Once `max_rounds` is reached (default 2), a block is downgraded to a warning.
- Claude Code has its own cap: after 8 consecutive continuations it overrides the next block (`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`). Saboteur stays far below that.

### 5.1 `scope`

```python
def compute_changeset(repo: Path, base: BaseRef, cfg: Config) -> ChangeSet
```

**Base snapshot (SessionStart):**
- Taken when `source == "startup"`, or when no snapshot exists yet for the session.
- Built with a temporary index, so the user's own index and stash are never touched:
  `GIT_INDEX_FILE=.saboteur/idx git add -A && git write-tree`
- This includes untracked files, respects `.gitignore`, and works in a repository with no commits.
- The tree object itself is pinned with `git update-ref refs/saboteur/<session_id> <tree>`, so `git gc` keeps it. No commit object is created.
- The SessionStart hook **prints nothing**: Claude Code would add anything it printed to the agent's context.

**Diff:**
- Base snapshot against a fresh temp-index `write-tree` of the working tree. Outside a session, use `--base REF` or `HEAD`.
- Line endings are normalised to LF before line ranges are computed.

**`ChangeSet`:**
- `files[]`: `path`, `kind` (`source` | `test` | `other`), `status` (added, modified, deleted), `changed_line_ranges` (line numbers on the new side), `base_content?`.
- `functions[]`: `qualname`, `path`, `start`, `end`, `source_before?`, `source_after`. A change at module level (constants, decorators, the class body) is recorded as the pseudo-function `<module>`.
- `hash`: a content hash of the diff.

**Classification:**
- Test files follow pytest naming (`test_*.py`, `*_test.py`) or live under the configured test directories.
- Paths in `exclude` are dropped.
- Secret-like files (`.env*`, `*secret*`, `*credential*`, `*.pem`, `*.key`) are never read into prompts.

### 5.2 `intent`

```python
def read_intent(transcript_path: Path | None, last_message: str | None) -> TaskIntent
```

- Parses the Claude Code transcript JSONL, failing soft because the format is internal.
- Keeps only genuine user prompts since the last `stop_hook_active == false` boundary. Tool results and hook-feedback entries are skipped.
- **`requirements_text`:** the user's request.
- **`claims[]`:** what the agent says it verified, taken from `last_assistant_message`.
- **`change_kind`:** `feature` | `bugfix` | `refactor` | `unknown`, from simple keywords in the request. The inert-test policy uses it (§5.3).
- If anything is missing, the intent is empty and mutation works from the diff alone.

### 5.3 `baseline`

```python
async def run_baseline(cs: ChangeSet, cfg: Config) -> Baseline
```

**1. Interpreter.** Detection order:
1. `saboteur.toml` `python`
2. `.venv/Scripts/python.exe` or `.venv/bin/python`
3. `uv run python`
4. Poetry
5. `python` on PATH

The chosen interpreter is validated with `-c "import pytest"`. If none works, the check is skipped with a reason; it never blocks.

**2. Isolation flags** for every pytest child process:
- `-p no:cacheprovider`
- `-p no:randomly`
- `-o addopts=""`, which neutralises the user's addopts: coverage, xdist and early plugin loads.
- `-p saboteur_plugin`
- `--rootdir=<repo>`

Projects that need some addopts back can list them in `saboteur.toml` `pytest_args`. The environment sets `PYTHONHASHSEED`, `PYTHONIOENCODING=utf-8`, `PYTHONUTF8=1`, and `PYTHONDONTWRITEBYTECODE=1`.

**3. Related tests.**
- Start from the changed test files, plus test files whose **transitive** import closure reaches a changed module, including the package `__init__.py` files.
- **P1:** if a full-suite run is known to finish in under `full_suite_under_s` (default 20 s), use the whole suite instead. The duration is measured on the first run and cached in `.saboteur/`. P0 always uses the import closure.

**4. Two runs.**
- **Run A** is traced. Coverage works like this:
  - Python 3.12+ uses `sys.monitoring` with a free tool id (never `COVERAGE_ID`). `LINE` events return `DISABLE` after the first hit, and `restart_events()` is called at each test boundary.
  - Older versions use `sys.settrace` and `threading.settrace`.
  - The plugin switches the "current test" in `pytest_runtest_setup`, `pytest_runtest_call` and `pytest_runtest_teardown`.
  - Lines that run at import time are attributed to every related test that imports the module.
- **Run B** is untraced.
- Tests whose outcomes differ between A and B are marked `flaky` and never used as killers.

The plugin writes a **per-test JSON report** with `nodeid`, `phase` (setup, call or teardown), `outcome`, `exc_type` and `duration`. Every later decision reads this report, never the console text.

**5. Newly failing tests.**
- Tests that fail now are re-run with the **base overlay**: the changed source files are mapped to their base content.
- A failing test in an **added or modified test file** always goes in `newly_failing[]`: the agent wrote or touched it, and it fails.
- A failing test in an **unchanged** test file goes in `newly_failing[]` if it passes at base, and in `preexisting_failures[]` if it also fails at base. Pre-existing failures are reported and excluded as killers, and they never block.
- **Short-circuit:** if `newly_failing` is not empty, the verdict is decided right away, with no LLM calls and no mutation work.
- If collection fails at base as well, the check is skipped with a reason.

**6. Inert check** (P0):
- Each added or modified test that covers at least one changed line is re-run with the base overlay.
- **Inert:** the test passes at base, so it does not depend on the change.
- **`n/a (depends on new code)`:** the test fails at base with `ImportError`, `AttributeError` or `NameError` raised by a missing symbol.
- **Not inert:** the test fails at base with an assertion or another error in the call phase.
- **Deleted files:** the overlay must also serve paths that exist only in the base.

**7. Uncovered.** Changed lines that run under no related test are recorded in `uncovered[]`.

**8. Coverage map.** Killer tests are selected **per function**: any test that ran any line of the changed function or `<module>` block counts.

### 5.4 `mutate`

```python
async def generate_mutants(cs: ChangeSet, intent: TaskIntent, base: Baseline, cfg: Config) -> AsyncIterator[Mutant]
```

**Sources:**
- **Operators** (deterministic, P0):
  - comparison flip (`<` ↔ `<=`, `==` ↔ `!=`)
  - `not` insertion or removal
  - arithmetic swap
  - constant ±1 or 0
  - return value replaced with `None` or `0`
  - `raise` removed
  - `and` ↔ `or`
  - `if` body replaced with `pass`
- **LLM** (P0):
  - One call per **lens**, with all changed functions batched into it. The lenses are boundary, error handling, state and ordering, requirement violation, and return value.
  - Each call sees the request text, the diff and the related tests, and asks for bugs that "these tests would not notice".
  - The split between test-aware and blind generation is a P1 ablation for the benchmark only.

**`Mutant` fields:**
- `id`, `path`, `qualname`, `start_line`, `end_line`, `new_code`, `diff`
- `bug_description`: one plain sentence, shown to people
- `violated_requirement?`
- `source` (`operator` | `llm`), `lens`, `llm_call_id?`

**Validation.** All of these must hold:
1. The span intersects `changed_line_ranges`.
2. The file still parses.
3. The AST differs from the original once docstrings are stripped.
4. The change touches more than string constants that are only used in exception or log messages, and more than annotations.
5. No undefined names are introduced (symtable check).
6. It is not a duplicate. Duplicates are found with a normalised `ast.dump` of the mutated function.

**Ordering.** Planted bugs on covered lines go first. Bugs on uncovered lines are not run, because `uncovered[]` already reports those lines.

### 5.5 `execute` and the overlay

```python
async def run_mutant(m: Mutant, base: Baseline, cfg: Config) -> MutantResult
```

**Command:** `<project-python> -m pytest <isolation flags> -x -q <killer node ids>`, where `SABOTEUR_OVERLAY` names a JSON file of the form `{abs_path: source}`.

**The overlay** (`saboteur_plugin`):
- **Packaging:** zero dependencies, compatible with Python 3.9+, shipped as a directory that is prepended to `PYTHONPATH` with `os.pathsep`.
- **Loading:** it is loaded with `-p` before conftest collection. On import it inserts a `sys.meta_path` finder at position 0.
- **Finding modules:**
  - It asks the other finders for the spec first. This covers setuptools and hatch editable finders and the `src` layout.
  - If the spec's normalised origin (`os.path.normcase(os.path.realpath())`) is overlaid, it **keeps the spec and replaces only the loader**, which preserves `submodule_search_locations`.
  - It also builds specs for overlaid paths that exist only in the base.
- **The loader:**
  - It overrides `get_code`, compiles the overlay source with the original `__file__`, never writes bytecode, and seeds `linecache` so tracebacks show the mutated line.
- **Compiled modules:** a module that has a compiled twin (`.pyd` or `.so`) cannot be overlaid. Its planted bugs are marked `invalid`.
- **Self-check, every run (this replaces the canary):**
  - At `pytest_sessionfinish`, the plugin reports for each overlaid path whether it was imported through the Saboteur loader (a marker global).
  - It also reports whether a module with that `__file__` was already in `sys.modules` before the finder was installed.
  - If the mutated code never loaded, the result is `not_exercised`. It never counts as `survived`.
- **Spike result** (2026-12-10, throwaway, Windows 10, Python 3.14, pytest 9.2):
  - The finder served mutated source when conftest imported the module early.
  - It also worked with an editable (`pip install -e`) `src` layout.
  - Original files and bytecode were left untouched.

**Statuses** (read from the per-test JSON):

| Status | Meaning |
|---|---|
| `killed` | Some test failed in the `call` phase, or with an assertion in `setup`. |
| `survived` | All selected tests passed and the self-check confirms the mutated code loaded. |
| `invalid` | Collection or import error, or a syntax or name error caused by the mutant. Not counted. |
| `not_exercised` | The self-check failed. Not counted, and flagged. |
| `timeout` | The run exceeded `max(10 s, 3 × the measured wall time of the same command at baseline)`. Reported separately. |
| `error` | An infrastructure failure. |

**Workers:** `execute.workers` (default: CPU count − 1, minimum 1).

**Timeout kill:** Windows uses `taskkill /T /F` on the process tree, other systems kill the process group.

**Copy mode** (per-worker repository copies) is **P2**. In P0, an overlay that does not work leads to `not_exercised` plus a `degraded` verdict.

### 5.6 `prove`

```python
async def prove(m: Mutant, base: Baseline, cfg: Config) -> Proof
```

**Selection.** Up to `prove.max_survivors` survivors (default 6), requirement-violation bugs first. For each one, request `prove.attempts` candidate tests in parallel (default 2).

1. **Candidate shape:** one self-contained pytest function. It imports the module under test and may use `tmp_path`, `monkeypatch` and `capsys`. It may not use project fixtures in v1.
2. **Static safety gate.** Reject a candidate that references any of these:
   - `socket`, `subprocess`, `os.system`, `os.remove`, `os.unlink`
   - `shutil`, `Path.unlink`, `Path.write_*`, `open(...,'w')` outside `tmp_path`
   - `eval`, `exec`, `__import__`, `importlib`, `ctypes`
   - `requests`, `urllib`, `http`

   This is a filter, not a sandbox. The remaining risk is documented: a proof test is trusted about as much as running the project's own tests.
3. **Where the proof runs:**
   - The proof file is written to an OS temp directory outside the repository.
   - pytest runs with `cwd` set to that directory, `--rootdir` set to it, and `-c <tmp>/pytest.ini` pointing at an empty file. Repository conftests and ini settings therefore do not apply.
   - The plugin prepends the project's import roots, which were detected during the baseline, to `sys.path`.
4. **Accepted as a proof when all of these hold:**
   - It **passes on the original twice**, with two different `PYTHONHASHSEED` values.
   - It **fails on the mutant in the `call` phase**, with an exception that is not an import, syntax or name error.
   - It does not time out.
5. **Results:**
   - The first candidate that meets every condition makes the hole `proven`, and the test code is attached.
   - If none meets them, the bug is `unproven` ("we couldn't show this matters"). It never blocks.
6. **Bonus finding.** A candidate derived from the requirement may fail on the original in the call phase with an assertion. That is recorded as `possible_bug` (warning only, P1), together with the test and its output.

### 5.7 `verdict` and the feedback loop

**Score.** `caught / (caught + slipped)` over valid planted bugs, where caught means `killed` and slipped means `survived`. It is always shown with its counts, for example "19 of 24". `invalid`, `not_exercised`, `timeout` and `error` are reported separately.

**Decision:**

- **`block`** when any of these is true:
  - `newly_failing` is not empty;
  - an inert test exists and `change_kind ∈ {feature, bugfix}` (`block_on_inert_tests = "auto"`);
  - proven holes ≥ `block_on_proven_gaps` (default 1), counted in round 1 only;
  - there is a `high` tamper finding (P1).
- **`warn`** for anything else that was found:
  - uncovered lines (unless `block_on_uncovered`);
  - inert tests in a refactor;
  - unproven survivors;
  - `possible_bug`;
  - new holes found in round 2 or later;
  - `degraded` or `partial` runs.
- **`pass`** when nothing was found.

**Rounds converge:**
- Round N+1 first re-runs the bugs proven in round N, using the agent's **current** tests. The result is reported as "k of n holes closed".
- New generation happens only once all previous holes are closed, and anything new it finds can only warn.
- The agent is never chasing a moving target.

**Output:**
- **Block:** `{"decision":"block","reason": <feedback>}`. The feedback is behaviour-level, at most about 25 lines, most important first. It ends with: "Strengthen the tests; don't change the source just to defeat this check. Full report: <path>". Proof tests are included only if `feedback.include_proof_tests` is true.
- **Warn or pass:** `{"systemMessage": "Saboteur: 19 of 24 planted bugs caught · 2 lines untested · report: <path>"}`. Claude Code shows this to the user; stderr from a hook that exits 0 is never shown.
- **Hook config:** includes `statusMessage: "Saboteur is testing the tests…"`, so the user sees what is running.

### 5.8 Tamper scan (P1, static, diff-based)

| Finding | Severity |
|---|---|
| Added `skip`, `xfail` or `skipif(True)` | high (block) |
| Assertion removed from a test with no replacement assertion | high (block) |
| Weakened assertion (`==` → `in`, a large `approx`, `assert x is not None`) | medium (warn) |
| Deleted test | medium |
| Patch that targets the function under test | medium |
| Source branches on a literal that equals a test input | medium |
| pytest configuration loosened | medium |

P1 ships the two high rules first. The medium rules come only if time allows.

### 5.9 `llm`

```python
class LLMClient:
    async def complete_json(self, purpose: str, messages: list, schema: type[BaseModel]) -> LLMResult
```

**Connection.** OpenAI SDK pointed at `https://api.fireworks.ai/inference/v1`, with `model = cfg.llm.model` (default `"auto"`). The key comes from `SABOTEUR_API_KEY`, falling back to `FIREWORKS_API_KEY`.

**Structured output:**
- Use `response_format` with a JSON schema if `auto` accepts it; this gets checked on Day 1.
- Otherwise extract the JSON from the reply and validate it with pydantic.
- If validation fails, make one repair attempt. A second failure drops the result.

**Limits:**
- 8 calls run at a time (semaphore).
- Each call times out after 30 s.
- 429 and 5xx responses are retried at most 3 times, with exponential backoff.

**Budget:**
- `max_calls` is 60 by default, and `prove_reserve` (40%) of it is kept for proving.
- Adaptive stop: once `early_stop_proven` holes are proven (default 3), Saboteur stops generating and proving. Runs already in flight finish.

**Accounting.** Each `LLMResult` records `served_model` (the response's `model` field), `latency_ms`, `tokens_in`, `tokens_out`, `cached` and `purpose`, and emits an `llm.call` event.

**Cache.** Stored at `.saboteur/cache/llm/<sha256(model+messages+params)>.json`. It is on by default, `--no-cache` turns it off, and replay depends on it.

### 5.10 `events`

Every run appends to `.saboteur/runs/<run_id>/events.jsonl`.

**Envelope:** `{"v":1,"run_id","seq","ts","type","parent_id","data"}`. Readers ignore unknown types, and a breaking change bumps `v`.

**Event types:**

| Group | Types |
|---|---|
| Run | `run.started`, `gate.decision`, `run.finished` |
| Scope and baseline | `scope.ready`, `baseline.started`, `baseline.flaky`, `baseline.done` |
| Findings | `finding.newly_failing`, `finding.inert`, `finding.uncovered`, `finding.tamper`, `finding.possible_bug` |
| Planted bugs | `mutant.generated`, `mutate.done` (counts by source and validation outcome), `mutant.started`, `mutant.finished` (status plus the killing test's nodeid) |
| Proofs | `proof.started`, `proof.finished` |
| LLM and budget | `llm.call`, `budget.decision` |
| Outcome | `round.summary` ("k of n closed"), `verdict.ready`, `error` |

**End of run.** Two more files are written next to the event log:
- `summary.json`;
- `report.html`: one self-contained file with the web app and the events embedded. It works offline and is the replay.

### 5.11 Shells

**CLI** (Typer + rich):

| Command | Purpose |
|---|---|
| `saboteur init [--shared] [--yes]` | Shows the hook entries it will write, then writes them on confirmation. They go to `.claude/settings.local.json` (default) or `.claude/settings.json` (`--shared`), merged with existing hooks. They are the Stop hook (`timeout: 600`, `statusMessage`) and the SessionStart hook, each calling the absolute path of the `saboteur` executable, because Claude Code runs hooks through Git Bash on Windows. It also writes `saboteur.toml` and adds `.saboteur/` to `.gitignore`. |
| `saboteur check [--base REF] [--json] [--no-llm] [--no-cache] [--open]` | Runs a check on demand. |
| `saboteur hook stop` / `saboteur hook session-start` | Reads `sys.stdin.buffer` as UTF-8. Always exits 0: failures are reported through `systemMessage`, and never block. |
| `saboteur watch [--port 7777]` | Starts a live server: the same web app plus SSE `/api/runs/{id}/events`. Falls back to the next free port. |
| `saboteur replay <run_id>` | Opens `report.html`. No API key needed. |
| `saboteur bench` | Runs the benchmark. |

**Time budget:** a 300 s internal budget, well under the 600 s hook timeout. Claude Code cancels a hook that times out and discards its output, so it fails open on its own.

**Web:** see §5.12.

### 5.12 The web experience, designed for people

**Who it is for.** The second reader comes first. Judges, managers and product owners must understand a run without knowing what a mutant is. Developers get the technical depth one click away.

**The 60-second test.** A stranger on a laptop or phone must be able to answer three questions:

1. **What happened?** "We planted 24 small bugs in the code your agent just changed. Your tests caught 19. 3 holes are proven."
2. **Why trust it?** "Every hole comes with a test that we ran: it passes on your code and fails on the bug."
3. **What now?** "The agent has been asked to add these tests." Or: "Copy the proof tests."

**Metaphor: the safety net** (recommended; the user confirms it at review).

Code sits on top. Tests are the threads of a net underneath. Planted bugs drop from the line where they were planted. A test that notices the bug catches it. A bug that no test notices falls through to the floor. A proof weaves a new thread, and the replayed bug is caught. Real data drives the picture: threads sit only under the lines each test actually ran (the coverage map), and each catch names the real killing test.

| Data state | Visual state |
|---|---|
| Changed line | A tile on the code shelf |
| Test that ran the line | A thread under that tile |
| Planted bug | Amber token, numbered |
| Caught (`killed`) | Token stops on the named thread and turns teal |
| Test ran but didn't notice | Thread ripples, token passes through ("ran it, didn't notice") |
| Slipped through (`survived`) | Token lands in the coral floor |
| No test runs this line (`uncovered`) | No thread under the tile; dashed outline marked "nothing under here" |
| Inert test | A thread drawn as a loose loop that connects to nothing; it passes with or without the change |
| Newly failing test | A torn thread |
| Proven hole | A new teal thread is woven in; the bug replays and is caught |
| Unproven | Grey token with "couldn't show this matters" |

**Vocabulary.** Plain words lead. The technical term sits in the details, so the UI never reads backwards.

| Engine | Shown to people | Why |
|---|---|---|
| mutant | planted bug | Everyone understands "planted bug" |
| killed | caught | "Killed = good" reads backwards |
| survived | slipped through | Clear and visual |
| mutation score | 19 of 24 planted bugs caught | Always shows the denominator |
| proven gap | proven hole, with the test that closes it | Shows the evidence |
| equivalent / unproven | couldn't show this matters | Honest |
| inert test | a test that passes even without the change | Plain description |

**Three levels of detail** (as in Temporal and Vercel):

1. **Story:** the net, one headline sentence, three numbers, and the next action. This is the first screen.
2. **Map:** every planted bug as a token on the net, filterable. Clicking one shows its before and after line in plain words, which test caught it or that it slipped, and the proof test.
3. **Technical details:** the three panes (original, mutant, proof test with output), raw events, model attribution, timings, and the speed-up (sum of task durations vs wall clock).

**Motion rules:**
- **Show the story once in detail, then summarise.** The first slipped bug plays in slow motion and names each test it passes through. The rest play fast.
- **Cause and effect.** Every animation is a real event from the log, in order.
- **One object, one identity.** A bug token keeps its number from planting to result to summary.
- **Motion budget.** Only `transform` and `opacity` are animated. No decorative loops, particles or confetti. When the user prefers reduced motion, the story becomes stepped 120 ms crossfades and nothing moves.
- **Stable layout.** Slots for every planted bug are reserved as soon as it is generated, so the layout never jumps while events stream in.

**Signature interaction: "Replay a slipped bug".** Click any coral token. It rises back to its line and falls again in slow motion, naming each test that ran and didn't notice. Then the proof thread is woven in and catches it. The keyboard works too: Enter replays, and arrow keys move between bugs. This is the moment the demo video is built around.

**Live and replay.** The same app runs live through `saboteur watch` over SSE, and offline as `report.html` with the events embedded. A timeline at the bottom scrubs the run, with slipped bugs marked as chapters (as in Sentry Replay).

**Honesty frame.** A small line on every screen: "Every hole shown here was proven by running a test · how this works →". The limits page lists what Saboteur cannot see: tests that need project fixtures (v1), non-Python code, and planted bugs it couldn't prove.

**Tech.**
- Plain HTML, CSS and TypeScript compiled once to one ES module by esbuild at build time. No framework and no runtime CDN.
- The net is SVG, with an HTML layer for labels.
- Fonts are self-hosted subsets.
- The bundle is under 120 kB gzip.
- WCAG 2.2 AA: colour is never the only signal (tokens carry a number and a shape or icon), and the whole page works from the keyboard.

`DESIGN.md` (the design step after this spec) defines the visual system: palette, type voices, tokens, and screenshots at 390, 768 and 1440 px.

**References studied** (from the research done on 2026-12-10):
- Bartosz Ciechanowski, *Mechanical Watch*: adds one concept per figure.
- Bret Victor, *Ladder of Abstraction*: one case, then all cases.
- Nicky Case, *Evolution of Trust*: predict, then reveal.
- Red Blob Games, *A\**: one persistent stage.
- Bloomberg, *What's Really Warming the World*: tests one suspect at a time against a fixed bar.
- samwho, *Load Balancing*: visible tokens, failures you can see.
- Stryker report: the state model, minus its jargon.
- Playwright Trace Viewer: before and after.
- Sentry Replay: chapters on the timeline.
- Temporal UI: three density levels.
- Chromatic: the proof as a reviewable diff.
- Linear: restraint.

## 6. Configuration (`saboteur.toml`)

```toml
[saboteur]
python = "auto"              # auto | explicit path
pytest_args = []             # re-add needed addopts (Saboteur clears addopts)
tests_dirs = ["tests"]
exclude = ["migrations/**"]
time_budget_s = 300
max_rounds = 2
full_suite_under_s = 20

[gate]
claim_patterns = "default"   # or a list of regexes

[llm]
model = "auto"
base_url = "https://api.fireworks.ai/inference/v1"
api_key_env = "SABOTEUR_API_KEY"   # falls back to FIREWORKS_API_KEY
max_calls = 60
prove_reserve = 0.4
concurrency = 8
timeout_s = 30
cache = true

[mutate]
lenses = ["boundary", "error", "state", "requirement", "return"]
operators = true
max_per_function = 12

[execute]
workers = "auto"

[prove]
max_survivors = 6
attempts = 2

[verdict]
block_on_newly_failing = true
block_on_inert_tests = "auto"   # auto | true | false
block_on_proven_gaps = 1
block_on_uncovered = false
early_stop_proven = 3

[feedback]
include_proof_tests = false
```

## 7. Error handling

1. **Fail open for the workflow.** Any internal error in the hook path exits 0 with a `systemMessage` warning and an `error` event. It never blocks.
2. **Fail closed for evidence.** "Proven" needs both executions. An incomplete run is `partial`. A partial run blocks only on newly failing tests, inert tests (in a feature or bugfix change), or holes already proven.

| Situation | Behaviour |
|---|---|
| Not a git repo, no pytest, or no Python changes | Skip; nothing is shown |
| No completion claim, a question to the user, or the changeset was already checked | Skip (gate) |
| Interpreter can't import pytest, or collection fails at base | Skip, with a `systemMessage` explaining why |
| Tests fail that also failed at base | Reported, never block |
| Newly failing tests | Block immediately, with no LLM calls |
| Flaky tests | Excluded as killers; noted |
| The planted bug breaks the import | `invalid` |
| The mutated code was never loaded | `not_exercised`, and the verdict is `degraded` |
| LLM unavailable, rate-limited or over budget | Operators only, and the verdict is `degraded` |
| Time budget exceeded | `partial` |
| Windows | No `fork`. UTF-8 everywhere. `pathlib`. `normcase(realpath)` when matching paths. Process-tree kill. CRLF normalised. |

## 8. Security and privacy

- **What reaches Fireworks:** only changed functions, the diff, related test files and the request text. Fireworks states Zero Data Retention for Nexus; the README says so.
- **Secrets:** secret-like files are never read into prompts. Keys come only from environment variables, and are never logged or written to events or reports; error text redacts them.
- **Model-written tests** pass the static gate and then run in a temp directory, as a subprocess with a timeout. The remaining risk is documented.
- **Network and telemetry:** no network traffic other than the configured LLM endpoint, and no telemetry. The web app loads nothing from third parties.

## 9. Testing strategy (TDD)

- **Unit:**
  - snapshot and diff, including untracked files, CRLF and a repository with no commits
  - extracting functions, `<module>` blocks included
  - gate rules
  - operators (golden files)
  - each validation rule
  - overlay finder: editable install, `src` layout, the conftest early-import case, a path that exists only in the base, the self-check
  - tracer attribution, import-time lines included
  - per-test JSON parsing
  - status classification
  - proof acceptance rules
  - verdict decision table, round convergence included
  - event round-trip
  - LLM JSON repair with a fake client
- **Integration:**
  - `tests/fixtures/repos/*`: one tiny repository per defect class, run through the full pipeline with a deterministic fake LLM.
  - CI: GitHub Actions on Windows and Linux, Saboteur on Python 3.11–3.13, and the plugin and tracer on Python 3.9–3.13.
- **Hook end-to-end:** recorded Stop and SessionStart JSON fed on stdin. The test asserts on stdout JSON, `systemMessage`, round resets and gate skips.
- **Live smoke:** `pytest -m live`, opt-in, needs a key.
- **Web:** a Playwright smoke test replays a fixture run and checks that bug tokens render, a slipped bug replays and the details open. The axe accessibility scan runs on the Story and Map levels.

## 10. Benchmark: the Hollow-Test Bench

**Size.** 10–12 tasks in the buildathon. The target is 20–30 afterwards.

**Each task contains:**
- a function;
- a requirement in plain language;
- an "agent-style" test file with one known defect class: inert, missing boundary, no assertion, over-mocked, special-cased, or assertion removed;
- a **good** test file as a negative control.

`bench/labels.json` is committed before any results.

**Metrics:**
- the share of holes detected;
- false blocks on good tests;
- proven holes;
- the share of invalid and unproven planted bugs;
- wall clock against the sequential sum;
- LLM calls and the models that served them.

**Variants:** operators only vs operators plus LLM (P0). Test-aware vs blind generation (P1).

**Limitations, stated with the results:** we wrote the suite ourselves, with AI help, so it may be easier than real code. 1–2 real OSS commits are added as qualitative examples.

## 11. Fireworks Nexus usage (explicit)

| Layer | Use | Evidence |
|---|---|---|
| Development | Built in Claude Code through `nexus claude`, with Nexus Auto routing across open and closed models | Redacted daily Analytics and Savings screenshots, `nexus claude usage --json` exports, `NEXUS_DEVELOPMENT_LOG.md` |
| Runtime | Planted-bug generation and proof-test writing through Fireworks (`model="auto"`); the model that served each call is recorded | `llm.call` events; the attribution panel in the report |

## 12. Open questions (resolve on 2026-12-14)

1. Can a Nexus Pro key be used for runtime calls from a CLI or hook, and what is the cap? Fallback: a Fireworks serverless key with an explicit open model.
2. Does `auto` accept `response_format` JSON schema? What are its latency and JSON reliability on short structured calls?
3. Do Claude-served turns made through our login appear in Nexus Analytics?

## 13. Risks

| Risk | Mitigation |
|---|---|
| LLM planted bugs are too often invalid or unproven | Validation, the proof stage and the operator fallback. **Pivot trigger at the end of Day 2:** narrow the product to newly failing tests, inert tests, uncovered lines and operator bugs with proofs. |
| The overlay fails on unusual import setups | Per-run self-check leads to `not_exercised` (never a false "slipped"); copy mode in P2. |
| Stop hook noise annoys users | Gate on claims and changeset hash, rounds per request, convergence rule, and a 2-round cap. |
| Test runtime dominates | Killer selection per function, `-x`, parallel workers, measured timeouts, short-circuit on failing tests. |
| The web UI eats the schedule | One self-contained app with no framework. The Story level comes first; Map and Technical details follow. |
| Proof tests can't use project fixtures (v1) | Documented limitation; fixture support is P2. |

## 14. Decision log

**2026-12-10 (v1):**
- Saboteur, in Python with pytest.
- Terminal output plus a web view.
- Event-sourced runs.
- Import overlay.
- Proof-carrying holes.
- Requirement-aware generation.
- An adaptive budget.
- Replay.
- Blocks are capped at 2 rounds.
- No proof tests in the agent feedback by default.
- The git repository is created on 2026-12-14, and these docs are disclosed as pre-build planning.

**2026-12-10 (v2), after the independent review and the spike:**
- The gate runs only on completion claims and a changed changeset.
- Rounds are counted per user request.
- Warn and pass go through `systemMessage`, and SessionStart prints nothing.
- The base snapshot is taken with a temporary index plus `write-tree`; `git stash create` dropped untracked files.
- Only **newly** failing tests block, and they short-circuit the run.
- Each run gets isolation flags and a validated interpreter.
- Phase-aware results come from the per-test JSON report.
- A per-run overlay self-check replaces the canary.
- Proofs must pass twice on the original and fail on the mutant in the call phase.
- Message-only, docstring-only and annotation-only mutants are filtered out.
- The tracer attributes import-time lines and selects killers per function.
- The inert check moves to P0, with `block_on_inert_tests = "auto"`.
- Rounds converge: proven holes are re-checked first.
- Copy mode moves to P2.
- LLM calls are batched per lens, with a reserve kept for proving.
- The tamper scan's high severity is limited to two rules.
- The web experience is designed for the second reader: the safety-net metaphor, plain vocabulary, three levels of detail, and "Replay a slipped bug".
- No Vite: a single self-contained app.
- The benchmark is 10–12 tasks.
