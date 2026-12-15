"""Copy examples/demo-shop into a fresh folder with its own git repository, ready for a live run.

Usage: uv run python scripts/demo_setup.py <destination>
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    dest = Path(argv[1]).resolve()
    if dest.exists() and any(dest.iterdir()):
        print(f"{dest} is not empty.")
        return 2
    src = Path(__file__).resolve().parent.parent / "examples" / "demo-shop"
    shutil.copytree(src, dest, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".saboteur"))

    def run(*args: str) -> None:
        subprocess.run(list(args), cwd=dest, check=True)

    run("git", "init", "-q")
    run("git", "add", "-A")
    run("git", "-c", "user.email=demo@saboteur.invalid", "-c", "user.name=Saboteur Demo",
        "-c", "commit.gpgsign=false", "commit", "-q", "-m", "demo shop")
    print(f"Demo repository ready at {dest}")
    print("Next: see DEMO.md (venv with pytest, `saboteur init`, then the scripted Claude Code task).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
