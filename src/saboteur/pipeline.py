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
    base = await run_baseline(repo, cs, cfg, python, work, deadline=t0 + budget_s * 0.5)  # D1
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
            cs, intent, related_tests_text(repo, base, cfg.llm.tests_context_chars), llm, cfg,
            deadline=t0 + budget_s * 0.55)  # D1
        mutants = llm_mutants + mutants  # LLM bugs win de-duplication: they carry the requirement
        degraded = degraded or gen_degraded

    uncovered: dict[str, set[int]] = {}  # D2
    for u in base.uncovered:
        uncovered.setdefault(u.path, set()).update(u.lines)

    seen: set[str] = set()
    valid = []
    rejected: Counter[str] = Counter()
    for m in mutants:
        f = cs.file(m.path)
        reason = validate_mutant(m, f.new_content or "", f.changed_lines, seen) if f else "file not in the change"
        if reason is None and not base.killers.get(m.function_key):
            reason = "no test runs this code"
        if reason is None and set(range(m.start_line, m.end_line + 1)) <= uncovered.get(m.path, set()):
            reason = "on a line no test runs"  # D2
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
