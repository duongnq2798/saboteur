import asyncio

from helpers import PRICING, make_shop_repo, project_python

from saboteur.paths import norm
from saboteur.runner import run_pytest

ALWAYS_FIVE = PRICING.replace("return 0 if total >= 50 else 5", "return 5")


def run(repo, tmp_path, targets, **kw):
    return asyncio.run(
        run_pytest(project_python(), cwd=repo, rootdir=repo, targets=targets, workdir=tmp_path / "work", **kw)
    )


def test_overlay_serves_mutated_source_without_touching_disk(tmp_path):
    repo = make_shop_repo(tmp_path)
    target = repo / "src" / "shop" / "pricing.py"
    before = target.read_bytes()
    rep = run(repo, tmp_path, ["tests/test_pricing.py"], overlay={str(target): ALWAYS_FIVE})
    assert rep.status_of("tests/test_pricing.py::test_shipping_free_over_50") == ("failed", "AssertionError")
    assert rep.status_of("tests/test_pricing.py::test_discount_big_order")[0] == "passed"
    assert norm(target) in rep.overlay_loaded
    assert rep.preloaded == []
    assert target.read_bytes() == before
    assert not list(repo.rglob("__pycache__"))


def test_overlay_applies_when_conftest_imports_early(tmp_path):
    repo = make_shop_repo(tmp_path, {"tests/conftest.py": "import shop  # noqa: F401\n"})
    target = repo / "src" / "shop" / "pricing.py"
    rep = run(repo, tmp_path, ["tests/test_pricing.py"], overlay={str(target): ALWAYS_FIVE})
    assert rep.status_of("tests/test_pricing.py::test_shipping_free_over_50")[0] == "failed"
    assert norm(target) in rep.overlay_loaded


def test_overlay_serves_a_path_missing_on_disk(tmp_path):
    repo = make_shop_repo(tmp_path, {"tests/test_legacy.py": (
        "from shop.legacy import old\n\n\ndef test_old():\n    assert old() == 'old'\n"
    )})
    legacy = repo / "src" / "shop" / "legacy.py"
    rep = run(repo, tmp_path, ["tests/test_legacy.py"], overlay={str(legacy): "def old():\n    return 'old'\n"})
    assert rep.status_of("tests/test_legacy.py::test_old")[0] == "passed", rep.output_tail
    assert norm(legacy) in rep.overlay_loaded


def test_overlay_can_make_a_module_absent(tmp_path):
    repo = make_shop_repo(tmp_path)
    target = repo / "src" / "shop" / "pricing.py"
    rep = run(repo, tmp_path, ["tests/test_pricing.py"],
              overlay={str(target): 'raise ImportError("absent at base")\n'})
    assert rep.collect_errors == ["tests/test_pricing.py"]


import pytest


@pytest.mark.parametrize("mode", ["auto", "settrace"])
def test_tracer_records_lines_per_test_and_at_import(tmp_path, mode):
    repo = make_shop_repo(tmp_path)
    target = repo / "src" / "shop" / "pricing.py"
    rep = run(repo, tmp_path, ["tests/test_pricing.py"], trace=[str(target)], trace_mode=mode)
    key = norm(target)
    ship = set(rep.coverage["tests/test_pricing.py::test_shipping_free_over_50"][key])
    big = set(rep.coverage["tests/test_pricing.py::test_discount_big_order"][key])
    small = set(rep.coverage["tests/test_pricing.py::test_discount_small_order"][key])
    assert 8 in ship and 2 not in ship
    assert {2, 3} <= big and 8 not in big
    assert {2, 4} <= small and 3 not in small
    assert {1, 7} <= set(rep.import_lines[key])
