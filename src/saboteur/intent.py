"""What the user asked for, read from the Claude Code transcript. Fails soft: the format is internal."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Iterator

from saboteur.models import ChangeKind, TaskIntent

BUGFIX = re.compile(r"\b(fix|fixes|fixing|bug|bugs|broken|crash|crashes|error|regression|wrong|incorrect|fails?|failing)\b"
                    r"|sửa|lỗi", re.IGNORECASE)
FEATURE = re.compile(r"\b(add|adds|adding|implement|create|build|support|new|feature|introduce|allow|enable)\b"
                     r"|thêm|tạo|hỗ trợ|tính năng|triển khai", re.IGNORECASE)
REFACTOR = re.compile(r"\b(refactor|rename|clean ?up|reorgani[sz]e|restructure|simplify|move|extract)\b"
                      r"|tái cấu trúc|đổi tên|dọn", re.IGNORECASE)
_SKIP_PREFIXES = ("<command-", "<local-command", "<system-reminder", "Stop hook feedback", 'Saboteur blocked "done"')


def change_kind(text: str) -> ChangeKind:
    if BUGFIX.search(text):
        return ChangeKind.BUGFIX
    if REFACTOR.search(text) and not FEATURE.search(text):
        return ChangeKind.REFACTOR
    if FEATURE.search(text):
        return ChangeKind.FEATURE
    if REFACTOR.search(text):
        return ChangeKind.REFACTOR
    return ChangeKind.UNKNOWN


def _entries(path: Path | None) -> Iterator[dict]:
    if path is None:
        return
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                if isinstance(e, dict):
                    yield e
    except (OSError, ValueError):
        return


def _text(content) -> str | None:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            return None
        texts = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
        return "\n".join(t for t in texts if t) or None
    return None


def last_user_prompt(path: Path | None) -> str:
    last = ""
    for e in _entries(path):
        if e.get("type") != "user" or e.get("isMeta"):
            continue
        t = _text((e.get("message") or {}).get("content"))
        if t and not t.lstrip().startswith(_SKIP_PREFIXES):
            last = t
    return last


def last_assistant_text(path: Path | None) -> str:
    last = ""
    for e in _entries(path):
        if e.get("type") == "assistant":
            t = _text((e.get("message") or {}).get("content"))
            if t:
                last = t
    return last


def read_intent(transcript_path: Path | None, last_message: str | None) -> TaskIntent:
    request = last_user_prompt(transcript_path)[:4000]
    claims = last_message if last_message is not None else last_assistant_text(transcript_path)
    return TaskIntent(requirements_text=request, claims=(claims or "")[:4000], change_kind=change_kind(request))
