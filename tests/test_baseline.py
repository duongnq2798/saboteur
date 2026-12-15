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


def test_test_that_passes_without_a_module_constant_change_is_inert(tmp_path):
    base = "FREE_FROM = 50\n\n\n" + PRICING.replace(">= 50", ">= FREE_FROM")
    repo = make_shop_repo(tmp_path, {"src/shop/pricing.py": base})
    cs = changeset_after(repo, {
        "src/shop/pricing.py": base.replace("FREE_FROM = 50", "FREE_FROM = 40"),
        "tests/test_more.py": "from shop import shipping\n\n\ndef test_free_at_80():\n    assert shipping(80) == 0\n",
    })
    b = asyncio.run(run_baseline(repo, cs, Config(), project_python(), tmp_path / "work"))
    assert [(i.nodeid, i.status) for i in b.inert] == [("tests/test_more.py::test_free_at_80", InertStatus.INERT)]


def test_timed_out_second_run_skips_instead_of_inventing_flaky_tests(tmp_path, monkeypatch):
    from saboteur import baseline as bl
    from saboteur.models import RunReport, TestRecord

    repo = make_shop_repo(tmp_path)
    cs = changeset_after(repo, {"src/shop/pricing.py": SHIP_40})
    calls = []

    async def fake(python, **kw):
        calls.append(kw)
        if len(calls) == 1:
            return RunReport(records=[TestRecord(nodeid="tests/test_pricing.py::test_a", phase="call",
                                                 outcome="passed")], wall_s=2.0)
        return RunReport(timed_out=True)

    monkeypatch.setattr(bl, "run_pytest", fake)
    b = asyncio.run(run_baseline(repo, cs, Config(), project_python(), tmp_path / "work"))
    assert b.skipped_reason and "second baseline run" in b.skipped_reason
    assert b.flaky == []
    assert calls[1]["timeout_s"] == 10.0  # max(10, 3 * 2.0), not the full budget


def test_deadline_caps_the_runs(tmp_path, monkeypatch):
    import time

    from saboteur import baseline as bl
    from saboteur.models import RunReport

    repo = make_shop_repo(tmp_path)
    cs = changeset_after(repo, {"src/shop/pricing.py": SHIP_40})
    seen = []

    async def fake(python, **kw):
        seen.append(kw["timeout_s"])
        return RunReport(timed_out=True)

    monkeypatch.setattr(bl, "run_pytest", fake)
    b = asyncio.run(run_baseline(repo, cs, Config(), project_python(), tmp_path / "work",
                                 deadline=time.monotonic() + 5))
    assert b.skipped_reason and seen[0] <= 5
