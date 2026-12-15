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
