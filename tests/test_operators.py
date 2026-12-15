import ast

from helpers import PRICING, changeset_after, make_shop_repo

from saboteur.config import Config
from saboteur.mutate.operators import generate_operator_mutants
from saboteur.mutate.textedit import replace_span
from saboteur.mutate.validate import validate_mutant

SHIP_40 = PRICING.replace(">= 50", ">= 40")


def muts_for(tmp_path, new_source, cfg=None):
    repo = make_shop_repo(tmp_path)
    cs = changeset_after(repo, {"src/shop/pricing.py": new_source})
    return cs, generate_operator_mutants(cs, cfg or Config())


def test_replace_span_uses_byte_offsets():
    src = "a = 'é' + b\nc = 1\n"
    col = len("a = 'é' + ".encode("utf-8"))
    assert replace_span(src, 1, col, 1, col + 1, "z") == "a = 'é' + z\nc = 1\n"


def test_comparison_flip_on_the_changed_line(tmp_path):
    cs, ms = muts_for(tmp_path, SHIP_40)
    snippets = {m.mutated_snippet.strip() for m in ms}
    assert "return 0 if (total > 40) else 5" in snippets
    assert "return None" in snippets
    assert all(m.function_key == "src/shop/pricing.py::shipping" and m.start_line == 8 for m in ms)
    assert all(m.original_snippet == "    return 0 if total >= 40 else 5" for m in ms)
    for m in ms:
        ast.parse(m.mutated_source)
        assert m.bug_description and "\n" not in m.bug_description


def test_unchanged_functions_get_no_bugs(tmp_path):
    cs, ms = muts_for(tmp_path, SHIP_40)
    assert not any(m.start_line <= 4 for m in ms)


def test_offsets_survive_non_ascii_text(tmp_path):  # Review Focus 2
    line = '    note = "giảm giá 🎁"; return 0 if total >= 40 else 5'
    cs, ms = muts_for(tmp_path, PRICING.replace("    return 0 if total >= 50 else 5", line))
    snippets = {m.mutated_snippet for m in ms}
    assert '    note = "giảm giá 🎁"; return 0 if (total > 40) else 5' in snippets
    for m in ms:
        ast.parse(m.mutated_source)
        assert '"giảm giá 🎁"' in m.mutated_source


def test_if_body_and_negation(tmp_path):
    cs, ms = muts_for(tmp_path, PRICING.replace("if total > 100:", "if total >= 100:"))
    snippets = {m.mutated_snippet.strip() for m in ms}
    assert "if (not total >= 100):" in snippets  # ast.unparse drops parentheses that `not` does not need
    assert any(m.mutated_snippet.strip().endswith("pass") for m in ms)
    new_source = cs.file("src/shop/pricing.py").new_content
    changed = cs.file("src/shop/pricing.py").changed_lines
    seen: set[str] = set()
    body = [m for m in ms if m.lens == "if_body"]
    assert body
    assert [validate_mutant(m, new_source, changed, seen) for m in body] == [None] * len(body)


def test_cap_per_function(tmp_path):
    cfg = Config()
    cfg.mutate.max_per_function = 2
    cs, ms = muts_for(tmp_path, SHIP_40, cfg)
    assert len(ms) == 2
    assert ms[0].mutated_snippet.strip() == "return 0 if (total > 40) else 5"  # comparisons come first
