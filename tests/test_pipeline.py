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


def test_phase_deadlines_are_wired(tmp_path, monkeypatch):  # D1
    import saboteur.pipeline as pl

    seen = {}
    real_baseline, real_gen = pl.run_baseline, pl.generate_llm_mutants

    async def spy_baseline(*a, **kw):
        seen["baseline"] = kw.get("deadline")
        return await real_baseline(*a, **kw)

    async def spy_gen(*a, **kw):
        seen["generate"] = kw.get("deadline")
        return await real_gen(*a, **kw)

    monkeypatch.setattr(pl, "run_baseline", spy_baseline)
    monkeypatch.setattr(pl, "generate_llm_mutants", spy_gen)
    check(tmp_path, {"src/shop/pricing.py": SHIP_40})
    assert isinstance(seen["baseline"], float) and isinstance(seen["generate"], float)
    assert seen["baseline"] < seen["generate"]


def test_mutants_on_lines_no_test_runs_are_rejected(tmp_path):  # D2
    src = PRICING.replace(
        "    return 0 if total >= 50 else 5\n",
        "    if total >= 40:\n        return 0\n    if total < 0:\n        return 5\n    return 5\n")
    repo, events, v = check(tmp_path, {"src/shop/pricing.py": src}, use_llm=False)
    done = [e for e in read_events(events.path) if e["type"] == "mutate.done"][0]
    assert "on a line no test runs" in json.dumps(done)
