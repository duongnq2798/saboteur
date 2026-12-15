"""Run only when the agent claims it is done, is not asking a question, and the change is new."""
from __future__ import annotations

import re
from dataclasses import dataclass

from saboteur.models import ChangeSet
from saboteur.session import SessionState

DEFAULT_CLAIMS = [
    r"\b(done|finished|completed?|implemented|fixed|resolved|ready (for review|to merge)|all set)\b",
    r"\b(all )?(the )?tests? (now )?(pass|passes|passed|passing|are passing|are green)\b",
    r"(xong|hoàn (thành|tất)|đã (sửa|thêm|cài đặt|triển khai)|chạy (qua|pass))",
]


@dataclass
class GateDecision:
    run: bool
    reason: str


def claim_gate(message: str | None, payload: dict, patterns: str | list[str]) -> GateDecision:
    msg = (message or "").strip()
    if not msg:
        return GateDecision(False, "no final message")
    if payload.get("background_tasks"):
        return GateDecision(False, "background tasks still running")
    last_line = [ln for ln in msg.splitlines() if ln.strip()][-1].rstrip()
    if last_line.endswith(("?", "？")):
        return GateDecision(False, "the agent asked a question")
    pats = DEFAULT_CLAIMS if patterns == "default" else list(patterns)
    if not any(re.search(p, msg, re.IGNORECASE) for p in pats):
        return GateDecision(False, "no completion claim")
    return GateDecision(True, "completion claim")


def change_gate(cs: ChangeSet, session: SessionState) -> GateDecision:
    if not cs.source_files() and not cs.test_files():
        return GateDecision(False, "no Python changes")
    if session.last_checked_hash == cs.hash:
        return GateDecision(False, "already checked")
    return GateDecision(True, "changed")
