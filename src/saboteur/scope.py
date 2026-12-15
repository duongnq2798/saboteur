from __future__ import annotations

import ast
import fnmatch
import hashlib
import re
from pathlib import Path

from saboteur.config import Config
from saboteur.gitsnap import blob, changed_lines, diff_trees, snapshot_tree
from saboteur.models import ChangedFile, ChangedFunction, ChangeSet, FileKind, FileStatus

TEST_RE = re.compile(r"(^|/)(test_[^/]*\.py|[^/]*_test\.py|conftest\.py)$")
SECRET_RE = re.compile(
    r"(^|/)(\.env[^/]*|[^/]*secret[^/]*|[^/]*credential[^/]*|[^/]*\.pem|[^/]*\.key)$", re.IGNORECASE
)


def classify(path: str, cfg: Config) -> FileKind:
    if not path.endswith(".py"):
        return FileKind.OTHER
    if TEST_RE.search(path):
        return FileKind.TEST
    for d in cfg.saboteur.tests_dirs:
        d = d.strip("/")
        if d and (path == d or path.startswith(d + "/")):
            return FileKind.TEST
    return FileKind.SOURCE


def is_excluded(path: str, cfg: Config) -> bool:
    if SECRET_RE.search(path):
        return True
    return any(fnmatch.fnmatch(path, pat) for pat in cfg.saboteur.exclude)


def _def_spans(tree: ast.AST) -> list[tuple[int, int, str]]:
    """(start, end, qualname) for every function; start includes decorators."""
    spans: list[tuple[int, int, str]] = []

    def visit(node: ast.AST, prefix: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q = f"{prefix}{child.name}"
                if not isinstance(child, ast.ClassDef):
                    start = min([d.lineno for d in child.decorator_list] + [child.lineno])
                    spans.append((start, child.end_lineno or child.lineno, q))
                visit(child, q + ".")
            else:
                visit(child, prefix)

    visit(tree, "")
    return spans


def changed_functions(path: str, source: str, lines: list[int]) -> list[ChangedFunction]:
    try:
        tree = ast.parse(source)
        spans = _def_spans(tree)
    except (SyntaxError, RecursionError):
        return []
    text = source.split("\n")
    n_lines = max(len(text), 1)
    by_span: dict[tuple[int, int, str], list[int]] = {}
    for ln in lines:
        stripped = text[ln - 1].strip() if 0 < ln <= len(text) else ""
        if not stripped or stripped.startswith("#"):
            continue  # blank and comment-only lines belong to no function
        inside = [(e - s, s, e, q) for s, e, q in spans if s <= ln <= e]
        if inside:
            _, s, e, q = min(inside)
        else:
            s, e, q = 1, n_lines, "<module>"
        by_span.setdefault((s, e, q), []).append(ln)  # key by span: same qualname, distinct defs stay apart
    out = [
        ChangedFunction(path=path, qualname=q, start=s, end=e, changed_lines=sorted(lns))
        for (s, e, q), lns in by_span.items()
    ]
    return sorted(out, key=lambda f: (f.start, f.qualname))


def compute_changeset(repo: Path, base_tree: str, cfg: Config, new_tree: str | None = None) -> ChangeSet:
    new_tree = new_tree or snapshot_tree(repo)
    files: list[ChangedFile] = []
    functions: list[ChangedFunction] = []
    h = hashlib.sha256(base_tree.encode())
    for status_letter, path in sorted(diff_trees(repo, base_tree, new_tree), key=lambda x: x[1]):
        if is_excluded(path, cfg):
            continue
        kind = classify(path, cfg)
        if kind == FileKind.OTHER:
            continue
        status = {"A": FileStatus.ADDED, "D": FileStatus.DELETED}.get(status_letter, FileStatus.MODIFIED)
        base = None if status == FileStatus.ADDED else blob(repo, base_tree, path)
        new = None if status == FileStatus.DELETED else blob(repo, new_tree, path)
        lines = [] if status == FileStatus.DELETED else changed_lines(repo, base_tree, new_tree, path)
        files.append(ChangedFile(path=path, kind=kind, status=status, changed_lines=lines,
                                 base_content=base, new_content=new))
        h.update(f"\0{path}\0{status.value}\0{new or ''}".encode("utf-8"))
        if kind == FileKind.SOURCE and new is not None:
            functions.extend(changed_functions(path, new, lines))
    return ChangeSet(files=files, functions=functions, hash=h.hexdigest()[:16],
                     base_tree=base_tree, new_tree=new_tree)
