import json

from helpers import PRICING, make_shop_repo, write
from typer.testing import CliRunner

import saboteur.hook as hook
from saboteur.cli import app
from saboteur.gitsnap import read_pin

runner = CliRunner()
SHIP_40 = PRICING.replace(">= 50", ">= 40")


def test_init_writes_local_settings_idempotently(tmp_path):
    repo = make_shop_repo(tmp_path)
    for _ in range(2):
        r = runner.invoke(app, ["init", "--yes", "--repo", str(repo)])
        assert r.exit_code == 0, r.output
    data = json.loads((repo / ".claude" / "settings.local.json").read_text(encoding="utf-8"))
    (stop,) = data["hooks"]["Stop"]
    (h,) = stop["hooks"]
    assert h["command"].endswith("hook stop") and h["timeout"] == 600
    assert h["statusMessage"] == "Saboteur is testing the tests…"
    assert len(data["hooks"]["SessionStart"]) == 1
    assert (repo / "saboteur.toml").exists()
    assert ".saboteur/" in (repo / ".gitignore").read_text(encoding="utf-8").splitlines()


def test_init_shared_writes_settings_json(tmp_path):
    repo = make_shop_repo(tmp_path)
    assert runner.invoke(app, ["init", "--yes", "--shared", "--repo", str(repo)]).exit_code == 0
    assert (repo / ".claude" / "settings.json").exists()


def test_hooks_outside_git_or_with_garbage_stay_silent(tmp_path):
    r = runner.invoke(app, ["hook", "stop"], input=json.dumps({"cwd": str(tmp_path), "session_id": "s"}))
    assert (r.exit_code, r.output) == (0, "")
    r = runner.invoke(app, ["hook", "stop"], input="not json")
    assert (r.exit_code, r.output) == (0, "")


def test_session_start_pins_and_prints_nothing(tmp_path):
    repo = make_shop_repo(tmp_path)
    r = runner.invoke(app, ["hook", "session-start"],
                      input=json.dumps({"cwd": str(repo), "session_id": "s1", "source": "startup"}))
    assert (r.exit_code, r.output) == (0, "")
    assert read_pin(repo, "s1")


def stop(repo, message, active=False):
    payload = {"cwd": str(repo), "session_id": "s1", "stop_hook_active": active, "last_assistant_message": message}
    r = runner.invoke(app, ["hook", "stop"], input=json.dumps(payload))
    assert r.exit_code == 0
    return json.loads(r.output) if r.output else None


def test_stop_hook_end_to_end_without_llm(tmp_path, monkeypatch):
    monkeypatch.delenv("SABOTEUR_API_KEY", raising=False)
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    repo = make_shop_repo(tmp_path)
    runner.invoke(app, ["hook", "session-start"], input=json.dumps({"cwd": str(repo), "session_id": "s1", "source": "startup"}))
    write(repo, {"src/shop/pricing.py": SHIP_40})
    out = stop(repo, "Done — all tests pass.")
    assert out is not None and out["systemMessage"].startswith("Saboteur: ")
    assert "planted bugs caught" in out["systemMessage"]
    assert stop(repo, "Done — all tests pass.") is None  # same change: already checked


def test_stop_hook_ignores_a_question(tmp_path):  # Review Focus 3
    repo = make_shop_repo(tmp_path)
    write(repo, {"src/shop/pricing.py": SHIP_40})
    assert stop(repo, "I changed shipping. Should I also add tests?") is None
    assert not (repo / ".saboteur" / "runs").exists()


def test_internal_error_becomes_a_message(tmp_path, monkeypatch):
    repo = make_shop_repo(tmp_path)
    write(repo, {"src/shop/pricing.py": SHIP_40})

    async def boom(*a, **k):
        raise RuntimeError("boom")

    monkeypatch.setattr(hook, "run_check", boom)
    out = stop(repo, "Done.")
    assert "internal error" in out["systemMessage"]
    assert "boom" in (repo / ".saboteur" / "last-error.log").read_text(encoding="utf-8")


def test_check_json_without_llm(tmp_path):
    repo = make_shop_repo(tmp_path)
    write(repo, {"src/shop/pricing.py": SHIP_40})
    r = runner.invoke(app, ["check", "--no-llm", "--json", "--repo", str(repo)])
    assert r.exit_code == 0, r.output
    assert json.loads(r.output)["decision"] in ("warn", "pass")
    (tmp_path / "clean").mkdir()
    clean = make_shop_repo(tmp_path / "clean")
    r = runner.invoke(app, ["check", "--repo", str(clean)])
    assert r.exit_code == 0 and "No Python changes" in r.output


# --- stop hook state machine (run_check stubbed) -------------------------------------------------
from saboteur.models import Decision, Hole, Mutant, MutantSource, Proof, ProofStatus, Verdict  # noqa: E402
from saboteur.session import load_session, save_session  # noqa: E402
from saboteur.verdict import FEEDBACK_END  # noqa: E402

SHIP_30 = PRICING.replace(">= 50", ">= 30")


def _hole():
    m = Mutant(id="m1", path="src/shop/pricing.py", function_key="shipping", start_line=3, end_line=3,
               original_snippet="a", mutated_snippet="b", mutated_source="x", bug_description="bug",
               source=MutantSource.OPERATOR)
    return Hole(mutant=m, proof=Proof(mutant_id="m1", status=ProofStatus.PROVEN, test_code="def test_x(): pass"))


def _stub(monkeypatch, decision, holes=()):
    calls = []

    async def fake(*a, **k):
        calls.append(1)
        return Verdict(decision=decision, headline="stub headline", holes=list(holes), report_path="r.md")

    monkeypatch.setattr(hook, "run_check", fake)
    return calls


def test_block_then_reblock_nothing_changed_and_round_cap(tmp_path, monkeypatch):
    repo = make_shop_repo(tmp_path)
    write(repo, {"src/shop/pricing.py": SHIP_40})
    calls = _stub(monkeypatch, Decision.BLOCK, [_hole()])
    out = stop(repo, "Done.")
    assert out["decision"] == "block"
    assert FEEDBACK_END.format(path="r.md") in out["reason"]
    st = load_session(repo, "s1")
    assert st.rounds_this_request == 1 and len(st.open_holes) == 1

    out = stop(repo, "Done.", active=True)  # same change, hole still open
    assert out["decision"] == "block" and "nothing changed" in out["reason"]
    assert load_session(repo, "s1").rounds_this_request == 2 and len(calls) == 1

    # at the cap the nothing-changed branch stays silent
    assert stop(repo, "Done.", active=True) is None
    assert len(calls) == 1


def test_overflow_becomes_system_message(tmp_path, monkeypatch):
    repo = make_shop_repo(tmp_path)
    write(repo, {"saboteur.toml": "[saboteur]\nmax_rounds = 1\n", "src/shop/pricing.py": SHIP_40})
    _stub(monkeypatch, Decision.BLOCK, [_hole()])
    assert stop(repo, "Done.")["decision"] == "block"  # round 1 of 1
    write(repo, {"src/shop/pricing.py": SHIP_30})
    out = stop(repo, "Done.", active=True)  # round 2 > max_rounds
    assert "decision" not in out and "not blocking again" in out["systemMessage"]
    assert load_session(repo, "s1").open_holes == []


def test_new_request_resets_rounds_and_open_holes(tmp_path, monkeypatch):
    repo = make_shop_repo(tmp_path)
    st = load_session(repo, "s1")
    st.rounds_this_request, st.open_holes = 2, [_hole()]
    save_session(repo, st)
    write(repo, {"src/shop/pricing.py": SHIP_40})
    _stub(monkeypatch, Decision.PASS)
    out = stop(repo, "Done.", active=False)
    assert "systemMessage" in out
    st = load_session(repo, "s1")
    assert st.rounds_this_request == 0 and st.open_holes == []


def test_skip_verdict_prints_nothing(tmp_path, monkeypatch):
    repo = make_shop_repo(tmp_path)
    write(repo, {"src/shop/pricing.py": SHIP_40})
    calls = _stub(monkeypatch, Decision.SKIP)
    assert stop(repo, "Done.") is None
    assert len(calls) == 1


def test_init_merge_keeps_foreign_hooks_and_replaces_stale_saboteur(tmp_path):
    repo = make_shop_repo(tmp_path)
    s = repo / ".claude" / "settings.local.json"
    s.parent.mkdir()
    s.write_text(json.dumps({"hooks": {"Stop": [
        {"hooks": [{"type": "command", "command": "echo foreign"}]},
        {"hooks": [{"type": "command", "command": '"/old/saboteur" hook stop'}]},
    ]}}), encoding="utf-8")
    assert runner.invoke(app, ["init", "--yes", "--repo", str(repo)]).exit_code == 0
    hooks = json.loads(s.read_text(encoding="utf-8"))["hooks"]
    cmds = [h["command"] for e in hooks["Stop"] for h in e["hooks"]]
    assert "echo foreign" in cmds
    assert "/old/saboteur" not in " ".join(cmds)
    assert sum("hook stop" in c and "saboteur" in c for c in cmds) == 1
    assert len(hooks["SessionStart"]) == 1
