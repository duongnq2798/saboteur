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


PRICING = (
    "def discount(total):\n"
    "    if total > 100:\n"
    "        return round(total * 0.9, 2)\n"
    "    return total\n"
    "\n"
    "\n"
    "def shipping(total):\n"
    "    return 0 if total >= 50 else 5\n"
)

SHOP_FILES = {
    "pyproject.toml": '[project]\nname = "shop"\nversion = "0"\n\n[tool.pytest.ini_options]\npythonpath = ["src"]\n',
    "src/shop/__init__.py": 'from shop.pricing import discount, shipping\n\n__all__ = ["discount", "shipping"]\n',
    "src/shop/pricing.py": PRICING,
    "tests/test_pricing.py": (
        "from shop import discount, shipping\n\n\n"
        "def test_discount_big_order():\n    assert discount(200) == 180.0\n\n\n"
        "def test_discount_small_order():\n    assert discount(50) == 50\n\n\n"
        "def test_shipping_free_over_50():\n    assert shipping(80) == 0\n"
    ),
}


def make_shop_repo(tmp_path: Path, extra: dict[str, str] | None = None) -> Path:
    return make_repo(tmp_path, {**SHOP_FILES, **(extra or {})})


def changeset_after(repo: Path, files: dict[str, str], cfg=None):
    """Snapshot, apply `files` as the agent's edit, and return the ChangeSet."""
    from saboteur.config import Config
    from saboteur.gitsnap import snapshot_tree
    from saboteur.scope import compute_changeset

    cfg = cfg or Config()
    base = snapshot_tree(repo)
    write(repo, files)
    return compute_changeset(repo, base, cfg)


def pid_alive(pid: int) -> bool:
    if os.name == "nt":
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
        return str(pid) in out
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    try:
        with open(f"/proc/{pid}/stat", encoding="utf-8") as fh:
            return fh.read().split()[2] != "Z"  # a zombie is dead
    except OSError:
        return True


def wait_dead(pid: int, seconds: float) -> bool:
    import time

    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if not pid_alive(pid):
            return True
        time.sleep(0.2)
    return not pid_alive(pid)


def shipping_mutant(cs, new_line: str, line: str = "    return 0 if total >= 40 else 5"):
    """A hand-made planted bug that replaces shipping's return line."""
    from saboteur.models import Mutant, MutantSource, mutant_id

    src = cs.file("src/shop/pricing.py").new_content
    assert line in src
    return Mutant(
        id=mutant_id("src/shop/pricing.py", 8, line, new_line), path="src/shop/pricing.py",
        function_key="src/shop/pricing.py::shipping", start_line=8, end_line=8,
        original_snippet=line, mutated_snippet=new_line, mutated_source=src.replace(line, new_line),
        bug_description=f"`{line.strip()}` became `{new_line.strip()}`.", source=MutantSource.OPERATOR,
    )


import json as _json
from types import SimpleNamespace as _NS

BUG_REPLY = _json.dumps({"bugs": [{
    "path": "src/shop/pricing.py", "function": "shipping",
    "original": "return 0 if total >= 40 else 5", "mutated": "return 0 if total > 40 else 5",
    "description": "An order of exactly 40 still pays shipping.", "violated_requirement": "Free shipping from 40",
}]})
PROOF_REPLY = _json.dumps({"test_code": (
    "from shop.pricing import shipping\n\n\ndef test_saboteur_proof():\n    assert shipping(40) == 0\n"
)})


def routing_transport(calls: list, bug_reply: str = BUG_REPLY, proof_reply: str = PROOF_REPLY):
    """A fake Fireworks endpoint: proof prompts get proof_reply, bug prompts get bug_reply."""
    async def create(**kw):
        calls.append(kw)
        system = kw["messages"][0]["content"]
        text = proof_reply if "exposes a specific bug" in system else bug_reply
        return _NS(model="fake/served", choices=[_NS(message=_NS(content=text))], usage=None)
    return create
