"""Claude Code hook handlers. Stop never raises and never blocks on Saboteur's own errors."""
from __future__ import annotations

import asyncio
import os
import traceback
from pathlib import Path

from saboteur.config import load_config
from saboteur.events import EventLog
from saboteur.gate import change_gate, claim_gate
from saboteur.gitsnap import GitError, empty_tree, pin, read_pin, repo_root, resolve_tree, snapshot_tree
from saboteur.intent import last_assistant_text, read_intent
from saboteur.models import Decision
from saboteur.pipeline import make_llm, run_check
from saboteur.scope import compute_changeset
from saboteur.session import load_session, save_session
from saboteur.verdict import FEEDBACK_END, feedback_text, plural, system_message


def _root(payload: dict) -> Path | None:
    return repo_root(Path(payload.get("cwd") or os.getcwd()))


def _head_or_empty(root: Path) -> str:
    try:
        return resolve_tree(root, "HEAD")
    except GitError:
        return empty_tree(root)


def handle_session_start(payload: dict) -> None:
    root = _root(payload)
    if root is None:
        return
    sid = str(payload.get("session_id") or "default")
    if payload.get("source") == "startup" or read_pin(root, sid) is None:
        tree = snapshot_tree(root)
        pin(root, sid, tree)
        st = load_session(root, sid)
        st.base_tree, st.rounds_this_request, st.open_holes, st.last_checked_hash = tree, 0, [], None
        save_session(root, st)


async def _stop(payload: dict) -> dict | None:
    root = _root(payload)
    if root is None:
        return None
    cfg = load_config(root)
    sid = str(payload.get("session_id") or "default")
    active = bool(payload.get("stop_hook_active"))
    transcript = Path(payload["transcript_path"]) if payload.get("transcript_path") else None
    message = payload.get("last_assistant_message") or last_assistant_text(transcript)

    gate = claim_gate(message, payload, cfg.gate.claim_patterns)
    if not gate.run:
        return None
    st = load_session(root, sid)
    if not active:
        st.rounds_this_request, st.open_holes = 0, []

    cs = compute_changeset(root, read_pin(root, sid) or _head_or_empty(root), cfg)
    change = change_gate(cs, st)
    if not change.run:
        if change.reason == "already checked" and active and st.open_holes \
                and st.rounds_this_request < cfg.saboteur.max_rounds:
            st.rounds_this_request += 1
            save_session(root, st)
            n = len(st.open_holes)
            return {"decision": "block", "reason": (
                f"Saboteur: nothing changed since the last check, so {n} proven {plural(n, 'hole')} "
                f"{'is' if n == 1 else 'are'} still open.\n" + FEEDBACK_END.format(path=st.last_report or "(not written)"))}
        save_session(root, st)
        return None

    events = EventLog(root / ".saboteur" / "runs")
    events.emit("gate.decision", {"claim": gate.reason, "change": change.reason, "round": st.rounds_this_request + 1})
    v = await run_check(root, cfg, cs, intent=read_intent(transcript, message), session=st,
                        llm=make_llm(root, cfg, events), events=events)
    st.last_checked_hash, st.last_report = cs.hash, v.report_path

    if v.decision == Decision.BLOCK:
        st.rounds_this_request += 1
        if st.rounds_this_request > cfg.saboteur.max_rounds:
            st.open_holes = []
            save_session(root, st)
            return {"systemMessage": system_message(v) + f" · not blocking again after {cfg.saboteur.max_rounds} rounds"}
        st.open_holes = v.holes
        save_session(root, st)
        return {"decision": "block", "reason": feedback_text(v, v.report_path, cfg.feedback.include_proof_tests)}
    st.open_holes = []
    save_session(root, st)
    if v.decision == Decision.SKIP:
        return None
    return {"systemMessage": system_message(v)}


def log_error(payload: dict) -> None:
    try:
        root = _root(payload) or Path.cwd()
        p = root / ".saboteur" / "last-error.log"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(traceback.format_exc(), encoding="utf-8")
    except Exception:  # noqa: BLE001 - logging must never raise
        pass


def handle_stop(payload: dict) -> dict | None:
    try:
        return asyncio.run(_stop(payload))
    except Exception as e:  # noqa: BLE001 - fail open for the workflow (spec §7)
        log_error(payload)
        return {"systemMessage": f"Saboteur hit an internal error and did not check this change "
                                 f"({type(e).__name__}). Details: .saboteur/last-error.log"}
