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


_QUESTION_TAIL = re.compile(r"[?？][\s)\]}*_\"'`>”’»]*$")


def _matches(msg: str, pattern: str) -> bool:
    try:
        return re.search(pattern, msg, re.IGNORECASE) is not None
    except re.error:
        return False


def claim_gate(message: str | None, payload: dict, patterns: str | list[str]) -> GateDecision:
    msg = (message or "").strip()
    if not msg:
        return GateDecision(False, "no final message")
    if payload.get("background_tasks"):
        return GateDecision(False, "background tasks still running")
    last_line = [ln for ln in msg.splitlines() if ln.strip()][-1].rstrip()
    if _QUESTION_TAIL.search(last_line):
        return GateDecision(False, "the agent asked a question")
    if patterns == "default":
        pats = DEFAULT_CLAIMS
    elif isinstance(patterns, str):
        pats = [patterns]
    else:
        pats = list(patterns)
    if not any(_matches(msg, p) for p in pats):
        return GateDecision(False, "no completion claim")
    return GateDecision(True, "completion claim")


def change_gate(cs: ChangeSet, session: SessionState) -> GateDecision:
    if not cs.source_files() and not cs.test_files():
        return GateDecision(False, "no Python changes")
    if session.last_checked_hash == cs.hash:
        return GateDecision(False, "already checked")
    return GateDecision(True, "changed")
