import sys

from helpers import PRICING, changeset_after, make_shop_repo, write

from saboteur.config import Config
from saboteur.gitsnap import snapshot_tree
from saboteur.models import FileKind, FileStatus
from saboteur.scope import changed_functions, classify, compute_changeset, is_excluded


def test_classify():
    cfg = Config()
    assert classify("src/shop/pricing.py", cfg) == FileKind.SOURCE
    assert classify("tests/test_pricing.py", cfg) == FileKind.TEST
    assert classify("pkg/pricing_test.py", cfg) == FileKind.TEST
    assert classify("pkg/conftest.py", cfg) == FileKind.TEST
    assert classify("tests/helpers.py", cfg) == FileKind.TEST
    assert classify("README.md", cfg) == FileKind.OTHER


def test_secrets_and_excludes():
    cfg = Config()
    assert is_excluded(".env", cfg)
    assert is_excluded("config/my_secret.py", cfg)
    assert is_excluded("migrations/0001_init.py", cfg)
    assert not is_excluded("src/shop/pricing.py", cfg)


def test_changed_functions_innermost_decorators_and_module():
    src = (
        "import functools\n"          # 1
        "RATE = 3\n"                  # 2
        "\n"                          # 3
        "@functools.cache\n"          # 4
        "def outer(x):\n"             # 5
        "    def inner(y):\n"         # 6
        "        return y + RATE\n"   # 7
        "    return inner(x)\n"       # 8
        "\n"                          # 9
        "class Cart:\n"               # 10
        "    TAX = 1\n"               # 11
        "    def total(self):\n"      # 12
        "        return self.TAX\n"   # 13
    )
    got = {f.qualname: f.changed_lines for f in changed_functions("m.py", src, [2, 4, 7, 8, 11, 13])}
    assert got == {"<module>": [2, 11], "outer": [4, 8], "outer.inner": [7], "Cart.total": [13]}
    outer = next(f for f in changed_functions("m.py", src, [8]) if f.qualname == "outer")
    assert (outer.start, outer.end) == (4, 8)


def test_changed_functions_on_syntax_error_is_empty():
    assert changed_functions("m.py", "def broken(:\n", [1]) == []


def test_blank_and_comment_lines_belong_to_no_function():
    assert changed_functions("m.py", "x = 1\n\n# note\n", [2, 3]) == []


def test_compute_changeset_finds_the_changed_function(tmp_path):
    repo = make_shop_repo(tmp_path)
    cs = changeset_after(repo, {"src/shop/pricing.py": PRICING.replace(">= 50", ">= 40")})
    (f,) = cs.files
    assert (f.path, f.kind, f.status, f.changed_lines) == ("src/shop/pricing.py", FileKind.SOURCE, FileStatus.MODIFIED, [8])
    assert f.base_content == PRICING
    assert [fn.key for fn in cs.functions] == ["src/shop/pricing.py::shipping"]


def test_changeset_includes_untracked_tests_and_skips_secrets(tmp_path):
    repo = make_shop_repo(tmp_path)
    cs = changeset_after(repo, {
        "tests/test_new.py": "def test_x():\n    assert True\n",
        "config/api_secret.py": "KEY = 'x'\n",
        "notes.md": "hello\n",
    })
    assert [(f.path, f.kind, f.status) for f in cs.files] == [("tests/test_new.py", FileKind.TEST, FileStatus.ADDED)]


def test_hash_is_stable_and_tracks_python_content(tmp_path):
    repo = make_shop_repo(tmp_path)
    cfg = Config()
    base = snapshot_tree(repo)
    write(repo, {"src/shop/pricing.py": PRICING.replace(">= 50", ">= 40")})
    h1 = compute_changeset(repo, base, cfg).hash
    write(repo, {"notes.md": "only docs changed\n"})
    assert compute_changeset(repo, base, cfg).hash == h1
    write(repo, {"src/shop/pricing.py": PRICING.replace(">= 50", ">= 30")})
    assert compute_changeset(repo, base, cfg).hash != h1


def test_property_getter_and_setter_are_separate_functions():
    src = (
        "class C:\n"                      # 1
        "    @property\n"                 # 2
        "    def x(self):\n"              # 3
        "        return self._x\n"        # 4
        "    @x.setter\n"                 # 5
        "    def x(self, v):\n"           # 6
        "        self._x = v\n"           # 7
    )
    fns = changed_functions("m.py", src, [4, 7])
    assert [(f.qualname, f.start, f.end, f.changed_lines) for f in fns] == [
        ("C.x", 2, 4, [4]),
        ("C.x", 5, 7, [7]),
    ]


def test_deep_ast_returns_empty_instead_of_raising():
    src = "x = " + " + ".join("1" for _ in range(500)) + "\n"
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(300)
    try:
        assert changed_functions("m.py", src, [1]) == []
    finally:
        sys.setrecursionlimit(old)


def test_nested_migrations_excluded_by_default():
    cfg = Config()
    assert is_excluded("shop/migrations/0002_x.py", cfg)
    assert is_excluded("migrations/0001_init.py", cfg)
