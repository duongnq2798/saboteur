"""Per-session state in .saboteur/sessions/<id>.json. Rounds are counted per user request."""
from __future__ import annotations

import os
import re
from pathlib import Path

from pydantic import BaseModel, ValidationError

from saboteur.models import Hole


class SessionState(BaseModel):
    session_id: str
    base_tree: str | None = None
    rounds_this_request: int = 0
    last_checked_hash: str | None = None
    last_report: str | None = None
    open_holes: list[Hole] = []


def _path(repo: Path, session_id: str) -> Path:
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", session_id)[:100] or "default"
    return Path(repo) / ".saboteur" / "sessions" / f"{safe}.json"


def load_session(repo: Path, session_id: str) -> SessionState:
    p = _path(repo, session_id)
    try:
        return SessionState.model_validate_json(p.read_text(encoding="utf-8"))
    except (OSError, ValueError, ValidationError):
        return SessionState(session_id=session_id)


def save_session(repo: Path, state: SessionState) -> None:
    p = _path(repo, state.session_id)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(state.model_dump_json(indent=2), encoding="utf-8", newline="\n")
    os.replace(tmp, p)
