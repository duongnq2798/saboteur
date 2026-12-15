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
