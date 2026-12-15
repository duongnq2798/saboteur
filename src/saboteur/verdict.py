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
