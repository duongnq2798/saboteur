"""Deterministic planted bugs on changed lines."""
from __future__ import annotations

import ast
import copy
from dataclasses import dataclass

from saboteur.config import Config
from saboteur.models import ChangedFile, ChangedFunction, ChangeSet, Mutant, MutantSource, mutant_id
from saboteur.mutate.textedit import replace_span, snippets

CMP_SWAP = {
    ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq,
    ast.Is: ast.IsNot, ast.IsNot: ast.Is, ast.In: ast.NotIn, ast.NotIn: ast.In,
}
BIN_SWAP = {
    ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Div, ast.Div: ast.Mult,
    ast.FloorDiv: ast.Mult, ast.Mod: ast.FloorDiv, ast.Pow: ast.Mult,
}
PRIORITY = {"compare": 0, "boolop": 1, "not": 1, "return": 2, "raise": 3, "if_body": 4, "negate": 5,
            "constant": 6, "binop": 7}
_WRAP = (ast.Compare, ast.BinOp, ast.BoolOp, ast.UnaryOp, ast.IfExp, ast.Lambda, ast.NamedExpr)


@dataclass
class _Edit:
    kind: str
    lineno: int
    col: int
    end_lineno: int
    end_col: int
    text: str
    what: str
    anchor: tuple[int, int] | None = None  # lines that make this edit "on the change"; default: its own span

    def lines(self) -> set[int]:
        a, b = self.anchor or (self.lineno, self.end_lineno)
        return set(range(a, b + 1))


def _expr(node: ast.AST) -> str:
    text = ast.unparse(node)
    return f"({text})" if isinstance(node, _WRAP) else text


def _edit(kind: str, node: ast.AST, text: str, what: str) -> _Edit:
    return _Edit(kind, node.lineno, node.col_offset, node.end_lineno, node.end_col_offset, text, what)


def _edits(tree: ast.AST) -> list[_Edit]:
    out: list[_Edit] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            for i, op in enumerate(node.ops):
                new_op = CMP_SWAP.get(type(op))
                if new_op:
                    n2 = copy.deepcopy(node)
                    n2.ops[i] = new_op()
                    out.append(_edit("compare", node, _expr(n2),
                                     f"The check `{ast.unparse(node)}` was changed to `{ast.unparse(n2)}`."))
        elif isinstance(node, ast.BoolOp):
            n2 = copy.deepcopy(node)
            n2.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
            out.append(_edit("boolop", node, _expr(n2),
                             f"`{ast.unparse(node)}` was changed to `{ast.unparse(n2)}`."))
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            out.append(_edit("not", node, _expr(node.operand), f"The `not` in `{ast.unparse(node)}` was dropped."))
        elif isinstance(node, ast.BinOp):
            new_op = BIN_SWAP.get(type(node.op))
            if new_op:
                n2 = copy.deepcopy(node)
                n2.op = new_op()
                out.append(_edit("binop", node, _expr(n2),
                                 f"The calculation `{ast.unparse(node)}` was changed to `{ast.unparse(n2)}`."))
        elif isinstance(node, ast.Constant) and type(node.value) in (int, float):
            v = node.value
            if v != 0:
                out.append(_edit("constant", node, "0", f"The number {v!r} was changed to 0."))
            out.append(_edit("constant", node, repr(v + 1), f"The number {v!r} was changed to {v + 1!r}."))
        elif isinstance(node, (ast.If, ast.While)):
            neg = ast.UnaryOp(op=ast.Not(), operand=node.test)
            out.append(_edit("negate", node.test, _expr(neg),
                             f"The condition `{ast.unparse(node.test)}` was reversed."))
            if isinstance(node, ast.If) and not (len(node.body) == 1 and isinstance(node.body[0], ast.Pass)):
                first, last = node.body[0], node.body[-1]
                out.append(_Edit("if_body", first.lineno, first.col_offset, last.end_lineno, last.end_col_offset,
                                 "pass", f"The steps under `if {ast.unparse(node.test)}` were skipped.",
                                 anchor=(node.lineno, last.end_lineno)))
        elif isinstance(node, ast.Return) and node.value is not None and not (
            isinstance(node.value, ast.Constant) and node.value.value is None
        ):
            out.append(_edit("return", node, "return None", f"`{ast.unparse(node)}` was changed to `return None`."))
        elif isinstance(node, ast.Raise):
            out.append(_edit("raise", node, "pass", f"`{ast.unparse(node)}` was removed, so no error is raised."))
    return out


def _mutant(f: ChangedFile, fn: ChangedFunction, source: str, e: _Edit) -> Mutant:
    mutated = replace_span(source, e.lineno, e.col, e.end_lineno, e.end_col, e.text)
    start, end = e.anchor or (e.lineno, e.end_lineno)
    orig, mut = snippets(source, mutated, start, end)
    return Mutant(
        id=mutant_id(f.path, start, orig, mut), path=f.path, function_key=fn.key,
        start_line=start, end_line=end, original_snippet=orig, mutated_snippet=mut,
        mutated_source=mutated, bug_description=e.what, source=MutantSource.OPERATOR, lens=e.kind,
    )


def generate_operator_mutants(cs: ChangeSet, cfg: Config) -> list[Mutant]:
    out: list[Mutant] = []
    for f in cs.source_files():
        source = f.new_content or ""
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        edits = _edits(tree)
        for fn in (x for x in cs.functions if x.path == f.path):
            changed = set(fn.changed_lines)
            mine = [
                e for e in edits
                if fn.start <= e.lineno and e.end_lineno <= fn.end and changed & e.lines()
            ]
            mine.sort(key=lambda e: (PRIORITY[e.kind], e.lineno, e.col))
            out.extend(_mutant(f, fn, source, e) for e in mine[: cfg.mutate.max_per_function])
    return out
