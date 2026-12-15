"""Git plumbing for base snapshots. The user's index, stash and branches are never touched."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path


class GitError(RuntimeError):
    pass


def git(repo: Path, *args: str, env: dict[str, str] | None = None, input: bytes | None = None) -> str:
    full_env = {**os.environ, **env} if env else None
    try:
        r = subprocess.run(
            ["git", "-c", "core.quotepath=false", *args],
            cwd=repo, input=input, capture_output=True, env=full_env,
        )
    except FileNotFoundError as e:
        raise GitError("git is not installed") from e
    if r.returncode != 0:
        raise GitError(f"git {' '.join(args)} failed: {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout.decode("utf-8", "replace")


def is_git_repo(path: Path) -> bool:
    try:
        return git(path, "rev-parse", "--is-inside-work-tree").strip() == "true"
    except (GitError, NotADirectoryError, FileNotFoundError):
        return False


def repo_root(path: Path) -> Path | None:
    try:
        top = git(path, "rev-parse", "--show-toplevel").strip()
    except (GitError, NotADirectoryError, FileNotFoundError):
        return None
    return Path(top).resolve() if top else None


def _is_secret_like(rel: str) -> bool:
    """Untracked secret-like files must never become blobs in .git/objects."""
    name = rel.rsplit("/", 1)[-1].lower()
    return name.startswith(".env") or "secret" in name or "credential" in name or name.endswith((".pem", ".key"))


def snapshot_tree(repo: Path) -> str:
    """Tree id of the working tree, untracked files included, built in a temporary index."""
    sab = repo / ".saboteur"
    sab.mkdir(exist_ok=True)
    idx = sab / f"index-{os.getpid()}"
    real_index = Path(repo, git(repo, "rev-parse", "--git-path", "index").strip())
    if real_index.exists():
        shutil.copy2(real_index, idx)  # reuse git's stat cache; a copy, never the original
    env = {"GIT_INDEX_FILE": str(idx.resolve())}
    try:
        if git(repo, "ls-files", "-z", env=env):  # `add -u` errors on an empty index (newer git)
            git(repo, "add", "-u", "--", ".", ":(exclude).saboteur", env=env)  # tracked edits/deletions, all names
        untracked = git(repo, "ls-files", "-o", "--exclude-standard", "-z", env=env).split("\0")
        keep = [
            f for f in untracked
            if f and f.split("/", 1)[0] != ".saboteur" and not _is_secret_like(f)
        ]
        if keep:
            spec = sab / f"paths-{os.getpid()}"
            try:
                spec.write_bytes(b"\0".join(f.encode("utf-8") for f in keep) + b"\0")
                git(repo, "add", "--pathspec-from-file=" + str(spec.resolve()), "--pathspec-file-nul", env=env)
            finally:
                spec.unlink(missing_ok=True)
        return git(repo, "write-tree", env=env).strip()
    finally:
        idx.unlink(missing_ok=True)


def _safe(session_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", session_id)[:100] or "default"


def pin(repo: Path, session_id: str, tree: str) -> None:
    """Point refs/saboteur/<id> at the tree object so `git gc` keeps it. No commit is created."""
    git(repo, "update-ref", f"refs/saboteur/{_safe(session_id)}", tree)


def read_pin(repo: Path, session_id: str) -> str | None:
    try:
        return git(repo, "rev-parse", "--verify", "-q", f"refs/saboteur/{_safe(session_id)}").strip() or None
    except GitError:
        return None


def resolve_tree(repo: Path, ref: str) -> str:
    return git(repo, "rev-parse", "--verify", f"{ref}^{{tree}}").strip()


def empty_tree(repo: Path) -> str:
    return git(repo, "mktree", input=b"").strip()


def diff_trees(repo: Path, base: str, new: str) -> list[tuple[str, str]]:
    out = git(repo, "diff-tree", "-r", "--no-renames", "--name-status", "-z", base, new)
    parts = out.split("\0")
    result = []
    i = 0
    while i + 1 < len(parts) and parts[i]:
        result.append((parts[i][0], parts[i + 1]))
        i += 2
    return result


def blob(repo: Path, tree: str, path: str) -> str | None:
    try:
        return git(repo, "cat-file", "-p", f"{tree}:{path}").replace("\r\n", "\n")
    except GitError:
        return None


_HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", re.M)


def changed_lines(repo: Path, base: str, new: str, path: str) -> list[int]:
    out = git(
        repo, "diff", "--no-ext-diff", "--no-textconv", "--no-color", "--no-renames",
        "--ignore-cr-at-eol", "-U0", base, new, "--", path,
    )
    lines: set[int] = set()
    for m in _HUNK.finditer(out):
        start = int(m.group(1))
        count = int(m.group(2)) if m.group(2) is not None else 1
        if count == 0:
            lines.add(max(start, 1))  # pure deletion: mark the line before the gap
        else:
            lines.update(range(start, start + count))
    return sorted(lines)
