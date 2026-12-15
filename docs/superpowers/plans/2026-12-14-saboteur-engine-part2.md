# Saboteur Engine — Part 2 (Day 2, Tasks 8–14)

> Part of [the engine plan](2026-12-14-saboteur-engine.md). Read its **Global Constraints** and **Review Focus** first. Tasks here use the helpers from Part 1: `make_repo`, `make_shop_repo`, `write`, `changeset_after`, `PRICING`, `SHOP_FILES`, `project_python`.

---

## Task 8: Related tests

**Files:**
- Create: `src/saboteur/related.py`
- Test: `tests/test_related.py`

**Interfaces:**
- Consumes: `ChangeSet`, `Config`, `classify`, `is_excluded` (Tasks 2 and 4).
- Produces:
  - `SKIP_DIRS: set[str]`
  - `import_roots(repo) -> list[Path]`: `repo/src` first if it exists, then `repo`
  - `import_prefixes(repo) -> list[str]`: the same roots as path prefixes, for example `["src/", ""]`
  - `module_name(rel, prefixes) -> str | None`
  - `iter_py_files(repo) -> list[str]`
  - `imported_modules(source, modname, is_pkg) -> set[str]`
  - `related_test_files(repo, cs, cfg) -> list[str]`: sorted repository-relative test module paths

- [ ] **Step 1: Write the failing tests**

`tests/test_related.py`:
```python
from helpers import PRICING, SHOP_FILES, changeset_after, make_repo, make_shop_repo

from saboteur.config import Config
from saboteur.related import imported_modules, module_name, related_test_files

UNRELATED = {"tests/test_other.py": "def test_unrelated():\n    assert True\n"}


def test_module_name():
    prefixes = ["src/", ""]
    assert module_name("src/shop/pricing.py", prefixes) == "shop.pricing"
    assert module_name("src/shop/__init__.py", prefixes) == "shop"
    assert module_name("tests/test_x.py", prefixes) == "tests.test_x"
    assert module_name("scripts/run-me.py", prefixes) is None


def test_imported_modules_resolves_relative_imports_and_parents():
    got = imported_modules("from ..core import util\nfrom . import helpers\nimport a.b.c\n", "pkg.sub.mod", False)
    assert {"pkg.core", "pkg.core.util", "pkg.sub", "pkg.sub.helpers", "a", "a.b", "a.b.c", "pkg"} <= got


def test_package_reexport_makes_test_related(tmp_path):  # Review Focus 4
    repo = make_shop_repo(tmp_path, UNRELATED)
    cs = changeset_after(repo, {"src/shop/pricing.py": PRICING.replace(">= 50", ">= 40")})
    assert related_test_files(repo, cs, Config()) == ["tests/test_pricing.py"]


def test_relative_reexport_in_package_init(tmp_path):
    files = {**SHOP_FILES, **UNRELATED, "src/shop/__init__.py": "from .pricing import discount, shipping\n"}
    repo = make_repo(tmp_path, files)
    cs = changeset_after(repo, {"src/shop/pricing.py": PRICING.replace(">= 50", ">= 40")})
    assert related_test_files(repo, cs, Config()) == ["tests/test_pricing.py"]


def test_transitive_import(tmp_path):
    repo = make_repo(tmp_path, {
        "src/app/__init__.py": "",
        "src/app/a.py": "def f():\n    return 1\n",
        "src/app/b.py": "from app.a import f\n\n\ndef g():\n    return f() + 1\n",
        "tests/test_b.py": "from app.b import g\n\n\ndef test_g():\n    assert g() == 2\n",
        "tests/test_none.py": "def test_x():\n    assert True\n",
    })
    cs = changeset_after(repo, {"src/app/a.py": "def f():\n    return 2\n"})
    assert related_test_files(repo, cs, Config()) == ["tests/test_b.py"]


def test_changed_conftest_relates_every_test_below_it(tmp_path):
    repo = make_shop_repo(tmp_path, {**UNRELATED, "tests/conftest.py": "X = 1\n"})
    cs = changeset_after(repo, {"tests/conftest.py": "X = 2\n"})
    assert related_test_files(repo, cs, Config()) == ["tests/test_other.py", "tests/test_pricing.py"]


def test_changed_test_file_is_related(tmp_path):
    repo = make_shop_repo(tmp_path, UNRELATED)
    cs = changeset_after(repo, {"tests/test_other.py": "def test_unrelated():\n    assert 1\n"})
    assert related_test_files(repo, cs, Config()) == ["tests/test_other.py"]
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_related.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.related'`.

- [ ] **Step 3: Implement**

`src/saboteur/related.py`:
```python
"""Which test files can see a change: the reverse transitive import closure."""
from __future__ import annotations

import ast
import os
import re
from collections import defaultdict
from pathlib import Path

from saboteur.config import Config
from saboteur.models import ChangeSet, FileKind, FileStatus
from saboteur.scope import classify, is_excluded

SKIP_DIRS = {
    ".git", ".hg", ".venv", "venv", "env", "node_modules", "__pycache__", ".saboteur", ".tox", ".nox",
    "build", "dist", ".mypy_cache", ".pytest_cache", ".ruff_cache", "site-packages",
}
TEST_MODULE_RE = re.compile(r"(^|/)(test_[^/]*\.py|[^/]*_test\.py)$")


def import_roots(repo: Path) -> list[Path]:
    roots = []
    if (repo / "src").is_dir():
        roots.append(repo / "src")
    roots.append(repo)
    return roots


def import_prefixes(repo: Path) -> list[str]:
    return ["" if r == repo else r.relative_to(repo).as_posix() + "/" for r in import_roots(repo)]


def module_name(rel: str, prefixes: list[str]) -> str | None:
    if not rel.endswith(".py"):
        return None
    for prefix in prefixes:
        if prefix and not rel.startswith(prefix):
            continue
        parts = rel[len(prefix):-3].split("/")
        if parts[-1] == "__init__":
            parts = parts[:-1]
        if parts and all(p.isidentifier() for p in parts):
            return ".".join(parts)
    return None


def iter_py_files(repo: Path) -> list[str]:
    out = []
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = [
            d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".") and not d.endswith(".egg-info")
        ]
        rel_dir = Path(dirpath).relative_to(repo).as_posix()
        for fn in filenames:
            if fn.endswith(".py"):
                out.append(fn if rel_dir == "." else f"{rel_dir}/{fn}")
    return sorted(out)


def imported_modules(source: str, modname: str | None, is_pkg: bool) -> set[str]:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return set()
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                if not modname:
                    continue
                pkg = modname.split(".") if is_pkg else modname.split(".")[:-1]
                up = node.level - 1
                if up > len(pkg):
                    continue
                pkg = pkg[: len(pkg) - up]
                base = ".".join(pkg + ([node.module] if node.module else []))
            if base:
                out.add(base)
            for a in node.names:
                if a.name != "*":
                    out.add(f"{base}.{a.name}" if base else a.name)
    for m in list(out):
        parts = m.split(".")
        for i in range(1, len(parts)):
            out.add(".".join(parts[:i]))
    return out


def related_test_files(repo: Path, cs: ChangeSet, cfg: Config) -> list[str]:
    prefixes = import_prefixes(repo)
    files = [f for f in iter_py_files(repo) if not is_excluded(f, cfg)]
    mod_of = {f: module_name(f, prefixes) for f in files}
    importers: dict[str, set[str]] = defaultdict(set)
    for f in files:
        try:
            src = (repo / f).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for m in imported_modules(src, mod_of[f], f.endswith("__init__.py")):
            importers[m].add(f)

    queue = [m for m in (module_name(f.path, prefixes) for f in cs.files if f.kind == FileKind.SOURCE) if m]
    seen: set[str] = set()
    affected: set[str] = set()
    while queue:
        m = queue.pop()
        if m in seen:
            continue
        seen.add(m)
        for f in importers.get(m, ()):
            if f not in affected:
                affected.add(f)
                if mod_of.get(f):
                    queue.append(mod_of[f])
    for t in cs.test_files():
        if t.status != FileStatus.DELETED:
            affected.add(t.path)

    conftest_dirs = [p.rsplit("/", 1)[0] if "/" in p else "" for p in affected if p.endswith("conftest.py")]
    return sorted(
        f for f in files
        if TEST_MODULE_RE.search(f)
        and classify(f, cfg) == FileKind.TEST
        and (f in affected or any(d == "" or f.startswith(d + "/") for d in conftest_dirs))
    )
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_related.py -v`
Expected: PASS (7 passed).

- [ ] **Step 5: Commit**

```bash
git add src/saboteur/related.py tests/test_related.py
git commit -m "feat: related tests via reverse transitive import closure

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 9: Baseline

**Files:**
- Create: `src/saboteur/baseline.py`
- Test: `tests/test_baseline.py`

**Interfaces:**
- Consumes: `run_pytest` (Task 5), `related_test_files` and `import_roots` (Task 8), `changed_functions` (Task 4), the models, `norm`.
- Produces:
  - `MISSING_SYMBOL: set[str]`
  - `ABSENT_AT_BASE: str`
  - `base_overlay(repo, cs) -> dict[str, str]`
  - `line_owners(source) -> dict[int, set[int]]`: executable line → the line numbers a tracer may report for it
  - `async run_baseline(repo, cs, cfg, python, workdir) -> Baseline`

**Rules** (spec §5.3):
- Run A is traced with seed 0. Run B is untraced with seed 1.
- A test whose outcome differs between A and B is **flaky**.
- A failing test in an added or modified test file, or under a changed `conftest.py`, is **newly failing** with no base run.
- A failing test in an unchanged file is re-run with the base overlay. If it passes there, it is **newly failing**; otherwise it is **pre-existing**.
- If anything is newly failing, the baseline returns before the inert check.
- **Inert candidates:**
  - a passing test, defined or changed in an added or modified test file, that covers a changed source line.
  - Re-run at base: pass → `inert`; missing-symbol or collect error → `n/a`; call-phase failure → `not_inert`.
- **Killers:** per function, the passing tests that ran any line of that function. For `<module>`, every passing test.
- **Uncovered:** changed executable lines that no test and no import ran.

- [ ] **Step 1: Write the failing tests**

`tests/test_baseline.py`:
```python
import asyncio

from helpers import PRICING, changeset_after, make_shop_repo, project_python

from saboteur.baseline import line_owners, run_baseline
from saboteur.config import Config
from saboteur.models import InertStatus

SHIP_40 = PRICING.replace(">= 50", ">= 40")
LOYALTY = PRICING + "\n\ndef loyalty(total):\n    return 5 if total >= 100 else 0\n"  # lines 11-12


def baseline_for(tmp_path, files, extra=None):
    repo = make_shop_repo(tmp_path, extra)
    cs = changeset_after(repo, files)
    return cs, asyncio.run(run_baseline(repo, cs, Config(), project_python(), tmp_path / "work"))


def test_line_owners_skips_blanks_comments_docstrings_and_maps_decorators():
    src = '"""Doc."""\nimport functools\n\n# note\n@functools.cache\ndef f(x):\n    """Doc."""\n    return (x +\n            1)\n'
    owners = line_owners(src)
    assert 1 not in owners and 3 not in owners and 4 not in owners and 7 not in owners
    assert owners[5] == {5, 6} and owners[6] == {5, 6}
    assert owners[9] == {8}


def test_killers_are_chosen_per_function(tmp_path):
    cs, b = baseline_for(tmp_path, {"src/shop/pricing.py": SHIP_40})
    assert b.skipped_reason is None
    assert b.related_test_files == ["tests/test_pricing.py"]
    assert b.killers == {"src/shop/pricing.py::shipping": ["tests/test_pricing.py::test_shipping_free_over_50"]}
    assert (b.newly_failing, b.preexisting_failures, b.uncovered, b.inert, b.flaky) == ([], [], [], [], [])
    assert len(b.passing) == 3 and b.test_wall_s > 0


def test_new_function_without_tests_is_uncovered(tmp_path):
    cs, b = baseline_for(tmp_path, {"src/shop/pricing.py": LOYALTY})
    assert [(u.path, u.lines) for u in b.uncovered] == [("src/shop/pricing.py", [12])]
    assert b.killers["src/shop/pricing.py::loyalty"] == []


def test_test_that_passes_without_the_change_is_inert(tmp_path):
    cs, b = baseline_for(tmp_path, {
        "src/shop/pricing.py": SHIP_40,
        "tests/test_more.py": "from shop import shipping\n\n\ndef test_free_at_80():\n    assert shipping(80) == 0\n",
    })
    assert [(i.nodeid, i.status) for i in b.inert] == [("tests/test_more.py::test_free_at_80", InertStatus.INERT)]


def test_test_that_needs_the_change_is_not_inert(tmp_path):
    cs, b = baseline_for(tmp_path, {
        "src/shop/pricing.py": SHIP_40,
        "tests/test_more.py": "from shop import shipping\n\n\ndef test_free_at_45():\n    assert shipping(45) == 0\n",
    })
    assert [(i.nodeid, i.status) for i in b.inert] == [("tests/test_more.py::test_free_at_45", InertStatus.NOT_INERT)]


def test_test_of_brand_new_code_is_not_applicable(tmp_path):
    cs, b = baseline_for(tmp_path, {
        "src/shop/pricing.py": LOYALTY,
        "tests/test_loyalty.py": "from shop.pricing import loyalty\n\n\ndef test_loyalty():\n    assert loyalty(100) == 5\n",
    })
    assert [(i.nodeid, i.status) for i in b.inert] == [("tests/test_loyalty.py::test_loyalty", InertStatus.NA)]
    assert b.uncovered == []


def test_broken_old_test_is_newly_failing(tmp_path):
    cs, b = baseline_for(tmp_path, {"src/shop/pricing.py": PRICING.replace("total * 0.9", "total * 0.8")})
    assert b.newly_failing == ["tests/test_pricing.py::test_discount_big_order"]
    assert b.inert == []


def test_failure_that_also_fails_at_base_is_preexisting(tmp_path):
    known = {"tests/test_known.py": "from shop import discount\n\n\ndef test_known_broken():\n    assert discount(1) == 2\n"}
    cs, b = baseline_for(tmp_path, {"src/shop/pricing.py": SHIP_40}, extra=known)
    assert b.preexisting_failures == ["tests/test_known.py::test_known_broken"]
    assert b.newly_failing == []
    assert "tests/test_known.py::test_known_broken" not in b.passing


def test_failing_test_in_changed_file_is_newly_failing(tmp_path):
    cs, b = baseline_for(tmp_path, {
        "src/shop/pricing.py": SHIP_40,
        "tests/test_more.py": "from shop import shipping\n\n\ndef test_wrong():\n    assert shipping(10) == 0\n",
    })
    assert b.newly_failing == ["tests/test_more.py::test_wrong"]


def test_outcome_that_changes_between_runs_is_flaky(tmp_path):
    cs, b = baseline_for(tmp_path, {
        "src/shop/pricing.py": SHIP_40,
        "tests/test_flaky.py": (
            "import os\nfrom shop import shipping\n\n\n"
            "def test_seed():\n    shipping(1)\n    assert os.environ['PYTHONHASHSEED'] == '0'\n"
        ),
    })
    assert b.flaky == ["tests/test_flaky.py::test_seed"]
    assert b.newly_failing == [] and "tests/test_flaky.py::test_seed" not in b.passing
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_baseline.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.baseline'`.

- [ ] **Step 3: Implement**

`src/saboteur/baseline.py`:
```python
"""Baseline: what the current tests already say about the change, before any planted bug."""
from __future__ import annotations

import ast
from pathlib import Path

from saboteur.config import Config
from saboteur.models import (
    Baseline, ChangedFile, ChangeSet, FileKind, FileStatus, InertResult, InertStatus, RunReport, UncoveredLines,
)
from saboteur.paths import norm
from saboteur.related import import_roots, related_test_files
from saboteur.runner import run_pytest
from saboteur.scope import changed_functions

MISSING_SYMBOL = {"ImportError", "ModuleNotFoundError", "AttributeError", "NameError"}
ABSENT_AT_BASE = 'raise ImportError("saboteur: this module does not exist at base")\n'


def base_overlay(repo: Path, cs: ChangeSet) -> dict[str, str]:
    """Changed source files mapped to their base content (added files become absent)."""
    out = {}
    for f in cs.files:
        if f.kind != FileKind.SOURCE:
            continue
        out[str(repo / f.path)] = ABSENT_AT_BASE if f.status == FileStatus.ADDED else (f.base_content or "")
    return out


def line_owners(source: str) -> dict[int, set[int]]:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return {}
    text = source.split("\n")
    doc_lines: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                doc_lines.update(range(first.lineno, (first.end_lineno or first.lineno) + 1))
    stmts = [n for n in ast.walk(tree) if isinstance(n, ast.stmt)]
    stmts.sort(key=lambda n: (n.end_lineno or n.lineno) - n.lineno, reverse=True)  # inner statements win
    owners: dict[int, set[int]] = {}
    for n in stmts:
        decorators = [d.lineno for d in getattr(n, "decorator_list", [])]
        aliases = {n.lineno, *decorators}
        for ln in range(min([n.lineno, *decorators]), (n.end_lineno or n.lineno) + 1):
            owners[ln] = aliases
    for ln in list(owners):
        t = text[ln - 1].strip() if ln - 1 < len(text) else ""
        if ln in doc_lines or not t or t.startswith("#"):
            del owners[ln]
    return owners


def _covered(line: int, owners: dict[int, set[int]], hits: set[int]) -> bool:
    return bool((owners.get(line, set()) | {line}) & hits)


def _uncovered(owners: dict[str, tuple[ChangedFile, dict[int, set[int]]]], hits: dict[str, set[int]]) -> list[UncoveredLines]:
    out = []
    for p, (f, own) in owners.items():
        h = hits.get(p, set())
        miss = [ln for ln in f.changed_lines if ln in own and not _covered(ln, own, h)]
        if miss:
            out.append(UncoveredLines(path=f.path, lines=miss))
    return sorted(out, key=lambda u: u.path)


def _qualname_of(nodeid: str) -> str:
    parts = nodeid.split("::")[1:]
    if parts:
        parts[-1] = parts[-1].split("[")[0]
    return ".".join(parts)


def _touches_changed(cov: dict[str, list[int]], owners: dict[str, tuple[ChangedFile, dict[int, set[int]]]]) -> bool:
    for p, (f, own) in owners.items():
        hits = set(cov.get(p, ()))
        if any(_covered(ln, own, hits) for ln in f.changed_lines if ln in own):
            return True
    return False


def _inert_candidates(cs: ChangeSet, passing: list[str], coverage: dict, owners: dict) -> list[str]:
    out = []
    for f in cs.test_files():
        if f.status == FileStatus.DELETED or f.path.endswith("conftest.py"):
            continue
        changed_q = {fn.qualname for fn in changed_functions(f.path, f.new_content or "", f.changed_lines)}
        for n in passing:
            if n.split("::")[0] != f.path:
                continue
            if f.status != FileStatus.ADDED and _qualname_of(n) not in changed_q:
                continue
            if _touches_changed(coverage.get(n, {}), owners):
                out.append(n)
    return sorted(out)


def _passed(rep: RunReport, nodeid: str) -> bool:
    if "::" in nodeid:
        return rep.status_of(nodeid)[0] == "passed"
    mine = [s for k, s in rep.outcomes().items() if k.split("::")[0] == nodeid]
    return bool(mine) and all(s == "passed" for s in mine) and nodeid not in rep.collect_errors


def _last_line(text: str) -> str:
    lines = [ln for ln in text.strip().splitlines() if ln.strip()]
    return lines[-1][:200] if lines else "no output"


async def run_baseline(repo: Path, cs: ChangeSet, cfg: Config, python: list[str], workdir: Path) -> Baseline:
    tests = related_test_files(repo, cs, cfg)
    b = Baseline(python=python, import_roots=[str(r) for r in import_roots(repo)], related_test_files=tests)
    sources = cs.source_files()
    owners = {norm(repo / f.path): (f, line_owners(f.new_content or "")) for f in sources}
    if not tests:
        b.uncovered = _uncovered(owners, {})
        b.killers = {fn.key: [] for fn in cs.functions}
        return b

    common = dict(cwd=repo, rootdir=repo, workdir=workdir, extra_args=cfg.saboteur.pytest_args,
                  timeout_s=float(cfg.saboteur.time_budget_s))
    a = await run_pytest(python, targets=tests, trace=[str(repo / f.path) for f in sources], hashseed="0", **common)
    if a.timed_out or a.report_missing:
        b.skipped_reason = ("the related tests did not finish in time" if a.timed_out
                            else "pytest could not start: " + _last_line(a.output_tail))
        return b
    rb = await run_pytest(python, targets=tests, hashseed="1", **common)
    b.test_wall_s = round(rb.wall_s, 3)

    oa, ob = a.outcomes(), rb.outcomes()
    b.flaky = sorted(n for n in set(oa) | set(ob) if oa.get(n) != ob.get(n))
    flaky = set(b.flaky)
    failing = sorted(n for n, s in ob.items() if s in ("failed", "error") and n not in flaky)
    failing += [c for c in rb.collect_errors if c and c not in failing]
    b.passing = sorted(n for n, s in ob.items() if s == "passed" and n not in flaky)
    if not b.passing and not failing:
        b.skipped_reason = "no related tests could be collected"
        return b

    changed_tests = {f.path for f in cs.test_files() if f.status != FileStatus.DELETED}
    conftest_dirs = [p.rsplit("/", 1)[0] if "/" in p else "" for p in changed_tests if p.endswith("conftest.py")]

    def touched(nodeid: str) -> bool:
        file = nodeid.split("::")[0]
        return file in changed_tests or any(d == "" or file.startswith(d + "/") for d in conftest_dirs)

    newly = [n for n in failing if touched(n)]
    check = [n for n in failing if not touched(n)]
    pre: list[str] = []
    if check:
        at_base = await run_pytest(python, targets=check, overlay=base_overlay(repo, cs), **common)
        for n in check:
            (newly if _passed(at_base, n) else pre).append(n)
    b.newly_failing = sorted(newly)
    b.preexisting_failures = sorted(pre)

    hits: dict[str, set[int]] = {}
    for p, lines in a.import_lines.items():
        hits.setdefault(p, set()).update(lines)
    for files in a.coverage.values():
        for p, lines in files.items():
            hits.setdefault(p, set()).update(lines)
    b.uncovered = _uncovered(owners, hits)

    passing = set(b.passing)
    for fn in cs.functions:
        if fn.qualname == "<module>":
            b.killers[fn.key] = sorted(passing)
            continue
        key = norm(repo / fn.path)
        span = set(range(fn.start, fn.end + 1))
        b.killers[fn.key] = sorted(n for n in passing if span & set(a.coverage.get(n, {}).get(key, ())))

    if b.newly_failing:
        return b  # short-circuit: the verdict is already decided

    candidates = _inert_candidates(cs, b.passing, a.coverage, owners)
    if candidates:
        at_base = await run_pytest(python, targets=candidates, overlay=base_overlay(repo, cs), **common)
        for n in candidates:
            status, exc = at_base.status_of(n)
            if status == "passed":
                b.inert.append(InertResult(nodeid=n, status=InertStatus.INERT, detail="passes without the change"))
            elif exc in MISSING_SYMBOL or exc == "CollectError":
                b.inert.append(InertResult(nodeid=n, status=InertStatus.NA, detail="depends on new code"))
            elif status == "failed":
                b.inert.append(InertResult(nodeid=n, status=InertStatus.NOT_INERT,
                                           detail=f"fails without the change ({exc})"))
            else:
                b.inert.append(InertResult(nodeid=n, status=InertStatus.NA, detail=status))
    return b
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_baseline.py -v`
Expected: PASS (10 passed). Each test spawns 2–3 pytest processes.

- [ ] **Step 5: Commit**

```bash
git add src/saboteur/baseline.py tests/test_baseline.py
git commit -m "feat: baseline with flaky, newly failing, inert, uncovered and per-function killers

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 10: Text edits and operator bugs

**Files:**
- Create: `src/saboteur/mutate/__init__.py` (empty), `src/saboteur/mutate/textedit.py`, `src/saboteur/mutate/operators.py`
- Test: `tests/test_operators.py`

**Interfaces:**
- Consumes: `ChangeSet`, `ChangedFunction`, `Mutant`, `mutant_id`, `MutantSource`, `Config`.
- Produces:
  - `textedit.replace_span(source, lineno, col, end_lineno, end_col, text) -> str`. `col` and `end_col` are **UTF-8 byte offsets**, as `ast` reports them. Lines are split on `"\n"` only.
  - `textedit.snippets(source, mutated, lineno, end_lineno) -> tuple[str, str]`
  - `operators.generate_operator_mutants(cs, cfg) -> list[Mutant]`: each mutant's `bug_description` is one plain sentence.

- [ ] **Step 1: Write the failing tests**

`tests/test_operators.py`:
```python
import ast

from helpers import PRICING, changeset_after, make_shop_repo

from saboteur.config import Config
from saboteur.mutate.operators import generate_operator_mutants
from saboteur.mutate.textedit import replace_span

SHIP_40 = PRICING.replace(">= 50", ">= 40")


def muts_for(tmp_path, new_source, cfg=None):
    repo = make_shop_repo(tmp_path)
    cs = changeset_after(repo, {"src/shop/pricing.py": new_source})
    return cs, generate_operator_mutants(cs, cfg or Config())


def test_replace_span_uses_byte_offsets():
    src = "a = 'é' + b\nc = 1\n"
    col = len("a = 'é' + ".encode("utf-8"))
    assert replace_span(src, 1, col, 1, col + 1, "z") == "a = 'é' + z\nc = 1\n"


def test_comparison_flip_on_the_changed_line(tmp_path):
    cs, ms = muts_for(tmp_path, SHIP_40)
    snippets = {m.mutated_snippet.strip() for m in ms}
    assert "return 0 if (total > 40) else 5" in snippets
    assert "return None" in snippets
    assert all(m.function_key == "src/shop/pricing.py::shipping" and m.start_line == 8 for m in ms)
    assert all(m.original_snippet == "    return 0 if total >= 40 else 5" for m in ms)
    for m in ms:
        ast.parse(m.mutated_source)
        assert m.bug_description and "\n" not in m.bug_description


def test_unchanged_functions_get_no_bugs(tmp_path):
    cs, ms = muts_for(tmp_path, SHIP_40)
    assert not any(m.start_line <= 4 for m in ms)


def test_offsets_survive_non_ascii_text(tmp_path):  # Review Focus 2
    line = '    note = "giảm giá 🎁"; return 0 if total >= 40 else 5'
    cs, ms = muts_for(tmp_path, PRICING.replace("    return 0 if total >= 50 else 5", line))
    snippets = {m.mutated_snippet for m in ms}
    assert '    note = "giảm giá 🎁"; return 0 if (total > 40) else 5' in snippets
    for m in ms:
        ast.parse(m.mutated_source)
        assert '"giảm giá 🎁"' in m.mutated_source


def test_if_body_and_negation(tmp_path):
    cs, ms = muts_for(tmp_path, PRICING.replace("if total > 100:", "if total >= 100:"))
    snippets = {m.mutated_snippet.strip() for m in ms}
    assert "if (not total >= 100):" in snippets  # ast.unparse drops parentheses that `not` does not need
    assert any(m.mutated_snippet.strip().endswith("pass") for m in ms)


def test_cap_per_function(tmp_path):
    cfg = Config()
    cfg.mutate.max_per_function = 2
    cs, ms = muts_for(tmp_path, SHIP_40, cfg)
    assert len(ms) == 2
    assert ms[0].mutated_snippet.strip() == "return 0 if (total > 40) else 5"  # comparisons come first
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_operators.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.mutate'`.

- [ ] **Step 3: Implement**

`src/saboteur/mutate/__init__.py`: an empty file.

`src/saboteur/mutate/textedit.py`:
```python
"""Source edits at AST positions. ast reports columns as UTF-8 byte offsets."""
from __future__ import annotations


def _char_offset(lines: list[str], lineno: int, byte_col: int) -> int:
    line = lines[lineno - 1]
    before = sum(len(ln) + 1 for ln in lines[: lineno - 1])
    return before + len(line.encode("utf-8")[:byte_col].decode("utf-8", "replace"))


def replace_span(source: str, lineno: int, col: int, end_lineno: int, end_col: int, text: str) -> str:
    lines = source.split("\n")
    start = _char_offset(lines, lineno, col)
    end = _char_offset(lines, end_lineno, end_col)
    return source[:start] + text + source[end:]


def snippets(source: str, mutated: str, lineno: int, end_lineno: int) -> tuple[str, str]:
    """The whole original lines lineno..end_lineno and the lines that replaced them."""
    old = source.split("\n")
    new = mutated.split("\n")
    n_new = (end_lineno - lineno + 1) + (len(new) - len(old))
    return "\n".join(old[lineno - 1:end_lineno]), "\n".join(new[lineno - 1:lineno - 1 + n_new])
```

`src/saboteur/mutate/operators.py`:
```python
"""Deterministic planted bugs on changed lines."""
from __future__ import annotations

import ast
import copy
from dataclasses import dataclass

from saboteur.config import Config
from saboteur.models import ChangedFile, ChangedFunction, ChangeSet, Mutant, MutantSource, mutant_id
from saboteur.mutate.textedit import replace_span, snippets

CMP_SWAP = {
    ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq,
    ast.Is: ast.IsNot, ast.IsNot: ast.Is, ast.In: ast.NotIn, ast.NotIn: ast.In,
}
BIN_SWAP = {
    ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Div, ast.Div: ast.Mult,
    ast.FloorDiv: ast.Mult, ast.Mod: ast.FloorDiv, ast.Pow: ast.Mult,
}
PRIORITY = {"compare": 0, "boolop": 1, "not": 1, "return": 2, "raise": 3, "if_body": 4, "negate": 5,
            "constant": 6, "binop": 7}
_WRAP = (ast.Compare, ast.BinOp, ast.BoolOp, ast.UnaryOp, ast.IfExp, ast.Lambda, ast.NamedExpr)


@dataclass
class _Edit:
    kind: str
    lineno: int
    col: int
    end_lineno: int
    end_col: int
    text: str
    what: str
    anchor: tuple[int, int] | None = None  # lines that make this edit "on the change"; default: its own span

    def lines(self) -> set[int]:
        a, b = self.anchor or (self.lineno, self.end_lineno)
        return set(range(a, b + 1))


def _expr(node: ast.AST) -> str:
    text = ast.unparse(node)
    return f"({text})" if isinstance(node, _WRAP) else text


def _edit(kind: str, node: ast.AST, text: str, what: str) -> _Edit:
    return _Edit(kind, node.lineno, node.col_offset, node.end_lineno, node.end_col_offset, text, what)


def _edits(tree: ast.AST) -> list[_Edit]:
    out: list[_Edit] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            for i, op in enumerate(node.ops):
                new_op = CMP_SWAP.get(type(op))
                if new_op:
                    n2 = copy.deepcopy(node)
                    n2.ops[i] = new_op()
                    out.append(_edit("compare", node, _expr(n2),
                                     f"The check `{ast.unparse(node)}` was changed to `{ast.unparse(n2)}`."))
        elif isinstance(node, ast.BoolOp):
            n2 = copy.deepcopy(node)
            n2.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
            out.append(_edit("boolop", node, _expr(n2),
                             f"`{ast.unparse(node)}` was changed to `{ast.unparse(n2)}`."))
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            out.append(_edit("not", node, _expr(node.operand), f"The `not` in `{ast.unparse(node)}` was dropped."))
        elif isinstance(node, ast.BinOp):
            new_op = BIN_SWAP.get(type(node.op))
            if new_op:
                n2 = copy.deepcopy(node)
                n2.op = new_op()
                out.append(_edit("binop", node, _expr(n2),
                                 f"The calculation `{ast.unparse(node)}` was changed to `{ast.unparse(n2)}`."))
        elif isinstance(node, ast.Constant) and type(node.value) in (int, float):
            v = node.value
            if v != 0:
                out.append(_edit("constant", node, "0", f"The number {v!r} was changed to 0."))
            out.append(_edit("constant", node, repr(v + 1), f"The number {v!r} was changed to {v + 1!r}."))
        elif isinstance(node, (ast.If, ast.While)):
            neg = ast.UnaryOp(op=ast.Not(), operand=node.test)
            out.append(_edit("negate", node.test, _expr(neg),
                             f"The condition `{ast.unparse(node.test)}` was reversed."))
            if isinstance(node, ast.If) and not (len(node.body) == 1 and isinstance(node.body[0], ast.Pass)):
                first, last = node.body[0], node.body[-1]
                out.append(_Edit("if_body", first.lineno, first.col_offset, last.end_lineno, last.end_col_offset,
                                 "pass", f"The steps under `if {ast.unparse(node.test)}` were skipped.",
                                 anchor=(node.lineno, last.end_lineno)))
        elif isinstance(node, ast.Return) and node.value is not None and not (
            isinstance(node.value, ast.Constant) and node.value.value is None
        ):
            out.append(_edit("return", node, "return None", f"`{ast.unparse(node)}` was changed to `return None`."))
        elif isinstance(node, ast.Raise):
            out.append(_edit("raise", node, "pass", f"`{ast.unparse(node)}` was removed, so no error is raised."))
    return out


def _mutant(f: ChangedFile, fn: ChangedFunction, source: str, e: _Edit) -> Mutant:
    mutated = replace_span(source, e.lineno, e.col, e.end_lineno, e.end_col, e.text)
    orig, mut = snippets(source, mutated, e.lineno, e.end_lineno)
    return Mutant(
        id=mutant_id(f.path, e.lineno, orig, mut), path=f.path, function_key=fn.key,
        start_line=e.lineno, end_line=e.end_lineno, original_snippet=orig, mutated_snippet=mut,
        mutated_source=mutated, bug_description=e.what, source=MutantSource.OPERATOR, lens=e.kind,
    )


def generate_operator_mutants(cs: ChangeSet, cfg: Config) -> list[Mutant]:
    out: list[Mutant] = []
    for f in cs.source_files():
        source = f.new_content or ""
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        edits = _edits(tree)
        for fn in (x for x in cs.functions if x.path == f.path):
            changed = set(fn.changed_lines)
            mine = [
                e for e in edits
                if fn.start <= e.lineno and e.end_lineno <= fn.end and changed & e.lines()
            ]
            mine.sort(key=lambda e: (PRIORITY[e.kind], e.lineno, e.col))
            out.extend(_mutant(f, fn, source, e) for e in mine[: cfg.mutate.max_per_function])
    return out
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_operators.py -v`
Expected: PASS (6 passed).

- [ ] **Step 5: Commit**

```bash
git add src/saboteur/mutate tests/test_operators.py
git commit -m "feat: operator planted bugs on changed lines with byte-safe edits

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 11: Bug validation

**Files:**
- Create: `src/saboteur/mutate/validate.py`
- Test: `tests/test_validate.py`

**Interfaces:**
- Consumes: `Mutant`.
- Produces:
  - `normalized_dump(source) -> str`: the AST with docstrings, annotations, exception messages and log messages removed.
  - `validate_mutant(m, original_source, changed_lines, seen) -> str | None`: `None` means valid; otherwise a short reason. `seen` is a caller-owned `set[str]` used for de-duplication.

- [ ] **Step 1: Write the failing tests**

`tests/test_validate.py`:
```python
from saboteur.models import Mutant, MutantSource
from saboteur.mutate.validate import validate_mutant

ORIG = (
    "import logging\n"                                         # 1
    "log = logging.getLogger(__name__)\n"                      # 2
    "\n"                                                       # 3
    "\n"                                                       # 4
    "def shipping(total: int) -> int:\n"                       # 5
    '    """Shipping cost."""\n'                               # 6
    "    if total < 0:\n"                                      # 7
    '        raise ValueError("bad total")\n'                  # 8
    '    log.info("shipping for %s", total)\n'                 # 9
    "    return 0 if total >= 40 else 5\n"                     # 10
)
CHANGED = [5, 6, 7, 8, 9, 10]


def mk(old, new, line):
    return Mutant(id="m-x", path="p.py", function_key="p.py::shipping", start_line=line, end_line=line,
                  original_snippet=old, mutated_snippet=new, mutated_source=ORIG.replace(old, new),
                  bug_description="d", source=MutantSource.LLM)


def test_real_behaviour_change_is_valid():
    assert validate_mutant(mk(">= 40", "> 40", 10), ORIG, CHANGED, set()) is None


def test_outside_the_change_is_rejected():
    assert validate_mutant(mk(">= 40", "> 40", 10), ORIG, [7], set()) == "outside the change"


def test_unparsable_is_rejected():
    assert validate_mutant(mk("if total < 0:", "if total < 0", 7), ORIG, CHANGED, set()) == "does not parse"


def test_docstring_message_and_annotation_only_are_rejected():
    for old, new, line in [
        ('"""Shipping cost."""', '"""Delivery cost."""', 6),
        ('"bad total"', '"total is bad"', 8),
        ('"shipping for %s"', '"cost for %s"', 9),
        ("total: int) -> int", "total: float) -> float", 5),
    ]:
        reason = validate_mutant(mk(old, new, line), ORIG, CHANGED, set())
        assert reason == "no behaviour change (docstring, message or annotation only)", (old, reason)


def test_new_undefined_name_is_rejected():
    reason = validate_mutant(mk(">= 40", ">= limit", 10), ORIG, CHANGED, set())
    assert reason == "uses an undefined name: limit"


def test_duplicate_is_rejected():
    seen: set[str] = set()
    assert validate_mutant(mk(">= 40", "> 40", 10), ORIG, CHANGED, seen) is None
    assert validate_mutant(mk(">= 40", "> 40", 10), ORIG, CHANGED, seen) == "duplicate"


def test_no_change_is_rejected():
    assert validate_mutant(mk(">= 40", ">= 40", 10), ORIG, CHANGED, set()) == "no change"
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_validate.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.mutate.validate'`.

- [ ] **Step 3: Implement**

`src/saboteur/mutate/validate.py`:
```python
"""Reject planted bugs that cannot change behaviour or cannot run."""
from __future__ import annotations

import ast
import builtins
from functools import lru_cache

from saboteur.models import Mutant

LOG_FUNCS = {"debug", "info", "warning", "warn", "error", "exception", "critical", "log", "print"}
_BUILTINS = set(dir(builtins)) | {"__name__", "__file__", "__doc__", "__package__", "__spec__"}


def _blank_strings(node: ast.AST) -> None:
    for sub in ast.walk(node):
        if isinstance(sub, ast.JoinedStr):
            sub.values = []
        elif isinstance(sub, ast.Constant) and isinstance(sub.value, str):
            sub.value = ""


class _Normalize(ast.NodeTransformer):
    def _strip_doc(self, node):
        body = getattr(node, "body", None)
        if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                and isinstance(body[0].value.value, str):
            node.body = body[1:] or [ast.Pass()]
        return node

    def visit_Module(self, node):
        self._strip_doc(node)
        self.generic_visit(node)
        return node

    def visit_ClassDef(self, node):
        self._strip_doc(node)
        self.generic_visit(node)
        return node

    def visit_FunctionDef(self, node):
        self._strip_doc(node)
        node.returns = None
        self.generic_visit(node)
        return node

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_arg(self, node):
        node.annotation = None
        return node

    def visit_AnnAssign(self, node):
        node.annotation = ast.Constant(value=None)
        self.generic_visit(node)
        return node

    def visit_Raise(self, node):
        self.generic_visit(node)
        _blank_strings(node)
        return node

    def visit_Call(self, node):
        self.generic_visit(node)
        f = node.func
        name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
        if name in LOG_FUNCS:
            for arg in [*node.args, *node.keywords]:
                _blank_strings(arg)
        return node


@lru_cache(maxsize=256)
def normalized_dump(source: str) -> str:
    tree = _Normalize().visit(ast.parse(source))
    return ast.dump(tree, annotate_fields=False, include_attributes=False)


def _names(tree: ast.AST) -> tuple[set[str], set[str]]:
    loads: set[str] = set()
    defined: set[str] = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Name):
            (loads if isinstance(n.ctx, ast.Load) else defined).add(n.id)
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            defined.add(n.name)
        elif isinstance(n, ast.arg):
            defined.add(n.arg)
        elif isinstance(n, ast.alias):
            defined.add((n.asname or n.name).split(".")[0])
        elif isinstance(n, ast.ExceptHandler) and n.name:
            defined.add(n.name)
    return loads, defined


def _has_star_import(tree: ast.AST) -> bool:
    return any(isinstance(n, ast.ImportFrom) and any(a.name == "*" for a in n.names) for n in ast.walk(tree))


def validate_mutant(m: Mutant, original_source: str, changed_lines: list[int], seen: set[str]) -> str | None:
    if not set(range(m.start_line, m.end_line + 1)) & set(changed_lines):
        return "outside the change"
    if m.mutated_source == original_source:
        return "no change"
    try:
        mutated_tree = ast.parse(m.mutated_source)
    except SyntaxError:
        return "does not parse"
    original_tree = ast.parse(original_source)
    key = normalized_dump(m.mutated_source)
    if key == normalized_dump(original_source):
        return "no behaviour change (docstring, message or annotation only)"
    if not _has_star_import(original_tree):
        o_loads, o_defined = _names(original_tree)
        m_loads, m_defined = _names(mutated_tree)
        new = sorted(m_loads - o_loads - o_defined - m_defined - _BUILTINS)
        if new:
            return "uses an undefined name: " + ", ".join(new)
    if key in seen:
        return "duplicate"
    seen.add(key)
    return None
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_validate.py -v`
Expected: PASS (7 passed).

- [ ] **Step 5: Commit**

```bash
git add src/saboteur/mutate/validate.py tests/test_validate.py
git commit -m "feat: reject no-op, unparsable, undefined-name and duplicate planted bugs

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 12: LLM client

**Files:**
- Create: `src/saboteur/llm.py`
- Test: `tests/test_llm.py`

**Interfaces:**
- Consumes: `LLMSection` (Task 2).
- Produces:
  - `BudgetExceeded(Exception)`, `LLMUnavailable(Exception)`
  - `Budget(max_calls, prove_reserve)`, with `.take(phase)` where phase is `"generate"` or `"prove"`, returning `bool`
  - `LLMResult`, a dataclass with: `call_id`, `purpose`, `served_model`, `latency_ms`, `tokens_in`, `tokens_out`, `cached`, `parsed`, `error`
  - `parse_json(text, schema) -> BaseModel`
  - `LLMClient(cfg, cache_dir, budget, on_call=None, transport=None)` with `.available: bool` and `async .complete_json(purpose, phase, messages, schema) -> LLMResult`
- `transport` is an async callable taking the same keyword arguments as `AsyncOpenAI().chat.completions.create`. Tests pass a fake one.

- [ ] **Step 1: Write the failing tests**

`tests/test_llm.py`:
```python
import asyncio
import os
from types import SimpleNamespace

import pytest
from pydantic import BaseModel

from saboteur.config import LLMSection
from saboteur.llm import Budget, BudgetExceeded, LLMClient, LLMUnavailable, parse_json


class Bugs(BaseModel):
    bugs: list[str]


def transport(replies, seen):
    async def create(**kw):
        seen.append(kw)
        text = replies.pop(0) if len(replies) > 1 else replies[0]
        return SimpleNamespace(
            model="accounts/fireworks/models/served-test",
            choices=[SimpleNamespace(message=SimpleNamespace(content=text))],
            usage=SimpleNamespace(prompt_tokens=11, completion_tokens=7),
        )
    return create


def client(tmp_path, replies, seen, cfg=None, budget=None, calls=None):
    return LLMClient(cfg or LLMSection(), tmp_path / "cache", budget or Budget(60, 0.4),
                     on_call=(calls.append if calls is not None else None), transport=transport(replies, seen))


MSG = [{"role": "user", "content": "plant bugs"}]


def test_parse_json_strips_thinking_and_fences_and_wraps_lists():
    assert parse_json('<think>hmm {"x"}</think>\n```json\n{"bugs": ["a"]}\n```', Bugs).bugs == ["a"]
    assert parse_json('Sure! ["a", "b"] done', Bugs).bugs == ["a", "b"]
    with pytest.raises(ValueError):
        parse_json("no json here", Bugs)


def test_complete_json_records_served_model_and_emits(tmp_path):
    seen, calls = [], []
    c = client(tmp_path, ['{"bugs": ["a"]}'], seen, calls=calls)
    res = asyncio.run(c.complete_json("mutate:boundary", "generate", MSG, Bugs))
    assert res.parsed.bugs == ["a"] and res.served_model.endswith("served-test")
    assert (res.tokens_in, res.tokens_out, res.cached, res.error) == (11, 7, False, None)
    assert seen[0]["model"] == "auto" and "response_format" not in seen[0]
    assert [r.purpose for r in calls] == ["mutate:boundary"]


def test_cache_hit_skips_the_network(tmp_path):
    seen = []
    c = client(tmp_path, ['{"bugs": ["a"]}'], seen)
    asyncio.run(c.complete_json("p", "generate", MSG, Bugs))
    again = asyncio.run(c.complete_json("p", "generate", MSG, Bugs))
    assert again.cached and again.parsed.bugs == ["a"] and len(seen) == 1


def test_one_repair_retry(tmp_path):
    seen = []
    c = client(tmp_path, ["not json", '{"bugs": ["b"]}'], seen)
    res = asyncio.run(c.complete_json("p", "generate", MSG, Bugs))
    assert res.parsed.bugs == ["b"] and len(seen) == 2
    assert "not valid JSON" in seen[1]["messages"][-1]["content"]


def test_budget_keeps_a_reserve_for_proofs():
    b = Budget(10, 0.4)
    assert sum(b.take("generate") for _ in range(10)) == 6
    assert sum(b.take("prove") for _ in range(10)) == 4


def test_budget_exceeded_raises(tmp_path):
    seen = []
    c = client(tmp_path, ['{"bugs": []}'], seen, budget=Budget(1, 0.0))
    asyncio.run(c.complete_json("p1", "generate", MSG, Bugs))
    with pytest.raises(BudgetExceeded):
        asyncio.run(c.complete_json("p2", "generate", [{"role": "user", "content": "other"}], Bugs))


def test_response_format_is_passed_when_configured(tmp_path):
    seen = []
    c = client(tmp_path, ['{"bugs": []}'], seen, cfg=LLMSection(response_format="json_object", cache=False))
    asyncio.run(c.complete_json("p", "generate", MSG, Bugs))
    assert seen[0]["response_format"] == {"type": "json_object"}


def test_without_key_the_client_is_unavailable(tmp_path, monkeypatch):
    monkeypatch.delenv("SABOTEUR_API_KEY", raising=False)
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    c = LLMClient(LLMSection(), None, Budget(60, 0.4))
    assert not c.available
    with pytest.raises(LLMUnavailable):
        asyncio.run(c.complete_json("p", "generate", MSG, Bugs))


@pytest.mark.live
def test_live_fireworks_round_trip(tmp_path):
    if not (os.environ.get("SABOTEUR_API_KEY") or os.environ.get("FIREWORKS_API_KEY")):
        pytest.skip("no key")
    c = LLMClient(LLMSection(cache=False), None, Budget(4, 0.0))
    res = asyncio.run(c.complete_json("live", "generate", [
        {"role": "system", "content": 'Reply with JSON only: {"bugs": ["..."]}'},
        {"role": "user", "content": "Name two bugs a shipping-cost function could have."},
    ], Bugs))
    assert res.error is None and res.parsed is not None and res.served_model
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_llm.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.llm'`.

- [ ] **Step 3: Implement**

`src/saboteur/llm.py`:
```python
"""Fireworks (OpenAI-compatible) client: budget, cache, JSON extraction, one repair retry."""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import re
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from pydantic import BaseModel, ValidationError

from saboteur.config import LLMSection


class BudgetExceeded(Exception):
    pass


class LLMUnavailable(Exception):
    pass


@dataclass
class Budget:
    max_calls: int
    prove_reserve: float
    used_generate: int = 0
    used_prove: int = 0

    def take(self, phase: str) -> bool:
        if self.used_generate + self.used_prove >= self.max_calls:
            return False
        if phase == "generate":
            if self.used_generate >= self.max_calls - int(self.max_calls * self.prove_reserve):
                return False
            self.used_generate += 1
        else:
            self.used_prove += 1
        return True


@dataclass
class LLMResult:
    call_id: str
    purpose: str
    served_model: str | None = None
    latency_ms: int = 0
    tokens_in: int | None = None
    tokens_out: int | None = None
    cached: bool = False
    parsed: Any = None
    error: str | None = None


_THINK = re.compile(r"<think>.*?</think>", re.S)
_FENCE = re.compile(r"```(?:json)?\s*(.*?)```", re.S)


def parse_json(text: str, schema: type[BaseModel]) -> BaseModel:
    t = _THINK.sub("", text or "")
    if "</think>" in t:
        t = t.split("</think>")[-1]
    t = t.strip()
    m = _FENCE.search(t)
    if m:
        t = m.group(1).strip()
    starts = [i for i in (t.find("{"), t.find("[")) if i >= 0]
    if not starts:
        raise ValueError("no JSON object in the reply")
    obj, _ = json.JSONDecoder().raw_decode(t[min(starts):])
    fields = list(schema.model_fields)
    if isinstance(obj, list) and len(fields) == 1:
        obj = {fields[0]: obj}
    return schema.model_validate(obj)


class LLMClient:
    def __init__(
        self,
        cfg: LLMSection,
        cache_dir: Path | None,
        budget: Budget,
        on_call: Callable[[LLMResult], None] | None = None,
        transport: Callable[..., Any] | None = None,
    ):
        self.cfg = cfg
        self.cache_dir = cache_dir if cfg.cache else None
        self.budget = budget
        self.on_call = on_call
        self._sem = asyncio.Semaphore(cfg.concurrency)
        key = os.environ.get(cfg.api_key_env) or os.environ.get("FIREWORKS_API_KEY")
        if transport is not None:
            self._create = transport
        elif key:
            from openai import AsyncOpenAI

            self._create = AsyncOpenAI(
                api_key=key, base_url=cfg.base_url, timeout=cfg.timeout_s, max_retries=3
            ).chat.completions.create
        else:
            self._create = None
        self.available = self._create is not None

    def _kwargs(self, messages: list[dict], schema: type[BaseModel]) -> dict:
        kw: dict = dict(model=self.cfg.model, messages=messages,
                        temperature=self.cfg.temperature, max_tokens=self.cfg.max_tokens)
        rf = self.cfg.response_format
        if rf == "json_object":
            kw["response_format"] = {"type": "json_object"}
        elif rf == "json_schema":
            kw["response_format"] = {"type": "json_schema",
                                     "json_schema": {"name": schema.__name__, "schema": schema.model_json_schema()}}
        elif rf == "json_object_schema":
            kw["response_format"] = {"type": "json_object", "schema": schema.model_json_schema()}
        return kw

    def _cache_path(self, messages: list[dict], schema: type[BaseModel]) -> Path | None:
        if self.cache_dir is None:
            return None
        key = json.dumps({"model": self.cfg.model, "messages": messages, "schema": schema.model_json_schema(),
                          "temperature": self.cfg.temperature}, sort_keys=True, ensure_ascii=False)
        return self.cache_dir / f"{hashlib.sha256(key.encode('utf-8')).hexdigest()}.json"

    def _emit(self, res: LLMResult) -> None:
        if self.on_call:
            self.on_call(res)

    async def complete_json(self, purpose: str, phase: str, messages: list[dict],
                            schema: type[BaseModel]) -> LLMResult:
        if not self.available:
            raise LLMUnavailable("no API key: set SABOTEUR_API_KEY or FIREWORKS_API_KEY")
        call_id = "c-" + uuid.uuid4().hex[:8]
        cache = self._cache_path(messages, schema)
        if cache is not None and cache.exists():
            try:
                data = json.loads(cache.read_text(encoding="utf-8"))
                res = LLMResult(call_id, purpose, served_model=data.get("served_model"), cached=True,
                                parsed=schema.model_validate(data["parsed"]))
                self._emit(res)
                return res
            except (ValueError, KeyError, ValidationError):
                pass
        msgs = list(messages)
        res = LLMResult(call_id, purpose, error="not called")
        for _attempt in range(2):
            if not self.budget.take(phase):
                raise BudgetExceeded(phase)
            t0 = time.perf_counter()
            try:
                async with self._sem:
                    resp = await self._create(**self._kwargs(msgs, schema))
            except Exception as e:  # noqa: BLE001 - network errors become a result, never a crash
                res = LLMResult(call_id, purpose, latency_ms=int((time.perf_counter() - t0) * 1000),
                                error=f"{type(e).__name__}: {str(e)[:200]}")
                self._emit(res)
                return res
            text = resp.choices[0].message.content or ""
            usage = getattr(resp, "usage", None)
            res = LLMResult(call_id, purpose, served_model=getattr(resp, "model", None),
                            latency_ms=int((time.perf_counter() - t0) * 1000),
                            tokens_in=getattr(usage, "prompt_tokens", None),
                            tokens_out=getattr(usage, "completion_tokens", None))
            try:
                res.parsed = parse_json(text, schema)
            except (ValueError, ValidationError) as e:
                res.error = f"invalid JSON: {str(e)[:300]}"
                self._emit(res)
                msgs = msgs + [
                    {"role": "assistant", "content": text[:4000]},
                    {"role": "user", "content": f"That reply was not valid JSON for the schema ({str(e)[:300]}). "
                                                "Reply again with only the JSON object."},
                ]
                continue
            if cache is not None:
                cache.parent.mkdir(parents=True, exist_ok=True)
                cache.write_text(json.dumps({"served_model": res.served_model, "parsed": res.parsed.model_dump()},
                                            ensure_ascii=False), encoding="utf-8")
            self._emit(res)
            return res
        return res
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_llm.py -v`
Expected: PASS (8 passed, 1 deselected).

Then, with the key exported in the shell, run `uv run pytest tests/test_llm.py -m live -v`. Expected: PASS. Note the `served_model` in `NEXUS_DEVELOPMENT_LOG.md`.

- [ ] **Step 5: Commit**

```bash
git add src/saboteur/llm.py tests/test_llm.py
git commit -m "feat: Fireworks LLM client with budget, cache and JSON repair

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 13: LLM planted bugs

**Files:**
- Create: `src/saboteur/mutate/llm_mutants.py`
- Test: `tests/test_llm_mutants.py`

**Interfaces:**
- Consumes: `LLMClient`, `BudgetExceeded` (Task 12); `ChangeSet`, `TaskIntent`, `Mutant`, `mutant_id`; `snippets` (Task 10).
- Produces:
  - `LLMBug(path, function, original, mutated, description, violated_requirement)`
  - `LLMBugBatch(bugs)`
  - `LENS_GUIDE: dict[str, str]`
  - `SYSTEM: str`
  - `build_prompt(cs, intent, tests_text, lens, n) -> list[dict]`
  - `apply_bug(bug, cs) -> tuple[ChangedFunction, str, int, int] | None`, returning (function, mutated source, start line, end line)
  - `async generate_llm_mutants(cs, intent, tests_text, llm, cfg) -> tuple[list[Mutant], bool]`. The bool is `degraded`: true when no lens produced a usable reply.

- [ ] **Step 1: Write the failing tests**

`tests/test_llm_mutants.py`:
```python
import asyncio
import json
from types import SimpleNamespace

from helpers import PRICING, changeset_after, make_shop_repo

from saboteur.config import Config, LLMSection
from saboteur.llm import Budget, LLMClient
from saboteur.models import MutantSource, TaskIntent
from saboteur.mutate.llm_mutants import LLMBug, apply_bug, build_prompt, generate_llm_mutants

SHIP_40 = PRICING.replace(">= 50", ">= 40")


def cs_for(tmp_path):
    repo = make_shop_repo(tmp_path)
    return changeset_after(repo, {"src/shop/pricing.py": SHIP_40})


def fixed_transport(text):
    async def create(**kw):
        return SimpleNamespace(model="m", choices=[SimpleNamespace(message=SimpleNamespace(content=text))], usage=None)
    return create


def test_apply_bug_exact_reindented_and_substring(tmp_path):
    cs = cs_for(tmp_path)
    exact = apply_bug(LLMBug(function="shipping", original="    return 0 if total >= 40 else 5",
                             mutated="    return 0 if total > 40 else 5", description="d"), cs)
    assert exact is not None and "return 0 if total > 40 else 5" in exact[1]
    loose = apply_bug(LLMBug(function="shipping", original="return 0 if total >= 40 else 5",
                             mutated="return 0 if total > 40 else 5", description="d"), cs)
    assert loose is not None and "\n    return 0 if total > 40 else 5\n" in loose[1]
    sub = apply_bug(LLMBug(function="shipping", original="total >= 40", mutated="total > 41", description="d"), cs)
    assert sub is not None and "return 0 if total > 41 else 5" in sub[1] and (sub[2], sub[3]) == (8, 8)
    assert apply_bug(LLMBug(function="shipping", original="nope", mutated="x", description="d"), cs) is None
    assert apply_bug(LLMBug(function="discount", original="total > 100", mutated="total > 1", description="d"), cs) is None


def test_prompt_contains_request_function_tests_and_lens(tmp_path):
    cs = cs_for(tmp_path)
    msgs = build_prompt(cs, TaskIntent(requirements_text="Free shipping from 40"), "def test_x(): ...", "boundary", 4)
    user = msgs[-1]["content"]
    for part in ("Free shipping from 40", "def shipping(total):", "def test_x(): ...", "boundary"):
        assert part in user


def test_generate_turns_replies_into_mutants(tmp_path):
    cs = cs_for(tmp_path)
    reply = json.dumps({"bugs": [{
        "path": "src/shop/pricing.py", "function": "shipping",
        "original": "return 0 if total >= 40 else 5", "mutated": "return 0 if total > 40 else 5",
        "description": "An order of exactly 40 pays shipping.", "violated_requirement": "Free shipping from 40",
    }]})
    llm = LLMClient(LLMSection(cache=False), None, Budget(60, 0.4), transport=fixed_transport(reply))
    ms, degraded = asyncio.run(generate_llm_mutants(cs, TaskIntent(), "tests", llm, Config()))
    assert not degraded and len(ms) == len(Config().mutate.lenses)
    m = ms[0]
    assert m.source == MutantSource.LLM and m.lens in Config().mutate.lenses and m.llm_call_id
    assert m.violated_requirement == "Free shipping from 40" and m.function_key == "src/shop/pricing.py::shipping"


def test_garbage_replies_degrade(tmp_path):
    cs = cs_for(tmp_path)
    llm = LLMClient(LLMSection(cache=False), None, Budget(60, 0.4), transport=fixed_transport("no json"))
    ms, degraded = asyncio.run(generate_llm_mutants(cs, TaskIntent(), "tests", llm, Config()))
    assert ms == [] and degraded
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_llm_mutants.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.mutate.llm_mutants'`.

- [ ] **Step 3: Implement**

`src/saboteur/mutate/llm_mutants.py`:
```python
"""Realistic planted bugs from the LLM: one batched call per lens."""
from __future__ import annotations

import asyncio
import textwrap

from pydantic import BaseModel

from saboteur.config import Config
from saboteur.llm import BudgetExceeded, LLMClient
from saboteur.models import ChangedFunction, ChangeSet, Mutant, MutantSource, TaskIntent, mutant_id
from saboteur.mutate.textedit import snippets


class LLMBug(BaseModel):
    function: str
    original: str
    mutated: str
    description: str
    violated_requirement: str | None = None
    path: str | None = None


class LLMBugBatch(BaseModel):
    bugs: list[LLMBug] = []


LENS_GUIDE = {
    "boundary": "off-by-one and boundary mistakes: < versus <=, thresholds, empty or single-item inputs, ranges",
    "error": "error-handling mistakes: missing validation, swallowed exceptions, wrong exception, missing None checks",
    "state": "state and ordering mistakes: updates in the wrong order, stale values, mutating inputs, missing resets",
    "requirement": "plain violations of the user's request: a rule from the request that the code no longer follows",
    "return": "wrong results: wrong variable returned, missing rounding, wrong units, an early return",
}

SYSTEM = (
    "You test a test suite by planting realistic bugs in code that was just changed. "
    "A good bug is small, plausible for a human or an AI to write, changes behaviour, and would NOT be noticed "
    "by the tests you are shown. Never plant a bug in comments, docstrings, log or error messages, or type hints. "
    'Reply with JSON only: {"bugs": [{"path": "...", "function": "...", "original": "...", "mutated": "...", '
    '"description": "...", "violated_requirement": "..." or null}]}'
)


def _function_source(cs: ChangeSet, fn: ChangedFunction) -> str:
    f = cs.file(fn.path)
    return "\n".join((f.new_content or "").split("\n")[fn.start - 1:fn.end]) if f else ""


def build_prompt(cs: ChangeSet, intent: TaskIntent, tests_text: str, lens: str, n: int) -> list[dict]:
    parts = [f"User request:\n{intent.requirements_text or '(not available)'}"]
    for fn in cs.functions:
        if fn.qualname == "<module>":
            continue
        parts.append(
            f"### {fn.path} :: {fn.qualname} (lines {fn.start}-{fn.end}; changed lines {fn.changed_lines})\n"
            f"```python\n{_function_source(cs, fn)}\n```"
        )
    parts.append(f"Related tests:\n```python\n{tests_text}\n```")
    parts.append(
        f"Lens: {lens}: {LENS_GUIDE.get(lens, lens)}.\n"
        f"Plant up to {n} different bugs, using this lens only, that these tests would NOT catch. "
        "`original` must be copied exactly from a changed function (one or more whole lines, or part of one line); "
        "`mutated` is what replaces it. `description` is one plain sentence a non-programmer understands, "
        "describing what goes wrong for a user. `violated_requirement` quotes the part of the request it breaks, or null."
    )
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": "\n\n".join(parts)}]


def _reindent(block: str, indent: str) -> list[str]:
    lines = textwrap.dedent(block.strip("\n")).split("\n")
    return [indent + ln if ln.strip() else ln for ln in lines]


def apply_bug(bug: LLMBug, cs: ChangeSet) -> tuple[ChangedFunction, str, int, int] | None:
    for fn in cs.functions:
        if fn.qualname == "<module>" or bug.function not in (fn.qualname, fn.qualname.split(".")[-1]):
            continue
        if bug.path and bug.path != fn.path:
            continue
        f = cs.file(fn.path)
        if f is None or f.new_content is None:
            continue
        lines = f.new_content.split("\n")
        body = lines[fn.start - 1:fn.end]
        want = [ln.strip() for ln in bug.original.strip("\n").split("\n") if ln.strip()]
        if not want:
            continue
        for i in range(len(body) - len(want) + 1):  # 1) whole-line block, compared without indentation
            window = body[i:i + len(want)]
            if [ln.strip() for ln in window] == want:
                indent = window[0][: len(window[0]) - len(window[0].lstrip())]
                start = fn.start + i
                end = start + len(want) - 1
                new_lines = lines[: start - 1] + _reindent(bug.mutated, indent) + lines[end:]
                return fn, "\n".join(new_lines), start, end
        if len(want) == 1:  # 2) part of exactly one line
            hits = [i for i, ln in enumerate(body) if want[0] in ln]
            if len(hits) == 1:
                ln_no = fn.start + hits[0]
                new_line = lines[ln_no - 1].replace(want[0], bug.mutated.strip(), 1)
                new_lines = lines[: ln_no - 1] + [new_line] + lines[ln_no:]
                return fn, "\n".join(new_lines), ln_no, ln_no
    return None


async def generate_llm_mutants(
    cs: ChangeSet, intent: TaskIntent, tests_text: str, llm: LLMClient, cfg: Config
) -> tuple[list[Mutant], bool]:
    if not llm.available or not any(fn.qualname != "<module>" for fn in cs.functions):
        return [], not llm.available

    async def one(lens: str):
        try:
            msgs = build_prompt(cs, intent, tests_text, lens, cfg.mutate.llm_bugs_per_lens)
            return lens, await llm.complete_json(f"mutate:{lens}", "generate", msgs, LLMBugBatch)
        except BudgetExceeded:
            return lens, None

    results = await asyncio.gather(*(one(lens) for lens in cfg.mutate.lenses))
    out: list[Mutant] = []
    usable = 0
    for lens, res in results:
        if res is None or res.parsed is None:
            continue
        usable += 1
        for bug in res.parsed.bugs[: cfg.mutate.llm_bugs_per_lens]:
            applied = apply_bug(bug, cs)
            if applied is None:
                continue
            fn, mutated, start, end = applied
            source = cs.file(fn.path).new_content or ""
            orig, mut = snippets(source, mutated, start, end)
            out.append(Mutant(
                id=mutant_id(fn.path, start, orig, mut), path=fn.path, function_key=fn.key,
                start_line=start, end_line=end, original_snippet=orig, mutated_snippet=mut,
                mutated_source=mutated, bug_description=bug.description.strip().split("\n")[0][:300],
                violated_requirement=bug.violated_requirement, source=MutantSource.LLM, lens=lens,
                llm_call_id=res.call_id,
            ))
    return out, usable == 0
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_llm_mutants.py -v`
Expected: PASS (4 passed).

- [ ] **Step 5: Commit**

```bash
git add src/saboteur/mutate/llm_mutants.py tests/test_llm_mutants.py
git commit -m "feat: LLM planted bugs, one batched call per lens

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

## Task 14: Execution

**Files:**
- Create: `src/saboteur/execute.py`
- Modify: `tests/helpers.py` (add `shipping_mutant`)
- Test: `tests/test_execute.py`

**Interfaces:**
- Consumes: `run_pytest` (Task 5), `Baseline` (Task 9), the models, `norm`.
- Produces:
  - `INVALID_EXC: set[str]`
  - `classify(report, overlay_key) -> tuple[MutantStatus, str | None, str | None, str]`, returning (status, killed_by, exc_type, detail)
  - `async run_mutant(m, repo, baseline, cfg, workdir, targets=None) -> MutantResult`
  - `async execute_all(mutants, repo, baseline, cfg, workdir, deadline, on_start=None, on_finish=None) -> tuple[list[MutantResult], bool]`. The bool is `partial`. `deadline` is a `time.monotonic()` value. Results keep the mutants' order and leave out the ones that never ran.

- [ ] **Step 1: Extend the helpers and write the failing tests**

Append to `tests/helpers.py`:
```python
def shipping_mutant(cs, new_line: str, line: str = "    return 0 if total >= 40 else 5"):
    """A hand-made planted bug that replaces shipping's return line."""
    from saboteur.models import Mutant, MutantSource, mutant_id

    src = cs.file("src/shop/pricing.py").new_content
    assert line in src
    return Mutant(
        id=mutant_id("src/shop/pricing.py", 8, line, new_line), path="src/shop/pricing.py",
        function_key="src/shop/pricing.py::shipping", start_line=8, end_line=8,
        original_snippet=line, mutated_snippet=new_line, mutated_source=src.replace(line, new_line),
        bug_description=f"`{line.strip()}` became `{new_line.strip()}`.", source=MutantSource.OPERATOR,
    )
```

`tests/test_execute.py`:
```python
import asyncio
import time

from helpers import PRICING, changeset_after, make_shop_repo, project_python, shipping_mutant

from saboteur.baseline import run_baseline
from saboteur.config import Config
from saboteur.execute import classify, execute_all, run_mutant
from saboteur.models import MutantStatus as S
from saboteur.models import RunReport, TestRecord

K = "key"


def rep(records=(), **kw):
    data = {"overlay_loaded": [K], "exit_code": 0}
    data.update(kw)
    return RunReport(records=[TestRecord(nodeid=n, phase=p, outcome=o, exc_type=e) for n, p, o, e in records], **data)


def test_classify_rules():
    assert classify(rep(timed_out=True, report_missing=True), K)[0] == S.TIMEOUT
    assert classify(rep(report_missing=True), K)[0] == S.ERROR
    assert classify(rep(overlay_loaded=[]), K)[0] == S.NOT_EXERCISED
    assert classify(rep(preloaded=[K]), K)[0] == S.NOT_EXERCISED
    assert classify(rep(collect_errors=["t.py"]), K)[0] == S.INVALID
    assert classify(rep([("t::a", "call", "failed", "NameError")]), K)[0] == S.INVALID
    killed = classify(rep([("t::a", "call", "failed", "AssertionError")]), K)
    assert killed[:3] == (S.KILLED, "t::a", "AssertionError")
    assert classify(rep([("t::a", "setup", "failed", "AssertionError")]), K)[0] == S.KILLED
    assert classify(rep([("t::a", "setup", "failed", "ValueError")]), K)[0] == S.INVALID
    assert classify(rep([("t::a", "call", "passed", None)]), K)[0] == S.SURVIVED
    assert classify(rep(exit_code=5), K)[0] == S.ERROR


def setup(tmp_path):
    repo = make_shop_repo(tmp_path)
    cs = changeset_after(repo, {"src/shop/pricing.py": PRICING.replace(">= 50", ">= 40")})
    b = asyncio.run(run_baseline(repo, cs, Config(), project_python(), tmp_path / "work"))
    return repo, cs, b


def test_killed_survived_and_untested(tmp_path):
    repo, cs, b = setup(tmp_path)
    work = tmp_path / "work"
    killed = asyncio.run(run_mutant(shipping_mutant(cs, "    return 5"), repo, b, Config(), work))
    assert killed.status == S.KILLED and killed.killed_by == "tests/test_pricing.py::test_shipping_free_over_50"
    survived = asyncio.run(run_mutant(shipping_mutant(cs, "    return 0 if total > 40 else 5"), repo, b, Config(), work))
    assert survived.status == S.SURVIVED
    untested = asyncio.run(run_mutant(shipping_mutant(cs, "    return 5"), repo, b, Config(), work, targets=[]))
    assert untested.status == S.NOT_EXERCISED


def test_hanging_bug_times_out(tmp_path):  # Review Focus 5
    repo, cs, b = setup(tmp_path)
    t0 = time.monotonic()
    r = asyncio.run(run_mutant(shipping_mutant(cs, "    while True:\n        pass"), repo, b, Config(), tmp_path / "work"))
    assert r.status == S.TIMEOUT
    assert time.monotonic() - t0 < 40


def test_execute_all_keeps_order_and_reports_partial(tmp_path):
    repo, cs, b = setup(tmp_path)
    ms = [shipping_mutant(cs, "    return 5"), shipping_mutant(cs, "    return 0 if total > 40 else 5")]
    results, partial = asyncio.run(execute_all(ms, repo, b, Config(), tmp_path / "work", time.monotonic() + 120))
    assert [r.mutant_id for r in results] == [m.id for m in ms] and not partial
    assert [r.status for r in results] == [S.KILLED, S.SURVIVED]
    late, partial = asyncio.run(execute_all(ms, repo, b, Config(), tmp_path / "work", time.monotonic() - 1))
    assert late == [] and partial
```

- [ ] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_execute.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'saboteur.execute'`.

- [ ] **Step 3: Implement**

`src/saboteur/execute.py`:
```python
"""Run each planted bug against its killer tests and classify the outcome."""
from __future__ import annotations

import asyncio
import time
from pathlib import Path
from typing import Callable

from saboteur.config import Config
from saboteur.models import Baseline, Mutant, MutantResult, MutantStatus, RunReport
from saboteur.paths import norm
from saboteur.runner import run_pytest

INVALID_EXC = {"SyntaxError", "IndentationError", "TabError", "NameError", "ImportError",
               "ModuleNotFoundError", "CollectError"}


def classify(report: RunReport, overlay_key: str) -> tuple[MutantStatus, str | None, str | None, str]:
    if report.timed_out:
        return MutantStatus.TIMEOUT, None, None, "the tests did not finish"
    if report.report_missing:
        return MutantStatus.ERROR, None, None, report.output_tail[-300:]
    if overlay_key in report.preloaded or overlay_key not in report.overlay_loaded:
        return MutantStatus.NOT_EXERCISED, None, None, "the planted bug was never loaded"
    if report.collect_errors:
        return MutantStatus.INVALID, None, "CollectError", "the tests could not be collected with this bug"
    failed = [r for r in report.records if r.outcome == "failed"]
    for r in failed:
        if r.exc_type in INVALID_EXC:
            return MutantStatus.INVALID, None, r.exc_type, f"{r.nodeid} raised {r.exc_type}"
    for r in failed:
        if r.phase == "call" or (r.phase == "setup" and r.exc_type == "AssertionError"):
            return MutantStatus.KILLED, r.nodeid, r.exc_type, ""
    if failed:
        return MutantStatus.INVALID, None, failed[0].exc_type, "a fixture failed with this bug"
    if report.exit_code == 5 or not report.records:
        return MutantStatus.ERROR, None, None, "no tests ran"
    return MutantStatus.SURVIVED, None, None, ""


async def run_mutant(m: Mutant, repo: Path, baseline: Baseline, cfg: Config, workdir: Path,
                     targets: list[str] | None = None) -> MutantResult:
    targets = baseline.killers.get(m.function_key, []) if targets is None else targets
    if not targets:
        return MutantResult(mutant_id=m.id, status=MutantStatus.NOT_EXERCISED, detail="no test runs this code")
    path = repo / m.path
    report = await run_pytest(
        baseline.python, cwd=repo, rootdir=repo, targets=targets, workdir=workdir,
        overlay={str(path): m.mutated_source}, extra_args=cfg.saboteur.pytest_args,
        timeout_s=max(10.0, 3 * baseline.test_wall_s), stop_first=True,
    )
    status, killed_by, exc, detail = classify(report, norm(path))
    return MutantResult(mutant_id=m.id, status=status, killed_by=killed_by, exc_type=exc,
                        wall_s=round(report.wall_s, 3), detail=detail)


async def execute_all(
    mutants: list[Mutant], repo: Path, baseline: Baseline, cfg: Config, workdir: Path, deadline: float,
    on_start: Callable[[Mutant], None] | None = None,
    on_finish: Callable[[Mutant, MutantResult], None] | None = None,
) -> tuple[list[MutantResult], bool]:
    sem = asyncio.Semaphore(cfg.execute.resolved_workers())

    async def one(m: Mutant) -> MutantResult | None:
        async with sem:
            if time.monotonic() >= deadline:
                return None
            if on_start:
                on_start(m)
            try:
                r = await run_mutant(m, repo, baseline, cfg, workdir)
            except Exception as e:  # noqa: BLE001 - one broken run must not sink the others
                r = MutantResult(mutant_id=m.id, status=MutantStatus.ERROR, detail=f"{type(e).__name__}: {e}")
            if on_finish:
                on_finish(m, r)
            return r

    if not mutants:
        return [], False
    tasks = [asyncio.create_task(one(m)) for m in mutants]
    done, pending = await asyncio.wait(tasks, timeout=max(0.0, deadline - time.monotonic()))
    for t in pending:
        t.cancel()
    await asyncio.gather(*pending, return_exceptions=True)
    results = [t.result() for t in tasks if t in done and t.result() is not None]
    return results, len(results) < len(mutants)
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_execute.py -v`
Expected: PASS (4 passed). The timeout test takes about 10 s.

- [ ] **Step 5: Run the whole suite, commit and push**

Run: `uv run pytest -q`
Expected: every test from Tasks 1–14 passes.

```bash
git add src/saboteur/execute.py tests/helpers.py tests/test_execute.py
git commit -m "feat: execute planted bugs with phase-aware classification and deadlines

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git push
```

- [ ] **Step 6: Day-2 pivot check** (about 20 minutes; this decides the shape of Day 3)

With the key in the environment, run this throwaway script with `uv run python %TEMP%\pivot_check.py`. Keep it outside the repository. It builds its own scratch git repository, so it needs nothing from Task 21:
```python
import asyncio
import collections
import subprocess
import tempfile
from pathlib import Path

from saboteur.config import Config
from saboteur.gitsnap import snapshot_tree
from saboteur.llm import Budget, LLMClient
from saboteur.models import ChangeKind, TaskIntent
from saboteur.mutate.llm_mutants import generate_llm_mutants
from saboteur.mutate.validate import validate_mutant
from saboteur.scope import compute_changeset

BASE = "def shipping(total):\n    return 0 if total >= 50 else 5\n"
EDIT = (
    "def shipping(total, member=False):\n"
    "    if member and total >= 500:\n"
    "        return 0\n"
    "    return 0 if total >= 50 else 5\n"
    "\n"
    "\n"
    "def loyalty_discount(total, member):\n"
    "    if member and total >= 100:\n"
    "        return round(total * 0.95, 2)\n"
    "    return total\n"
)
TESTS = "from shop.pricing import shipping\n\n\ndef test_shipping():\n    assert shipping(80) == 0\n"

repo = Path(tempfile.mkdtemp(prefix="saboteur-pivot-"))
(repo / "shop").mkdir()
(repo / "shop" / "__init__.py").write_text("", encoding="utf-8")
(repo / "shop" / "pricing.py").write_text(BASE, encoding="utf-8", newline="\n")
(repo / "test_pricing.py").write_text(TESTS, encoding="utf-8", newline="\n")
subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
base = snapshot_tree(repo)
(repo / "shop" / "pricing.py").write_text(EDIT, encoding="utf-8", newline="\n")

cfg = Config()
cs = compute_changeset(repo, base, cfg)
intent = TaskIntent(requirements_text="Members get 5% off orders of 100 or more, and free shipping over 500.",
                    change_kind=ChangeKind.FEATURE)
llm = LLMClient(cfg.llm, None, Budget(10, 0.0))
ms, degraded = asyncio.run(generate_llm_mutants(cs, intent, TESTS, llm, cfg))
seen: set[str] = set()
reasons = collections.Counter(
    validate_mutant(m, cs.file(m.path).new_content, cs.file(m.path).changed_lines, seen) or "valid" for m in ms)
print(len(ms), dict(reasons), "degraded" if degraded else "")
```
Record the counts in `NEXUS_DEVELOPMENT_LOG.md`. If fewer than about a third of the LLM bugs are `valid` after two prompt tweaks, take the pivot in `MVP_SCOPE.md`: set the default of `MutateSection.llm_bugs` to `False` (Task 2's config). Task 19 then plants operator bugs only and keeps the LLM for proofs.
