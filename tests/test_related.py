from helpers import PRICING, SHOP_FILES, changeset_after, make_repo, make_shop_repo

from saboteur.config import Config
from saboteur.related import imported_modules, module_name, related_test_files

UNRELATED = {"tests/test_other.py": "def test_unrelated():\n    assert True\n"}


def test_module_name():
    prefixes = ["src/", ""]
    assert module_name("src/shop/pricing.py", prefixes) == "shop.pricing"
    assert module_name("src/shop/__init__.py", prefixes) == "shop"
    assert module_name("tests/test_x.py", prefixes) == "tests.test_x"
    assert module_name("scripts/run-me.py", prefixes) is None


def test_imported_modules_resolves_relative_imports_and_parents():
    got = imported_modules("from ..core import util\nfrom . import helpers\nimport a.b.c\n", "pkg.sub.mod", False)
    assert {"pkg.core", "pkg.core.util", "pkg.sub", "pkg.sub.helpers", "a", "a.b", "a.b.c", "pkg"} <= got


def test_package_reexport_makes_test_related(tmp_path):  # Review Focus 4
    repo = make_shop_repo(tmp_path, UNRELATED)
    cs = changeset_after(repo, {"src/shop/pricing.py": PRICING.replace(">= 50", ">= 40")})
    assert related_test_files(repo, cs, Config()) == ["tests/test_pricing.py"]


def test_relative_reexport_in_package_init(tmp_path):
    files = {**SHOP_FILES, **UNRELATED, "src/shop/__init__.py": "from .pricing import discount, shipping\n"}
    repo = make_repo(tmp_path, files)
    cs = changeset_after(repo, {"src/shop/pricing.py": PRICING.replace(">= 50", ">= 40")})
    assert related_test_files(repo, cs, Config()) == ["tests/test_pricing.py"]


def test_transitive_import(tmp_path):
    repo = make_repo(tmp_path, {
        "src/app/__init__.py": "",
        "src/app/a.py": "def f():\n    return 1\n",
        "src/app/b.py": "from app.a import f\n\n\ndef g():\n    return f() + 1\n",
        "tests/test_b.py": "from app.b import g\n\n\ndef test_g():\n    assert g() == 2\n",
        "tests/test_none.py": "def test_x():\n    assert True\n",
    })
    cs = changeset_after(repo, {"src/app/a.py": "def f():\n    return 2\n"})
    assert related_test_files(repo, cs, Config()) == ["tests/test_b.py"]


def test_changed_conftest_relates_every_test_below_it(tmp_path):
    repo = make_shop_repo(tmp_path, {**UNRELATED, "tests/conftest.py": "X = 1\n"})
    cs = changeset_after(repo, {"tests/conftest.py": "X = 2\n"})
    assert related_test_files(repo, cs, Config()) == ["tests/test_other.py", "tests/test_pricing.py"]


def test_changed_test_file_is_related(tmp_path):
    repo = make_shop_repo(tmp_path, UNRELATED)
    cs = changeset_after(repo, {"tests/test_other.py": "def test_unrelated():\n    assert 1\n"})
    assert related_test_files(repo, cs, Config()) == ["tests/test_other.py"]
