import asyncio
import time

from helpers import SHOP_FILES, make_repo, make_shop_repo, project_python, wait_dead, write

from saboteur.runner import run_pytest


def run(repo, tmp_path, targets, **kw):
    return asyncio.run(
        run_pytest(project_python(), cwd=repo, rootdir=repo, targets=targets, workdir=tmp_path / "work", **kw)
    )


def test_reports_each_test(tmp_path):
    repo = make_shop_repo(tmp_path)
    rep = run(repo, tmp_path, ["tests/test_pricing.py"])
    assert rep.exit_code == 0 and not rep.report_missing and not rep.timed_out
    assert rep.outcomes() == {
        "tests/test_pricing.py::test_discount_big_order": "passed",
        "tests/test_pricing.py::test_discount_small_order": "passed",
        "tests/test_pricing.py::test_shipping_free_over_50": "passed",
    }
    assert not list((tmp_path / "work").glob("*.json")), "temporary files are cleaned up"


def test_failure_carries_exception_type(tmp_path):
    repo = make_shop_repo(tmp_path, {"tests/test_fail.py": (
        "def test_bad():\n    assert 1 == 2\n\n\ndef test_err():\n    raise KeyError('k')\n"
    )})
    rep = run(repo, tmp_path, ["tests/test_fail.py"])
    assert rep.status_of("tests/test_fail.py::test_bad") == ("failed", "AssertionError")
    assert rep.status_of("tests/test_fail.py::test_err") == ("failed", "KeyError")
    bad = next(r for r in rep.records if r.nodeid.endswith("test_bad") and r.phase == "call")
    assert bad.message.startswith("AssertionError: assert 1 == 2")  # shown on the proof card


def test_collect_error_does_not_stop_other_files(tmp_path):
    repo = make_shop_repo(tmp_path, {"tests/test_broken.py": "def test_x(:\n"})
    rep = run(repo, tmp_path, ["tests/test_broken.py", "tests/test_pricing.py"])
    assert rep.collect_errors == ["tests/test_broken.py"]
    assert rep.status_of("tests/test_broken.py::test_x") == ("error", "CollectError")
    assert rep.status_of("tests/test_pricing.py::test_discount_big_order")[0] == "passed"


def test_user_addopts_and_env_addopts_are_neutralised(tmp_path, monkeypatch):
    files = dict(SHOP_FILES)
    files["pyproject.toml"] += 'addopts = "--no-such-option"\n'
    repo = make_repo(tmp_path, files)
    monkeypatch.setenv("PYTEST_ADDOPTS", "--also-not-an-option")
    rep = run(repo, tmp_path, ["tests/test_pricing.py"])
    assert rep.exit_code == 0, rep.output_tail


def test_timeout_kills_the_whole_tree(tmp_path):  # Review Focus 5
    pidfile = tmp_path / "child.pid"
    repo = make_shop_repo(tmp_path)
    write(repo, {"tests/test_hang.py": (
        "import subprocess, sys, time\n\n\n"
        "def test_hang():\n"
        "    child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'])\n"
        f"    open({str(pidfile)!r}, 'w').write(str(child.pid))\n"
        "    time.sleep(120)\n"
    )})
    t0 = time.monotonic()
    rep = run(repo, tmp_path, ["tests/test_hang.py"], timeout_s=15)
    assert rep.timed_out
    assert time.monotonic() - t0 < 45
    assert wait_dead(int(pidfile.read_text()), 10)
