from __future__ import annotations

import os
from pathlib import Path


def norm(path: str | Path) -> str:
    """The one way Saboteur compares paths: real path, case-normalised on Windows."""
    return os.path.normcase(os.path.realpath(str(path)))
