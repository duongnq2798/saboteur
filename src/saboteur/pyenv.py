"""Find the interpreter that runs the project's tests (never Saboteur's own)."""
from __future__ import annotations

import shutil
import subprocess
import time
from pathlib import Path


def candidate_pythons(repo: Path, configured: str) -> list[list[str]]:
    if configured and configured != "auto":
        return [[configured]]
    out: list[list[str]] = []
    for rel in (".venv/Scripts/python.exe", ".venv/bin/python", "venv/Scripts/python.exe", "venv/bin/python"):
        p = repo / rel
        if p.exists():
            out.append([str(p)])
    if shutil.which("uv") and (repo / "uv.lock").exists():
        out.append(["uv", "run", "--no-sync", "--frozen", "python"])
    if shutil.which("poetry") and (repo / "poetry.lock").exists():
        out.append(["poetry", "run", "python"])
    for name in ("python", "python3"):
        found = shutil.which(name)
        if found:
            out.append([found])
    return out


def _resolve(cmd: list[str], repo: Path, timeout: float = 90) -> list[str] | None:
    """[absolute interpreter] if `cmd` can import pytest, else None."""
    try:
        r = subprocess.run(
            [*cmd, "-c", "import pytest, sys; print(sys.executable)"],
            cwd=repo, capture_output=True, text=True, encoding="utf-8", timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    lines = r.stdout.strip().splitlines()
    exe = lines[-1].strip() if lines else ""
    return [exe] if exe and Path(exe).exists() else list(cmd)


def find_project_python(repo: Path, configured: str, *, deadline_s: float = 60.0) -> list[str] | None:
    end = time.monotonic() + deadline_s
    for cmd in candidate_pythons(repo, configured):
        remaining = end - time.monotonic()
        if remaining <= 0:
            return None
        found = _resolve(cmd, repo, timeout=min(90.0, remaining))
        if found:
            return found
    return None
