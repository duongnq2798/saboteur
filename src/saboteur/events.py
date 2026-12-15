"""Append-only JSONL event log, one per run. Readers ignore unknown types."""
from __future__ import annotations

import json
import re
import threading
import time
import uuid
from pathlib import Path

_SENSITIVE_KEY = re.compile(r"(?i)api[_-]?key|authorization|token|secret|password")
# "key: value" or "key=value" inside free text; also consumes an optional "Bearer " prefix before the value.
_KEY_VALUE = re.compile(r'(?i)((?:api[_-]?key|authorization|token|secret|password)"?\s*[:=]\s*"?)(?:Bearer\s+)?([^\s",}]+)')
_TOKEN = re.compile(r"\bsk-[A-Za-z0-9_-]{8,}|fw_[A-Za-z0-9]{10,}")


def _scrub_text(s: str) -> str:
    return _TOKEN.sub("[redacted]", _KEY_VALUE.sub(r"\1[redacted]", s))


def redact(obj, key: str | None = None):
    """Structural redaction: string values under sensitive keys are replaced; other strings get a token scan.
    Non-string values (null, numbers, bools) pass through untouched, so serialized output stays valid JSON."""
    if isinstance(obj, dict):
        return {k: redact(v, str(k)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [redact(v, key) for v in obj]
    if isinstance(obj, str):
        if key is not None and _SENSITIVE_KEY.search(key):
            return "[redacted]"
        return _scrub_text(obj)
    return obj


class EventLog:
    def __init__(self, runs_dir: Path, run_id: str | None = None):
        self.run_id = run_id or time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:4]
        self.dir = Path(runs_dir) / self.run_id
        self.dir.mkdir(parents=True, exist_ok=True)
        self.path = self.dir / "events.jsonl"
        self._seq = 0
        self._lock = threading.Lock()

    def emit(self, type: str, data: dict | None = None, parent_id: int | None = None) -> int:
        with self._lock:
            self._seq += 1
            envelope = {"v": 1, "run_id": self.run_id, "seq": self._seq, "ts": round(time.time(), 3),
                        "type": type, "parent_id": parent_id, "data": data or {}}
            # Normalize to plain JSON types first, then redact structurally, then serialize.
            plain = json.loads(json.dumps(envelope, ensure_ascii=False, default=str))
            line = json.dumps(redact(plain), ensure_ascii=False)
            with open(self.path, "a", encoding="utf-8", newline="\n") as fh:
                fh.write(line + "\n")
            return self._seq


def read_events(path: Path) -> list[dict]:
    out = []
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    continue
    except OSError:
        return []
    return out
