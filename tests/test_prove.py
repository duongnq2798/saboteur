import asyncio
import json
import time
from types import SimpleNamespace

from helpers import PRICING, changeset_after, make_shop_repo, project_python, shipping_mutant

from saboteur.baseline import run_baseline
from saboteur.config import Config, LLMSection
from saboteur.llm import Budget, LLMClient
from saboteur.models import ProofStatus, TaskIntent
from saboteur.prove import check_candidate, prove_one, prove_survivors, safety_problem

GOOD = "from shop.pricing import shipping\n\n\ndef test_saboteur_proof():\n    assert shipping(40) == 0\n"
WRONG = "from shop.pricing import shipping\n\n\ndef test_saboteur_proof():\n    assert shipping(40) == 5\n"
WEAK = "from shop.pricing import shipping\n\n\ndef test_saboteur_proof():\n    assert shipping(80) == 0\n"


def test_safety_gate():
    assert safety_problem(GOOD) is None
    assert safety_problem("def test_a():\n    pass\n\n\ndef test_b():\n    pass\n") == "must define exactly one test function"
    assert safety_problem("import subprocess\n\n\ndef test_a():\n    pass\n") == "imports subprocess"
    assert safety_problem("from os import system\n\n\ndef test_a():\n    pass\n") == "imports os.system"
    assert safety_problem("import os\n\n\ndef test_a():\n    os.remove('x')\n") == "calls os.remove"
    assert safety_problem("def test_a():\n    eval('1')\n") == "calls eval"
    assert safety_problem("def test_a():\n    open('x.txt', 'w')\n") == "writes a file outside tmp_path"
    assert safety_problem("def test_a(tmp_path):\n    open(tmp_path / 'x.txt', 'w')\n") is None
    assert safety_problem("from pathlib import Path\n\n\ndef test_a():\n    Path('x').write_text('y')\n") == \
        "calls .write_text() outside tmp_path"
    assert safety_problem("def test_a():\n    assert 'a-b'.replace('-', '') == 'ab'\n") is None
    assert safety_problem("def test_a(:\n").startswith("does not parse")


def test_safety_gate_bypasses():
    assert safety_problem("import os as o\n\n\ndef test_a():\n    o.remove('x')\n") == "imports os as o"
    assert safety_problem("from os import *\n\n\ndef test_a():\n    remove('x')\n") == "imports os.*"
    assert safety_problem("from pathlib import Path\n\n\ndef test_a():\n    Path('x').open('w')\n") == \
        "writes a file outside tmp_path"
    assert safety_problem("def test_a():\n    open('tmp_path_x', 'w')\n") == "writes a file outside tmp_path"
    assert safety_problem("import os\n\n\ndef test_a():\n    getattr(os, 'remove')('x')\n") == "calls getattr"
    assert safety_problem("import builtins\n\n\ndef test_a():\n    pass\n") == "imports builtins"
    assert safety_problem("import asyncio\n\n\ndef test_a():\n    pass\n") == "imports asyncio"
    assert safety_problem("import os\n\n\ndef test_a():\n    os.makedirs('x')\n") == "calls os.makedirs"
    assert safety_problem("import os\n\n\ndef test_a():\n    x = os\n    x.remove('y')\n") == "uses os indirectly"
    assert safety_problem("def test_a(tmp_path):\n    open(tmp_path / 'x', 'w')\n") is None
    assert safety_problem("def test_a(tmp_path):\n    (tmp_path / 'x').open('w')\n") is None


def setup(tmp_path):
    repo = make_shop_repo(tmp_path)
    cs = changeset_after(repo, {"src/shop/pricing.py": PRICING.replace(">= 50", ">= 40")})
    b = asyncio.run(run_baseline(repo, cs, Config(), project_python(), tmp_path / "work"))
    return repo, cs, b, shipping_mutant(cs, "    return 0 if total > 40 else 5")


def test_check_candidate(tmp_path):
    repo, cs, b, m = setup(tmp_path)
    work = tmp_path / "work"
    ok, why = asyncio.run(check_candidate(GOOD, m, b, repo, work, 30))
    assert ok, why
    ok, why = asyncio.run(check_candidate(WRONG, m, b, repo, work, 30))
    assert not ok and why.startswith("does not pass on the original code")
    ok, why = asyncio.run(check_candidate(WEAK, m, b, repo, work, 30))
    assert (ok, why) == (False, "does not fail on the bug")


def llm_replying(code):
    async def create(**kw):
        text = json.dumps({"test_code": code})
        return SimpleNamespace(model="m", choices=[SimpleNamespace(message=SimpleNamespace(content=text))], usage=None)
    return LLMClient(LLMSection(cache=False), None, Budget(60, 0.4), transport=create)


def test_prove_one_and_survivors(tmp_path):
    repo, cs, b, m = setup(tmp_path)
    work = tmp_path / "work"
    proof = asyncio.run(prove_one(m, cs, TaskIntent(), b, repo, llm_replying(GOOD), Config(), work))
    assert proof.status == ProofStatus.PROVEN and proof.test_code == GOOD
    assert proof.bug_output.startswith("AssertionError: assert 5 == 0")  # with the bug, shipping(40) is 5
    weak = asyncio.run(prove_one(m, cs, TaskIntent(), b, repo, llm_replying(WEAK), Config(), work))
    assert weak.status == ProofStatus.UNPROVEN and weak.detail == "does not fail on the bug"
    holes, unproven, partial = asyncio.run(prove_survivors(
        [m], cs, TaskIntent(), b, repo, llm_replying(GOOD), Config(), work, time.monotonic() + 120))
    assert [h.mutant.id for h in holes] == [m.id] and unproven == [] and not partial
