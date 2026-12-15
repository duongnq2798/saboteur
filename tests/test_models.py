from saboteur.models import ChangedFunction, RunReport, TestRecord, mutant_id


def rec(nodeid, phase, outcome, exc=None):
    return TestRecord(nodeid=nodeid, phase=phase, outcome=outcome, exc_type=exc)


def test_outcomes_worst_phase_wins():
    r = RunReport(
        records=[
            rec("a", "setup", "passed"), rec("a", "call", "passed"), rec("a", "teardown", "failed", "RuntimeError"),
            rec("b", "setup", "passed"), rec("b", "call", "failed", "AssertionError"), rec("b", "teardown", "passed"),
            rec("c", "setup", "skipped"),
        ]
    )
    assert r.outcomes() == {"a": "error", "b": "failed", "c": "skipped"}


def test_status_of_reports_exception_and_collect_errors():
    r = RunReport(records=[rec("t.py::b", "call", "failed", "AssertionError")], collect_errors=["u.py"])
    assert r.status_of("t.py::b") == ("failed", "AssertionError")
    assert r.status_of("u.py::x") == ("error", "CollectError")
    assert r.status_of("v.py::y") == ("missing", None)


def test_mutant_id_is_stable_and_short():
    a = mutant_id("src/a.py", 3, "x < 1", "x <= 1")
    assert a == mutant_id("src/a.py", 3, "x < 1", "x <= 1")
    assert a != mutant_id("src/a.py", 3, "x < 1", "x > 1")
    assert a.startswith("m-") and len(a) == 10


def test_changed_function_key():
    f = ChangedFunction(path="src/a.py", qualname="Cart.total", start=3, end=9, changed_lines=[4])
    assert f.key == "src/a.py::Cart.total"


def test_outcomes_ignores_rerun_records():
    r = RunReport(records=[rec("a", "call", "rerun"), rec("a", "call", "passed"), rec("b", "call", "rerun")])
    assert r.outcomes() == {"a": "passed"}
    assert r.status_of("b") == ("missing", None)


def test_status_of_directory_level_collect_error():
    r = RunReport(collect_errors=["tests"])
    assert r.status_of("tests/test_x.py::t") == ("error", "CollectError")
    assert r.status_of("tests_other/test_x.py::t") == ("missing", None)
