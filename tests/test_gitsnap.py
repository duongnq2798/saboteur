import os

from helpers import git, make_repo, write

from saboteur.gitsnap import (
    blob, changed_lines, diff_trees, empty_tree, pin, read_pin, repo_root, resolve_tree, snapshot_tree,
)


def test_snapshot_includes_untracked_and_leaves_index_alone(tmp_path):
    repo = make_repo(tmp_path, {"a.py": "x = 1\n"})
    write(repo, {"b.py": "y = 2\n"})
    staged_before = git(repo, "ls-files", "--stage")
    tree = snapshot_tree(repo)
    assert "b.py" in git(repo, "ls-tree", "--name-only", tree).split()
    assert git(repo, "ls-files", "--stage") == staged_before
    assert not list((repo / ".saboteur").glob("index-*"))


def test_snapshot_works_without_commits(tmp_path):
    repo = make_repo(tmp_path, {"a.py": "x = 1\n"}, commit=False)
    tree = snapshot_tree(repo)
    assert git(repo, "ls-tree", "--name-only", tree).split() == ["a.py"]


def test_snapshot_empty_index_does_not_raise(tmp_path):
    # Empty index: `git add -u` errors on newer git, so it must be skipped entirely.
    repo = make_repo(tmp_path, {}, commit=False)
    assert git(repo, "ls-files") == ""
    tree = snapshot_tree(repo)
    assert git(repo, "ls-tree", "--name-only", tree) == ""


def test_snapshot_includes_staged_uncommitted_file(tmp_path):
    repo = make_repo(tmp_path, {"a.py": "x = 1\n"}, commit=False)
    git(repo, "add", "a.py")
    write(repo, {"b.py": "y = 2\n"})
    tree = snapshot_tree(repo)
    assert sorted(git(repo, "ls-tree", "--name-only", tree).split()) == ["a.py", "b.py"]
    assert git(repo, "ls-files").split() == ["a.py"]  # real index untouched


def test_snapshot_excludes_saboteur_dir(tmp_path):
    repo = make_repo(tmp_path, {"a.py": "x = 1\n"})
    write(repo, {".saboteur/runs/r1/events.jsonl": "{}\n"})
    tree = snapshot_tree(repo)
    assert git(repo, "ls-tree", "--name-only", tree).split() == ["a.py"]


def test_pin_round_trip(tmp_path):
    repo = make_repo(tmp_path, {"a.py": "x = 1\n"})
    tree = snapshot_tree(repo)
    pin(repo, "sess/1:x", tree)
    assert read_pin(repo, "sess/1:x") == tree
    assert read_pin(repo, "other") is None


def test_diff_blob_and_changed_lines(tmp_path):
    repo = make_repo(tmp_path, {"m.py": "a = 1\nb = 2\nc = 3\n", "gone.py": "z = 0\n"})
    base = snapshot_tree(repo)
    write(repo, {"m.py": "a = 1\nb = 20\nc = 3\nd = 4\n", "new.py": "n = 1\n"})
    (repo / "gone.py").unlink()
    new = snapshot_tree(repo)
    assert sorted(diff_trees(repo, base, new)) == [("A", "new.py"), ("D", "gone.py"), ("M", "m.py")]
    assert changed_lines(repo, base, new, "m.py") == [2, 4]
    assert blob(repo, base, "m.py") == "a = 1\nb = 2\nc = 3\n"
    assert blob(repo, new, "gone.py") is None


def test_pure_deletion_marks_the_line_before(tmp_path):
    repo = make_repo(tmp_path, {"m.py": "a = 1\nb = 2\nc = 3\n"})
    base = snapshot_tree(repo)
    write(repo, {"m.py": "a = 1\nc = 3\n"})
    assert changed_lines(repo, base, snapshot_tree(repo), "m.py") == [1]


def test_resolve_tree_empty_tree_and_root(tmp_path):
    repo = make_repo(tmp_path, {"a.py": "x = 1\n"})
    assert resolve_tree(repo, "HEAD") == snapshot_tree(repo)
    assert git(repo, "ls-tree", empty_tree(repo)) == ""
    (repo / "pkg").mkdir()
    assert repo_root(repo / "pkg") == repo.resolve()
    assert repo_root(tmp_path) is None


def test_same_size_edit_right_after_commit_is_detected(tmp_path):
    # Regression for racy-git: a same-size edit whose mtime equals the index file's mtime
    # must still be re-hashed. Pinning the mtime makes the race deterministic (no sleeps).
    for i in range(20):
        d = tmp_path / f"r{i}"
        d.mkdir()
        repo = make_repo(d, {"pricing.py": "def shipping(total):\n    return 0 if total >= 50 else 5\n"})
        base = snapshot_tree(repo)
        idx_mtime_ns = (repo / ".git" / "index").stat().st_mtime_ns
        target = repo / "pricing.py"
        write(repo, {"pricing.py": "def shipping(total):\n    return 0 if total >= 40 else 5\n"})
        os.utime(target, ns=(idx_mtime_ns, idx_mtime_ns))
        assert snapshot_tree(repo) != base, f"iteration {i}: same-size edit was not detected"


def test_snapshot_excludes_secret_like_untracked_files(tmp_path):
    repo = make_repo(tmp_path, {"a.py": "x = 1\n"})
    write(repo, {
        "pkg/ok.py": "y = 2\n", "notes.txt": "n\n",
        ".env": "K=1\n", "cfg/.env.local": "K=2\n", "credentials.json": "{}\n",
        "pkg/secret_config.py": "s = 1\n", "a.pem": "p\n", "b.key": "k\n",
        "deep/er/c.pem": "p\n", "deep/er/d.key": "k\n", "deep/credentials.json": "{}\n",
    })
    tree = snapshot_tree(repo)
    names = git(repo, "ls-tree", "-r", "--name-only", tree).split()
    assert {"a.py", "pkg/ok.py", "notes.txt"} <= set(names)
    for bad in (".env", "cfg/.env.local", "credentials.json", "pkg/secret_config.py", "a.pem", "b.key",
                "deep/er/c.pem", "deep/er/d.key", "deep/credentials.json"):
        assert bad not in names, bad


def test_snapshot_sees_edits_to_tracked_secret_like_files(tmp_path):
    repo = make_repo(tmp_path, {"secrets_manager.py": "a = 1\n", "credentials.py": "b = 1\n", "ok.py": "c = 1\n"})
    base = snapshot_tree(repo)
    write(repo, {"secrets_manager.py": "a = 2\n"})
    edited = snapshot_tree(repo)
    assert edited != base
    assert ("M", "secrets_manager.py") in diff_trees(repo, base, edited)


def test_snapshot_reflects_deleted_tracked_secret_like_file(tmp_path):
    repo = make_repo(tmp_path, {"credentials.py": "b = 1\n", "ok.py": "c = 1\n"})
    (repo / "credentials.py").unlink()
    tree = snapshot_tree(repo)
    assert "credentials.py" not in git(repo, "ls-tree", "-r", "--name-only", tree).split()


def test_snapshot_includes_untracked_normal_files_in_subdirs(tmp_path):
    repo = make_repo(tmp_path, {"a.py": "x = 1\n"})
    write(repo, {"pkg/new.py": "y = 2\n", "top.py": "z = 3\n"})
    names = git(repo, "ls-tree", "-r", "--name-only", snapshot_tree(repo)).split()
    assert {"pkg/new.py", "top.py"} <= set(names)
