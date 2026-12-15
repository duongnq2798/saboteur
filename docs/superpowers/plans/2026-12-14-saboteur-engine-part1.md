# Saboteur Engine — Part 1 (Day 1, Tasks 1–7)

> Part of [the engine plan](2026-12-14-saboteur-engine.md). Read its **Global Constraints** and **Review Focus** first: they apply to every task here.

Before Task 1, finish the Day-1 setup in `IMPLEMENTATION_PLAN.md`: Nexus login, `git init`, and import of the planning docs. Every command runs from the repository root.

---

## Task 1: Scaffold, CI, Fireworks probe

**Files:**
- Create: `pyproject.toml`, `README.md`, `.gitignore`, `src/saboteur/__init__.py`, `src/saboteur/__main__.py`, `.github/workflows/ci.yml`, `scripts/probe_fireworks.py`
- Test: `tests/test_smoke.py`

**Interfaces:**
- Produces: the installable package `saboteur` (`__version__ = "0.1.0"`), the console script `saboteur = "saboteur.cli:app"` (the CLI arrives in Task 20), `python -m saboteur`, and the pytest marker `live`.

- [ ] **Step 1: Write the failing test**

`tests/test_smoke.py`:
```python
import saboteur


def test_version():
    assert saboteur.__version__ == "0.1.0"
```

- [ ] **Step 2: Run it to verify it fails**

Run: `python -m pytest tests/test_smoke.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur'`.

- [ ] **Step 3: Create the scaffold**

`pyproject.toml`:
```toml
[build-system]
requires = ["hatchling>=1.24"]
build-backend = "hatchling.build"

[project]
name = "saboteur-ai"
version = "0.1.0"
description = "Mutation-proof 'done' for coding agents: a Claude Code Stop hook that tests the tests."
readme = "README.md"
requires-python = ">=3.11"
license = "MIT"
dependencies = [
  "pydantic>=2.7",
  "openai>=1.40",
  "typer>=0.12",
  "rich>=13",
]

[project.optional-dependencies]
live = ["starlette>=0.37", "uvicorn>=0.30"]

[project.scripts]
saboteur = "saboteur.cli:app"

[tool.hatch.build.targets.wheel]
packages = ["src/saboteur"]

[dependency-groups]
dev = ["pytest>=8"]

[tool.pytest.ini_options]
testpaths = ["tests"]
markers = ["live: calls the real Fireworks API (needs SABOTEUR_API_KEY)"]
addopts = "-m 'not live'"
```

`README.md`:
```markdown
# Saboteur

Saboteur tests your tests. When a coding agent says "done", Saboteur plants realistic bugs in the code it changed, runs the related tests, and proves every bug that slipped through with a test of its own.

Status: under construction during the Fireworks Ultra-fast Buildathon (2026-12-14 → 2026-12-20).
```

`.gitignore`:
```gitignore
__pycache__/
*.pyc
.venv/
dist/
build/
.pytest_cache/
.saboteur/
.env
.env.*
evidence/private/
```

`src/saboteur/__init__.py`:
```python
"""Saboteur: mutation-proof "done" for coding agents."""

__version__ = "0.1.0"
```

`src/saboteur/__main__.py`:
```python
from saboteur.cli import app

app()
```

`.github/workflows/ci.yml`:
```yaml
name: ci
on: [push, pull_request]

jobs:
  test:
    strategy:
      fail-fast: false
      matrix:
        os: [windows-latest, ubuntu-latest]
        python: ["3.11", "3.12", "3.13"]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v6
        with:
          python-version: ${{ matrix.python }}
      - run: uv sync --group dev
      - run: uv run pytest -q

  plugin-compat:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        project-python: ["3.9", "3.10"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.project-python }}
      - name: Build a project interpreter with pytest
        run: python -m venv "$RUNNER_TEMP/proj" && "$RUNNER_TEMP/proj/bin/pip" install pytest
      - uses: astral-sh/setup-uv@v6
        with:
          python-version: "3.12"
      - run: uv sync --group dev
      - run: uv run pytest -q tests/test_runner.py tests/test_plugin.py
        env:
          SABOTEUR_TEST_PROJECT_PYTHON: ${{ runner.temp }}/proj/bin/python
```

`scripts/probe_fireworks.py`:
```python
"""Day-1 probe: what does the Fireworks `auto` model accept?

Prints facts only and never prints the key. Run it by hand:
    uv run python scripts/probe_fireworks.py
Copy the printed lines (no key) into NEXUS_DEVELOPMENT_LOG.md, then set
`[llm] response_format` in saboteur.toml to the best mode that parsed.
"""
from __future__ import annotations

import json
import os
import sys
import time

from openai import OpenAI

SCHEMA = {
    "type": "object",
    "properties": {
        "bugs": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"original": {"type": "string"}, "mutated": {"type": "string"}},
                "required": ["original", "mutated"],
            },
        }
    },
    "required": ["bugs"],
}

MESSAGES = [
    {"role": "system", "content": "Reply with JSON only."},
    {
        "role": "user",
        "content": (
            "Function:\ndef shipping(total):\n    return 0 if total >= 50 else 5\n"
            'Give 2 plausible bugs as {"bugs":[{"original":"...","mutated":"..."}]}.'
        ),
    },
]

MODES = {
    "none": None,
    "json_object": {"type": "json_object"},
    "json_schema": {"type": "json_schema", "json_schema": {"name": "bugs", "schema": SCHEMA}},
    "json_object_schema": {"type": "json_object", "schema": SCHEMA},
}


def main() -> int:
    key = os.environ.get("SABOTEUR_API_KEY") or os.environ.get("FIREWORKS_API_KEY")
    if not key:
        print("Set SABOTEUR_API_KEY (or FIREWORKS_API_KEY) first.")
        return 2
    model = os.environ.get("SABOTEUR_MODEL", "auto")
    client = OpenAI(api_key=key, base_url="https://api.fireworks.ai/inference/v1", timeout=60)
    for name, rf in MODES.items():
        kwargs = {"response_format": rf} if rf else {}
        t0 = time.perf_counter()
        try:
            r = client.chat.completions.create(
                model=model, messages=MESSAGES, max_tokens=800, temperature=0.7, **kwargs
            )
            ms = int((time.perf_counter() - t0) * 1000)
            text = r.choices[0].message.content or ""
            try:
                json.loads(text)
                parsed = "yes"
            except ValueError:
                parsed = "no"
            u = r.usage
            print(
                f"{name:18} ok   served_model={r.model} ms={ms} parsed_json={parsed} "
                f"tokens_in={getattr(u, 'prompt_tokens', None)} tokens_out={getattr(u, 'completion_tokens', None)}"
            )
        except Exception as e:  # noqa: BLE001 - a probe reports every failure
            ms = int((time.perf_counter() - t0) * 1000)
            print(f"{name:18} FAIL ms={ms} {type(e).__name__}: {str(e)[:200]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 4: Install and run the test to verify it passes**

Run: `uv sync --group dev` then `uv run pytest tests/test_smoke.py -v`
Expected: PASS (1 passed).

- [ ] **Step 5: Run the probe once** (needs the Fireworks key in the environment; never paste the key into a file)

Run: `uv run python scripts/probe_fireworks.py`
Expected: one line per mode. Record the lines in `NEXUS_DEVELOPMENT_LOG.md` under "Day 1 probe". The best mode with `parsed_json=yes` becomes the default `response_format` in Task 2's `DEFAULT_TOML` and `LLMSection`. If every mode fails because of the key, follow the fallback in `IMPLEMENTATION_PLAN.md` (Day 1, "Key fallback").

- [ ] **Step 6: Commit**

```bash
git add pyproject.toml README.md .gitignore src tests .github scripts uv.lock
git commit -m "chore: scaffold saboteur-ai package, CI and Fireworks probe

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 2: Paths, models, config

**Files:**
- Create: `src/saboteur/paths.py`, `src/saboteur/models.py`, `src/saboteur/config.py`
- Test: `tests/test_models.py`, `tests/test_config.py`

**Interfaces:**
- Produces (every later task uses these names exactly):
  - `paths.norm(path) -> str`
  - Enums: `FileKind`, `FileStatus`, `InertStatus`, `MutantSource`, `MutantStatus`, `ProofStatus`, `Decision`, `ChangeKind`
  - Models: `ChangedFile`, `ChangedFunction` (`.key`), `ChangeSet` (`source_files()`, `test_files()`, `file(path)`), `TaskIntent`, `TestRecord`, `RunReport` (`outcomes()`, `status_of(nodeid)`), `InertResult`, `UncoveredLines`, `Baseline`, `Mutant`, `mutant_id(path, start, orig, mut)`, `MutantResult`, `Proof`, `Hole`, `Verdict`
  - `config.Config` with the sections `saboteur`, `gate`, `llm`, `mutate`, `execute`, `prove`, `verdict`, `feedback`; `load_config(repo) -> Config`; `DEFAULT_TOML: str`

- [ ] **Step 1: Write the failing tests**

`tests/test_models.py`:
```python
from saboteur.models import ChangedFunction, RunReport, TestRecord, mutant_id


def rec(nodeid, phase, outcome, exc=None):
    return TestRecord(nodeid=nodeid, phase=phase, outcome=outcome, exc_type=exc)


def test_outcomes_worst_phase_wins():
    r = RunReport(
        records=[
            rec("a", "setup", "passed"), rec("a", "call", "passed"), rec("a", "teardown", "failed", "RuntimeError"),
            rec("b", "setup", "passed"), rec("b", "call", "failed", "AssertionError"), rec("b", "teardown", "passed"),
            rec("c", "setup", "skipped"),
        ]
    )
    assert r.outcomes() == {"a": "error", "b": "failed", "c": "skipped"}


def test_status_of_reports_exception_and_collect_errors():
    r = RunReport(records=[rec("t.py::b", "call", "failed", "AssertionError")], collect_errors=["u.py"])
    assert r.status_of("t.py::b") == ("failed", "AssertionError")
    assert r.status_of("u.py::x") == ("error", "CollectError")
    assert r.status_of("v.py::y") == ("missing", None)


def test_mutant_id_is_stable_and_short():
    a = mutant_id("src/a.py", 3, "x < 1", "x <= 1")
    assert a == mutant_id("src/a.py", 3, "x < 1", "x <= 1")
    assert a != mutant_id("src/a.py", 3, "x < 1", "x > 1")
    assert a.startswith("m-") and len(a) == 10


def test_changed_function_key():
    f = ChangedFunction(path="src/a.py", qualname="Cart.total", start=3, end=9, changed_lines=[4])
    assert f.key == "src/a.py::Cart.total"
```

`tests/test_config.py`:
```python
import pytest

from saboteur.config import DEFAULT_TOML, Config, ExecuteSection, load_config


def test_defaults_match_spec(tmp_path):
    cfg = load_config(tmp_path)
    assert cfg.saboteur.time_budget_s == 300
    assert cfg.saboteur.max_rounds == 2
    assert cfg.llm.model == "auto"
    assert cfg.llm.max_calls == 60
    assert cfg.llm.prove_reserve == 0.4
    assert cfg.llm.concurrency == 8
    assert cfg.prove.max_survivors == 6
    assert cfg.prove.attempts == 2
    assert cfg.verdict.block_on_inert_tests == "auto"
    assert cfg.verdict.block_on_proven_gaps == 1


def test_default_toml_round_trips(tmp_path):
    (tmp_path / "saboteur.toml").write_text(DEFAULT_TOML, encoding="utf-8")
    assert load_config(tmp_path) == Config()


def test_partial_toml_overrides_one_value(tmp_path):
    (tmp_path / "saboteur.toml").write_text("[llm]\nmax_calls = 10\n", encoding="utf-8")
    cfg = load_config(tmp_path)
    assert cfg.llm.max_calls == 10
    assert cfg.llm.model == "auto"


def test_unknown_key_is_rejected(tmp_path):
    (tmp_path / "saboteur.toml").write_text("[llm]\nmax_cals = 10\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_config(tmp_path)


def test_workers_auto_is_at_least_one():
    assert ExecuteSection().resolved_workers() >= 1
    assert ExecuteSection(workers=3).resolved_workers() == 3
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_models.py tests/test_config.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.models'`.

- [ ] **Step 3: Implement**

`src/saboteur/paths.py`:
```python
from __future__ import annotations

import os
from pathlib import Path


def norm(path: str | Path) -> str:
    """The one way Saboteur compares paths: real path, case-normalised on Windows."""
    return os.path.normcase(os.path.realpath(str(path)))
```

`src/saboteur/models.py`:
```python
from __future__ import annotations

import hashlib
from enum import Enum

from pydantic import BaseModel


class FileKind(str, Enum):
    SOURCE = "source"
    TEST = "test"
    OTHER = "other"


class FileStatus(str, Enum):
    ADDED = "added"
    MODIFIED = "modified"
    DELETED = "deleted"


class InertStatus(str, Enum):
    INERT = "inert"
    NOT_INERT = "not_inert"
    NA = "n/a"


class MutantSource(str, Enum):
    OPERATOR = "operator"
    LLM = "llm"


class MutantStatus(str, Enum):
    KILLED = "killed"
    SURVIVED = "survived"
    INVALID = "invalid"
    NOT_EXERCISED = "not_exercised"
    TIMEOUT = "timeout"
    ERROR = "error"


class ProofStatus(str, Enum):
    PROVEN = "proven"
    UNPROVEN = "unproven"


class Decision(str, Enum):
    BLOCK = "block"
    WARN = "warn"
    PASS = "pass"
    SKIP = "skip"


class ChangeKind(str, Enum):
    FEATURE = "feature"
    BUGFIX = "bugfix"
    REFACTOR = "refactor"
    UNKNOWN = "unknown"


class ChangedFile(BaseModel):
    path: str  # repository-relative, forward slashes
    kind: FileKind
    status: FileStatus
    changed_lines: list[int] = []
    base_content: str | None = None
    new_content: str | None = None


class ChangedFunction(BaseModel):
    path: str
    qualname: str  # "<module>" for module-level changes
    start: int
    end: int
    changed_lines: list[int]

    @property
    def key(self) -> str:
        return f"{self.path}::{self.qualname}"


class ChangeSet(BaseModel):
    files: list[ChangedFile] = []
    functions: list[ChangedFunction] = []
    hash: str = ""
    base_tree: str = ""
    new_tree: str = ""

    def source_files(self) -> list[ChangedFile]:
        return [f for f in self.files if f.kind == FileKind.SOURCE and f.status != FileStatus.DELETED]

    def test_files(self) -> list[ChangedFile]:
        return [f for f in self.files if f.kind == FileKind.TEST]

    def file(self, path: str) -> ChangedFile | None:
        return next((f for f in self.files if f.path == path), None)


class TaskIntent(BaseModel):
    requirements_text: str = ""
    claims: str = ""
    change_kind: ChangeKind = ChangeKind.UNKNOWN


class TestRecord(BaseModel):
    __test__ = False  # not a pytest test class

    nodeid: str
    phase: str  # setup | call | teardown
    outcome: str  # passed | failed | skipped
    exc_type: str | None = None
    message: str | None = None  # first line of the failure, e.g. "AssertionError: assert 5 == 0"
    duration: float = 0.0


_RANK = {"passed": 0, "skipped": 1, "error": 2, "failed": 3}


class RunReport(BaseModel):
    records: list[TestRecord] = []
    collect_errors: list[str] = []
    overlay_loaded: list[str] = []  # norm() paths imported through the overlay loader
    preloaded: list[str] = []  # norm() paths already imported before the overlay was installed
    coverage: dict[str, dict[str, list[int]]] = {}  # nodeid -> norm path -> lines
    import_lines: dict[str, list[int]] = {}  # norm path -> lines run outside any test
    exit_code: int | None = None
    timed_out: bool = False
    wall_s: float = 0.0
    output_tail: str = ""
    report_missing: bool = False

    def outcomes(self) -> dict[str, str]:
        """nodeid -> passed | skipped | error | failed; the worst phase wins."""
        out: dict[str, str] = {}
        for r in self.records:
            if r.phase == "call":
                v = r.outcome
            elif r.outcome == "failed":
                v = "error"
            elif r.outcome == "skipped":
                v = "skipped"
            else:
                v = "passed"
            prev = out.get(r.nodeid)
            if prev is None or _RANK[v] > _RANK[prev]:
                out[r.nodeid] = v
        return out

    def status_of(self, nodeid: str) -> tuple[str, str | None]:
        status = self.outcomes().get(nodeid)
        if status is None:
            file = nodeid.split("::")[0]
            if any(c and (c == file or nodeid.startswith(c + "::")) for c in self.collect_errors):
                return ("error", "CollectError")
            return ("missing", None)
        exc = next((r.exc_type for r in self.records if r.nodeid == nodeid and r.outcome == "failed"), None)
        return (status, exc)


class InertResult(BaseModel):
    nodeid: str
    status: InertStatus
    detail: str = ""


class UncoveredLines(BaseModel):
    path: str
    lines: list[int]


class Baseline(BaseModel):
    python: list[str] = []
    import_roots: list[str] = []
    related_test_files: list[str] = []
    passing: list[str] = []
    flaky: list[str] = []
    newly_failing: list[str] = []
    preexisting_failures: list[str] = []
    inert: list[InertResult] = []
    uncovered: list[UncoveredLines] = []
    killers: dict[str, list[str]] = {}  # ChangedFunction.key -> nodeids
    test_wall_s: float = 0.0
    skipped_reason: str | None = None


def mutant_id(path: str, start: int, orig: str, mut: str) -> str:
    return "m-" + hashlib.sha1(f"{path}:{start}:{orig}:{mut}".encode("utf-8")).hexdigest()[:8]


class Mutant(BaseModel):
    id: str
    path: str
    function_key: str
    start_line: int
    end_line: int
    original_snippet: str
    mutated_snippet: str
    mutated_source: str
    bug_description: str
    violated_requirement: str | None = None
    source: MutantSource
    lens: str | None = None
    llm_call_id: str | None = None


class MutantResult(BaseModel):
    mutant_id: str
    status: MutantStatus
    killed_by: str | None = None
    exc_type: str | None = None
    wall_s: float = 0.0
    detail: str = ""


class Proof(BaseModel):
    mutant_id: str
    status: ProofStatus
    test_code: str | None = None
    attempts: int = 0
    detail: str = ""
    bug_output: str | None = None  # how the proof failed on the bug, e.g. "AssertionError: assert 5 == 0"


class Hole(BaseModel):
    mutant: Mutant
    proof: Proof


class Verdict(BaseModel):
    decision: Decision
    headline: str = ""
    reasons: list[str] = []
    planted: int = 0  # counted planted bugs: caught + slipped
    caught: int = 0
    slipped: int = 0
    not_counted: int = 0
    newly_failing: list[str] = []
    inert: list[str] = []
    uncovered: list[UncoveredLines] = []
    holes: list[Hole] = []
    unproven: list[Mutant] = []
    round_no: int = 1
    round_summary: str | None = None
    degraded: bool = False
    partial: bool = False
    skip_reason: str | None = None
    run_id: str | None = None
    report_path: str | None = None
```

`src/saboteur/config.py`:
```python
from __future__ import annotations

import os
import tomllib
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class _Section(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SaboteurSection(_Section):
    python: str = "auto"
    pytest_args: list[str] = []
    tests_dirs: list[str] = ["tests"]
    exclude: list[str] = ["migrations/**"]
    time_budget_s: int = 300
    max_rounds: int = 2
    full_suite_under_s: int = 20  # P1; unused in P0


class GateSection(_Section):
    claim_patterns: str | list[str] = "default"


class LLMSection(_Section):
    model: str = "auto"
    base_url: str = "https://api.fireworks.ai/inference/v1"
    api_key_env: str = "SABOTEUR_API_KEY"
    max_calls: int = 60
    prove_reserve: float = 0.4
    concurrency: int = 8
    timeout_s: int = 30
    cache: bool = True
    temperature: float = 0.7
    max_tokens: int = 4096
    response_format: Literal["none", "json_object", "json_schema", "json_object_schema"] = "none"
    tests_context_chars: int = 12000


class MutateSection(_Section):
    lenses: list[str] = ["boundary", "error", "state", "requirement", "return"]
    operators: bool = True
    max_per_function: int = 12
    llm_bugs_per_lens: int = 4
    llm_bugs: bool = True  # False = the Day-2 pivot: operator bugs only, LLM for proofs


class ExecuteSection(_Section):
    workers: int | Literal["auto"] = "auto"

    def resolved_workers(self) -> int:
        if self.workers == "auto":
            return max(1, (os.cpu_count() or 2) - 1)
        return max(1, int(self.workers))


class ProveSection(_Section):
    max_survivors: int = 6
    attempts: int = 2


class VerdictSection(_Section):
    block_on_newly_failing: bool = True
    block_on_inert_tests: bool | Literal["auto"] = "auto"
    block_on_proven_gaps: int = 1
    block_on_uncovered: bool = False
    early_stop_proven: int = 3


class FeedbackSection(_Section):
    include_proof_tests: bool = False


class Config(_Section):
    saboteur: SaboteurSection = Field(default_factory=SaboteurSection)
    gate: GateSection = Field(default_factory=GateSection)
    llm: LLMSection = Field(default_factory=LLMSection)
    mutate: MutateSection = Field(default_factory=MutateSection)
    execute: ExecuteSection = Field(default_factory=ExecuteSection)
    prove: ProveSection = Field(default_factory=ProveSection)
    verdict: VerdictSection = Field(default_factory=VerdictSection)
    feedback: FeedbackSection = Field(default_factory=FeedbackSection)


def load_config(repo: Path) -> Config:
    path = Path(repo) / "saboteur.toml"
    if not path.exists():
        return Config()
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    return Config.model_validate(data)


DEFAULT_TOML = """\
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
response_format = "none"     # set from the Day-1 probe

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
"""
```

If the Day-1 probe found a better `response_format`, change the default in **both** `LLMSection.response_format` and `DEFAULT_TOML`, so `test_default_toml_round_trips` keeps passing.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_models.py tests/test_config.py -v`
Expected: PASS (9 passed).

- [ ] **Step 5: Commit**

```bash
git add src/saboteur/paths.py src/saboteur/models.py src/saboteur/config.py tests/test_models.py tests/test_config.py
git commit -m "feat: core models and saboteur.toml config

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 3: Git snapshot

**Files:**
- Create: `src/saboteur/gitsnap.py`, `tests/helpers.py`
- Test: `tests/test_gitsnap.py`

**Interfaces:**
- Consumes: nothing.
- Produces:
  - `GitError(RuntimeError)`
  - `git(repo, *args, env=None, input=None) -> str`
  - `is_git_repo(path) -> bool`
  - `repo_root(path) -> Path | None`
  - `snapshot_tree(repo) -> str` (tree id; the user's index is never touched)
  - `pin(repo, session_id, tree) -> None`
  - `read_pin(repo, session_id) -> str | None`
  - `resolve_tree(repo, ref) -> str`
  - `empty_tree(repo) -> str`
  - `diff_trees(repo, base, new) -> list[tuple[str, str]]` (status letter, path)
  - `blob(repo, tree, path) -> str | None` (LF-normalised)
  - `changed_lines(repo, base, new, path) -> list[int]` (new-side line numbers)
- Test helpers: `git`, `write`, `make_repo`, `project_python`.

- [ ] **Step 1: Write the test helpers and the failing tests**

`tests/helpers.py`:
```python
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

GIT_ID = [
    "-c", "user.email=test@example.invalid",
    "-c", "user.name=Saboteur Test",
    "-c", "core.autocrlf=false",
    "-c", "commit.gpgsign=false",
]


def git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", *GIT_ID, *args], cwd=repo, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr}")
    return r.stdout


def write(repo: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)


def make_repo(tmp_path: Path, files: dict[str, str], commit: bool = True) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "core.autocrlf", "false")
    write(repo, files)
    if commit:
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "base")
    return repo


def project_python() -> list[str]:
    """The interpreter that runs the *project's* tests (the plugin must work on 3.9+)."""
    p = os.environ.get("SABOTEUR_TEST_PROJECT_PYTHON")
    return [p] if p else [sys.executable]
```

`tests/test_gitsnap.py`:
```python
from helpers import git, make_repo, write

from saboteur.gitsnap import (
    blob, changed_lines, diff_trees, empty_tree, pin, read_pin, repo_root, resolve_tree, snapshot_tree,
)


def test_snapshot_includes_untracked_and_leaves_index_alone(tmp_path):
    repo = make_repo(tmp_path, {"a.py": "x = 1\n"})
    write(repo, {"b.py": "y = 2\n"})
    staged_before = git(repo, "ls-files", "--stage")
    tree = snapshot_tree(repo)
    assert "b.py" in git(repo, "ls-tree", "--name-only", tree).split()
    assert git(repo, "ls-files", "--stage") == staged_before
    assert not list((repo / ".saboteur").glob("index-*"))


def test_snapshot_works_without_commits(tmp_path):
    repo = make_repo(tmp_path, {"a.py": "x = 1\n"}, commit=False)
    tree = snapshot_tree(repo)
    assert git(repo, "ls-tree", "--name-only", tree).split() == ["a.py"]


def test_snapshot_excludes_saboteur_dir(tmp_path):
    repo = make_repo(tmp_path, {"a.py": "x = 1\n"})
    write(repo, {".saboteur/runs/r1/events.jsonl": "{}\n"})
    tree = snapshot_tree(repo)
    assert git(repo, "ls-tree", "--name-only", tree).split() == ["a.py"]


def test_pin_round_trip(tmp_path):
    repo = make_repo(tmp_path, {"a.py": "x = 1\n"})
    tree = snapshot_tree(repo)
    pin(repo, "sess/1:x", tree)
    assert read_pin(repo, "sess/1:x") == tree
    assert read_pin(repo, "other") is None


def test_diff_blob_and_changed_lines(tmp_path):
    repo = make_repo(tmp_path, {"m.py": "a = 1\nb = 2\nc = 3\n", "gone.py": "z = 0\n"})
    base = snapshot_tree(repo)
    write(repo, {"m.py": "a = 1\nb = 20\nc = 3\nd = 4\n", "new.py": "n = 1\n"})
    (repo / "gone.py").unlink()
    new = snapshot_tree(repo)
    assert sorted(diff_trees(repo, base, new)) == [("A", "new.py"), ("D", "gone.py"), ("M", "m.py")]
    assert changed_lines(repo, base, new, "m.py") == [2, 4]
    assert blob(repo, base, "m.py") == "a = 1\nb = 2\nc = 3\n"
    assert blob(repo, new, "gone.py") is None


def test_pure_deletion_marks_the_line_before(tmp_path):
    repo = make_repo(tmp_path, {"m.py": "a = 1\nb = 2\nc = 3\n"})
    base = snapshot_tree(repo)
    write(repo, {"m.py": "a = 1\nc = 3\n"})
    assert changed_lines(repo, base, snapshot_tree(repo), "m.py") == [1]


def test_resolve_tree_empty_tree_and_root(tmp_path):
    repo = make_repo(tmp_path, {"a.py": "x = 1\n"})
    assert resolve_tree(repo, "HEAD") == snapshot_tree(repo)
    assert git(repo, "ls-tree", empty_tree(repo)) == ""
    (repo / "pkg").mkdir()
    assert repo_root(repo / "pkg") == repo.resolve()
    assert repo_root(tmp_path) is None
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_gitsnap.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.gitsnap'`.

- [ ] **Step 3: Implement**

`src/saboteur/gitsnap.py`:
```python
"""Git plumbing for base snapshots. The user's index, stash and branches are never touched."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path


class GitError(RuntimeError):
    pass


def git(repo: Path, *args: str, env: dict[str, str] | None = None, input: bytes | None = None) -> str:
    full_env = {**os.environ, **env} if env else None
    try:
        r = subprocess.run(
            ["git", "-c", "core.quotepath=false", *args],
            cwd=repo, input=input, capture_output=True, env=full_env,
        )
    except FileNotFoundError as e:
        raise GitError("git is not installed") from e
    if r.returncode != 0:
        raise GitError(f"git {' '.join(args)} failed: {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout.decode("utf-8", "replace")


def is_git_repo(path: Path) -> bool:
    try:
        return git(path, "rev-parse", "--is-inside-work-tree").strip() == "true"
    except (GitError, NotADirectoryError, FileNotFoundError):
        return False


def repo_root(path: Path) -> Path | None:
    try:
        top = git(path, "rev-parse", "--show-toplevel").strip()
    except (GitError, NotADirectoryError, FileNotFoundError):
        return None
    return Path(top).resolve() if top else None


def snapshot_tree(repo: Path) -> str:
    """Tree id of the working tree, untracked files included, built in a temporary index."""
    sab = repo / ".saboteur"
    sab.mkdir(exist_ok=True)
    idx = sab / f"index-{os.getpid()}"
    real_index = Path(repo, git(repo, "rev-parse", "--git-path", "index").strip())
    if real_index.exists():
        shutil.copyfile(real_index, idx)  # reuse git's stat cache; a copy, never the original
    env = {"GIT_INDEX_FILE": str(idx.resolve())}
    try:
        git(repo, "add", "-A", "--", ".", ":(exclude).saboteur", env=env)
        return git(repo, "write-tree", env=env).strip()
    finally:
        idx.unlink(missing_ok=True)


def _safe(session_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", session_id)[:100] or "default"


def pin(repo: Path, session_id: str, tree: str) -> None:
    """Point refs/saboteur/<id> at the tree object so `git gc` keeps it. No commit is created."""
    git(repo, "update-ref", f"refs/saboteur/{_safe(session_id)}", tree)


def read_pin(repo: Path, session_id: str) -> str | None:
    try:
        return git(repo, "rev-parse", "--verify", "-q", f"refs/saboteur/{_safe(session_id)}").strip() or None
    except GitError:
        return None


def resolve_tree(repo: Path, ref: str) -> str:
    return git(repo, "rev-parse", "--verify", f"{ref}^{{tree}}").strip()


def empty_tree(repo: Path) -> str:
    return git(repo, "mktree", input=b"").strip()


def diff_trees(repo: Path, base: str, new: str) -> list[tuple[str, str]]:
    out = git(repo, "diff-tree", "-r", "--no-renames", "--name-status", "-z", base, new)
    parts = out.split("\0")
    result = []
    i = 0
    while i + 1 < len(parts) and parts[i]:
        result.append((parts[i][0], parts[i + 1]))
        i += 2
    return result


def blob(repo: Path, tree: str, path: str) -> str | None:
    try:
        return git(repo, "cat-file", "-p", f"{tree}:{path}").replace("\r\n", "\n")
    except GitError:
        return None


_HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", re.M)


def changed_lines(repo: Path, base: str, new: str, path: str) -> list[int]:
    out = git(
        repo, "diff", "--no-ext-diff", "--no-textconv", "--no-color", "--no-renames",
        "--ignore-cr-at-eol", "-U0", base, new, "--", path,
    )
    lines: set[int] = set()
    for m in _HUNK.finditer(out):
        start = int(m.group(1))
        count = int(m.group(2)) if m.group(2) is not None else 1
        if count == 0:
            lines.add(max(start, 1))  # pure deletion: mark the line before the gap
        else:
            lines.update(range(start, start + count))
    return sorted(lines)
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_gitsnap.py -v`
Expected: PASS (7 passed).

- [ ] **Step 5: Commit**

```bash
git add src/saboteur/gitsnap.py tests/helpers.py tests/test_gitsnap.py
git commit -m "feat: temp-index snapshots, tree pins and tree diffs

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 4: Scope

**Files:**
- Create: `src/saboteur/scope.py`
- Modify: `tests/helpers.py` (add `SHOP_FILES`, `PRICING`, `make_shop_repo`, `changeset_after`)
- Test: `tests/test_scope.py`

**Interfaces:**
- Consumes: Task 2 models and `Config`; Task 3 `snapshot_tree`, `diff_trees`, `blob`, `changed_lines`.
- Produces:
  - `TEST_RE`, `SECRET_RE`
  - `classify(path, cfg) -> FileKind`
  - `is_excluded(path, cfg) -> bool`
  - `changed_functions(path, source, lines) -> list[ChangedFunction]`
  - `compute_changeset(repo, base_tree, cfg, new_tree=None) -> ChangeSet`
- Test helpers: `SHOP_FILES`, `PRICING`, `make_shop_repo(tmp_path)`, `changeset_after(repo, files, cfg=None) -> ChangeSet`.

The shop fixture is used from here on. These are the line numbers of `src/shop/pricing.py`:

```
1 def discount(total):
2     if total > 100:
3         return round(total * 0.9, 2)
4     return total
5
6
7 def shipping(total):
8     return 0 if total >= 50 else 5
```

- [ ] **Step 1: Extend the helpers and write the failing tests**

Append to `tests/helpers.py`:
```python
PRICING = (
    "def discount(total):\n"
    "    if total > 100:\n"
    "        return round(total * 0.9, 2)\n"
    "    return total\n"
    "\n"
    "\n"
    "def shipping(total):\n"
    "    return 0 if total >= 50 else 5\n"
)

SHOP_FILES = {
    "pyproject.toml": '[project]\nname = "shop"\nversion = "0"\n\n[tool.pytest.ini_options]\npythonpath = ["src"]\n',
    "src/shop/__init__.py": 'from shop.pricing import discount, shipping\n\n__all__ = ["discount", "shipping"]\n',
    "src/shop/pricing.py": PRICING,
    "tests/test_pricing.py": (
        "from shop import discount, shipping\n\n\n"
        "def test_discount_big_order():\n    assert discount(200) == 180.0\n\n\n"
        "def test_discount_small_order():\n    assert discount(50) == 50\n\n\n"
        "def test_shipping_free_over_50():\n    assert shipping(80) == 0\n"
    ),
}


def make_shop_repo(tmp_path: Path, extra: dict[str, str] | None = None) -> Path:
    return make_repo(tmp_path, {**SHOP_FILES, **(extra or {})})


def changeset_after(repo: Path, files: dict[str, str], cfg=None):
    """Snapshot, apply `files` as the agent's edit, and return the ChangeSet."""
    from saboteur.config import Config
    from saboteur.gitsnap import snapshot_tree
    from saboteur.scope import compute_changeset

    cfg = cfg or Config()
    base = snapshot_tree(repo)
    write(repo, files)
    return compute_changeset(repo, base, cfg)
```

`tests/test_scope.py`:
```python
from helpers import PRICING, changeset_after, make_shop_repo, write

from saboteur.config import Config
from saboteur.gitsnap import snapshot_tree
from saboteur.models import FileKind, FileStatus
from saboteur.scope import changed_functions, classify, compute_changeset, is_excluded


def test_classify():
    cfg = Config()
    assert classify("src/shop/pricing.py", cfg) == FileKind.SOURCE
    assert classify("tests/test_pricing.py", cfg) == FileKind.TEST
    assert classify("pkg/pricing_test.py", cfg) == FileKind.TEST
    assert classify("pkg/conftest.py", cfg) == FileKind.TEST
    assert classify("tests/helpers.py", cfg) == FileKind.TEST
    assert classify("README.md", cfg) == FileKind.OTHER


def test_secrets_and_excludes():
    cfg = Config()
    assert is_excluded(".env", cfg)
    assert is_excluded("config/my_secret.py", cfg)
    assert is_excluded("migrations/0001_init.py", cfg)
    assert not is_excluded("src/shop/pricing.py", cfg)


def test_changed_functions_innermost_decorators_and_module():
    src = (
        "import functools\n"          # 1
        "RATE = 3\n"                  # 2
        "\n"                          # 3
        "@functools.cache\n"          # 4
        "def outer(x):\n"             # 5
        "    def inner(y):\n"         # 6
        "        return y + RATE\n"   # 7
        "    return inner(x)\n"       # 8
        "\n"                          # 9
        "class Cart:\n"               # 10
        "    TAX = 1\n"               # 11
        "    def total(self):\n"      # 12
        "        return self.TAX\n"   # 13
    )
    got = {f.qualname: f.changed_lines for f in changed_functions("m.py", src, [2, 4, 7, 8, 11, 13])}
    assert got == {"<module>": [2, 11], "outer": [4, 8], "outer.inner": [7], "Cart.total": [13]}
    outer = next(f for f in changed_functions("m.py", src, [8]) if f.qualname == "outer")
    assert (outer.start, outer.end) == (4, 8)


def test_changed_functions_on_syntax_error_is_empty():
    assert changed_functions("m.py", "def broken(:\n", [1]) == []


def test_blank_and_comment_lines_belong_to_no_function():
    assert changed_functions("m.py", "x = 1\n\n# note\n", [2, 3]) == []


def test_compute_changeset_finds_the_changed_function(tmp_path):
    repo = make_shop_repo(tmp_path)
    cs = changeset_after(repo, {"src/shop/pricing.py": PRICING.replace(">= 50", ">= 40")})
    (f,) = cs.files
    assert (f.path, f.kind, f.status, f.changed_lines) == ("src/shop/pricing.py", FileKind.SOURCE, FileStatus.MODIFIED, [8])
    assert f.base_content == PRICING
    assert [fn.key for fn in cs.functions] == ["src/shop/pricing.py::shipping"]


def test_changeset_includes_untracked_tests_and_skips_secrets(tmp_path):
    repo = make_shop_repo(tmp_path)
    cs = changeset_after(repo, {
        "tests/test_new.py": "def test_x():\n    assert True\n",
        "config/api_secret.py": "KEY = 'x'\n",
        "notes.md": "hello\n",
    })
    assert [(f.path, f.kind, f.status) for f in cs.files] == [("tests/test_new.py", FileKind.TEST, FileStatus.ADDED)]


def test_hash_is_stable_and_tracks_python_content(tmp_path):
    repo = make_shop_repo(tmp_path)
    cfg = Config()
    base = snapshot_tree(repo)
    write(repo, {"src/shop/pricing.py": PRICING.replace(">= 50", ">= 40")})
    h1 = compute_changeset(repo, base, cfg).hash
    write(repo, {"notes.md": "only docs changed\n"})
    assert compute_changeset(repo, base, cfg).hash == h1
    write(repo, {"src/shop/pricing.py": PRICING.replace(">= 50", ">= 30")})
    assert compute_changeset(repo, base, cfg).hash != h1
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_scope.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.scope'`.

- [ ] **Step 3: Implement**

`src/saboteur/scope.py`:
```python
from __future__ import annotations

import ast
import fnmatch
import hashlib
import re
from pathlib import Path

from saboteur.config import Config
from saboteur.gitsnap import blob, changed_lines, diff_trees, snapshot_tree
from saboteur.models import ChangedFile, ChangedFunction, ChangeSet, FileKind, FileStatus

TEST_RE = re.compile(r"(^|/)(test_[^/]*\.py|[^/]*_test\.py|conftest\.py)$")
SECRET_RE = re.compile(
    r"(^|/)(\.env[^/]*|[^/]*secret[^/]*|[^/]*credential[^/]*|[^/]*\.pem|[^/]*\.key)$", re.IGNORECASE
)


def classify(path: str, cfg: Config) -> FileKind:
    if not path.endswith(".py"):
        return FileKind.OTHER
    if TEST_RE.search(path):
        return FileKind.TEST
    for d in cfg.saboteur.tests_dirs:
        d = d.strip("/")
        if d and (path == d or path.startswith(d + "/")):
            return FileKind.TEST
    return FileKind.SOURCE


def is_excluded(path: str, cfg: Config) -> bool:
    if SECRET_RE.search(path):
        return True
    return any(fnmatch.fnmatch(path, pat) for pat in cfg.saboteur.exclude)


def _def_spans(tree: ast.AST) -> list[tuple[int, int, str]]:
    """(start, end, qualname) for every function; start includes decorators."""
    spans: list[tuple[int, int, str]] = []

    def visit(node: ast.AST, prefix: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q = f"{prefix}{child.name}"
                if not isinstance(child, ast.ClassDef):
                    start = min([d.lineno for d in child.decorator_list] + [child.lineno])
                    spans.append((start, child.end_lineno or child.lineno, q))
                visit(child, q + ".")
            else:
                visit(child, prefix)

    visit(tree, "")
    return spans


def changed_functions(path: str, source: str, lines: list[int]) -> list[ChangedFunction]:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    spans = _def_spans(tree)
    span_of = {q: (s, e) for s, e, q in spans}
    text = source.split("\n")
    by_q: dict[str, list[int]] = {}
    for ln in lines:
        stripped = text[ln - 1].strip() if 0 < ln <= len(text) else ""
        if not stripped or stripped.startswith("#"):
            continue  # blank and comment-only lines belong to no function
        inside = [(e - s, q) for s, e, q in spans if s <= ln <= e]
        q = min(inside)[1] if inside else "<module>"
        by_q.setdefault(q, []).append(ln)
    n_lines = max(len(source.split("\n")), 1)
    out = []
    for q, lns in by_q.items():
        s, e = span_of.get(q, (1, n_lines))
        out.append(ChangedFunction(path=path, qualname=q, start=s, end=e, changed_lines=sorted(lns)))
    return sorted(out, key=lambda f: (f.start, f.qualname))


def compute_changeset(repo: Path, base_tree: str, cfg: Config, new_tree: str | None = None) -> ChangeSet:
    new_tree = new_tree or snapshot_tree(repo)
    files: list[ChangedFile] = []
    functions: list[ChangedFunction] = []
    h = hashlib.sha256(base_tree.encode())
    for status_letter, path in sorted(diff_trees(repo, base_tree, new_tree), key=lambda x: x[1]):
        if is_excluded(path, cfg):
            continue
        kind = classify(path, cfg)
        if kind == FileKind.OTHER:
            continue
        status = {"A": FileStatus.ADDED, "D": FileStatus.DELETED}.get(status_letter, FileStatus.MODIFIED)
        base = None if status == FileStatus.ADDED else blob(repo, base_tree, path)
        new = None if status == FileStatus.DELETED else blob(repo, new_tree, path)
        lines = [] if status == FileStatus.DELETED else changed_lines(repo, base_tree, new_tree, path)
        files.append(ChangedFile(path=path, kind=kind, status=status, changed_lines=lines,
                                 base_content=base, new_content=new))
        h.update(f"\0{path}\0{status.value}\0{new or ''}".encode("utf-8"))
        if kind == FileKind.SOURCE and new is not None:
            functions.extend(changed_functions(path, new, lines))
    return ChangeSet(files=files, functions=functions, hash=h.hexdigest()[:16],
                     base_tree=base_tree, new_tree=new_tree)
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_scope.py -v`
Expected: PASS (8 passed).

- [ ] **Step 5: Commit**

```bash
git add src/saboteur/scope.py tests/helpers.py tests/test_scope.py
git commit -m "feat: changeset with file kinds, changed functions and content hash

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 5: Interpreter, runner, plugin report

**Files:**
- Create: `src/saboteur/pyenv.py`, `src/saboteur/runner.py`, `src/saboteur/_plugin/saboteur_plugin.py`
- Modify: `tests/helpers.py` (add `pid_alive`, `wait_dead`)
- Test: `tests/test_pyenv.py`, `tests/test_runner.py`

**Interfaces:**
- Consumes: `RunReport`, `TestRecord` (Task 2).
- Produces:
  - `pyenv.candidate_pythons(repo, configured) -> list[list[str]]`
  - `pyenv.find_project_python(repo, configured) -> list[str] | None`: returns `[absolute interpreter path]`, already checked to import pytest.
  - `runner.PLUGIN_DIR: Path`
  - `runner.ISOLATION_ARGS: list[str]`
  - `async runner.run_pytest(python, *, cwd, rootdir, targets, workdir, overlay=None, trace=None, import_roots=None, extra_args=None, timeout_s=120.0, hashseed="0", stop_first=False, ini_file=None, trace_mode="auto") -> RunReport`
- Plugin environment contract (Tasks 6 and 7 extend it):
  - `SABOTEUR_REPORT`: the report path;
  - `SABOTEUR_OVERLAY`: a JSON file `{path: source}`;
  - `SABOTEUR_IMPORT_ROOTS`: directories joined with `os.pathsep`;
  - `SABOTEUR_TRACE`: files joined with `os.pathsep`;
  - `SABOTEUR_TRACE_MODE`: `auto` or `settrace`.

- [ ] **Step 1: Extend the helpers and write the failing tests**

Append to `tests/helpers.py`:
```python
def pid_alive(pid: int) -> bool:
    if os.name == "nt":
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
        return str(pid) in out
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    try:
        with open(f"/proc/{pid}/stat", encoding="utf-8") as fh:
            return fh.read().split()[2] != "Z"  # a zombie is dead
    except OSError:
        return True


def wait_dead(pid: int, seconds: float) -> bool:
    import time

    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if not pid_alive(pid):
            return True
        time.sleep(0.2)
    return not pid_alive(pid)
```

`tests/test_pyenv.py`:
```python
import sys
from pathlib import Path

from saboteur.pyenv import candidate_pythons, find_project_python


def test_configured_interpreter_without_pytest_gives_none(tmp_path):  # Review Focus 1
    fake = tmp_path / "not-python.exe"
    fake.write_text("", encoding="utf-8")
    assert find_project_python(tmp_path, str(fake)) is None


def test_venv_comes_first(tmp_path):
    (tmp_path / ".venv" / "bin").mkdir(parents=True)
    (tmp_path / ".venv" / "bin" / "python").write_text("", encoding="utf-8")
    assert candidate_pythons(tmp_path, "auto")[0] == [str(tmp_path / ".venv" / "bin" / "python")]


def test_current_interpreter_is_accepted_and_resolved(tmp_path):
    got = find_project_python(tmp_path, sys.executable)
    assert got is not None and len(got) == 1 and Path(got[0]).exists()
```

`tests/test_runner.py`:
```python
import asyncio
import time

from helpers import SHOP_FILES, make_repo, make_shop_repo, project_python, wait_dead, write

from saboteur.runner import run_pytest


def run(repo, tmp_path, targets, **kw):
    return asyncio.run(
        run_pytest(project_python(), cwd=repo, rootdir=repo, targets=targets, workdir=tmp_path / "work", **kw)
    )


def test_reports_each_test(tmp_path):
    repo = make_shop_repo(tmp_path)
    rep = run(repo, tmp_path, ["tests/test_pricing.py"])
    assert rep.exit_code == 0 and not rep.report_missing and not rep.timed_out
    assert rep.outcomes() == {
        "tests/test_pricing.py::test_discount_big_order": "passed",
        "tests/test_pricing.py::test_discount_small_order": "passed",
        "tests/test_pricing.py::test_shipping_free_over_50": "passed",
    }
    assert not list((tmp_path / "work").glob("*.json")), "temporary files are cleaned up"


def test_failure_carries_exception_type(tmp_path):
    repo = make_shop_repo(tmp_path, {"tests/test_fail.py": (
        "def test_bad():\n    assert 1 == 2\n\n\ndef test_err():\n    raise KeyError('k')\n"
    )})
    rep = run(repo, tmp_path, ["tests/test_fail.py"])
    assert rep.status_of("tests/test_fail.py::test_bad") == ("failed", "AssertionError")
    assert rep.status_of("tests/test_fail.py::test_err") == ("failed", "KeyError")
    bad = next(r for r in rep.records if r.nodeid.endswith("test_bad") and r.phase == "call")
    assert bad.message.startswith("AssertionError: assert 1 == 2")  # shown on the proof card


def test_collect_error_does_not_stop_other_files(tmp_path):
    repo = make_shop_repo(tmp_path, {"tests/test_broken.py": "def test_x(:\n"})
    rep = run(repo, tmp_path, ["tests/test_broken.py", "tests/test_pricing.py"])
    assert rep.collect_errors == ["tests/test_broken.py"]
    assert rep.status_of("tests/test_broken.py::test_x") == ("error", "CollectError")
    assert rep.status_of("tests/test_pricing.py::test_discount_big_order")[0] == "passed"


def test_user_addopts_and_env_addopts_are_neutralised(tmp_path, monkeypatch):
    files = dict(SHOP_FILES)
    files["pyproject.toml"] += 'addopts = "--no-such-option"\n'
    repo = make_repo(tmp_path, files)
    monkeypatch.setenv("PYTEST_ADDOPTS", "--also-not-an-option")
    rep = run(repo, tmp_path, ["tests/test_pricing.py"])
    assert rep.exit_code == 0, rep.output_tail


def test_timeout_kills_the_whole_tree(tmp_path):  # Review Focus 5
    pidfile = tmp_path / "child.pid"
    repo = make_shop_repo(tmp_path)
    write(repo, {"tests/test_hang.py": (
        "import subprocess, sys, time\n\n\n"
        "def test_hang():\n"
        "    child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'])\n"
        f"    open({str(pidfile)!r}, 'w').write(str(child.pid))\n"
        "    time.sleep(120)\n"
    )})
    t0 = time.monotonic()
    rep = run(repo, tmp_path, ["tests/test_hang.py"], timeout_s=15)
    assert rep.timed_out
    assert time.monotonic() - t0 < 45
    assert wait_dead(int(pidfile.read_text()), 10)
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_pyenv.py tests/test_runner.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.pyenv'`.

- [ ] **Step 3: Implement `pyenv.py`**

`src/saboteur/pyenv.py`:
```python
"""Find the interpreter that runs the project's tests (never Saboteur's own)."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def candidate_pythons(repo: Path, configured: str) -> list[list[str]]:
    if configured and configured != "auto":
        return [[configured]]
    out: list[list[str]] = []
    for rel in (".venv/Scripts/python.exe", ".venv/bin/python", "venv/Scripts/python.exe", "venv/bin/python"):
        p = repo / rel
        if p.exists():
            out.append([str(p)])
    if shutil.which("uv") and (repo / "uv.lock").exists():
        out.append(["uv", "run", "--frozen", "python"])
    if shutil.which("poetry") and (repo / "poetry.lock").exists():
        out.append(["poetry", "run", "python"])
    for name in ("python", "python3"):
        found = shutil.which(name)
        if found:
            out.append([found])
    return out


def _resolve(cmd: list[str], repo: Path) -> list[str] | None:
    """[absolute interpreter] if `cmd` can import pytest, else None."""
    try:
        r = subprocess.run(
            [*cmd, "-c", "import pytest, sys; print(sys.executable)"],
            cwd=repo, capture_output=True, text=True, encoding="utf-8", timeout=90,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    lines = r.stdout.strip().splitlines()
    exe = lines[-1].strip() if lines else ""
    return [exe] if exe and Path(exe).exists() else list(cmd)


def find_project_python(repo: Path, configured: str) -> list[str] | None:
    for cmd in candidate_pythons(repo, configured):
        found = _resolve(cmd, repo)
        if found:
            return found
    return None
```

- [ ] **Step 4: Create the plugin (report part)**

`src/saboteur/_plugin/saboteur_plugin.py`:
```python
"""Saboteur's pytest plugin. Zero dependencies beyond pytest; Python 3.9+.

Loaded with `-p saboteur_plugin` (its directory is prepended to PYTHONPATH).
Environment:
  SABOTEUR_REPORT        path of the JSON report written at session end
  SABOTEUR_OVERLAY       path of a JSON file {absolute path: source} (Task 6)
  SABOTEUR_IMPORT_ROOTS  directories (os.pathsep) put first on sys.path
  SABOTEUR_TRACE         files (os.pathsep) whose executed lines are recorded (Task 7)
  SABOTEUR_TRACE_MODE    "auto" (sys.monitoring when available) or "settrace" (Task 7)
"""
from __future__ import annotations

import json
import os
import sys

import pytest

_NORM_CACHE = {}


def _norm(path):
    r = _NORM_CACHE.get(path)
    if r is None:
        r = os.path.normcase(os.path.realpath(path))
        _NORM_CACHE[path] = r
    return r


def _load_json(env_name):
    p = os.environ.get(env_name)
    if not p:
        return None
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


_OVERLAY = {_norm(k): v for k, v in (_load_json("SABOTEUR_OVERLAY") or {}).items()}
_LOADED = set()
_PRELOADED = set()
_RECORDS = []
_COLLECT_ERRORS = []
_COVERAGE = {}
_IMPORT_LINES = {}

for _root in reversed([r for r in os.environ.get("SABOTEUR_IMPORT_ROOTS", "").split(os.pathsep) if r]):
    if _root in sys.path:
        sys.path.remove(_root)
    sys.path.insert(0, _root)

# --- overlay (Task 6) ---

# --- tracer (Task 7) ---


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if call.excinfo is not None:
        report.saboteur_exc = call.excinfo.typename
        lines = call.excinfo.exconly().strip().splitlines()
        report.saboteur_msg = lines[0][:300] if lines else None


def pytest_runtest_logreport(report):
    _RECORDS.append({
        "nodeid": report.nodeid,
        "phase": report.when,
        "outcome": report.outcome,
        "exc_type": getattr(report, "saboteur_exc", None),
        "message": getattr(report, "saboteur_msg", None),
        "duration": round(getattr(report, "duration", 0.0) or 0.0, 4),
    })


def pytest_collectreport(report):
    if report.failed:
        _COLLECT_ERRORS.append(report.nodeid)


def pytest_sessionfinish(session, exitstatus):
    path = os.environ.get("SABOTEUR_REPORT")
    if not path:
        return
    data = {
        "records": _RECORDS,
        "collect_errors": _COLLECT_ERRORS,
        "overlay_loaded": sorted(_LOADED),
        "preloaded": sorted(_PRELOADED),
        "coverage": {n: {p: sorted(ls) for p, ls in files.items()} for n, files in _COVERAGE.items()},
        "import_lines": {p: sorted(ls) for p, ls in _IMPORT_LINES.items()},
    }
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    os.replace(tmp, path)
```

- [ ] **Step 5: Implement `runner.py`**

`src/saboteur/runner.py`:
```python
"""Run pytest in a child process with the Saboteur plugin and read its JSON report."""
from __future__ import annotations

import asyncio
import json
import os
import signal
import subprocess
import time
import uuid
from pathlib import Path

from saboteur.models import RunReport, TestRecord

PLUGIN_DIR = Path(__file__).parent / "_plugin"
ISOLATION_ARGS = [
    "-p", "no:cacheprovider",
    "-p", "no:randomly",
    "-o", "addopts=",
    "-p", "saboteur_plugin",
    "--continue-on-collection-errors",
]
_DROP_ENV = (
    "PYTEST_ADDOPTS", "PYTEST_PLUGINS", "SABOTEUR_OVERLAY", "SABOTEUR_TRACE",
    "SABOTEUR_REPORT", "SABOTEUR_IMPORT_ROOTS", "SABOTEUR_TRACE_MODE",
)
_MAX_CMDLINE = 24000  # Windows limits a command line to 32767 characters


def _fit_targets(targets: list[str]) -> list[str]:
    if sum(len(t) + 1 for t in targets) <= _MAX_CMDLINE:
        return targets
    return sorted({t.split("::")[0] for t in targets})  # fall back to whole files


async def _kill_tree(proc: asyncio.subprocess.Process) -> None:
    if proc.returncode is not None:
        return
    try:
        if os.name == "nt":
            killer = await asyncio.create_subprocess_exec(
                "taskkill", "/T", "/F", "/PID", str(proc.pid),
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            await killer.wait()
        else:
            os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, OSError):
        pass
    try:
        await asyncio.wait_for(proc.wait(), 10)
    except asyncio.TimeoutError:
        pass


def _read_report(path: Path) -> RunReport:
    if not path.exists():
        return RunReport(report_missing=True)
    data = json.loads(path.read_text(encoding="utf-8"))
    return RunReport(
        records=[TestRecord(**r) for r in data.get("records", [])],
        collect_errors=data.get("collect_errors", []),
        overlay_loaded=data.get("overlay_loaded", []),
        preloaded=data.get("preloaded", []),
        coverage=data.get("coverage", {}),
        import_lines=data.get("import_lines", {}),
    )


async def run_pytest(
    python: list[str],
    *,
    cwd: Path,
    rootdir: Path,
    targets: list[str],
    workdir: Path,
    overlay: dict[str, str] | None = None,
    trace: list[str] | None = None,
    import_roots: list[str] | None = None,
    extra_args: list[str] | None = None,
    timeout_s: float = 120.0,
    hashseed: str = "0",
    stop_first: bool = False,
    ini_file: Path | None = None,
    trace_mode: str = "auto",
) -> RunReport:
    workdir.mkdir(parents=True, exist_ok=True)
    tag = uuid.uuid4().hex[:10]
    report_path = workdir / f"report-{tag}.json"
    overlay_path = workdir / f"overlay-{tag}.json"
    env = {k: v for k, v in os.environ.items() if k not in _DROP_ENV}
    env.update(
        PYTHONHASHSEED=hashseed, PYTHONIOENCODING="utf-8", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1",
        SABOTEUR_REPORT=str(report_path), SABOTEUR_TRACE_MODE=trace_mode,
    )
    env["PYTHONPATH"] = os.pathsep.join([str(PLUGIN_DIR)] + ([env["PYTHONPATH"]] if env.get("PYTHONPATH") else []))
    if overlay:
        overlay_path.write_text(json.dumps(overlay), encoding="utf-8")
        env["SABOTEUR_OVERLAY"] = str(overlay_path)
    if trace:
        env["SABOTEUR_TRACE"] = os.pathsep.join(trace)
    if import_roots:
        env["SABOTEUR_IMPORT_ROOTS"] = os.pathsep.join(import_roots)

    args = [*python, "-m", "pytest", *ISOLATION_ARGS, f"--rootdir={rootdir}", "-q", "--color=no"]
    if ini_file is not None:
        args += ["-c", str(ini_file)]
    if stop_first:
        args.append("-x")
    args += list(extra_args or [])
    args += _fit_targets(targets)

    kwargs: dict = {}
    if os.name == "nt":
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True

    t0 = time.perf_counter()
    proc = await asyncio.create_subprocess_exec(
        *args, cwd=str(cwd), env=env,
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **kwargs,
    )
    timed_out = False
    out = b""
    try:
        out, _ = await asyncio.wait_for(proc.communicate(), timeout_s)
    except asyncio.TimeoutError:
        timed_out = True
        await _kill_tree(proc)
    except asyncio.CancelledError:
        await _kill_tree(proc)
        raise
    wall = time.perf_counter() - t0

    report = RunReport(report_missing=True) if timed_out else _read_report(report_path)
    report.exit_code = proc.returncode
    report.timed_out = timed_out
    report.wall_s = wall
    report.output_tail = out.decode("utf-8", "replace")[-4000:]
    for p in (report_path, overlay_path, Path(str(report_path) + ".tmp")):
        p.unlink(missing_ok=True)
    return report
```

- [ ] **Step 6: Run the tests to verify they pass**

Run: `uv run pytest tests/test_pyenv.py tests/test_runner.py -v`
Expected: PASS (8 passed). `test_timeout_kills_the_whole_tree` takes about 15 s.

- [ ] **Step 7: Commit**

```bash
git add src/saboteur/pyenv.py src/saboteur/runner.py src/saboteur/_plugin tests/helpers.py tests/test_pyenv.py tests/test_runner.py
git commit -m "feat: isolated pytest runner with per-test JSON report and tree kill

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 6: Plugin overlay

**Files:**
- Modify: `src/saboteur/_plugin/saboteur_plugin.py`: replace the line `# --- overlay (Task 6) ---`.
- Test: `tests/test_plugin.py`

**Interfaces:**
- Consumes: `run_pytest(..., overlay={absolute path: source})` from Task 5; `paths.norm`.
- Produces: in the report, `overlay_loaded` (normed paths imported through the overlay loader) and `preloaded` (normed overlaid paths that were imported before the finder was installed). Execution (Task 14) and proofs (Task 15) rely on both.

- [ ] **Step 1: Write the failing tests**

`tests/test_plugin.py`:
```python
import asyncio

from helpers import PRICING, make_shop_repo, project_python

from saboteur.paths import norm
from saboteur.runner import run_pytest

ALWAYS_FIVE = PRICING.replace("return 0 if total >= 50 else 5", "return 5")


def run(repo, tmp_path, targets, **kw):
    return asyncio.run(
        run_pytest(project_python(), cwd=repo, rootdir=repo, targets=targets, workdir=tmp_path / "work", **kw)
    )


def test_overlay_serves_mutated_source_without_touching_disk(tmp_path):
    repo = make_shop_repo(tmp_path)
    target = repo / "src" / "shop" / "pricing.py"
    before = target.read_bytes()
    rep = run(repo, tmp_path, ["tests/test_pricing.py"], overlay={str(target): ALWAYS_FIVE})
    assert rep.status_of("tests/test_pricing.py::test_shipping_free_over_50") == ("failed", "AssertionError")
    assert rep.status_of("tests/test_pricing.py::test_discount_big_order")[0] == "passed"
    assert norm(target) in rep.overlay_loaded
    assert rep.preloaded == []
    assert target.read_bytes() == before
    assert not list(repo.rglob("__pycache__"))


def test_overlay_applies_when_conftest_imports_early(tmp_path):
    repo = make_shop_repo(tmp_path, {"tests/conftest.py": "import shop  # noqa: F401\n"})
    target = repo / "src" / "shop" / "pricing.py"
    rep = run(repo, tmp_path, ["tests/test_pricing.py"], overlay={str(target): ALWAYS_FIVE})
    assert rep.status_of("tests/test_pricing.py::test_shipping_free_over_50")[0] == "failed"
    assert norm(target) in rep.overlay_loaded


def test_overlay_serves_a_path_missing_on_disk(tmp_path):
    repo = make_shop_repo(tmp_path, {"tests/test_legacy.py": (
        "from shop.legacy import old\n\n\ndef test_old():\n    assert old() == 'old'\n"
    )})
    legacy = repo / "src" / "shop" / "legacy.py"
    rep = run(repo, tmp_path, ["tests/test_legacy.py"], overlay={str(legacy): "def old():\n    return 'old'\n"})
    assert rep.status_of("tests/test_legacy.py::test_old")[0] == "passed", rep.output_tail
    assert norm(legacy) in rep.overlay_loaded


def test_overlay_can_make_a_module_absent(tmp_path):
    repo = make_shop_repo(tmp_path)
    target = repo / "src" / "shop" / "pricing.py"
    rep = run(repo, tmp_path, ["tests/test_pricing.py"],
              overlay={str(target): 'raise ImportError("absent at base")\n'})
    assert rep.collect_errors == ["tests/test_pricing.py"]
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_plugin.py -v`
Expected: `test_overlay_serves_mutated_source_without_touching_disk` FAILS: `test_shipping_free_over_50` passes because nothing is overlaid yet.

- [ ] **Step 3: Implement the overlay**

In `src/saboteur/_plugin/saboteur_plugin.py`, add `import importlib.abc`, `import importlib.util` and `import linecache` to the imports at the top. Then replace the line `# --- overlay (Task 6) ---` with:
```python
class _OverlayLoader(importlib.abc.Loader):
    """Executes overlay source compiled with the real file name; never writes bytecode."""

    def __init__(self, fullname, origin, source):
        self.fullname = fullname
        self.origin = origin
        self.source = source

    def create_module(self, spec):
        return None

    def get_source(self, fullname):
        return self.source

    def get_code(self, fullname):
        return compile(self.source, self.origin, "exec", dont_inherit=True)

    def exec_module(self, module):
        lines = self.source.splitlines(True)
        linecache.cache[self.origin] = (len(self.source), None, lines, self.origin)
        module.__saboteur_overlay__ = True
        _LOADED.add(_norm(self.origin))
        exec(self.get_code(module.__name__), module.__dict__)


class _OverlayFinder(importlib.abc.MetaPathFinder):
    """Asks the other finders first, then swaps only the loader of overlaid files."""

    def find_spec(self, fullname, path=None, target=None):
        spec = None
        for finder in sys.meta_path:
            if finder is self or not hasattr(finder, "find_spec"):
                continue
            spec = finder.find_spec(fullname, path, target)
            if spec is not None:
                break
        if spec is None:
            return self._base_only(fullname, path)
        origin = spec.origin
        if origin and spec.has_location and _norm(origin) in _OVERLAY:
            spec.loader = _OverlayLoader(fullname, origin, _OVERLAY[_norm(origin)])
            spec.cached = None
        return spec

    def _base_only(self, fullname, path):
        """Specs for overlaid files that exist only at base (deleted on disk)."""
        name = fullname.rpartition(".")[2]
        for d in (path if path is not None else sys.path):
            if not isinstance(d, str):
                continue
            d = d or os.getcwd()
            for cand, is_pkg in ((os.path.join(d, name, "__init__.py"), True), (os.path.join(d, name + ".py"), False)):
                key = _norm(cand)
                if key in _OVERLAY and not os.path.exists(cand):
                    loader = _OverlayLoader(fullname, cand, _OVERLAY[key])
                    spec = importlib.util.spec_from_loader(fullname, loader, origin=cand, is_package=is_pkg)
                    spec.has_location = True
                    if is_pkg:
                        spec.submodule_search_locations = [os.path.dirname(cand)]
                    return spec
        return None


if _OVERLAY:
    for _m in list(sys.modules.values()):
        _f = getattr(_m, "__file__", None)
        if _f and _norm(_f) in _OVERLAY:
            _PRELOADED.add(_norm(_f))
    sys.meta_path.insert(0, _OverlayFinder())
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_plugin.py tests/test_runner.py -v`
Expected: PASS (9 passed).

- [ ] **Step 5: Commit**

```bash
git add src/saboteur/_plugin/saboteur_plugin.py tests/test_plugin.py
git commit -m "feat: in-memory import overlay with per-run self-check

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 7: Plugin tracer

**Files:**
- Modify: `src/saboteur/_plugin/saboteur_plugin.py`:
  - replace the line `# --- tracer (Task 7) ---`;
  - add a `pytest_runtest_protocol` hook;
  - call `_stop_tracing()` in `pytest_sessionfinish`.
- Modify: `tests/test_plugin.py` (append the tracer test)

**Interfaces:**
- Consumes: `run_pytest(..., trace=[absolute paths], trace_mode="auto"|"settrace")`.
- Produces:
  - `RunReport.coverage[nodeid][norm(path)] -> lines` executed while that test ran (setup, call and teardown);
  - `RunReport.import_lines[norm(path)] -> lines` executed outside any test (imports and collection).
  - The baseline (Task 9) reads both.

- [ ] **Step 1: Write the failing test**

Append to `tests/test_plugin.py`:
```python
import pytest


@pytest.mark.parametrize("mode", ["auto", "settrace"])
def test_tracer_records_lines_per_test_and_at_import(tmp_path, mode):
    repo = make_shop_repo(tmp_path)
    target = repo / "src" / "shop" / "pricing.py"
    rep = run(repo, tmp_path, ["tests/test_pricing.py"], trace=[str(target)], trace_mode=mode)
    key = norm(target)
    ship = set(rep.coverage["tests/test_pricing.py::test_shipping_free_over_50"][key])
    big = set(rep.coverage["tests/test_pricing.py::test_discount_big_order"][key])
    small = set(rep.coverage["tests/test_pricing.py::test_discount_small_order"][key])
    assert 8 in ship and 2 not in ship
    assert {2, 3} <= big and 8 not in big
    assert {2, 4} <= small and 3 not in small
    assert {1, 7} <= set(rep.import_lines[key])
```

- [ ] **Step 2: Run it to verify it fails**

Run: `uv run pytest tests/test_plugin.py -k tracer -v`
Expected: FAIL with `KeyError: 'tests/test_pricing.py::test_shipping_free_over_50'`.

- [ ] **Step 3: Implement the tracer**

Add `import threading` to the plugin's imports. Then replace the line `# --- tracer (Task 7) ---` with:
```python
_TRACE_FILES = {_norm(p) for p in os.environ.get("SABOTEUR_TRACE", "").split(os.pathsep) if p}
_CURRENT = [None]  # nodeid of the running test; None during import and collection
_STATE = {}


def _hit(path, line):
    nodeid = _CURRENT[0]
    if nodeid is None:
        _IMPORT_LINES.setdefault(path, set()).add(line)
    else:
        _COVERAGE.setdefault(nodeid, {}).setdefault(path, set()).add(line)


def _start_tracing():
    if not _TRACE_FILES:
        return
    mon = getattr(sys, "monitoring", None)
    if mon is not None and os.environ.get("SABOTEUR_TRACE_MODE", "auto") == "auto":
        for tool in (3, 4):  # never COVERAGE_ID (1) or the debugger/profiler ids
            if mon.get_tool(tool) is None:
                mon.use_tool_id(tool, "saboteur")
                _STATE["tool"] = tool
                break
    if "tool" in _STATE:
        mon = sys.monitoring
        disable = mon.DISABLE

        def on_line(code, line):
            p = _norm(code.co_filename)
            if p in _TRACE_FILES:
                _hit(p, line)
            return disable  # one event per line until restart_events() at the next test

        mon.register_callback(_STATE["tool"], mon.events.LINE, on_line)
        mon.set_events(_STATE["tool"], mon.events.LINE)
        return

    def tracer(frame, event, arg):
        p = _norm(frame.f_code.co_filename)
        if p not in _TRACE_FILES:
            return None
        if event == "line":
            _hit(p, frame.f_lineno)
        return tracer

    sys.settrace(tracer)
    threading.settrace(tracer)
    _STATE["settrace"] = True


def _stop_tracing():
    tool = _STATE.pop("tool", None)
    if tool is not None:
        mon = sys.monitoring
        mon.set_events(tool, 0)
        mon.register_callback(tool, mon.events.LINE, None)
        mon.free_tool_id(tool)
    if _STATE.pop("settrace", False):
        sys.settrace(None)
        threading.settrace(None)


_start_tracing()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item, nextitem):
    _CURRENT[0] = item.nodeid
    if "tool" in _STATE:
        sys.monitoring.restart_events()
    yield
    _CURRENT[0] = None
```

In `pytest_sessionfinish`, make `_stop_tracing()` the first statement, before `path = os.environ.get("SABOTEUR_REPORT")`.

- [ ] **Step 4: Run all of Day 1's tests**

Run: `uv run pytest -v`
Expected: PASS. Every test from Tasks 1–7 is green. Both tracer modes pass. On Python 3.11, `auto` falls back to settrace.

- [ ] **Step 5: Commit and push**

```bash
git add src/saboteur/_plugin/saboteur_plugin.py tests/test_plugin.py
git commit -m "feat: per-test line tracer with sys.monitoring and settrace fallback

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git push
```
Then check that CI is green on Windows and Linux, plugin-compat included. A red plugin-compat job usually means 3.10+ syntax crept into the plugin.
