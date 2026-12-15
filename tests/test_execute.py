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
