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
