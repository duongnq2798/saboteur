"""Baseline: what the current tests already say about the change, before any planted bug."""
from __future__ import annotations

import ast
import time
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


def _touches_changed(cov: dict[str, list[int]], owners: dict[str, tuple[ChangedFile, dict[int, set[int]]]],
                     import_lines: dict[str, list[int]] | None = None) -> bool:
    """Import-time lines (module constants, defs) run for every test that imports the module (spec 5.3.4),
    so a changed import-time line counts for every related test, not only per-test coverage."""
    for p, (f, own) in owners.items():
        hits = set(cov.get(p, ())) | set((import_lines or {}).get(p, ()))
        if any(_covered(ln, own, hits) for ln in f.changed_lines if ln in own):
            return True
    return False


def _inert_candidates(cs: ChangeSet, passing: list[str], coverage: dict, owners: dict,
                      import_lines: dict[str, list[int]] | None = None) -> list[str]:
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
            if _touches_changed(coverage.get(n, {}), owners, import_lines):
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


async def run_baseline(repo: Path, cs: ChangeSet, cfg: Config, python: list[str], workdir: Path,
                       deadline: float | None = None) -> Baseline:
    tests = related_test_files(repo, cs, cfg)
    b = Baseline(python=python, import_roots=[str(r) for r in import_roots(repo)], related_test_files=tests)
    sources = cs.source_files()
    owners = {norm(repo / f.path): (f, line_owners(f.new_content or "")) for f in sources}
    if not tests:
        b.uncovered = _uncovered(owners, {})
        b.killers = {fn.key: [] for fn in cs.functions}
        return b

    budget = float(cfg.saboteur.time_budget_s)

    def timeout_for(cap: float = budget) -> float:
        left = float("inf") if deadline is None else deadline - time.monotonic()
        return max(1.0, min(cap, left))

    common = dict(cwd=repo, rootdir=repo, workdir=workdir, extra_args=cfg.saboteur.pytest_args)
    a = await run_pytest(python, targets=tests, trace=[str(repo / f.path) for f in sources], hashseed="0",
                         timeout_s=timeout_for(), **common)
    if a.timed_out or a.report_missing:
        b.skipped_reason = ("the related tests did not finish in time" if a.timed_out
                            else "pytest could not start: " + _last_line(a.output_tail))
        return b
    rb = await run_pytest(python, targets=tests, hashseed="1",
                          timeout_s=timeout_for(max(10.0, 3 * a.wall_s)), **common)
    if rb.timed_out or rb.report_missing:  # a partial run B would make every missing test look flaky
        b.skipped_reason = "the second baseline run did not finish"
        return b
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
        at_base = await run_pytest(python, targets=check, overlay=base_overlay(repo, cs),
                                   timeout_s=timeout_for(), **common)
        if at_base.timed_out or at_base.report_missing:
            b.skipped_reason = "the check for failures that already existed did not finish"
            return b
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

    candidates = _inert_candidates(cs, b.passing, a.coverage, owners, a.import_lines)
    if candidates:
        at_base = await run_pytest(python, targets=candidates, overlay=base_overlay(repo, cs),
                                   timeout_s=timeout_for(), **common)
        if at_base.timed_out or at_base.report_missing:
            b.skipped_reason = "the check for tests that pass without the change did not finish"
            return b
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
