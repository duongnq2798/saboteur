"""Run pytest in a child process with the Saboteur plugin and read its JSON report."""
from __future__ import annotations

import asyncio
import json
import os
import signal
import subprocess
import time
import uuid
from pathlib import Path

from saboteur.models import RunReport, TestRecord

PLUGIN_DIR = Path(__file__).parent / "_plugin"
ISOLATION_ARGS = [
    "-p", "no:cacheprovider",
    "-p", "no:randomly",
    "-o", "addopts=",
    "-p", "saboteur_plugin",
    "--continue-on-collection-errors",
]
_DROP_ENV = (
    "PYTEST_ADDOPTS", "PYTEST_PLUGINS", "SABOTEUR_OVERLAY", "SABOTEUR_TRACE",
    "SABOTEUR_REPORT", "SABOTEUR_IMPORT_ROOTS", "SABOTEUR_TRACE_MODE",
)
_MAX_CMDLINE = 24000  # Windows limits a command line to 32767 characters


def _fit_targets(targets: list[str]) -> list[str]:
    if sum(len(t) + 1 for t in targets) <= _MAX_CMDLINE:
        return targets
    return sorted({t.split("::")[0] for t in targets})  # fall back to whole files


async def _kill_tree(proc: asyncio.subprocess.Process) -> None:
    if proc.returncode is not None:
        return
    try:
        if os.name == "nt":
            killer = await asyncio.create_subprocess_exec(
                "taskkill", "/T", "/F", "/PID", str(proc.pid),
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            await killer.wait()
        else:
            os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, OSError):
        pass
    try:
        await asyncio.wait_for(proc.wait(), 10)
    except asyncio.TimeoutError:
        pass


def _read_report(path: Path) -> RunReport:
    if not path.exists():
        return RunReport(report_missing=True)
    data = json.loads(path.read_text(encoding="utf-8"))
    return RunReport(
        records=[TestRecord(**r) for r in data.get("records", [])],
        collect_errors=data.get("collect_errors", []),
        overlay_loaded=data.get("overlay_loaded", []),
        preloaded=data.get("preloaded", []),
        coverage=data.get("coverage", {}),
        import_lines=data.get("import_lines", {}),
    )


async def run_pytest(
    python: list[str],
    *,
    cwd: Path,
    rootdir: Path,
    targets: list[str],
    workdir: Path,
    overlay: dict[str, str] | None = None,
    trace: list[str] | None = None,
    import_roots: list[str] | None = None,
    extra_args: list[str] | None = None,
    timeout_s: float = 120.0,
    hashseed: str = "0",
    stop_first: bool = False,
    ini_file: Path | None = None,
    trace_mode: str = "auto",
) -> RunReport:
    workdir.mkdir(parents=True, exist_ok=True)
    tag = uuid.uuid4().hex[:10]
    report_path = workdir / f"report-{tag}.json"
    overlay_path = workdir / f"overlay-{tag}.json"
    env = {k: v for k, v in os.environ.items() if k not in _DROP_ENV}
    env.update(
        PYTHONHASHSEED=hashseed, PYTHONIOENCODING="utf-8", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1",
        SABOTEUR_REPORT=str(report_path), SABOTEUR_TRACE_MODE=trace_mode,
    )
    env["PYTHONPATH"] = os.pathsep.join([str(PLUGIN_DIR)] + ([env["PYTHONPATH"]] if env.get("PYTHONPATH") else []))
    if overlay:
        overlay_path.write_text(json.dumps(overlay), encoding="utf-8")
        env["SABOTEUR_OVERLAY"] = str(overlay_path)
    if trace:
        env["SABOTEUR_TRACE"] = os.pathsep.join(trace)
    if import_roots:
        env["SABOTEUR_IMPORT_ROOTS"] = os.pathsep.join(import_roots)

    args = [*python, "-m", "pytest", *ISOLATION_ARGS, f"--rootdir={rootdir}", "-q", "--color=no"]
    if ini_file is not None:
        args += ["-c", str(ini_file)]
    if stop_first:
        args.append("-x")
    args += list(extra_args or [])
    args += _fit_targets(targets)

    kwargs: dict = {}
    if os.name == "nt":
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True

    t0 = time.perf_counter()
    proc = await asyncio.create_subprocess_exec(
        *args, cwd=str(cwd), env=env,
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **kwargs,
    )
    timed_out = False
    out = b""
    try:
        out, _ = await asyncio.wait_for(proc.communicate(), timeout_s)
    except asyncio.TimeoutError:
        timed_out = True
        await _kill_tree(proc)
    except asyncio.CancelledError:
        await _kill_tree(proc)
        raise
    wall = time.perf_counter() - t0

    report = RunReport(report_missing=True) if timed_out else _read_report(report_path)
    report.exit_code = proc.returncode
    report.timed_out = timed_out
    report.wall_s = wall
    report.output_tail = out.decode("utf-8", "replace")[-4000:]
    for p in (report_path, overlay_path, Path(str(report_path) + ".tmp")):
        p.unlink(missing_ok=True)
    return report
