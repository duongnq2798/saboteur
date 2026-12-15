"""Saboteur's pytest plugin. Zero dependencies beyond pytest; Python 3.9+.

Loaded with `-p saboteur_plugin` (its directory is prepended to PYTHONPATH).
Environment:
  SABOTEUR_REPORT        path of the JSON report written at session end
  SABOTEUR_OVERLAY       path of a JSON file {absolute path: source} (Task 6)
  SABOTEUR_IMPORT_ROOTS  directories (os.pathsep) put first on sys.path
  SABOTEUR_TRACE         files (os.pathsep) whose executed lines are recorded (Task 7)
  SABOTEUR_TRACE_MODE    "auto" (sys.monitoring when available) or "settrace" (Task 7)
"""
from __future__ import annotations

import json
import os
import sys

import pytest

_NORM_CACHE = {}


def _norm(path):
    r = _NORM_CACHE.get(path)
    if r is None:
        r = os.path.normcase(os.path.realpath(path))
        _NORM_CACHE[path] = r
    return r


def _load_json(env_name):
    p = os.environ.get(env_name)
    if not p:
        return None
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


_OVERLAY = {_norm(k): v for k, v in (_load_json("SABOTEUR_OVERLAY") or {}).items()}
_LOADED = set()
_PRELOADED = set()
_RECORDS = []
_COLLECT_ERRORS = []
_COVERAGE = {}
_IMPORT_LINES = {}

for _root in reversed([r for r in os.environ.get("SABOTEUR_IMPORT_ROOTS", "").split(os.pathsep) if r]):
    if _root in sys.path:
        sys.path.remove(_root)
    sys.path.insert(0, _root)

# --- overlay (Task 6) ---

# --- tracer (Task 7) ---


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if call.excinfo is not None:
        report.saboteur_exc = call.excinfo.typename
        lines = call.excinfo.exconly().strip().splitlines()
        report.saboteur_msg = lines[0][:300] if lines else None


def pytest_runtest_logreport(report):
    _RECORDS.append({
        "nodeid": report.nodeid,
        "phase": report.when,
        "outcome": report.outcome,
        "exc_type": getattr(report, "saboteur_exc", None),
        "message": getattr(report, "saboteur_msg", None),
        "duration": round(getattr(report, "duration", 0.0) or 0.0, 4),
    })


def pytest_collectreport(report):
    if report.failed:
        _COLLECT_ERRORS.append(report.nodeid)


def pytest_sessionfinish(session, exitstatus):
    path = os.environ.get("SABOTEUR_REPORT")
    if not path:
        return
    data = {
        "records": _RECORDS,
        "collect_errors": _COLLECT_ERRORS,
        "overlay_loaded": sorted(_LOADED),
        "preloaded": sorted(_PRELOADED),
        "coverage": {n: {p: sorted(ls) for p, ls in files.items()} for n, files in _COVERAGE.items()},
        "import_lines": {p: sorted(ls) for p, ls in _IMPORT_LINES.items()},
    }
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    os.replace(tmp, path)
