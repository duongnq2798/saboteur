from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

GIT_ID = [
    "-c", "user.email=test@example.invalid",
    "-c", "user.name=Saboteur Test",
    "-c", "core.autocrlf=false",
    "-c", "commit.gpgsign=false",
]


def git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", *GIT_ID, *args], cwd=repo, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr}")
    return r.stdout


def write(repo: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)


def make_repo(tmp_path: Path, files: dict[str, str], commit: bool = True) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "core.autocrlf", "false")
    write(repo, files)
    if commit:
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "base")
    return repo


def project_python() -> list[str]:
    """The interpreter that runs the *project's* tests (the plugin must work on 3.9+)."""
    p = os.environ.get("SABOTEUR_TEST_PROJECT_PYTHON")
    return [p] if p else [sys.executable]
