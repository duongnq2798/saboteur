"""Which test files can see a change: the reverse transitive import closure."""
from __future__ import annotations

import ast
import os
import re
from collections import defaultdict
from pathlib import Path

from saboteur.config import Config
from saboteur.models import ChangeSet, FileKind, FileStatus
from saboteur.scope import classify, is_excluded

SKIP_DIRS = {
    ".git", ".hg", ".venv", "venv", "env", "node_modules", "__pycache__", ".saboteur", ".tox", ".nox",
    "build", "dist", ".mypy_cache", ".pytest_cache", ".ruff_cache", "site-packages",
}
TEST_MODULE_RE = re.compile(r"(^|/)(test_[^/]*\.py|[^/]*_test\.py)$")


def import_roots(repo: Path) -> list[Path]:
    roots = []
    if (repo / "src").is_dir():
        roots.append(repo / "src")
    roots.append(repo)
    return roots


def import_prefixes(repo: Path) -> list[str]:
    return ["" if r == repo else r.relative_to(repo).as_posix() + "/" for r in import_roots(repo)]


def module_name(rel: str, prefixes: list[str]) -> str | None:
    if not rel.endswith(".py"):
        return None
    for prefix in prefixes:
        if prefix and not rel.startswith(prefix):
            continue
        parts = rel[len(prefix):-3].split("/")
        if parts[-1] == "__init__":
            parts = parts[:-1]
        if parts and all(p.isidentifier() for p in parts):
            return ".".join(parts)
    return None


def iter_py_files(repo: Path) -> list[str]:
    out = []
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = [
            d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".") and not d.endswith(".egg-info")
        ]
        rel_dir = Path(dirpath).relative_to(repo).as_posix()
        for fn in filenames:
            if fn.endswith(".py"):
                out.append(fn if rel_dir == "." else f"{rel_dir}/{fn}")
    return sorted(out)


def imported_modules(source: str, modname: str | None, is_pkg: bool) -> set[str]:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return set()
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                if not modname:
                    continue
                pkg = modname.split(".") if is_pkg else modname.split(".")[:-1]
                up = node.level - 1
                if up > len(pkg):
                    continue
                pkg = pkg[: len(pkg) - up]
                base = ".".join(pkg + ([node.module] if node.module else []))
            if base:
                out.add(base)
            for a in node.names:
                if a.name != "*":
                    out.add(f"{base}.{a.name}" if base else a.name)
    for m in list(out):
        parts = m.split(".")
        for i in range(1, len(parts)):
            out.add(".".join(parts[:i]))
    return out


def related_test_files(repo: Path, cs: ChangeSet, cfg: Config) -> list[str]:
    prefixes = import_prefixes(repo)
    files = [f for f in iter_py_files(repo) if not is_excluded(f, cfg)]
    mod_of = {f: module_name(f, prefixes) for f in files}
    importers: dict[str, set[str]] = defaultdict(set)
    for f in files:
        try:
            src = (repo / f).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for m in imported_modules(src, mod_of[f], f.endswith("__init__.py")):
            importers[m].add(f)

    queue = [m for m in (module_name(f.path, prefixes) for f in cs.files if f.kind == FileKind.SOURCE) if m]
    seen: set[str] = set()
    affected: set[str] = set()
    while queue:
        m = queue.pop()
        if m in seen:
            continue
        seen.add(m)
        for f in importers.get(m, ()):
            if f not in affected:
                affected.add(f)
                if mod_of.get(f):
                    queue.append(mod_of[f])
    for t in cs.test_files():
        if t.status != FileStatus.DELETED:
            affected.add(t.path)

    conftest_dirs = [p.rsplit("/", 1)[0] if "/" in p else "" for p in affected if p.endswith("conftest.py")]
    return sorted(
        f for f in files
        if TEST_MODULE_RE.search(f)
        and classify(f, cfg) == FileKind.TEST
        and (f in affected or any(d == "" or f.startswith(d + "/") for d in conftest_dirs))
    )
