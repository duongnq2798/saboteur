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

import importlib.abc
import importlib.util
import json
import linecache
import os
import sys
import threading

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

class _OverlayLoader(importlib.abc.Loader):
    """Executes overlay source compiled with the real file name; never writes bytecode."""

    def __init__(self, fullname, origin, source):
        self.fullname = fullname
        self.origin = origin
        self.source = source

    def create_module(self, spec):
        return None

    def get_source(self, fullname):
        return self.source

    def get_code(self, fullname):
        return compile(self.source, self.origin, "exec", dont_inherit=True)

    def exec_module(self, module):
        lines = self.source.splitlines(True)
        linecache.cache[self.origin] = (len(self.source), None, lines, self.origin)
        module.__saboteur_overlay__ = True
        _LOADED.add(_norm(self.origin))
        exec(self.get_code(module.__name__), module.__dict__)


class _OverlayFinder(importlib.abc.MetaPathFinder):
    """Asks the other finders first, then swaps only the loader of overlaid files."""

    def find_spec(self, fullname, path=None, target=None):
        spec = None
        for finder in sys.meta_path:
            if finder is self or not hasattr(finder, "find_spec"):
                continue
            spec = finder.find_spec(fullname, path, target)
            if spec is not None:
                break
        if spec is None:
            return self._base_only(fullname, path)
        origin = spec.origin
        if origin and spec.has_location and _norm(origin) in _OVERLAY:
            spec.loader = _OverlayLoader(fullname, origin, _OVERLAY[_norm(origin)])
            spec.cached = None
        return spec

    def _base_only(self, fullname, path):
        """Specs for overlaid files that exist only at base (deleted on disk)."""
        name = fullname.rpartition(".")[2]
        for d in (path if path is not None else sys.path):
            if not isinstance(d, str):
                continue
            d = d or os.getcwd()
            for cand, is_pkg in ((os.path.join(d, name, "__init__.py"), True), (os.path.join(d, name + ".py"), False)):
                key = _norm(cand)
                if key in _OVERLAY and not os.path.exists(cand):
                    loader = _OverlayLoader(fullname, cand, _OVERLAY[key])
                    spec = importlib.util.spec_from_loader(fullname, loader, origin=cand, is_package=is_pkg)
                    spec.has_location = True
                    if is_pkg:
                        spec.submodule_search_locations = [os.path.dirname(cand)]
                    return spec
        return None


if _OVERLAY:
    for _m in list(sys.modules.values()):
        _f = getattr(_m, "__file__", None)
        if _f and _norm(_f) in _OVERLAY:
            _PRELOADED.add(_norm(_f))
    sys.meta_path.insert(0, _OverlayFinder())

_TRACE_FILES = {_norm(p) for p in os.environ.get("SABOTEUR_TRACE", "").split(os.pathsep) if p}
_CURRENT = [None]  # nodeid of the running test; None during import and collection
_STATE = {}


def _hit(path, line):
    nodeid = _CURRENT[0]
    if nodeid is None:
        _IMPORT_LINES.setdefault(path, set()).add(line)
    else:
        _COVERAGE.setdefault(nodeid, {}).setdefault(path, set()).add(line)


def _start_tracing():
    if not _TRACE_FILES:
        return
    mon = getattr(sys, "monitoring", None)
    if mon is not None and os.environ.get("SABOTEUR_TRACE_MODE", "auto") == "auto":
        for tool in (3, 4):  # never COVERAGE_ID (1) or the debugger/profiler ids
            if mon.get_tool(tool) is None:
                mon.use_tool_id(tool, "saboteur")
                _STATE["tool"] = tool
                break
    if "tool" in _STATE:
        mon = sys.monitoring
        disable = mon.DISABLE

        def on_line(code, line):
            p = _norm(code.co_filename)
            if p in _TRACE_FILES:
                _hit(p, line)
            return disable  # one event per line until restart_events() at the next test

        mon.register_callback(_STATE["tool"], mon.events.LINE, on_line)
        mon.set_events(_STATE["tool"], mon.events.LINE)
        return

    def tracer(frame, event, arg):
        p = _norm(frame.f_code.co_filename)
        if p not in _TRACE_FILES:
            return None
        if event == "line":
            _hit(p, frame.f_lineno)
        return tracer

    sys.settrace(tracer)
    threading.settrace(tracer)
    _STATE["settrace"] = True


def _stop_tracing():
    tool = _STATE.pop("tool", None)
    if tool is not None:
        mon = sys.monitoring
        mon.set_events(tool, 0)
        mon.register_callback(tool, mon.events.LINE, None)
        mon.free_tool_id(tool)
    if _STATE.pop("settrace", False):
        sys.settrace(None)
        threading.settrace(None)


_start_tracing()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item, nextitem):
    _CURRENT[0] = item.nodeid
    if "tool" in _STATE:
        sys.monitoring.restart_events()
    yield
    _CURRENT[0] = None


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
    _stop_tracing()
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
