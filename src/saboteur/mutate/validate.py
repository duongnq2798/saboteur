"""Reject planted bugs that cannot change behaviour or cannot run."""
from __future__ import annotations

import ast
import builtins
from functools import lru_cache

from saboteur.models import Mutant

LOG_FUNCS = {"debug", "info", "warning", "warn", "error", "exception", "critical", "log", "print"}
_BUILTINS = set(dir(builtins)) | {"__name__", "__file__", "__doc__", "__package__", "__spec__"}


def _blank_strings(node: ast.AST) -> None:
    for sub in ast.walk(node):
        if isinstance(sub, ast.JoinedStr):
            sub.values = []
        elif isinstance(sub, ast.Constant) and isinstance(sub.value, str):
            sub.value = ""


class _Normalize(ast.NodeTransformer):
    def _strip_doc(self, node):
        body = getattr(node, "body", None)
        if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                and isinstance(body[0].value.value, str):
            node.body = body[1:] or [ast.Pass()]
        return node

    def visit_Module(self, node):
        self._strip_doc(node)
        self.generic_visit(node)
        return node

    def visit_ClassDef(self, node):
        self._strip_doc(node)
        self.generic_visit(node)
        return node

    def visit_FunctionDef(self, node):
        self._strip_doc(node)
        node.returns = None
        self.generic_visit(node)
        return node

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_arg(self, node):
        node.annotation = None
        return node

    def visit_AnnAssign(self, node):
        node.annotation = ast.Constant(value=None)
        self.generic_visit(node)
        return node

    def visit_Raise(self, node):
        self.generic_visit(node)
        _blank_strings(node)
        return node

    def visit_Call(self, node):
        self.generic_visit(node)
        f = node.func
        name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
        if name in LOG_FUNCS:
            for arg in [*node.args, *node.keywords]:
                _blank_strings(arg)
        return node


@lru_cache(maxsize=256)
def normalized_dump(source: str) -> str:
    tree = _Normalize().visit(ast.parse(source))
    return ast.dump(tree, annotate_fields=False, include_attributes=False)


def _names(tree: ast.AST) -> tuple[set[str], set[str]]:
    loads: set[str] = set()
    defined: set[str] = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Name):
            (loads if isinstance(n.ctx, ast.Load) else defined).add(n.id)
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            defined.add(n.name)
        elif isinstance(n, ast.arg):
            defined.add(n.arg)
        elif isinstance(n, ast.alias):
            defined.add((n.asname or n.name).split(".")[0])
        elif isinstance(n, ast.ExceptHandler) and n.name:
            defined.add(n.name)
    return loads, defined


def _has_star_import(tree: ast.AST) -> bool:
    return any(isinstance(n, ast.ImportFrom) and any(a.name == "*" for a in n.names) for n in ast.walk(tree))


def validate_mutant(m: Mutant, original_source: str, changed_lines: list[int], seen: set[str]) -> str | None:
    if not set(range(m.start_line, m.end_line + 1)) & set(changed_lines):
        return "outside the change"
    if m.mutated_source == original_source:
        return "no change"
    try:
        mutated_tree = ast.parse(m.mutated_source)
    except SyntaxError:
        return "does not parse"
    original_tree = ast.parse(original_source)
    key = normalized_dump(m.mutated_source)
    if key == normalized_dump(original_source):
        return "no behaviour change (docstring, message or annotation only)"
    if not _has_star_import(original_tree):
        o_loads, o_defined = _names(original_tree)
        m_loads, m_defined = _names(mutated_tree)
        new = sorted(m_loads - o_loads - o_defined - m_defined - _BUILTINS)
        if new:
            return "uses an undefined name: " + ", ".join(new)
    if key in seen:
        return "duplicate"
    seen.add(key)
    return None
