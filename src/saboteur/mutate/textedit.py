"""Source edits at AST positions. ast reports columns as UTF-8 byte offsets."""
from __future__ import annotations


def _char_offset(lines: list[str], lineno: int, byte_col: int) -> int:
    line = lines[lineno - 1]
    before = sum(len(ln) + 1 for ln in lines[: lineno - 1])
    return before + len(line.encode("utf-8")[:byte_col].decode("utf-8", "replace"))


def replace_span(source: str, lineno: int, col: int, end_lineno: int, end_col: int, text: str) -> str:
    lines = source.split("\n")
    start = _char_offset(lines, lineno, col)
    end = _char_offset(lines, end_lineno, end_col)
    return source[:start] + text + source[end:]


def snippets(source: str, mutated: str, lineno: int, end_lineno: int) -> tuple[str, str]:
    """The whole original lines lineno..end_lineno and the lines that replaced them."""
    old = source.split("\n")
    new = mutated.split("\n")
    n_new = (end_lineno - lineno + 1) + (len(new) - len(old))
    return "\n".join(old[lineno - 1:end_lineno]), "\n".join(new[lineno - 1:lineno - 1 + n_new])
