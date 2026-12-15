"""saboteur init | check | hook stop | hook session-start"""
from __future__ import annotations

import asyncio
import json
import shutil
import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.markup import escape

from saboteur.config import DEFAULT_TOML, load_config
from saboteur.events import EventLog
from saboteur.gitsnap import GitError, empty_tree, repo_root, resolve_tree
from saboteur.hook import handle_session_start, handle_stop, log_error
from saboteur.intent import change_kind
from saboteur.models import Decision, TaskIntent, Verdict
from saboteur.pipeline import make_llm, run_check
from saboteur.scope import compute_changeset
from saboteur.verdict import ranges

app = typer.Typer(add_completion=False, no_args_is_help=True,
                  help="Saboteur tests your tests: it plants bugs in changed code and checks that the tests notice.")
hook_app = typer.Typer(help="Entry points called by Claude Code hooks.")
app.add_typer(hook_app, name="hook")
STATUS = "Saboteur is testing the tests…"


def _utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def _payload() -> dict:
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", "replace")
        data = json.loads(raw) if raw.strip() else {}
    except (ValueError, OSError, AttributeError):
        return {}
    return data if isinstance(data, dict) else {}


@hook_app.command("stop")
def hook_stop() -> None:
    _utf8()
    out = handle_stop(_payload())
    if out:
        sys.stdout.write(json.dumps(out, ensure_ascii=True))
    raise typer.Exit(0)


@hook_app.command("session-start")
def hook_session_start() -> None:
    payload = _payload()
    try:
        handle_session_start(payload)
    except Exception:  # noqa: BLE001 - SessionStart prints nothing, ever
        log_error(payload)
    raise typer.Exit(0)


def _exe() -> str:
    found = shutil.which("saboteur")
    if found:
        return f'"{Path(found).resolve().as_posix()}"'
    return f'"{Path(sys.executable).resolve().as_posix()}" -m saboteur'


def _merge(hooks: dict, event: str, sub: str, exe: str, extra: dict) -> None:
    entries = []
    for e in hooks.get(event, []):
        kept = [h for h in e.get("hooks", [])
                if not ("saboteur" in h.get("command", "") and h.get("command", "").rstrip().endswith(f"hook {sub}"))]
        if kept:
            entries.append({**e, "hooks": kept})
    entries.append({"hooks": [{"type": "command", "command": f"{exe} hook {sub}", **extra}]})
    hooks[event] = entries


@app.command()
def init(
    shared: bool = typer.Option(False, "--shared", help="Write .claude/settings.json (shared) instead of settings.local.json."),
    yes: bool = typer.Option(False, "--yes", "-y", help="Write without asking."),
    repo: Path = typer.Option(Path("."), "--repo", help="Repository to set up."),
) -> None:
    """Add Saboteur's Stop and SessionStart hooks to this repository's Claude Code settings."""
    _utf8()
    console = Console()
    root = repo_root(repo.resolve())
    if root is None:
        console.print("Saboteur needs a git repository. Run `git init` first.")
        raise typer.Exit(2)
    settings = root / ".claude" / ("settings.json" if shared else "settings.local.json")
    data = json.loads(settings.read_text(encoding="utf-8")) if settings.exists() else {}
    hooks = data.setdefault("hooks", {})
    exe = _exe()
    _merge(hooks, "Stop", "stop", exe, {"timeout": 600, "statusMessage": STATUS})
    _merge(hooks, "SessionStart", "session-start", exe, {"timeout": 60})
    console.print(f"Saboteur will add two hooks to [bold]{escape(settings.relative_to(root).as_posix())}[/]:")
    console.print(f"  Stop          {escape(exe)} hook stop")
    console.print(f"  SessionStart  {escape(exe)} hook session-start")
    if not yes and not typer.confirm("Write these settings?", default=True):
        raise typer.Exit(1)
    settings.parent.mkdir(parents=True, exist_ok=True)
    settings.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    toml = root / "saboteur.toml"
    if not toml.exists():
        toml.write_text(DEFAULT_TOML, encoding="utf-8", newline="\n")
    gi = root / ".gitignore"
    text = gi.read_text(encoding="utf-8") if gi.exists() else ""
    if ".saboteur/" not in text.splitlines() and ".saboteur" not in text.splitlines():
        gi.write_text(text + ("" if not text or text.endswith("\n") else "\n") + ".saboteur/\n",
                      encoding="utf-8", newline="\n")
    console.print("Done. Set SABOTEUR_API_KEY (or FIREWORKS_API_KEY) so Saboteur can plant realistic bugs and write proofs.")


def render(console: Console, v: Verdict) -> None:
    style = {Decision.BLOCK: "bold red", Decision.WARN: "bold yellow",
             Decision.PASS: "bold green", Decision.SKIP: "dim"}[v.decision]
    console.print(f"[{style}]{v.decision.value.upper()}[/] {escape(v.headline)}")
    if v.planted:
        extra = f", {v.not_counted} not counted" if v.not_counted else ""
        console.print(f"  Planted bugs: {v.caught} of {v.planted} caught, {v.slipped} slipped through{extra}")
    for n in v.newly_failing:
        console.print(f"  [red]Now failing[/] {escape(n)}")
    for h in v.holes:
        console.print(f"  [red]Proven hole[/] {escape(h.mutant.path)}:{h.mutant.start_line}  {escape(h.mutant.bug_description)}")
    for m in v.unproven:
        console.print(f"  Slipped through, we couldn't show this matters: {escape(m.path)}:{m.start_line}  "
                      f"{escape(m.bug_description)}")
    for n in v.inert:
        console.print(f"  Passes even without the change: {escape(n)}")
    for u in v.uncovered:
        console.print(f"  Untested lines: {escape(u.path)} {ranges(u.lines)}")
    if v.report_path:
        console.print(f"  Report: {escape(v.report_path)}")


@app.command()
def check(
    base: str = typer.Option("HEAD", "--base", help="Compare the working tree against this commit."),
    request: str = typer.Option("", "--request", help="What the change was meant to do."),
    json_out: bool = typer.Option(False, "--json", help="Print the verdict as JSON."),
    no_llm: bool = typer.Option(False, "--no-llm", help="Operator bugs only, no proofs."),
    no_cache: bool = typer.Option(False, "--no-cache", help="Do not reuse cached LLM replies."),
    repo: Path = typer.Option(Path("."), "--repo", help="Repository to check."),
) -> None:
    """Check the uncommitted change in a repository, outside Claude Code."""
    _utf8()
    console = Console()
    root = repo_root(repo.resolve())
    if root is None:
        console.print("Not a git repository.")
        raise typer.Exit(2)
    cfg = load_config(root)
    if no_cache:
        cfg.llm.cache = False
    try:
        base_tree = resolve_tree(root, base)
    except GitError:
        if base != "HEAD":
            console.print(f"Cannot find {escape(base)}.")
            raise typer.Exit(2)
        base_tree = empty_tree(root)
    cs = compute_changeset(root, base_tree, cfg)
    if not cs.source_files() and not cs.test_files():
        console.print(f"No Python changes against {escape(base)}.")
        raise typer.Exit(0)
    events = EventLog(root / ".saboteur" / "runs")
    intent = TaskIntent(requirements_text=request, change_kind=change_kind(request))
    v = asyncio.run(run_check(root, cfg, cs, intent=intent, session=None, llm=make_llm(root, cfg, events),
                              events=events, use_llm=not no_llm))
    if json_out:
        sys.stdout.write(v.model_dump_json(indent=2) + "\n")
    else:
        render(console, v)
    raise typer.Exit(1 if v.decision == Decision.BLOCK else 0)
