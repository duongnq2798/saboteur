from saboteur.models import Mutant, MutantSource
from saboteur.mutate.validate import validate_mutant

ORIG = (
    "import logging\n"                                         # 1
    "log = logging.getLogger(__name__)\n"                      # 2
    "\n"                                                       # 3
    "\n"                                                       # 4
    "def shipping(total: int) -> int:\n"                       # 5
    '    """Shipping cost."""\n'                               # 6
    "    if total < 0:\n"                                      # 7
    '        raise ValueError("bad total")\n'                  # 8
    '    log.info("shipping for %s", total)\n'                 # 9
    "    return 0 if total >= 40 else 5\n"                     # 10
)
CHANGED = [5, 6, 7, 8, 9, 10]


def mk(old, new, line):
    return Mutant(id="m-x", path="p.py", function_key="p.py::shipping", start_line=line, end_line=line,
                  original_snippet=old, mutated_snippet=new, mutated_source=ORIG.replace(old, new),
                  bug_description="d", source=MutantSource.LLM)


def test_real_behaviour_change_is_valid():
    assert validate_mutant(mk(">= 40", "> 40", 10), ORIG, CHANGED, set()) is None


def test_outside_the_change_is_rejected():
    assert validate_mutant(mk(">= 40", "> 40", 10), ORIG, [7], set()) == "outside the change"


def test_unparsable_is_rejected():
    assert validate_mutant(mk("if total < 0:", "if total < 0", 7), ORIG, CHANGED, set()) == "does not parse"


def test_docstring_message_and_annotation_only_are_rejected():
    for old, new, line in [
        ('"""Shipping cost."""', '"""Delivery cost."""', 6),
        ('"bad total"', '"total is bad"', 8),
        ('"shipping for %s"', '"cost for %s"', 9),
        ("total: int) -> int", "total: float) -> float", 5),
    ]:
        reason = validate_mutant(mk(old, new, line), ORIG, CHANGED, set())
        assert reason == "no behaviour change (docstring, message or annotation only)", (old, reason)


def test_new_undefined_name_is_rejected():
    reason = validate_mutant(mk(">= 40", ">= limit", 10), ORIG, CHANGED, set())
    assert reason == "uses an undefined name: limit"


def test_duplicate_is_rejected():
    seen: set[str] = set()
    assert validate_mutant(mk(">= 40", "> 40", 10), ORIG, CHANGED, seen) is None
    assert validate_mutant(mk(">= 40", "> 40", 10), ORIG, CHANGED, seen) == "duplicate"


def test_no_change_is_rejected():
    assert validate_mutant(mk(">= 40", ">= 40", 10), ORIG, CHANGED, set()) == "no change"
