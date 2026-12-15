# System Architecture — Saboteur

> **Normative detail:** [design spec §4–§8](docs/superpowers/specs/2026-12-10-saboteur-design.md). This document is the overview.

## Shape

- **Local-first.** Saboteur is a Python CLI and library installed per user (`uvx`/`pipx`).
- **No server-side component.** The only network calls are to the configured LLM endpoint (Fireworks).

```
Claude Code ─(Stop / SessionStart hooks, JSON on stdin)─► saboteur hook
Developer ───────────────────────────────────────────────► saboteur check / watch / replay / bench
                                   │
                         run_check(config) → Verdict      (one process, asyncio; pipelined in P1)
                                   │
   gate ─► scope ─► baseline ─► mutate ─► execute ─► prove ─► verdict
     │         │           │          │          │
     │         │      LLM (Fireworks, model="auto")  ◄── adaptive budget · disk cache
     │         │                      │
     └── lang/python: AST · project interpreter · pytest child processes
                 · saboteur_plugin (overlay + tracer + per-test JSON, zero-dep, via PYTHONPATH)
                                   │
                     .saboteur/runs/<id>/events.jsonl  ──►  web (Starlette + SSE, live)
                                                       ──►  report.html · summary.json
```

## Key mechanisms

| Mechanism | Why | How |
|---|---|---|
| **Gate** | The Stop hook fires on every turn; only "done" claims on a changed changeset deserve a check | Claim detector, changeset hash, rounds counted per user request (`stop_hook_active`) |
| **Import overlay** | Run dozens of mutants in parallel without copying the repo or touching user files; works on Windows (spike-verified 2026-12-10) | A pytest plugin loaded with `-p` puts a `sys.meta_path` finder first. It delegates spec lookup to the other finders and swaps only the loader for any path listed in the `SABOTEUR_OVERLAY` map |
| **Per-run self-check** | Never report "slipped through" when the mutated code wasn't actually loaded | The plugin reports whether each overlaid module was imported through its loader. If not, the mutant is `not_exercised` (copy mode is P2) |
| **Per-test JSON report** | Decisions that respect the test phase: an import error is not a "catch" | The plugin writes nodeid / phase / outcome / exception type for every test |
| **Line tracer** | Know which tests run which changed lines, with no `coverage`/`pytest-cov` needed in the user's environment | `sys.monitoring` (3.12+, a free tool id) or `settrace`, limited to changed files. Import-time lines are attributed to every importing test; killers are chosen per function |
| **Base overlay** | Find newly failing tests and inert tests without touching git state | The overlay maps changed source files to their base-snapshot content |
| **Temp-index snapshot** | A base that includes untracked files and leaves the user's index and stash alone | `GIT_INDEX_FILE=… git add -A && git write-tree`, pinned under `refs/saboteur/<session>` |
| **Pipelined stages (P1)** | Wall-clock ≈ the slowest stage, not the sum of all stages | `asyncio` queues between stages; mutants start running as soon as each LLM call returns |
| **Proof-carrying gaps** | No false blocks from equivalent mutants | A survivor becomes "proven" only when a model-written test passes on the original **and** fails on the mutant, both executed |
| **Event sourcing** | Live view, replay without keys, benchmark analysis, submission evidence | Append-only, versioned JSONL; every shell reads the same log |
| **Fail-open hook** | Never break the developer's session | Internal errors produce exit 0, a warning and an `error` event |

## Technology stack

| Concern | Choice | Reason |
|---|---|---|
| Language / runtime | Python 3.11+ | Native AST and pytest for the v1 target |
| Packaging | `uv`, published as `saboteur-ai`, CLI `saboteur` | Fast installs; `uvx` one-liners |
| CLI / terminal | Typer + rich | Clear commands; live progress |
| Data types | pydantic v2 | Validated LLM output and events |
| LLM client | `openai` SDK → `https://api.fireworks.ai/inference/v1` | OpenAI-compatible Fireworks/Nexus endpoint; response `model` gives attribution |
| Async | asyncio | Pipelined stages, bounded concurrency |
| Web server | Starlette + uvicorn, SSE | Small; streams events |
| Frontend | Plain HTML/CSS/TypeScript → one ES module (esbuild at build time), SVG safety-net stage; embedded into a self-contained `report.html` and served live by `watch` | No framework, no runtime CDN, < 120 kB gzip; works offline as replay. Designed for non-developers (spec §5.12); visual system in `DESIGN.md` |
| Tests | pytest, Playwright (web smoke) | Same ecosystem |
| CI | GitHub Actions: Windows and Linux. Saboteur runs on Python 3.11–3.13; the plugin and tracer run on 3.9–3.13 | The builder develops on Windows. The plugin runs on the user's own Python |

## Data on disk (`.saboteur/`, git-ignored)

```
.saboteur/
  sessions/<session_id>.json      base ref snapshot, block round count
  runs/<run_id>/events.jsonl      source of truth for a run
  runs/<run_id>/report.html       self-contained static report
  runs/<run_id>/summary.json      machine-readable verdict
  tmp/<run_id>/                   proof tests, overlay manifests, copy-mode sandboxes
  cache/llm/<hash>.json           LLM response cache (replay / reproducibility)
```

## Extension points (designed, not built in v1)

- **`LanguageAdapter`:** a TypeScript adapter (vitest/jest) would implement parse/validate, run tests, overlay and tracer equivalents.
- **Agent adapters:** Codex and Cursor stop hooks map their JSON to the same `run_check` input.
- **CI shell:** a GitHub Action that runs `saboteur check --base $BASE --json` and posts the summary.

## Security posture

See spec §8.

- Only changed code and related tests leave the machine.
- No secret-like files are sent.
- Keys come from env vars only.
- Model-written tests pass a static safety gate and run sandboxed by subprocess and timeout.
- There is no telemetry.
