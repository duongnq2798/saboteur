import asyncio
import json
import subprocess
import sys
from pathlib import Path

from helpers import changeset_after, routing_transport

from saboteur.config import Config
from saboteur.events import EventLog
from saboteur.models import ChangeKind, Decision, TaskIntent
from saboteur.pipeline import make_llm, run_check

ROOT = Path(__file__).resolve().parent.parent
AGENT_EDIT = (
    "\n\ndef member_discount(total, member):\n"
    '    """Members get 5% off orders of 100 or more."""\n'
    "    if member and total >= 100:\n"
    "        return round(total * 0.95, 2)\n"
    "    return total\n"
)
WEAK_TEST = (
    "from shop.pricing import member_discount\n\n\n"
    "def test_member_discount():\n    assert member_discount(200, True) == 190.0\n\n\n"
    "def test_no_member_discount():\n    assert member_discount(200, False) == 200\n"
)
BUG = json.dumps({"bugs": [{"path": "src/shop/pricing.py", "function": "member_discount",
                            "original": "if member and total >= 100:", "mutated": "if member and total > 100:",
                            "description": "A member spending exactly 100 gets no discount.",
                            "violated_requirement": "5% off orders of 100 or more"}]})
PROOF = json.dumps({"test_code": "from shop.pricing import member_discount\n\n\n"
                                 "def test_saboteur_proof():\n    assert member_discount(100, True) == 95.0\n"})


def setup_demo(tmp_path):
    dest = tmp_path / "demo"
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "demo_setup.py"), str(dest)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return dest


def test_demo_setup_makes_a_clean_repo(tmp_path):
    dest = setup_demo(tmp_path)
    log = subprocess.run(["git", "log", "--oneline"], cwd=dest, capture_output=True, text=True).stdout
    assert "demo shop" in log
    status = subprocess.run(["git", "status", "--porcelain"], cwd=dest, capture_output=True, text=True).stdout
    assert status == ""


def test_weak_agent_tests_get_blocked_with_proof(tmp_path):
    dest = setup_demo(tmp_path)
    pricing = (dest / "src" / "shop" / "pricing.py").read_text(encoding="utf-8")
    cs = changeset_after(dest, {"src/shop/pricing.py": pricing + AGENT_EDIT, "tests/test_member.py": WEAK_TEST})
    cfg = Config()
    cfg.llm.cache = False
    events = EventLog(dest / ".saboteur" / "runs")
    llm = make_llm(dest, cfg, events, transport=routing_transport([], bug_reply=BUG, proof_reply=PROOF))
    intent = TaskIntent(requirements_text="Members get 5% off orders of 100 or more, and free shipping over 500.",
                        change_kind=ChangeKind.FEATURE)
    v = asyncio.run(run_check(dest, cfg, cs, intent=intent, session=None, llm=llm, events=events))
    assert v.decision == Decision.BLOCK, v.reasons
    assert any("100" in h.mutant.mutated_snippet for h in v.holes)
