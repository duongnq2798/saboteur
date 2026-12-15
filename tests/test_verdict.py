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
