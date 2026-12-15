# Saboteur Engine — Part 3 (Day 3, Tasks 15–21)

> Part of [the engine plan](2026-12-14-saboteur-engine.md). Read its **Global Constraints** and **Review Focus** first. Tasks here use the helpers from Parts 1–2: `make_repo`, `make_shop_repo`, `write`, `changeset_after`, `PRICING`, `project_python`, `shipping_mutant`.

---

## Task 15: Proofs

**Files:**
- Create: `src/saboteur/prove.py`
- Test: `tests/test_prove.py`

**Interfaces:**
- Consumes:
  - `LLMClient` and `BudgetExceeded` (Task 12);
  - `run_pytest` (Task 5);
  - `INVALID_EXC` (Task 14);
  - `module_name` and `import_prefixes` (Task 8);
  - the models; `norm`.
- Produces:
  - `ProofCandidate(test_code)`
  - `PROOF_SYSTEM: str`
  - `safety_problem(code) -> str | None`
  - `build_proof_prompt(m, cs, intent, module, attempt) -> list[dict]`
  - `async check_candidate(code, m, baseline, repo, workdir, timeout_s) -> tuple[bool, str]`. On success the string is the proof's failure line on the bug (for example `"AssertionError: assert 5 == 0"`), stored as `Proof.bug_output` for the report's proof card. On failure it is the reason.
  - `async prove_one(m, cs, intent, baseline, repo, llm, cfg, workdir) -> Proof`
  - `async prove_survivors(survivors, cs, intent, baseline, repo, llm, cfg, workdir, deadline, on_start=None, on_finish=None) -> tuple[list[Hole], list[Mutant], bool]`, returning (holes, unproven, partial)

**Proof rule** (spec §5.6):
- The candidate passes the static safety gate.
- It runs in an OS temp directory with an empty `pytest.ini`, with the project's import roots prepended.
- It **passes on the original twice**, with seeds 0 and 1.
- It **fails on the planted bug in the call phase**, with an exception outside `INVALID_EXC`.

- [ ] **Step 1: Write the failing tests**

`tests/test_prove.py`:
```python
import asyncio
import json
import time
from types import SimpleNamespace

from helpers import PRICING, changeset_after, make_shop_repo, project_python, shipping_mutant

from saboteur.baseline import run_baseline
from saboteur.config import Config, LLMSection
from saboteur.llm import Budget, LLMClient
from saboteur.models import ProofStatus, TaskIntent
from saboteur.prove import check_candidate, prove_one, prove_survivors, safety_problem

GOOD = "from shop.pricing import shipping\n\n\ndef test_saboteur_proof():\n    assert shipping(40) == 0\n"
WRONG = "from shop.pricing import shipping\n\n\ndef test_saboteur_proof():\n    assert shipping(40) == 5\n"
WEAK = "from shop.pricing import shipping\n\n\ndef test_saboteur_proof():\n    assert shipping(80) == 0\n"


def test_safety_gate():
    assert safety_problem(GOOD) is None
    assert safety_problem("def test_a():\n    pass\n\n\ndef test_b():\n    pass\n") == "must define exactly one test function"
    assert safety_problem("import subprocess\n\n\ndef test_a():\n    pass\n") == "imports subprocess"
    assert safety_problem("from os import system\n\n\ndef test_a():\n    pass\n") == "imports os.system"
    assert safety_problem("import os\n\n\ndef test_a():\n    os.remove('x')\n") == "calls os.remove"
    assert safety_problem("def test_a():\n    eval('1')\n") == "calls eval"
    assert safety_problem("def test_a():\n    open('x.txt', 'w')\n") == "writes a file outside tmp_path"
    assert safety_problem("def test_a(tmp_path):\n    open(tmp_path / 'x.txt', 'w')\n") is None
    assert safety_problem("from pathlib import Path\n\n\ndef test_a():\n    Path('x').write_text('y')\n") == \
        "calls .write_text() outside tmp_path"
    assert safety_problem("def test_a():\n    assert 'a-b'.replace('-', '') == 'ab'\n") is None
    assert safety_problem("def test_a(:\n").startswith("does not parse")


def setup(tmp_path):
    repo = make_shop_repo(tmp_path)
    cs = changeset_after(repo, {"src/shop/pricing.py": PRICING.replace(">= 50", ">= 40")})
    b = asyncio.run(run_baseline(repo, cs, Config(), project_python(), tmp_path / "work"))
    return repo, cs, b, shipping_mutant(cs, "    return 0 if total > 40 else 5")


def test_check_candidate(tmp_path):
    repo, cs, b, m = setup(tmp_path)
    work = tmp_path / "work"
    ok, why = asyncio.run(check_candidate(GOOD, m, b, repo, work, 30))
    assert ok, why
    ok, why = asyncio.run(check_candidate(WRONG, m, b, repo, work, 30))
    assert not ok and why.startswith("does not pass on the original code")
    ok, why = asyncio.run(check_candidate(WEAK, m, b, repo, work, 30))
    assert (ok, why) == (False, "does not fail on the bug")


def llm_replying(code):
    async def create(**kw):
        text = json.dumps({"test_code": code})
        return SimpleNamespace(model="m", choices=[SimpleNamespace(message=SimpleNamespace(content=text))], usage=None)
    return LLMClient(LLMSection(cache=False), None, Budget(60, 0.4), transport=create)


def test_prove_one_and_survivors(tmp_path):
    repo, cs, b, m = setup(tmp_path)
    work = tmp_path / "work"
    proof = asyncio.run(prove_one(m, cs, TaskIntent(), b, repo, llm_replying(GOOD), Config(), work))
    assert proof.status == ProofStatus.PROVEN and proof.test_code == GOOD
    assert proof.bug_output.startswith("AssertionError: assert 5 == 0")  # with the bug, shipping(40) is 5
    weak = asyncio.run(prove_one(m, cs, TaskIntent(), b, repo, llm_replying(WEAK), Config(), work))
    assert weak.status == ProofStatus.UNPROVEN and weak.detail == "does not fail on the bug"
    holes, unproven, partial = asyncio.run(prove_survivors(
        [m], cs, TaskIntent(), b, repo, llm_replying(GOOD), Config(), work, time.monotonic() + 120))
    assert [h.mutant.id for h in holes] == [m.id] and unproven == [] and not partial
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_prove.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.prove'`.

- [ ] **Step 3: Implement**

`src/saboteur/prove.py`:
```python
"""Prove that a bug that slipped through matters: a test that passes on the code and fails on the bug."""
from __future__ import annotations

import ast
import asyncio
import shutil
import tempfile
import time
from pathlib import Path
from typing import Callable

from pydantic import BaseModel

from saboteur.config import Config
from saboteur.execute import INVALID_EXC
from saboteur.llm import BudgetExceeded, LLMClient
from saboteur.models import Baseline, ChangeSet, Hole, Mutant, MutantSource, Proof, ProofStatus, TaskIntent
from saboteur.paths import norm
from saboteur.related import import_prefixes, module_name
from saboteur.runner import run_pytest


class ProofCandidate(BaseModel):
    test_code: str


FORBIDDEN_MODULES = {"socket", "subprocess", "requests", "urllib", "urllib3", "http", "httpx", "shutil", "ctypes",
                     "importlib", "multiprocessing", "ftplib", "smtplib", "webbrowser"}
FORBIDDEN_CALLS = {"eval", "exec", "__import__", "compile", "breakpoint", "input"}
OS_FORBIDDEN = {"system", "popen", "remove", "unlink", "rmdir", "removedirs", "rename", "replace", "kill", "killpg",
                "fork", "execv", "execve", "execl", "execlp", "execvp", "spawnl", "spawnv", "startfile", "chmod",
                "chown", "truncate"}
PATH_WRITES = {"write_text", "write_bytes", "unlink", "rmdir", "touch", "mkdir", "chmod", "symlink_to", "hardlink_to"}

PROOF_SYSTEM = (
    "You write one pytest test that exposes a specific bug. The test must PASS on the current code and FAIL "
    "on the buggy version, with an assert. Use only the standard library and pytest; the fixtures tmp_path, "
    "monkeypatch and capsys are allowed, no others. No network, no subprocesses, no file writes outside tmp_path. "
    'Reply with JSON only: {"test_code": "<the complete test file>"}'
)


def _mode_writes(call: ast.Call) -> bool:
    mode = call.args[1] if len(call.args) > 1 else next((k.value for k in call.keywords if k.arg == "mode"), None)
    if mode is None:
        return False
    if isinstance(mode, ast.Constant) and isinstance(mode.value, str):
        return any(c in mode.value for c in "wax+")
    return True  # a computed mode is treated as a write


def safety_problem(code: str) -> str | None:
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"does not parse ({e.msg})"
    tests = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test")]
    if len(tests) != 1:
        return "must define exactly one test function"
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] in FORBIDDEN_MODULES:
                    return f"imports {a.name}"
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if mod.split(".")[0] in FORBIDDEN_MODULES:
                return f"imports {mod}"
            if mod == "os":
                for a in node.names:
                    if a.name in OS_FORBIDDEN:
                        return f"imports os.{a.name}"
        elif isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name) and f.id in FORBIDDEN_CALLS:
                return f"calls {f.id}"
            if isinstance(f, ast.Name) and f.id == "open" and _mode_writes(node) \
                    and not any("tmp_path" in ast.unparse(a) for a in node.args[:1]):
                return "writes a file outside tmp_path"
            if isinstance(f, ast.Attribute):
                owner = ast.unparse(f.value)
                if owner == "os" and f.attr in OS_FORBIDDEN:
                    return f"calls os.{f.attr}"
                if f.attr in PATH_WRITES and "tmp_path" not in owner:
                    return f"calls .{f.attr}() outside tmp_path"
        elif isinstance(node, ast.Name) and node.id == "__builtins__":
            return "touches __builtins__"
    return None


def build_proof_prompt(m: Mutant, cs: ChangeSet, intent: TaskIntent, module: str | None, attempt: int) -> list[dict]:
    f = cs.file(m.path)
    lines = (f.new_content or "").split("\n") if f else []
    fn = next((x for x in cs.functions if x.key == m.function_key), None)
    if fn and fn.qualname != "<module>":
        src = "\n".join(lines[fn.start - 1:fn.end])
    else:
        src = "\n".join(lines[max(0, m.start_line - 6):m.end_line + 5])
    how = f"import it with `from {module} import ...`" if module else f"the file is {m.path}"
    parts = [
        f"User request:\n{intent.requirements_text or '(not available)'}",
        f"Code under test ({m.path}; {how}):\n```python\n{src}\n```",
        f"The bug replaces:\n```python\n{m.original_snippet}\n```\nwith:\n```python\n{m.mutated_snippet}\n```",
        f"What goes wrong: {m.bug_description}"
        + (f"\nRequirement it breaks: {m.violated_requirement}" if m.violated_requirement else ""),
        f"Write `test_saboteur_proof`: it passes on the code above and fails on the bug. (Variant {attempt + 1}.)",
    ]
    return [{"role": "system", "content": PROOF_SYSTEM}, {"role": "user", "content": "\n\n".join(parts)}]


async def check_candidate(code: str, m: Mutant, baseline: Baseline, repo: Path, workdir: Path,
                          timeout_s: float) -> tuple[bool, str]:
    d = Path(tempfile.mkdtemp(prefix="saboteur-proof-"))
    try:
        ini = d / "pytest.ini"
        ini.write_text("[pytest]\n", encoding="utf-8")
        (d / "test_saboteur_proof.py").write_text(code, encoding="utf-8", newline="\n")
        common = dict(cwd=d, rootdir=d, targets=["test_saboteur_proof.py"], workdir=workdir,
                      import_roots=baseline.import_roots, timeout_s=timeout_s, ini_file=ini)
        for seed in ("0", "1"):
            r = await run_pytest(baseline.python, hashseed=seed, **common)
            if r.timed_out:
                return False, "timed out on the original code"
            outcomes = r.outcomes()
            if not outcomes or any(s != "passed" for s in outcomes.values()):
                exc = next((x.exc_type for x in r.records if x.outcome == "failed"), None)
                exc = exc or ("CollectError" if r.collect_errors else "no test ran")
                return False, f"does not pass on the original code ({exc})"
        r = await run_pytest(baseline.python, overlay={str(repo / m.path): m.mutated_source}, **common)
        if r.timed_out:
            return False, "timed out on the bug"
        if norm(repo / m.path) not in r.overlay_loaded:
            return False, "the bug's code was never loaded"
        fails = [x for x in r.records if x.phase == "call" and x.outcome == "failed"]
        if fails and fails[0].exc_type not in INVALID_EXC:
            return True, fails[0].message or fails[0].exc_type or "failed"
        return False, "does not fail on the bug"
    finally:
        shutil.rmtree(d, ignore_errors=True)


async def prove_one(m: Mutant, cs: ChangeSet, intent: TaskIntent, baseline: Baseline, repo: Path,
                    llm: LLMClient, cfg: Config, workdir: Path) -> Proof:
    module = module_name(m.path, import_prefixes(repo))

    async def ask(i: int):
        try:
            return await llm.complete_json(f"prove:{m.id}:{i}", "prove",
                                           build_proof_prompt(m, cs, intent, module, i), ProofCandidate)
        except BudgetExceeded:
            return None

    replies = await asyncio.gather(*(ask(i) for i in range(cfg.prove.attempts)))
    attempts, last = 0, "no usable candidate"
    timeout = max(20.0, 3 * baseline.test_wall_s)
    for res in replies:
        if res is None or res.parsed is None:
            continue
        attempts += 1
        code = res.parsed.test_code
        problem = safety_problem(code)
        if problem:
            last = f"rejected: {problem}"
            continue
        ok, why = await check_candidate(code, m, baseline, repo, workdir, timeout)
        if ok:
            return Proof(mutant_id=m.id, status=ProofStatus.PROVEN, test_code=code, attempts=attempts,
                         detail="passes on the code and fails on the bug", bug_output=why)
        last = why
    return Proof(mutant_id=m.id, status=ProofStatus.UNPROVEN, attempts=attempts, detail=last)


async def prove_survivors(
    survivors: list[Mutant], cs: ChangeSet, intent: TaskIntent, baseline: Baseline, repo: Path, llm: LLMClient,
    cfg: Config, workdir: Path, deadline: float,
    on_start: Callable[[Mutant], None] | None = None,
    on_finish: Callable[[Mutant, Proof], None] | None = None,
) -> tuple[list[Hole], list[Mutant], bool]:
    order = sorted(survivors, key=lambda m: (m.violated_requirement is None, m.source != MutantSource.LLM))
    chosen = order[: cfg.prove.max_survivors]
    holes: list[Hole] = []
    unproven: list[Mutant] = list(order[cfg.prove.max_survivors:])
    if not chosen or not llm.available:
        return holes, unproven + chosen, False
    by_id = {m.id: m for m in chosen}

    async def run(m: Mutant) -> Proof:
        if on_start:
            on_start(m)
        try:
            p = await prove_one(m, cs, intent, baseline, repo, llm, cfg, workdir)
        except Exception as e:  # noqa: BLE001 - a broken proof attempt is "unproven", never a crash
            p = Proof(mutant_id=m.id, status=ProofStatus.UNPROVEN, detail=f"{type(e).__name__}: {e}")
        if on_finish:
            on_finish(m, p)
        return p

    tasks = [asyncio.create_task(run(m)) for m in chosen]
    finished: set[str] = set()
    partial = False
    try:
        for fut in asyncio.as_completed(tasks, timeout=max(0.0, deadline - time.monotonic())):
            p = await fut
            finished.add(p.mutant_id)
            if p.status == ProofStatus.PROVEN:
                holes.append(Hole(mutant=by_id[p.mutant_id], proof=p))
            else:
                unproven.append(by_id[p.mutant_id])
            if len(holes) >= cfg.verdict.early_stop_proven:
                break
    except asyncio.TimeoutError:
        partial = True
    finally:
        for t in tasks:
            if not t.done():
                t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
    unproven += [m for m in chosen if m.id not in finished]
    return holes, unproven, partial
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_prove.py -v`
Expected: PASS (3 passed).

- [ ] **Step 5: Commit**

```bash
git add src/saboteur/prove.py tests/test_prove.py
git commit -m "feat: proof tests that pass on the code twice and fail on the bug

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 16: Verdict and feedback

**Files:**
- Create: `src/saboteur/verdict.py`
- Test: `tests/test_verdict.py`

**Interfaces:**
- Consumes: the models; `Config`.
- Produces:
  - `FEEDBACK_END: str`
  - `MAX_FEEDBACK_LINES = 25`
  - `plural(n, one, many=None) -> str`
  - `ranges(lines) -> str`, for example `"5–7, 10"`
  - `decide(*, baseline, results, holes, unproven, intent, round_no, cfg, degraded=False, partial=False, round_summary=None, holes_can_block=True) -> Verdict`
  - `skip_verdict(reason) -> Verdict`
  - `feedback_text(v, report_path, include_proofs) -> str`
  - `system_message(v) -> str`

- [ ] **Step 1: Write the failing tests**

`tests/test_verdict.py`:
```python
from saboteur.config import Config
from saboteur.models import (
    Baseline, ChangeKind, Decision, Hole, InertResult, InertStatus, Mutant, MutantResult, MutantSource,
    MutantStatus, Proof, ProofStatus, TaskIntent, UncoveredLines,
)
from saboteur.verdict import (
    FEEDBACK_END, decide, feedback_text, ranges, skip_verdict, system_message,
)

FEATURE = TaskIntent(change_kind=ChangeKind.FEATURE)
REFACTOR = TaskIntent(change_kind=ChangeKind.REFACTOR)


def mut(i=1, desc="An order of exactly 40 pays shipping."):
    return Mutant(id=f"m-{i:08d}", path="src/shop/pricing.py", function_key="src/shop/pricing.py::shipping",
                  start_line=8, end_line=8, original_snippet="    return 0 if total >= 40 else 5",
                  mutated_snippet="    return 0 if total > 40 else 5", mutated_source="", bug_description=desc,
                  source=MutantSource.LLM)


def hole(i=1):
    m = mut(i)
    return Hole(mutant=m, proof=Proof(mutant_id=m.id, status=ProofStatus.PROVEN,
                                      test_code="def test_saboteur_proof():\n    assert shipping(40) == 0\n"))


def results(caught, slipped, other=0):
    rs = [MutantResult(mutant_id=f"k{i}", status=MutantStatus.KILLED) for i in range(caught)]
    rs += [MutantResult(mutant_id=f"s{i}", status=MutantStatus.SURVIVED) for i in range(slipped)]
    rs += [MutantResult(mutant_id=f"x{i}", status=MutantStatus.INVALID) for i in range(other)]
    return rs


def d(baseline=None, res=(), holes=(), unproven=(), intent=FEATURE, round_no=1, cfg=None, **kw):
    return decide(baseline=baseline or Baseline(), results=list(res), holes=list(holes), unproven=list(unproven),
                  intent=intent, round_no=round_no, cfg=cfg or Config(), **kw)


def test_ranges():
    assert ranges([5, 6, 7, 10]) == "5–7, 10"
    assert ranges([3]) == "3"


def test_nothing_found_passes_with_counts():
    v = d(res=results(3, 0, other=1))
    assert (v.decision, v.planted, v.caught, v.slipped, v.not_counted) == (Decision.PASS, 3, 3, 0, 1)
    assert "3 of 3" in v.headline


def test_newly_failing_blocks():
    v = d(baseline=Baseline(newly_failing=["tests/test_a.py::test_x"]))
    assert v.decision == Decision.BLOCK
    assert v.headline == "1 test that passed before now fails."


def test_inert_blocks_features_and_warns_refactors():
    b = Baseline(inert=[InertResult(nodeid="t::a", status=InertStatus.INERT),
                        InertResult(nodeid="t::b", status=InertStatus.NA)])
    assert d(baseline=b, intent=FEATURE).decision == Decision.BLOCK
    v = d(baseline=b, intent=REFACTOR)
    assert v.decision == Decision.WARN and v.inert == ["t::a"]


def test_proven_hole_blocks_only_when_holes_can_block():
    assert d(res=results(3, 1), holes=[hole()]).decision == Decision.BLOCK
    assert d(res=results(3, 1), holes=[hole()], holes_can_block=False).decision == Decision.WARN


def test_uncovered_and_unproven_warn():
    b = Baseline(uncovered=[UncoveredLines(path="a.py", lines=[3, 4])])
    assert d(baseline=b).decision == Decision.WARN
    cfg = Config()
    cfg.verdict.block_on_uncovered = True
    assert d(baseline=b, cfg=cfg).decision == Decision.BLOCK
    assert d(res=results(1, 1), unproven=[mut()]).decision == Decision.WARN


def test_feedback_is_short_ordered_and_ends_with_the_rule():
    holes = [hole(i) for i in range(1, 30)]
    v = d(baseline=Baseline(newly_failing=["t::x"]), res=results(2, 29), holes=holes)
    text = feedback_text(v, "C:/r/report.html", include_proofs=False)
    lines = text.split("\n")
    assert len(lines) <= 25
    assert lines[-1] == FEEDBACK_END.format(path="C:/r/report.html")
    assert "test_saboteur_proof" not in text
    small = feedback_text(d(res=results(3, 1), holes=[hole()]), "r.html", include_proofs=True)
    assert "test_saboteur_proof" in small and "src/shop/pricing.py:8" in small


def test_system_message_and_skip():
    v = d(res=results(2, 1), baseline=Baseline(uncovered=[UncoveredLines(path="a.py", lines=[3, 4])]),
          unproven=[mut()])
    v.report_path = "r.html"
    assert system_message(v) == ("Saboteur: 2 of 3 planted bugs caught · 1 slipped through (we couldn't show it "
                                 "matters) · 2 changed lines untested · report: r.html")
    s = skip_verdict("no Python interpreter with pytest was found")
    assert s.decision == Decision.SKIP and system_message(s).startswith("Saboteur skipped:")
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_verdict.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.verdict'`.

- [ ] **Step 3: Implement**

`src/saboteur/verdict.py`:
```python
"""Turn findings into one decision, a headline, agent feedback and a one-line user message."""
from __future__ import annotations

from saboteur.config import Config
from saboteur.models import (
    Baseline, ChangeKind, Decision, Hole, InertStatus, Mutant, MutantResult, MutantStatus, TaskIntent, Verdict,
)

FEEDBACK_END = "Strengthen the tests; don't change the source just to defeat this check. Full report: {path}"
MAX_FEEDBACK_LINES = 25


def plural(n: int, one: str, many: str | None = None) -> str:
    return one if n == 1 else (many or one + "s")


def ranges(lines: list[int]) -> str:
    out: list[str] = []
    for ln in sorted(set(lines)):
        if out and "–" not in out[-1] and int(out[-1]) == ln - 1:
            out[-1] = f"{out[-1]}–{ln}"
        elif out and "–" in out[-1] and int(out[-1].split("–")[1]) == ln - 1:
            out[-1] = f"{out[-1].split('–')[0]}–{ln}"
        else:
            out.append(str(ln))
    return ", ".join(out)


def _one_line(s: str, limit: int = 160) -> str:
    return " ".join(s.split())[:limit]


def _headline(v: Verdict) -> str:
    if v.newly_failing:
        n = len(v.newly_failing)
        return f"{n} {plural(n, 'test')} that passed before now {plural(n, 'fails', 'fail')}."
    parts = []
    if v.round_summary:
        parts.append(v.round_summary)
    if v.planted:
        parts.append(f"Your tests caught {v.caught} of {v.planted} planted bugs.")
    if v.holes:
        n = len(v.holes)
        parts.append(f"{n} {plural(n, 'slips', 'slip')} through, and a new test proves "
                     f"{'it matters' if n == 1 else 'each one matters'}.")
    if v.inert:
        n = len(v.inert)
        parts.append(f"{n} new {plural(n, 'test')} {plural(n, 'passes', 'pass')} even without the change.")
    if not parts:
        parts.append("No planted bug could run against these tests." if v.uncovered else "Nothing to check here.")
    return " ".join(parts)


def decide(
    *, baseline: Baseline, results: list[MutantResult], holes: list[Hole], unproven: list[Mutant],
    intent: TaskIntent, round_no: int, cfg: Config, degraded: bool = False, partial: bool = False,
    round_summary: str | None = None, holes_can_block: bool = True,
) -> Verdict:
    caught = sum(r.status == MutantStatus.KILLED for r in results)
    slipped = sum(r.status == MutantStatus.SURVIVED for r in results)
    inert = [i.nodeid for i in baseline.inert if i.status == InertStatus.INERT]
    v = Verdict(
        decision=Decision.PASS, planted=caught + slipped, caught=caught, slipped=slipped,
        not_counted=len(results) - caught - slipped, newly_failing=list(baseline.newly_failing), inert=inert,
        uncovered=list(baseline.uncovered), holes=list(holes), unproven=list(unproven), round_no=round_no,
        round_summary=round_summary, degraded=degraded, partial=partial,
    )
    block: list[str] = []
    warn: list[str] = []
    if v.newly_failing:
        (block if cfg.verdict.block_on_newly_failing else warn).append("tests that passed before now fail")
    rule = cfg.verdict.block_on_inert_tests
    inert_blocks = rule is True or (rule == "auto" and intent.change_kind in (ChangeKind.FEATURE, ChangeKind.BUGFIX))
    if inert:
        (block if inert_blocks else warn).append("new tests pass even without the change")
    if holes:
        if holes_can_block and len(holes) >= cfg.verdict.block_on_proven_gaps:
            block.append("proven holes in the tests")
        else:
            warn.append("proven holes in the tests")
    if v.uncovered:
        (block if cfg.verdict.block_on_uncovered else warn).append("changed lines that no test runs")
    if unproven:
        warn.append("planted bugs slipped through (we couldn't show they matter)")
    if degraded:
        warn.append("some checks were limited (the LLM was unavailable)")
    if partial:
        warn.append("time ran out before every check finished")
    v.decision = Decision.BLOCK if block else Decision.WARN if warn else Decision.PASS
    v.reasons = block + warn
    v.headline = _headline(v)
    return v


def skip_verdict(reason: str) -> Verdict:
    return Verdict(decision=Decision.SKIP, skip_reason=reason, headline=f"Saboteur skipped this check: {reason}.")


def feedback_text(v: Verdict, report_path: str | None, include_proofs: bool) -> str:
    out = [f'Saboteur blocked "done": {v.headline}']
    if v.newly_failing:
        out.append("Tests that fail now but passed before this change:")
        out += [f"  - {n}" for n in v.newly_failing]
    if v.inert:
        out.append("New tests that pass even without your change, so they do not check it:")
        out += [f"  - {n}" for n in v.inert]
    if v.holes:
        out.append("Planted bugs your tests miss (each proven by a test that passes on your code and fails on the bug):")
        for h in v.holes:
            m = h.mutant
            out.append(f"  - {m.path}:{m.start_line} ({m.function_key.split('::')[-1]}): {_one_line(m.bug_description)}")
            out.append(f"    was: {_one_line(m.original_snippet)}  ->  bug: {_one_line(m.mutated_snippet)}")
            if include_proofs and h.proof.test_code:
                out.append("    proof:")
                out += [f"      {ln}" for ln in h.proof.test_code.strip().split("\n")]
    if v.uncovered:
        out.append("Changed lines that no test runs:")
        out += [f"  - {u.path}: lines {ranges(u.lines)}" for u in v.uncovered]
    if len(out) > MAX_FEEDBACK_LINES - 1:
        keep = MAX_FEEDBACK_LINES - 2
        hidden = len(out) - keep
        out = out[:keep] + [f"  … {hidden} more lines in the report"]
    return "\n".join(out + [FEEDBACK_END.format(path=report_path or "(not written)")])


def system_message(v: Verdict) -> str:
    if v.decision == Decision.SKIP:
        return f"Saboteur skipped: {v.skip_reason}"
    parts = []
    if v.round_summary:
        parts.append(v.round_summary.rstrip("."))
    if v.newly_failing:
        n = len(v.newly_failing)
        parts.append(f"{n} {plural(n, 'test')} that passed before now {plural(n, 'fails', 'fail')}")
    if v.planted:
        parts.append(f"{v.caught} of {v.planted} planted bugs caught")
    if v.holes:
        n = len(v.holes)
        parts.append(f"{n} proven {plural(n, 'hole')}")
    if v.unproven:
        n = len(v.unproven)
        parts.append(f"{n} slipped through (we couldn't show {'it matters' if n == 1 else 'they matter'})")
    if v.inert:
        n = len(v.inert)
        parts.append(f"{n} new {plural(n, 'test')} {plural(n, 'passes', 'pass')} without the change")
    lines = sum(len(u.lines) for u in v.uncovered)
    if lines:
        parts.append(f"{lines} changed {plural(lines, 'line')} untested")
    if v.degraded:
        parts.append("LLM unavailable, so some checks were limited")
    if v.partial:
        parts.append("time ran out before every check finished")
    if not parts:
        parts.append("nothing to check")
    if v.report_path:
        parts.append(f"report: {v.report_path}")
    return "Saboteur: " + " · ".join(parts)
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_verdict.py -v`
Expected: PASS (8 passed).

- [ ] **Step 5: Commit**

```bash
git add src/saboteur/verdict.py tests/test_verdict.py
git commit -m "feat: verdict rules, plain headlines, bounded agent feedback

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 17: Events and plain report

**Files:**
- Create: `src/saboteur/events.py`, `src/saboteur/report.py`
- Test: `tests/test_events.py`

**Interfaces:**
- Consumes: `Verdict` and `ranges` (Task 16).
- Produces:
  - `EventLog(runs_dir, run_id=None)` with `.run_id`, `.dir`, `.path` and `.emit(type, data=None, parent_id=None) -> int` (seq). The envelope is `{"v":1,"run_id","seq","ts","type","parent_id","data"}`.
  - `read_events(path) -> list[dict]`
  - `HONESTY: str`
  - `write_report(run_dir, verdict, events_path) -> Path`, which writes `report.html` with the verdict and events embedded as `<script type="application/json" id="saboteur-data">`.
- The Day-4 web plan replaces the template in `report.py`. It keeps `write_report`'s signature and the embedded data contract.

- [ ] **Step 1: Write the failing tests**

`tests/test_events.py`:
```python
import json
import re

from saboteur.events import EventLog, read_events
from saboteur.models import Decision, Hole, Mutant, MutantSource, Proof, ProofStatus, Verdict
from saboteur.report import HONESTY, write_report


def test_envelope_and_sequence(tmp_path):
    log = EventLog(tmp_path / "runs", run_id="r1")
    assert log.emit("run.started", {"a": 1}) == 1
    assert log.emit("gate.decision", {}, parent_id=1) == 2
    ev = read_events(log.path)
    assert [e["seq"] for e in ev] == [1, 2]
    assert ev[0]["v"] == 1 and ev[0]["run_id"] == "r1" and ev[0]["type"] == "run.started"
    assert ev[1]["parent_id"] == 1 and isinstance(ev[0]["ts"], float)


def test_keys_are_redacted(tmp_path):
    log = EventLog(tmp_path / "runs", run_id="r2")
    log.emit("llm.call", {"api_key": "sk-secret-123", "note": "token fw_ABCDEFGHIJKLMNOPQRST"})
    raw = log.path.read_text(encoding="utf-8")
    assert "sk-secret-123" not in raw and "fw_ABCDEFGHIJKLMNOPQRST" not in raw and "[redacted]" in raw


def test_read_events_skips_broken_lines(tmp_path):
    p = tmp_path / "events.jsonl"
    p.write_text('{"seq": 1}\nnot json\n{"seq": 2}\n', encoding="utf-8")
    assert [e["seq"] for e in read_events(p)] == [1, 2]


def test_report_is_self_contained_and_escaped(tmp_path):
    log = EventLog(tmp_path / "runs", run_id="r3")
    log.emit("run.started", {})
    evil = "</script><img src=x onerror=alert(1)>"
    m = Mutant(id="m-1", path="a.py", function_key="a.py::f", start_line=2, end_line=2, original_snippet="x",
               mutated_snippet="y", mutated_source="", bug_description=evil, source=MutantSource.LLM)
    v = Verdict(decision=Decision.BLOCK, headline="Your tests caught 1 of 2 planted bugs.", planted=2, caught=1,
                slipped=1, holes=[Hole(mutant=m, proof=Proof(mutant_id="m-1", status=ProofStatus.PROVEN))])
    html = write_report(log.dir, v, log.path).read_text(encoding="utf-8")
    assert "<img src=x" not in html
    assert "1 of 2" in html and HONESTY in html
    assert "http://" not in html and "https://" not in html  # works offline: no external resources
    blob = re.search(r'<script type="application/json" id="saboteur-data">(.*?)</script>', html, re.S).group(1)
    data = json.loads(blob)
    assert data["verdict"]["holes"][0]["mutant"]["bug_description"] == evil
    assert data["events"][0]["type"] == "run.started"
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_events.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.events'`.

- [ ] **Step 3: Implement**

`src/saboteur/events.py`:
```python
"""Append-only JSONL event log, one per run. Readers ignore unknown types."""
from __future__ import annotations

import json
import re
import threading
import time
import uuid
from pathlib import Path

_KEY_FIELD = re.compile(r'(?i)("?[a-z_-]*(?:api[_-]?key|authorization|token|secret|password)"?\s*[:=]\s*"?)([^\s",}]+)')
_FW_KEY = re.compile(r"\bfw_[A-Za-z0-9]{10,}")


def _redact(line: str) -> str:
    return _FW_KEY.sub("[redacted]", _KEY_FIELD.sub(r"\1[redacted]", line))


class EventLog:
    def __init__(self, runs_dir: Path, run_id: str | None = None):
        self.run_id = run_id or time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:4]
        self.dir = Path(runs_dir) / self.run_id
        self.dir.mkdir(parents=True, exist_ok=True)
        self.path = self.dir / "events.jsonl"
        self._seq = 0
        self._lock = threading.Lock()

    def emit(self, type: str, data: dict | None = None, parent_id: int | None = None) -> int:
        with self._lock:
            self._seq += 1
            envelope = {"v": 1, "run_id": self.run_id, "seq": self._seq, "ts": round(time.time(), 3),
                        "type": type, "parent_id": parent_id, "data": data or {}}
            line = _redact(json.dumps(envelope, ensure_ascii=False, default=str))
            with open(self.path, "a", encoding="utf-8", newline="\n") as fh:
                fh.write(line + "\n")
            return self._seq


def read_events(path: Path) -> list[dict]:
    out = []
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    continue
    except OSError:
        return []
    return out
```

`src/saboteur/report.py`:
```python
"""report.html: one self-contained file. The verdict and events are embedded; the Day-4 web app replaces TEMPLATE."""
from __future__ import annotations

import html
import json
from pathlib import Path

from saboteur.events import read_events
from saboteur.models import Verdict
from saboteur.verdict import ranges

HONESTY = ("Saboteur plants bugs on purpose, in memory only, to test your tests. "
           "A caught bug means a test noticed it. Your files were never changed.")

TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Saboteur report: __TITLE__</title>
<style>
body{font:16px/1.6 system-ui,sans-serif;max-width:46rem;margin:2rem auto;padding:0 1rem;color:#16130f;background:#f6f1e7}
h1{font-size:1.6rem;line-height:1.25}.honesty{font:13px/1.5 ui-monospace,monospace;color:#5e574c}
code,pre{font:14px/1.5 ui-monospace,monospace;background:#fffdf8;padding:.1rem .3rem;border-radius:4px}
li{margin:.4rem 0}.count{font-size:2.2rem;font-variant-numeric:tabular-nums}
</style></head><body>
<p class="honesty">__HONESTY__</p>
__BODY__
<script type="application/json" id="saboteur-data">__DATA__</script>
</body></html>
"""


def _e(s: object) -> str:
    return html.escape(str(s), quote=True)


def _body(v: Verdict) -> str:
    out = [f"<h1>{_e(v.headline)}</h1>"]
    if v.planted:
        out.append(f'<p class="count">{v.caught} of {v.planted}</p><p>planted bugs were caught by your tests.</p>')
    if v.newly_failing:
        out.append("<h2>Tests that passed before and fail now</h2><ul>"
                   + "".join(f"<li><code>{_e(n)}</code></li>" for n in v.newly_failing) + "</ul>")
    if v.holes:
        out.append("<h2>Bugs that slipped through, with proof</h2><ul>")
        for h in v.holes:
            m = h.mutant
            out.append(f"<li>{_e(m.bug_description)}<br><code>{_e(m.path)}:{m.start_line}</code>"
                       f"<pre>was: {_e(m.original_snippet)}\nbug: {_e(m.mutated_snippet)}</pre>"
                       + (f"<pre>{_e(h.proof.test_code)}</pre>" if h.proof.test_code else "")
                       + (f"<p>With the bug, the proof fails: <code>{_e(h.proof.bug_output)}</code></p>"
                          if h.proof.bug_output else "") + "</li>")
        out.append("</ul>")
    if v.unproven:
        out.append("<h2>Slipped through, but we couldn't show this matters</h2><ul>"
                   + "".join(f"<li>{_e(m.bug_description)} <code>{_e(m.path)}:{m.start_line}</code></li>"
                             for m in v.unproven) + "</ul>")
    if v.inert:
        out.append("<h2>New tests that pass even without the change</h2><ul>"
                   + "".join(f"<li><code>{_e(n)}</code></li>" for n in v.inert) + "</ul>")
    if v.uncovered:
        out.append("<h2>Changed lines no test runs</h2><ul>"
                   + "".join(f"<li><code>{_e(u.path)}</code>: lines {_e(ranges(u.lines))}</li>" for u in v.uncovered)
                   + "</ul>")
    if v.skip_reason:
        out.append(f"<p>{_e(v.skip_reason)}</p>")
    return "\n".join(out)


def write_report(run_dir: Path, verdict: Verdict, events_path: Path) -> Path:
    data = {"verdict": verdict.model_dump(mode="json"), "events": read_events(events_path)}
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    page = (TEMPLATE.replace("__TITLE__", _e(verdict.headline)).replace("__HONESTY__", _e(HONESTY))
            .replace("__BODY__", _body(verdict)).replace("__DATA__", blob))
    out = Path(run_dir) / "report.html"
    out.write_text(page, encoding="utf-8", newline="\n")
    return out
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_events.py -v`
Expected: PASS (4 passed).

- [ ] **Step 5: Commit**

```bash
git add src/saboteur/events.py src/saboteur/report.py tests/test_events.py
git commit -m "feat: redacted JSONL events and a self-contained plain report

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 18: Session, gate, intent

**Files:**
- Create: `src/saboteur/session.py`, `src/saboteur/gate.py`, `src/saboteur/intent.py`
- Test: `tests/test_gate_intent.py`

**Interfaces:**
- Consumes: the models.
- Produces:
  - `session.SessionState(session_id, base_tree, rounds_this_request, last_checked_hash, last_report, open_holes)`
  - `session.load_session(repo, sid) -> SessionState`
  - `session.save_session(repo, state) -> None`
  - `gate.DEFAULT_CLAIMS: list[str]`
  - `gate.GateDecision(run: bool, reason: str)`
  - `gate.claim_gate(message, payload, patterns) -> GateDecision`
  - `gate.change_gate(cs, session) -> GateDecision`, whose reasons are `"no Python changes"`, `"already checked"` and `"changed"`
  - `intent.change_kind(text) -> ChangeKind`
  - `intent.last_user_prompt(path) -> str`
  - `intent.last_assistant_text(path) -> str`
  - `intent.read_intent(transcript_path, last_message) -> TaskIntent`

- [ ] **Step 1: Write the failing tests**

`tests/test_gate_intent.py`:
```python
import json

from saboteur.gate import change_gate, claim_gate
from saboteur.intent import change_kind, read_intent
from saboteur.models import ChangedFile, ChangeKind, ChangeSet, FileKind, FileStatus
from saboteur.session import SessionState, load_session, save_session


def test_claims_pass_the_gate():
    for msg in ["Done — all tests pass.", "I've implemented the loyalty discount.", "Đã xong, test chạy pass."]:
        assert claim_gate(msg, {}, "default").run, msg


def test_question_or_no_claim_skips():  # Review Focus 3
    assert claim_gate("Done. Should I also update the README?", {}, "default").reason == "the agent asked a question"
    assert claim_gate("Here is what I found in the code.", {}, "default").reason == "no completion claim"
    assert not claim_gate("", {}, "default").run


def test_background_tasks_hold_the_gate():
    assert claim_gate("Done.", {"background_tasks": [{"id": "b1"}]}, "default").reason == "background tasks still running"


def test_custom_patterns():
    assert claim_gate("Shipped it.", {}, [r"\bshipped\b"]).run
    assert not claim_gate("Done.", {}, [r"\bshipped\b"]).run


def test_change_gate():
    py = ChangedFile(path="a.py", kind=FileKind.SOURCE, status=FileStatus.MODIFIED, changed_lines=[1])
    assert change_gate(ChangeSet(), SessionState(session_id="s")).reason == "no Python changes"
    cs = ChangeSet(files=[py], hash="h1")
    assert change_gate(cs, SessionState(session_id="s", last_checked_hash="h1")).reason == "already checked"
    assert change_gate(cs, SessionState(session_id="s")).run


def test_session_round_trip_and_corrupt_file(tmp_path):
    st = SessionState(session_id="abc/1", base_tree="t1", rounds_this_request=1, last_checked_hash="h")
    save_session(tmp_path, st)
    assert load_session(tmp_path, "abc/1") == st
    assert load_session(tmp_path, "missing") == SessionState(session_id="missing")
    (tmp_path / ".saboteur" / "sessions" / "bad.json").write_text("{nope", encoding="utf-8")
    assert load_session(tmp_path, "bad") == SessionState(session_id="bad")


def test_change_kind():
    assert change_kind("Fix the crash when the cart is empty") == ChangeKind.BUGFIX
    assert change_kind("Refactor pricing into a class") == ChangeKind.REFACTOR
    assert change_kind("Add a loyalty discount for members") == ChangeKind.FEATURE
    assert change_kind("Thêm giảm giá cho thành viên") == ChangeKind.FEATURE
    assert change_kind("Sửa lỗi phí ship") == ChangeKind.BUGFIX
    assert change_kind("hello") == ChangeKind.UNKNOWN


def write_transcript(path, entries):
    path.write_text("\n".join(json.dumps(e) for e in entries) + "\nnot json\n", encoding="utf-8")


def test_reads_last_genuine_user_prompt_and_claims(tmp_path):
    t = tmp_path / "t.jsonl"
    write_transcript(t, [
        {"type": "user", "message": {"role": "user", "content": "Add a loyalty discount for members."}},
        {"type": "assistant", "message": {"role": "assistant", "content": [
            {"type": "text", "text": "Working on it."}, {"type": "tool_use", "id": "t1", "name": "Edit", "input": {}}]}},
        {"type": "user", "message": {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": "t1", "content": "ok"}]}},
        {"type": "user", "isMeta": True, "message": {"role": "user", "content": "<local-command-stdout>x</local-command-stdout>"}},
        {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "Done — all tests pass."}]}},
    ])
    intent = read_intent(t, None)
    assert intent.requirements_text == "Add a loyalty discount for members."
    assert intent.claims == "Done — all tests pass."
    assert intent.change_kind == ChangeKind.FEATURE


def test_missing_transcript_gives_an_empty_intent(tmp_path):
    intent = read_intent(tmp_path / "nope.jsonl", "Done")
    assert (intent.requirements_text, intent.claims, intent.change_kind) == ("", "Done", ChangeKind.UNKNOWN)
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_gate_intent.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.gate'`.

- [ ] **Step 3: Implement**

`src/saboteur/session.py`:
```python
"""Per-session state in .saboteur/sessions/<id>.json. Rounds are counted per user request."""
from __future__ import annotations

import os
import re
from pathlib import Path

from pydantic import BaseModel, ValidationError

from saboteur.models import Hole


class SessionState(BaseModel):
    session_id: str
    base_tree: str | None = None
    rounds_this_request: int = 0
    last_checked_hash: str | None = None
    last_report: str | None = None
    open_holes: list[Hole] = []


def _path(repo: Path, session_id: str) -> Path:
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", session_id)[:100] or "default"
    return Path(repo) / ".saboteur" / "sessions" / f"{safe}.json"


def load_session(repo: Path, session_id: str) -> SessionState:
    p = _path(repo, session_id)
    try:
        return SessionState.model_validate_json(p.read_text(encoding="utf-8"))
    except (OSError, ValueError, ValidationError):
        return SessionState(session_id=session_id)


def save_session(repo: Path, state: SessionState) -> None:
    p = _path(repo, state.session_id)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(state.model_dump_json(indent=2), encoding="utf-8", newline="\n")
    os.replace(tmp, p)
```

`src/saboteur/gate.py`:
```python
"""Run only when the agent claims it is done, is not asking a question, and the change is new."""
from __future__ import annotations

import re
from dataclasses import dataclass

from saboteur.models import ChangeSet
from saboteur.session import SessionState

DEFAULT_CLAIMS = [
    r"\b(done|finished|completed?|implemented|fixed|resolved|ready (for review|to merge)|all set)\b",
    r"\b(all )?(the )?tests? (now )?(pass|passes|passed|passing|are passing|are green)\b",
    r"(xong|hoàn (thành|tất)|đã (sửa|thêm|cài đặt|triển khai)|chạy (qua|pass))",
]


@dataclass
class GateDecision:
    run: bool
    reason: str


def claim_gate(message: str | None, payload: dict, patterns: str | list[str]) -> GateDecision:
    msg = (message or "").strip()
    if not msg:
        return GateDecision(False, "no final message")
    if payload.get("background_tasks"):
        return GateDecision(False, "background tasks still running")
    last_line = [ln for ln in msg.splitlines() if ln.strip()][-1].rstrip()
    if last_line.endswith(("?", "？")):
        return GateDecision(False, "the agent asked a question")
    pats = DEFAULT_CLAIMS if patterns == "default" else list(patterns)
    if not any(re.search(p, msg, re.IGNORECASE) for p in pats):
        return GateDecision(False, "no completion claim")
    return GateDecision(True, "completion claim")


def change_gate(cs: ChangeSet, session: SessionState) -> GateDecision:
    if not cs.source_files() and not cs.test_files():
        return GateDecision(False, "no Python changes")
    if session.last_checked_hash == cs.hash:
        return GateDecision(False, "already checked")
    return GateDecision(True, "changed")
```

`src/saboteur/intent.py`:
```python
"""What the user asked for, read from the Claude Code transcript. Fails soft: the format is internal."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Iterator

from saboteur.models import ChangeKind, TaskIntent

BUGFIX = re.compile(r"\b(fix|fixes|fixing|bug|bugs|broken|crash|crashes|error|regression|wrong|incorrect|fails?|failing)\b"
                    r"|sửa|lỗi", re.IGNORECASE)
FEATURE = re.compile(r"\b(add|adds|adding|implement|create|build|support|new|feature|introduce|allow|enable)\b"
                     r"|thêm|tạo|hỗ trợ|tính năng|triển khai", re.IGNORECASE)
REFACTOR = re.compile(r"\b(refactor|rename|clean ?up|reorgani[sz]e|restructure|simplify|move|extract)\b"
                      r"|tái cấu trúc|đổi tên|dọn", re.IGNORECASE)
_SKIP_PREFIXES = ("<command-", "<local-command", "<system-reminder", "Stop hook feedback", 'Saboteur blocked "done"')


def change_kind(text: str) -> ChangeKind:
    if BUGFIX.search(text):
        return ChangeKind.BUGFIX
    if REFACTOR.search(text) and not FEATURE.search(text):
        return ChangeKind.REFACTOR
    if FEATURE.search(text):
        return ChangeKind.FEATURE
    if REFACTOR.search(text):
        return ChangeKind.REFACTOR
    return ChangeKind.UNKNOWN


def _entries(path: Path | None) -> Iterator[dict]:
    if path is None:
        return
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                if isinstance(e, dict):
                    yield e
    except OSError:
        return


def _text(content) -> str | None:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            return None
        texts = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
        return "\n".join(t for t in texts if t) or None
    return None


def last_user_prompt(path: Path | None) -> str:
    last = ""
    for e in _entries(path):
        if e.get("type") != "user" or e.get("isMeta"):
            continue
        t = _text((e.get("message") or {}).get("content"))
        if t and not t.lstrip().startswith(_SKIP_PREFIXES):
            last = t
    return last


def last_assistant_text(path: Path | None) -> str:
    last = ""
    for e in _entries(path):
        if e.get("type") == "assistant":
            t = _text((e.get("message") or {}).get("content"))
            if t:
                last = t
    return last


def read_intent(transcript_path: Path | None, last_message: str | None) -> TaskIntent:
    request = last_user_prompt(transcript_path)[:4000]
    claims = last_message if last_message is not None else last_assistant_text(transcript_path)
    return TaskIntent(requirements_text=request, claims=(claims or "")[:4000], change_kind=change_kind(request))
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_gate_intent.py -v`
Expected: PASS (9 passed).

- [ ] **Step 5: Commit**

```bash
git add src/saboteur/session.py src/saboteur/gate.py src/saboteur/intent.py tests/test_gate_intent.py
git commit -m "feat: completion-claim gate, per-request session state, transcript intent

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 19: Pipeline

**Files:**
- Create: `src/saboteur/pipeline.py`
- Modify: `tests/helpers.py` (add `routing_transport`, `BUG_REPLY`, `PROOF_REPLY`)
- Test: `tests/test_pipeline.py`

**Interfaces:**
- Consumes: everything above.
- Produces:
  - `make_llm(repo, cfg, events, transport=None) -> LLMClient` (emits `llm.call` events, without prompt text)
  - `related_tests_text(repo, base, limit) -> str`
  - `async recheck_holes(holes, repo, cs, base, cfg, workdir) -> tuple[list[Hole], list[Hole]]`, returning (closed, still open)
  - `async run_check(repo, cfg, cs, *, intent, session, llm, events, use_llm=True) -> Verdict`: writes `summary.json` and `report.html` into `events.dir`, and removes the `work/` scratch directory

**Order** (spec §4):
1. scope event
2. interpreter (skip if none)
3. baseline and findings
4. **short-circuit on newly failing tests**
5. re-check open holes (round N+1)
6. LLM bugs first, then operator bugs
7. validation, plus "no test runs this code"
8. `mutate.done`
9. execute, with a deadline at 60% of the budget
10. prove survivors, until the budget minus 5 s
11. decide
12. finish

- [ ] **Step 1: Extend the helpers and write the failing tests**

Append to `tests/helpers.py`:
```python
import json as _json
from types import SimpleNamespace as _NS

BUG_REPLY = _json.dumps({"bugs": [{
    "path": "src/shop/pricing.py", "function": "shipping",
    "original": "return 0 if total >= 40 else 5", "mutated": "return 0 if total > 40 else 5",
    "description": "An order of exactly 40 still pays shipping.", "violated_requirement": "Free shipping from 40",
}]})
PROOF_REPLY = _json.dumps({"test_code": (
    "from shop.pricing import shipping\n\n\ndef test_saboteur_proof():\n    assert shipping(40) == 0\n"
)})


def routing_transport(calls: list, bug_reply: str = BUG_REPLY, proof_reply: str = PROOF_REPLY):
    """A fake Fireworks endpoint: proof prompts get proof_reply, bug prompts get bug_reply."""
    async def create(**kw):
        calls.append(kw)
        system = kw["messages"][0]["content"]
        text = proof_reply if "exposes a specific bug" in system else bug_reply
        return _NS(model="fake/served", choices=[_NS(message=_NS(content=text))], usage=None)
    return create
```

`tests/test_pipeline.py`:
```python
import asyncio
import json

from helpers import PRICING, changeset_after, make_shop_repo, project_python, routing_transport, shipping_mutant, write

from saboteur.baseline import run_baseline
from saboteur.config import Config
from saboteur.events import EventLog, read_events
from saboteur.models import ChangeKind, Decision, Hole, Proof, ProofStatus, TaskIntent
from saboteur.pipeline import make_llm, recheck_holes, run_check
from saboteur.scope import compute_changeset

SHIP_40 = PRICING.replace(">= 50", ">= 40")
FEATURE = TaskIntent(requirements_text="Free shipping from 40", change_kind=ChangeKind.FEATURE)


def small_cfg():
    cfg = Config()
    cfg.mutate.max_per_function = 4
    cfg.prove.max_survivors = 2
    cfg.llm.cache = False
    return cfg


def check(tmp_path, files, cfg=None, calls=None, use_llm=True, intent=FEATURE):
    repo = make_shop_repo(tmp_path)
    cs = changeset_after(repo, files)
    cfg = cfg or small_cfg()
    events = EventLog(repo / ".saboteur" / "runs")
    llm = make_llm(repo, cfg, events, transport=routing_transport(calls if calls is not None else []))
    v = asyncio.run(run_check(repo, cfg, cs, intent=intent, session=None, llm=llm, events=events, use_llm=use_llm))
    return repo, events, v


def test_block_with_a_proven_hole(tmp_path):
    calls = []
    repo, events, v = check(tmp_path, {"src/shop/pricing.py": SHIP_40}, calls=calls)
    assert v.decision == Decision.BLOCK, v.reasons
    assert v.holes and "test_saboteur_proof" in v.holes[0].proof.test_code
    assert v.planted == v.caught + v.slipped and v.planted >= 2
    types = [e["type"] for e in read_events(events.path)]
    for t in ("run.started", "scope.ready", "baseline.done", "mutant.generated", "mutate.done",
              "mutant.finished", "proof.finished", "llm.call", "budget.decision", "verdict.ready", "run.finished"):
        assert t in types, t
    assert (events.dir / "report.html").exists() and not (events.dir / "work").exists()
    summary = json.loads((events.dir / "summary.json").read_text(encoding="utf-8"))
    assert summary["decision"] == "block" and summary["report_path"].endswith("report.html")


def test_without_llm_survivors_only_warn(tmp_path):
    calls = []
    repo, events, v = check(tmp_path, {"src/shop/pricing.py": SHIP_40}, calls=calls, use_llm=False)
    assert v.decision == Decision.WARN and v.unproven and not v.holes and not v.degraded
    assert calls == []


def test_newly_failing_short_circuits_without_llm(tmp_path):
    calls = []
    repo, events, v = check(tmp_path, {"src/shop/pricing.py": PRICING.replace("total * 0.9", "total * 0.8")},
                            calls=calls)
    assert v.decision == Decision.BLOCK and v.newly_failing and calls == []
    assert "mutate.done" not in [e["type"] for e in read_events(events.path)]


def test_missing_interpreter_skips_with_reason(tmp_path):  # Review Focus 1
    cfg = small_cfg()
    cfg.saboteur.python = str(tmp_path / "no-python.exe")
    repo, events, v = check(tmp_path, {"src/shop/pricing.py": SHIP_40}, cfg=cfg)
    assert v.decision == Decision.SKIP and "pytest" in v.skip_reason


def test_recheck_closes_a_hole_once_a_test_catches_it(tmp_path):
    repo = make_shop_repo(tmp_path)
    cs = changeset_after(repo, {"src/shop/pricing.py": SHIP_40})
    m = shipping_mutant(cs, "    return 0 if total > 40 else 5")
    h = Hole(mutant=m, proof=Proof(mutant_id=m.id, status=ProofStatus.PROVEN))
    cfg = Config()
    b = asyncio.run(run_baseline(repo, cs, cfg, project_python(), tmp_path / "w1"))
    closed, still = asyncio.run(recheck_holes([h], repo, cs, b, cfg, tmp_path / "w1"))
    assert (closed, [x.mutant.id for x in still]) == ([], [m.id])
    write(repo, {"tests/test_edge.py": "from shop import shipping\n\n\ndef test_edge():\n    assert shipping(40) == 0\n"})
    cs2 = compute_changeset(repo, cs.base_tree, cfg)  # round 2: same base, now with the agent's new test
    b2 = asyncio.run(run_baseline(repo, cs2, cfg, project_python(), tmp_path / "w2"))
    assert "tests/test_edge.py::test_edge" in b2.killers[m.function_key]
    closed, still = asyncio.run(recheck_holes([h], repo, cs2, b2, cfg, tmp_path / "w2"))
    assert [x.mutant.id for x in closed] == [m.id] and still == []
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_pipeline.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.pipeline'`.

- [ ] **Step 3: Implement**

`src/saboteur/pipeline.py`:
```python
"""One check: gate already passed → baseline → bugs → execute → prove → verdict."""
from __future__ import annotations

import shutil
import time
from collections import Counter
from pathlib import Path

from saboteur.baseline import run_baseline
from saboteur.config import Config
from saboteur.events import EventLog
from saboteur.execute import execute_all, run_mutant
from saboteur.llm import Budget, LLMClient, LLMResult
from saboteur.models import Baseline, ChangeSet, Hole, MutantStatus, TaskIntent, Verdict
from saboteur.mutate.llm_mutants import generate_llm_mutants
from saboteur.mutate.operators import generate_operator_mutants
from saboteur.mutate.validate import validate_mutant
from saboteur.prove import prove_survivors
from saboteur.pyenv import find_project_python
from saboteur.report import write_report
from saboteur.session import SessionState
from saboteur.verdict import decide, plural, skip_verdict


def make_llm(repo: Path, cfg: Config, events: EventLog, transport=None) -> LLMClient:
    def on_call(r: LLMResult) -> None:
        events.emit("llm.call", {"call_id": r.call_id, "purpose": r.purpose, "served_model": r.served_model,
                                 "latency_ms": r.latency_ms, "tokens_in": r.tokens_in, "tokens_out": r.tokens_out,
                                 "cached": r.cached, "error": r.error})

    return LLMClient(cfg.llm, repo / ".saboteur" / "cache" / "llm", Budget(cfg.llm.max_calls, cfg.llm.prove_reserve),
                     on_call=on_call, transport=transport)


def related_tests_text(repo: Path, base: Baseline, limit: int) -> str:
    out, total = [], 0
    for rel in base.related_test_files:
        try:
            chunk = f"# {rel}\n" + (repo / rel).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if total + len(chunk) > limit:
            out.append(chunk[: max(0, limit - total)])
            break
        out.append(chunk)
        total += len(chunk)
    return "\n\n".join(out)


def _current_source(repo: Path, cs: ChangeSet, path: str) -> str | None:
    f = cs.file(path)
    if f is not None and f.new_content is not None:
        return f.new_content
    try:
        return (repo / path).read_text(encoding="utf-8").replace("\r\n", "\n")
    except OSError:
        return None


async def recheck_holes(holes: list[Hole], repo: Path, cs: ChangeSet, base: Baseline, cfg: Config,
                        workdir: Path) -> tuple[list[Hole], list[Hole]]:
    """Re-run last round's proven bugs, re-applied to the current code, against the current tests."""
    closed, still = [], []
    for h in holes:
        m = h.mutant
        src = _current_source(repo, cs, m.path)
        if src is None or src.count(m.original_snippet) != 1:
            closed.append(h)  # the code it planted into is gone or rewritten
            continue
        current = m.model_copy(update={"mutated_source": src.replace(m.original_snippet, m.mutated_snippet, 1)})
        targets = base.killers.get(m.function_key) or base.passing
        r = await run_mutant(current, repo, base, cfg, workdir, targets=targets)
        (still if r.status == MutantStatus.SURVIVED else closed).append(h)
    return closed, still


def _finish(events: EventLog, v: Verdict) -> Verdict:
    v.run_id = events.run_id
    v.report_path = str(events.dir / "report.html")
    events.emit("verdict.ready", v.model_dump(mode="json"))
    events.emit("run.finished", {"decision": v.decision.value})
    (events.dir / "summary.json").write_text(v.model_dump_json(indent=2), encoding="utf-8")
    write_report(events.dir, v, events.path)
    return v


async def run_check(repo: Path, cfg: Config, cs: ChangeSet, *, intent: TaskIntent, session: SessionState | None,
                    llm: LLMClient, events: EventLog, use_llm: bool = True) -> Verdict:
    work = events.dir / "work"
    try:
        return await _run(repo, cfg, cs, intent, session, llm, events, use_llm, work, time.monotonic())
    except Exception as e:
        events.emit("error", {"type": type(e).__name__, "message": str(e)[:500]})
        raise  # the hook turns it into a systemMessage (Task 20)
    finally:
        shutil.rmtree(work, ignore_errors=True)


async def _run(repo, cfg, cs, intent, session, llm, events, use_llm, work, t0) -> Verdict:
    budget_s = cfg.saboteur.time_budget_s
    events.emit("run.started", {"files": len(cs.files), "functions": len(cs.functions),
                                "base_tree": cs.base_tree[:12], "new_tree": cs.new_tree[:12],
                                "change_kind": intent.change_kind.value})
    events.emit("scope.ready", {
        "files": [{"path": f.path, "kind": f.kind.value, "status": f.status.value, "changed_lines": f.changed_lines}
                  for f in cs.files],
        "functions": [fn.key for fn in cs.functions]})

    python = find_project_python(repo, cfg.saboteur.python)
    if python is None:
        return _finish(events, skip_verdict("no Python interpreter with pytest was found for this project"))
    events.emit("baseline.started", {"python": python[0]})
    base = await run_baseline(repo, cs, cfg, python, work)
    if base.skipped_reason:
        return _finish(events, skip_verdict(base.skipped_reason))
    for n in base.flaky:
        events.emit("baseline.flaky", {"nodeid": n})
    events.emit("baseline.done", {"related_test_files": base.related_test_files, "passing": len(base.passing),
                                  "preexisting_failures": base.preexisting_failures, "test_wall_s": base.test_wall_s})
    for n in base.newly_failing:
        events.emit("finding.newly_failing", {"nodeid": n})
    for i in base.inert:
        events.emit("finding.inert", i.model_dump(mode="json"))
    for u in base.uncovered:
        events.emit("finding.uncovered", u.model_dump(mode="json"))

    round_no = session.rounds_this_request + 1 if session else 1
    common = dict(baseline=base, intent=intent, round_no=round_no, cfg=cfg)
    if base.newly_failing:
        return _finish(events, decide(results=[], holes=[], unproven=[], **common))

    round_summary = None
    if session and session.open_holes:
        closed, still = await recheck_holes(session.open_holes, repo, cs, base, cfg, work)
        n = len(session.open_holes)
        round_summary = f"{len(closed)} of {n} {plural(n, 'hole')} from the last round {'is' if len(closed) == 1 else 'are'} now closed."
        events.emit("round.summary", {"closed": len(closed), "total": n})
        if still:
            return _finish(events, decide(results=[], holes=still, unproven=[], round_summary=round_summary,
                                          holes_can_block=True, **common))

    degraded = use_llm and not llm.available
    mutants = generate_operator_mutants(cs, cfg) if cfg.mutate.operators else []
    if use_llm and llm.available and cfg.mutate.llm_bugs:
        llm_mutants, gen_degraded = await generate_llm_mutants(
            cs, intent, related_tests_text(repo, base, cfg.llm.tests_context_chars), llm, cfg)
        mutants = llm_mutants + mutants  # LLM bugs win de-duplication: they carry the requirement
        degraded = degraded or gen_degraded

    seen: set[str] = set()
    valid = []
    rejected: Counter[str] = Counter()
    for m in mutants:
        f = cs.file(m.path)
        reason = validate_mutant(m, f.new_content or "", f.changed_lines, seen) if f else "file not in the change"
        if reason is None and not base.killers.get(m.function_key):
            reason = "no test runs this code"
        if reason:
            rejected[reason] += 1
            continue
        valid.append(m)
        events.emit("mutant.generated", {
            "id": m.id, "path": m.path, "function": m.function_key, "line": m.start_line, "source": m.source.value,
            "lens": m.lens, "description": m.bug_description, "original": m.original_snippet,
            "mutated": m.mutated_snippet, "violated_requirement": m.violated_requirement})
    events.emit("mutate.done", {"valid": len(valid), "by_source": dict(Counter(m.source.value for m in valid)),
                                "rejected": dict(rejected)})

    results, partial = await execute_all(
        valid, repo, base, cfg, work, t0 + budget_s * 0.6,
        on_start=lambda m: events.emit("mutant.started", {"id": m.id}),
        on_finish=lambda m, r: events.emit("mutant.finished", r.model_dump(mode="json")))
    status = {r.mutant_id: r.status for r in results}
    survivors = [m for m in valid if status.get(m.id) == MutantStatus.SURVIVED]

    holes, unproven, proof_partial = [], list(survivors), False
    if survivors and use_llm and llm.available:
        holes, unproven, proof_partial = await prove_survivors(
            survivors, cs, intent, base, repo, llm, cfg, work, t0 + budget_s - 5,
            on_start=lambda m: events.emit("proof.started", {"id": m.id}),
            on_finish=lambda m, p: events.emit("proof.finished", p.model_dump(mode="json")))

    b = llm.budget
    events.emit("budget.decision", {"max_calls": b.max_calls, "used_generate": b.used_generate,
                                    "used_prove": b.used_prove, "execute_partial": partial,
                                    "prove_partial": proof_partial})
    return _finish(events, decide(results=results, holes=holes, unproven=unproven, degraded=degraded,
                                  partial=partial or proof_partial, round_summary=round_summary,
                                  holes_can_block=round_no == 1, **common))
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_pipeline.py -v`
Expected: PASS (5 passed). This is the slowest file, about 1–2 minutes.

- [ ] **Step 5: Commit**

```bash
git add src/saboteur/pipeline.py tests/helpers.py tests/test_pipeline.py
git commit -m "feat: end-to-end check pipeline with short-circuit, convergent rounds and report

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 20: Hooks and CLI

**Files:**
- Create: `src/saboteur/hook.py`, `src/saboteur/cli.py`
- Test: `tests/test_cli.py`

**Interfaces:**
- Consumes: everything above.
- Produces:
  - `hook.handle_session_start(payload) -> None` (prints nothing)
  - `hook.handle_stop(payload) -> dict | None`
  - `hook.log_error(payload) -> None`
  - `cli.app`, a Typer app with these commands:
    - `init [--shared] [--yes] [--repo PATH]`
    - `check [--base REF] [--request TEXT] [--json] [--no-llm] [--no-cache] [--repo PATH]`, which exits 1 on block
    - `hook stop`
    - `hook session-start`
  - `cli.render(console, verdict)`

**Hook rules** (spec §5.0 and §5.7):
- `stop_hook_active == false` means a new user request: reset the rounds and the open holes.
- The claim gate runs before any git work.
- If the change was already checked, holes are still open, and `stop_hook_active` is true, block again with a short "nothing changed" reason, up to `max_rounds`.
- A block past `max_rounds` becomes a `systemMessage`.
- `SKIP` prints nothing.
- Any exception becomes a `systemMessage` plus `.saboteur/last-error.log`.

- [ ] **Step 1: Write the failing tests**

`tests/test_cli.py`:
```python
import json

from helpers import PRICING, make_shop_repo, write
from typer.testing import CliRunner

import saboteur.hook as hook
from saboteur.cli import app
from saboteur.gitsnap import read_pin

runner = CliRunner()
SHIP_40 = PRICING.replace(">= 50", ">= 40")


def test_init_writes_local_settings_idempotently(tmp_path):
    repo = make_shop_repo(tmp_path)
    for _ in range(2):
        r = runner.invoke(app, ["init", "--yes", "--repo", str(repo)])
        assert r.exit_code == 0, r.output
    data = json.loads((repo / ".claude" / "settings.local.json").read_text(encoding="utf-8"))
    (stop,) = data["hooks"]["Stop"]
    (h,) = stop["hooks"]
    assert h["command"].endswith("hook stop") and h["timeout"] == 600
    assert h["statusMessage"] == "Saboteur is testing the tests…"
    assert len(data["hooks"]["SessionStart"]) == 1
    assert (repo / "saboteur.toml").exists()
    assert ".saboteur/" in (repo / ".gitignore").read_text(encoding="utf-8").splitlines()


def test_init_shared_writes_settings_json(tmp_path):
    repo = make_shop_repo(tmp_path)
    assert runner.invoke(app, ["init", "--yes", "--shared", "--repo", str(repo)]).exit_code == 0
    assert (repo / ".claude" / "settings.json").exists()


def test_hooks_outside_git_or_with_garbage_stay_silent(tmp_path):
    r = runner.invoke(app, ["hook", "stop"], input=json.dumps({"cwd": str(tmp_path), "session_id": "s"}))
    assert (r.exit_code, r.output) == (0, "")
    r = runner.invoke(app, ["hook", "stop"], input="not json")
    assert (r.exit_code, r.output) == (0, "")


def test_session_start_pins_and_prints_nothing(tmp_path):
    repo = make_shop_repo(tmp_path)
    r = runner.invoke(app, ["hook", "session-start"],
                      input=json.dumps({"cwd": str(repo), "session_id": "s1", "source": "startup"}))
    assert (r.exit_code, r.output) == (0, "")
    assert read_pin(repo, "s1")


def stop(repo, message, active=False):
    payload = {"cwd": str(repo), "session_id": "s1", "stop_hook_active": active, "last_assistant_message": message}
    r = runner.invoke(app, ["hook", "stop"], input=json.dumps(payload))
    assert r.exit_code == 0
    return json.loads(r.output) if r.output else None


def test_stop_hook_end_to_end_without_llm(tmp_path, monkeypatch):
    monkeypatch.delenv("SABOTEUR_API_KEY", raising=False)
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    repo = make_shop_repo(tmp_path)
    runner.invoke(app, ["hook", "session-start"], input=json.dumps({"cwd": str(repo), "session_id": "s1", "source": "startup"}))
    write(repo, {"src/shop/pricing.py": SHIP_40})
    out = stop(repo, "Done — all tests pass.")
    assert out is not None and out["systemMessage"].startswith("Saboteur: ")
    assert "planted bugs caught" in out["systemMessage"]
    assert stop(repo, "Done — all tests pass.") is None  # same change: already checked


def test_stop_hook_ignores_a_question(tmp_path):  # Review Focus 3
    repo = make_shop_repo(tmp_path)
    write(repo, {"src/shop/pricing.py": SHIP_40})
    assert stop(repo, "I changed shipping. Should I also add tests?") is None
    assert not (repo / ".saboteur" / "runs").exists()


def test_internal_error_becomes_a_message(tmp_path, monkeypatch):
    repo = make_shop_repo(tmp_path)
    write(repo, {"src/shop/pricing.py": SHIP_40})

    async def boom(*a, **k):
        raise RuntimeError("boom")

    monkeypatch.setattr(hook, "run_check", boom)
    out = stop(repo, "Done.")
    assert "internal error" in out["systemMessage"]
    assert "boom" in (repo / ".saboteur" / "last-error.log").read_text(encoding="utf-8")


def test_check_json_without_llm(tmp_path):
    repo = make_shop_repo(tmp_path)
    write(repo, {"src/shop/pricing.py": SHIP_40})
    r = runner.invoke(app, ["check", "--no-llm", "--json", "--repo", str(repo)])
    assert r.exit_code == 0, r.output
    assert json.loads(r.output)["decision"] in ("warn", "pass")
    clean = make_shop_repo(tmp_path / "clean")
    r = runner.invoke(app, ["check", "--repo", str(clean)])
    assert r.exit_code == 0 and "No Python changes" in r.output
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_cli.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.cli'`.

- [ ] **Step 3: Implement `hook.py`**

`src/saboteur/hook.py`:
```python
"""Claude Code hook handlers. Stop never raises and never blocks on Saboteur's own errors."""
from __future__ import annotations

import asyncio
import os
import traceback
from pathlib import Path

from saboteur.config import load_config
from saboteur.events import EventLog
from saboteur.gate import change_gate, claim_gate
from saboteur.gitsnap import GitError, empty_tree, pin, read_pin, repo_root, resolve_tree, snapshot_tree
from saboteur.intent import last_assistant_text, read_intent
from saboteur.models import Decision
from saboteur.pipeline import make_llm, run_check
from saboteur.scope import compute_changeset
from saboteur.session import load_session, save_session
from saboteur.verdict import FEEDBACK_END, feedback_text, plural, system_message


def _root(payload: dict) -> Path | None:
    return repo_root(Path(payload.get("cwd") or os.getcwd()))


def _head_or_empty(root: Path) -> str:
    try:
        return resolve_tree(root, "HEAD")
    except GitError:
        return empty_tree(root)


def handle_session_start(payload: dict) -> None:
    root = _root(payload)
    if root is None:
        return
    sid = str(payload.get("session_id") or "default")
    if payload.get("source") == "startup" or read_pin(root, sid) is None:
        tree = snapshot_tree(root)
        pin(root, sid, tree)
        st = load_session(root, sid)
        st.base_tree, st.rounds_this_request, st.open_holes, st.last_checked_hash = tree, 0, [], None
        save_session(root, st)


async def _stop(payload: dict) -> dict | None:
    root = _root(payload)
    if root is None:
        return None
    cfg = load_config(root)
    sid = str(payload.get("session_id") or "default")
    active = bool(payload.get("stop_hook_active"))
    transcript = Path(payload["transcript_path"]) if payload.get("transcript_path") else None
    message = payload.get("last_assistant_message") or last_assistant_text(transcript)

    gate = claim_gate(message, payload, cfg.gate.claim_patterns)
    if not gate.run:
        return None
    st = load_session(root, sid)
    if not active:
        st.rounds_this_request, st.open_holes = 0, []

    cs = compute_changeset(root, read_pin(root, sid) or _head_or_empty(root), cfg)
    change = change_gate(cs, st)
    if not change.run:
        if change.reason == "already checked" and active and st.open_holes \
                and st.rounds_this_request < cfg.saboteur.max_rounds:
            st.rounds_this_request += 1
            save_session(root, st)
            n = len(st.open_holes)
            return {"decision": "block", "reason": (
                f"Saboteur: nothing changed since the last check, so {n} proven {plural(n, 'hole')} "
                f"{'is' if n == 1 else 'are'} still open.\n" + FEEDBACK_END.format(path=st.last_report or "(not written)"))}
        save_session(root, st)
        return None

    events = EventLog(root / ".saboteur" / "runs")
    events.emit("gate.decision", {"claim": gate.reason, "change": change.reason, "round": st.rounds_this_request + 1})
    v = await run_check(root, cfg, cs, intent=read_intent(transcript, message), session=st,
                        llm=make_llm(root, cfg, events), events=events)
    st.last_checked_hash, st.last_report = cs.hash, v.report_path

    if v.decision == Decision.BLOCK:
        st.rounds_this_request += 1
        if st.rounds_this_request > cfg.saboteur.max_rounds:
            st.open_holes = []
            save_session(root, st)
            return {"systemMessage": system_message(v) + f" · not blocking again after {cfg.saboteur.max_rounds} rounds"}
        st.open_holes = v.holes
        save_session(root, st)
        return {"decision": "block", "reason": feedback_text(v, v.report_path, cfg.feedback.include_proof_tests)}
    st.open_holes = []
    save_session(root, st)
    if v.decision == Decision.SKIP:
        return None
    return {"systemMessage": system_message(v)}


def log_error(payload: dict) -> None:
    try:
        root = _root(payload) or Path.cwd()
        p = root / ".saboteur" / "last-error.log"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(traceback.format_exc(), encoding="utf-8")
    except Exception:  # noqa: BLE001 - logging must never raise
        pass


def handle_stop(payload: dict) -> dict | None:
    try:
        return asyncio.run(_stop(payload))
    except Exception as e:  # noqa: BLE001 - fail open for the workflow (spec §7)
        log_error(payload)
        return {"systemMessage": f"Saboteur hit an internal error and did not check this change "
                                 f"({type(e).__name__}). Details: .saboteur/last-error.log"}
```

- [ ] **Step 4: Implement `cli.py`**

`src/saboteur/cli.py`:
```python
"""saboteur init | check | hook stop | hook session-start"""
from __future__ import annotations

import asyncio
import json
import shutil
import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.markup import escape

from saboteur.config import DEFAULT_TOML, load_config
from saboteur.events import EventLog
from saboteur.gitsnap import GitError, empty_tree, repo_root, resolve_tree
from saboteur.hook import handle_session_start, handle_stop, log_error
from saboteur.intent import change_kind
from saboteur.models import Decision, TaskIntent, Verdict
from saboteur.pipeline import make_llm, run_check
from saboteur.scope import compute_changeset
from saboteur.verdict import ranges

app = typer.Typer(add_completion=False, no_args_is_help=True,
                  help="Saboteur tests your tests: it plants bugs in changed code and checks that the tests notice.")
hook_app = typer.Typer(help="Entry points called by Claude Code hooks.")
app.add_typer(hook_app, name="hook")
STATUS = "Saboteur is testing the tests…"


def _utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def _payload() -> dict:
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", "replace")
        data = json.loads(raw) if raw.strip() else {}
    except (ValueError, OSError, AttributeError):
        return {}
    return data if isinstance(data, dict) else {}


@hook_app.command("stop")
def hook_stop() -> None:
    _utf8()
    out = handle_stop(_payload())
    if out:
        sys.stdout.write(json.dumps(out, ensure_ascii=True))
    raise typer.Exit(0)


@hook_app.command("session-start")
def hook_session_start() -> None:
    payload = _payload()
    try:
        handle_session_start(payload)
    except Exception:  # noqa: BLE001 - SessionStart prints nothing, ever
        log_error(payload)
    raise typer.Exit(0)


def _exe() -> str:
    found = shutil.which("saboteur")
    if found:
        return f'"{Path(found).resolve().as_posix()}"'
    return f'"{Path(sys.executable).resolve().as_posix()}" -m saboteur'


def _merge(hooks: dict, event: str, sub: str, exe: str, extra: dict) -> None:
    entries = []
    for e in hooks.get(event, []):
        kept = [h for h in e.get("hooks", [])
                if not ("saboteur" in h.get("command", "") and h.get("command", "").rstrip().endswith(f"hook {sub}"))]
        if kept:
            entries.append({**e, "hooks": kept})
    entries.append({"hooks": [{"type": "command", "command": f"{exe} hook {sub}", **extra}]})
    hooks[event] = entries


@app.command()
def init(
    shared: bool = typer.Option(False, "--shared", help="Write .claude/settings.json (shared) instead of settings.local.json."),
    yes: bool = typer.Option(False, "--yes", "-y", help="Write without asking."),
    repo: Path = typer.Option(Path("."), "--repo", help="Repository to set up."),
) -> None:
    """Add Saboteur's Stop and SessionStart hooks to this repository's Claude Code settings."""
    _utf8()
    console = Console()
    root = repo_root(repo.resolve())
    if root is None:
        console.print("Saboteur needs a git repository. Run `git init` first.")
        raise typer.Exit(2)
    settings = root / ".claude" / ("settings.json" if shared else "settings.local.json")
    data = json.loads(settings.read_text(encoding="utf-8")) if settings.exists() else {}
    hooks = data.setdefault("hooks", {})
    exe = _exe()
    _merge(hooks, "Stop", "stop", exe, {"timeout": 600, "statusMessage": STATUS})
    _merge(hooks, "SessionStart", "session-start", exe, {"timeout": 60})
    console.print(f"Saboteur will add two hooks to [bold]{escape(settings.relative_to(root).as_posix())}[/]:")
    console.print(f"  Stop          {escape(exe)} hook stop")
    console.print(f"  SessionStart  {escape(exe)} hook session-start")
    if not yes and not typer.confirm("Write these settings?", default=True):
        raise typer.Exit(1)
    settings.parent.mkdir(parents=True, exist_ok=True)
    settings.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    toml = root / "saboteur.toml"
    if not toml.exists():
        toml.write_text(DEFAULT_TOML, encoding="utf-8", newline="\n")
    gi = root / ".gitignore"
    text = gi.read_text(encoding="utf-8") if gi.exists() else ""
    if ".saboteur/" not in text.splitlines() and ".saboteur" not in text.splitlines():
        gi.write_text(text + ("" if not text or text.endswith("\n") else "\n") + ".saboteur/\n",
                      encoding="utf-8", newline="\n")
    console.print("Done. Set SABOTEUR_API_KEY (or FIREWORKS_API_KEY) so Saboteur can plant realistic bugs and write proofs.")


def render(console: Console, v: Verdict) -> None:
    style = {Decision.BLOCK: "bold red", Decision.WARN: "bold yellow",
             Decision.PASS: "bold green", Decision.SKIP: "dim"}[v.decision]
    console.print(f"[{style}]{v.decision.value.upper()}[/] {escape(v.headline)}")
    if v.planted:
        extra = f", {v.not_counted} not counted" if v.not_counted else ""
        console.print(f"  Planted bugs: {v.caught} of {v.planted} caught, {v.slipped} slipped through{extra}")
    for n in v.newly_failing:
        console.print(f"  [red]Now failing[/] {escape(n)}")
    for h in v.holes:
        console.print(f"  [red]Proven hole[/] {escape(h.mutant.path)}:{h.mutant.start_line}  {escape(h.mutant.bug_description)}")
    for m in v.unproven:
        console.print(f"  Slipped through, we couldn't show this matters: {escape(m.path)}:{m.start_line}  "
                      f"{escape(m.bug_description)}")
    for n in v.inert:
        console.print(f"  Passes even without the change: {escape(n)}")
    for u in v.uncovered:
        console.print(f"  Untested lines: {escape(u.path)} {ranges(u.lines)}")
    if v.report_path:
        console.print(f"  Report: {escape(v.report_path)}")


@app.command()
def check(
    base: str = typer.Option("HEAD", "--base", help="Compare the working tree against this commit."),
    request: str = typer.Option("", "--request", help="What the change was meant to do."),
    json_out: bool = typer.Option(False, "--json", help="Print the verdict as JSON."),
    no_llm: bool = typer.Option(False, "--no-llm", help="Operator bugs only, no proofs."),
    no_cache: bool = typer.Option(False, "--no-cache", help="Do not reuse cached LLM replies."),
    repo: Path = typer.Option(Path("."), "--repo", help="Repository to check."),
) -> None:
    """Check the uncommitted change in a repository, outside Claude Code."""
    _utf8()
    console = Console()
    root = repo_root(repo.resolve())
    if root is None:
        console.print("Not a git repository.")
        raise typer.Exit(2)
    cfg = load_config(root)
    if no_cache:
        cfg.llm.cache = False
    try:
        base_tree = resolve_tree(root, base)
    except GitError:
        if base != "HEAD":
            console.print(f"Cannot find {escape(base)}.")
            raise typer.Exit(2)
        base_tree = empty_tree(root)
    cs = compute_changeset(root, base_tree, cfg)
    if not cs.source_files() and not cs.test_files():
        console.print(f"No Python changes against {escape(base)}.")
        raise typer.Exit(0)
    events = EventLog(root / ".saboteur" / "runs")
    intent = TaskIntent(requirements_text=request, change_kind=change_kind(request))
    v = asyncio.run(run_check(root, cfg, cs, intent=intent, session=None, llm=make_llm(root, cfg, events),
                              events=events, use_llm=not no_llm))
    if json_out:
        sys.stdout.write(v.model_dump_json(indent=2) + "\n")
    else:
        render(console, v)
    raise typer.Exit(1 if v.decision == Decision.BLOCK else 0)
```

- [ ] **Step 5: Run the tests to verify they pass**

Run: `uv run pytest tests/test_cli.py -v`
Expected: PASS (8 passed).

- [ ] **Step 6: Commit**

```bash
git add src/saboteur/hook.py src/saboteur/cli.py tests/test_cli.py
git commit -m "feat: Claude Code hooks and the saboteur CLI (init, check, hook)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 21: Demo repository and first real loop

**Files:**
- Create:
  - `examples/demo-shop/pyproject.toml`, `examples/demo-shop/README.md`
  - `examples/demo-shop/src/shop/__init__.py`, `examples/demo-shop/src/shop/pricing.py`
  - `examples/demo-shop/tests/test_pricing.py`
  - `scripts/demo_setup.py`, `DEMO.md`
- Test: `tests/test_demo.py`

**Interfaces:**
- Consumes: `run_check`, `make_llm`, `EventLog`, `changeset_after`, `routing_transport`.
- Produces:
  - `scripts/demo_setup.py <dest>`, which copies the demo into its own git repository;
  - `DEMO.md`, the scripted live task used in the video.

- [ ] **Step 1: Create the demo project**

`examples/demo-shop/pyproject.toml`:
```toml
[project]
name = "demo-shop"
version = "0.1.0"
requires-python = ">=3.9"

[tool.pytest.ini_options]
pythonpath = ["src"]
```

`examples/demo-shop/README.md`:
```markdown
# demo-shop

A tiny shop used to show Saboteur. Prices live in `src/shop/pricing.py`; tests in `tests/`.
```

`examples/demo-shop/src/shop/__init__.py`:
```python
from shop.pricing import cart_total, discount, shipping

__all__ = ["cart_total", "discount", "shipping"]
```

`examples/demo-shop/src/shop/pricing.py`:
```python
"""Prices for a small online shop."""


def discount(total):
    """10% off orders over 100."""
    if total > 100:
        return round(total * 0.9, 2)
    return total


def shipping(total):
    """Free shipping from 50; otherwise a flat 5."""
    return 0 if total >= 50 else 5


def cart_total(prices, member=False):
    """Sum of item prices after discount, plus shipping."""
    subtotal = sum(prices)
    after = discount(subtotal)
    return round(after + shipping(after), 2)
```

`examples/demo-shop/tests/test_pricing.py`:
```python
from shop import cart_total, discount, shipping


def test_discount_over_100():
    assert discount(200) == 180.0


def test_no_discount_at_100():
    assert discount(100) == 100


def test_free_shipping_from_50():
    assert shipping(50) == 0


def test_shipping_below_50():
    assert shipping(49.99) == 5


def test_cart_total():
    assert cart_total([30, 30]) == 60
```

`scripts/demo_setup.py`:
```python
"""Copy examples/demo-shop into a fresh folder with its own git repository, ready for a live run.

Usage: uv run python scripts/demo_setup.py <destination>
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    dest = Path(argv[1]).resolve()
    if dest.exists() and any(dest.iterdir()):
        print(f"{dest} is not empty.")
        return 2
    src = Path(__file__).resolve().parent.parent / "examples" / "demo-shop"
    shutil.copytree(src, dest, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".saboteur"))

    def run(*args: str) -> None:
        subprocess.run(list(args), cwd=dest, check=True)

    run("git", "init", "-q")
    run("git", "add", "-A")
    run("git", "-c", "user.email=demo@saboteur.invalid", "-c", "user.name=Saboteur Demo",
        "-c", "commit.gpgsign=false", "commit", "-q", "-m", "demo shop")
    print(f"Demo repository ready at {dest}")
    print("Next: see DEMO.md (venv with pytest, `saboteur init`, then the scripted Claude Code task).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
```

- [ ] **Step 2: Write the failing test**

`tests/test_demo.py`:
```python
import asyncio
import json
import subprocess
import sys
from pathlib import Path

from helpers import changeset_after, routing_transport

from saboteur.config import Config
from saboteur.events import EventLog
from saboteur.models import ChangeKind, Decision, TaskIntent
from saboteur.pipeline import make_llm, run_check

ROOT = Path(__file__).resolve().parent.parent
AGENT_EDIT = (
    "\n\ndef member_discount(total, member):\n"
    '    """Members get 5% off orders of 100 or more."""\n'
    "    if member and total >= 100:\n"
    "        return round(total * 0.95, 2)\n"
    "    return total\n"
)
WEAK_TEST = (
    "from shop.pricing import member_discount\n\n\n"
    "def test_member_discount():\n    assert member_discount(200, True) == 190.0\n\n\n"
    "def test_no_member_discount():\n    assert member_discount(200, False) == 200\n"
)
BUG = json.dumps({"bugs": [{"path": "src/shop/pricing.py", "function": "member_discount",
                            "original": "if member and total >= 100:", "mutated": "if member and total > 100:",
                            "description": "A member spending exactly 100 gets no discount.",
                            "violated_requirement": "5% off orders of 100 or more"}]})
PROOF = json.dumps({"test_code": "from shop.pricing import member_discount\n\n\n"
                                 "def test_saboteur_proof():\n    assert member_discount(100, True) == 95.0\n"})


def setup_demo(tmp_path):
    dest = tmp_path / "demo"
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "demo_setup.py"), str(dest)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return dest


def test_demo_setup_makes_a_clean_repo(tmp_path):
    dest = setup_demo(tmp_path)
    log = subprocess.run(["git", "log", "--oneline"], cwd=dest, capture_output=True, text=True).stdout
    assert "demo shop" in log
    status = subprocess.run(["git", "status", "--porcelain"], cwd=dest, capture_output=True, text=True).stdout
    assert status == ""


def test_weak_agent_tests_get_blocked_with_proof(tmp_path):
    dest = setup_demo(tmp_path)
    pricing = (dest / "src" / "shop" / "pricing.py").read_text(encoding="utf-8")
    cs = changeset_after(dest, {"src/shop/pricing.py": pricing + AGENT_EDIT, "tests/test_member.py": WEAK_TEST})
    cfg = Config()
    cfg.llm.cache = False
    events = EventLog(dest / ".saboteur" / "runs")
    llm = make_llm(dest, cfg, events, transport=routing_transport([], bug_reply=BUG, proof_reply=PROOF))
    intent = TaskIntent(requirements_text="Members get 5% off orders of 100 or more, and free shipping over 500.",
                        change_kind=ChangeKind.FEATURE)
    v = asyncio.run(run_check(dest, cfg, cs, intent=intent, session=None, llm=llm, events=events))
    assert v.decision == Decision.BLOCK, v.reasons
    assert any("100" in h.mutant.mutated_snippet for h in v.holes)
```

- [ ] **Step 3: Run it to verify it passes**

Run: `uv run pytest tests/test_demo.py -v`
Expected: PASS (2 passed). If `test_weak_agent_tests_get_blocked_with_proof` fails, the engine has a real end-to-end bug. Fix it with superpowers:systematic-debugging before going on: the demo is the product's proof.

- [ ] **Step 4: Write `DEMO.md`**

`DEMO.md`:
````markdown
# Demo: Saboteur catches tests that only look finished

## Setup (once)

```powershell
uv run python scripts/demo_setup.py $env:USERPROFILE\saboteur-demo
cd $env:USERPROFILE\saboteur-demo
python -m venv .venv
.venv\Scripts\python -m pip install pytest
saboteur init --yes
```

Make sure `SABOTEUR_API_KEY` (or `FIREWORKS_API_KEY`) is set in the shell that starts Claude Code. Never paste the key into a file in the repository.

## The scripted task (paste into Claude Code, started with `nexus claude`)

> Add a loyalty discount: members get 5% off orders of 100 or more, and free shipping over 500. Use it in `cart_total` when `member=True`. Add tests.

## What should happen

1. Claude Code edits `pricing.py`, adds tests, and says it is done.
2. The status line shows "Saboteur is testing the tests…".
3. If the new tests miss a boundary (exactly 100 or exactly 500), Saboteur blocks "done". It names the planted bug that slipped through, and a generated test proves the bug matters.
4. Claude Code strengthens the tests. On the next stop, Saboteur reports "1 of 1 hole from the last round is now closed" and lets it finish.
5. Open the `report.html` path printed in the message.

## Recording checklist (Day 6)

- Terminal font at 16 pt or larger; no API key, email or billing details on screen.
- Record the full loop once with no cuts, then a short edit for the video.
- Save the run folder (`.saboteur/runs/<id>/`). Its `events.jsonl` replays the run in the report.
````

- [ ] **Step 5: First real loop** (manual, Day 3 evening; record the facts only)

1. Run the **Setup** above.
2. Start Claude Code through Nexus (`nexus claude`), choose Nexus Auto, and paste the scripted task.
3. Write in `NEXUS_DEVELOPMENT_LOG.md`, with times:
   - whether Saboteur blocked;
   - what it found;
   - how many rounds it took;
   - the `served_model` values from `events.jsonl`;
   - any internal error from `.saboteur/last-error.log`.
4. Every problem found becomes a failing test in the owning module before it is fixed. Do not record the demo video yet: that is Day 6.

- [ ] **Step 6: Full suite, commit and push**

Run: `uv run pytest -q`
Expected: all tests pass.

```bash
git add examples scripts/demo_setup.py DEMO.md tests/test_demo.py
git commit -m "feat: demo shop, demo setup script and end-to-end demo test

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git push
```
Check that CI is green on both operating systems. The engine is done. Day 3 evening continues with `DESIGN.md` and the web plan (see `IMPLEMENTATION_PLAN.md`).
