"""Append-only JSONL event log, one per run. Readers ignore unknown types."""
from __future__ import annotations

import json
import re
import threading
import time
import uuid
from pathlib import Path

_KEY_FIELD = re.compile(r'(?i)("?[a-z_-]*(?:api[_-]?key|authorization|token|secret|password)"?\s*[:=]\s*"?)([^\s",}]+)')
_FW_KEY = re.compile(r"\bfw_[A-Za-z0-9]{10,}")


def _redact(line: str) -> str:
    return _FW_KEY.sub("[redacted]", _KEY_FIELD.sub(r"\1[redacted]", line))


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
            line = _redact(json.dumps(envelope, ensure_ascii=False, default=str))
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
