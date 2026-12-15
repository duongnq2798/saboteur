import asyncio
import json
from types import SimpleNamespace

from helpers import PRICING, changeset_after, make_shop_repo

from saboteur.config import Config, LLMSection
from saboteur.llm import Budget, LLMClient
from saboteur.models import MutantSource, TaskIntent
from saboteur.mutate.llm_mutants import LLMBug, apply_bug, build_prompt, generate_llm_mutants

SHIP_40 = PRICING.replace(">= 50", ">= 40")


def cs_for(tmp_path):
    repo = make_shop_repo(tmp_path)
    return changeset_after(repo, {"src/shop/pricing.py": SHIP_40})


def fixed_transport(text):
    async def create(**kw):
        return SimpleNamespace(model="m", choices=[SimpleNamespace(message=SimpleNamespace(content=text))], usage=None)
    return create


def test_apply_bug_exact_reindented_and_substring(tmp_path):
    cs = cs_for(tmp_path)
    exact = apply_bug(LLMBug(function="shipping", original="    return 0 if total >= 40 else 5",
                             mutated="    return 0 if total > 40 else 5", description="d"), cs)
    assert exact is not None and "return 0 if total > 40 else 5" in exact[1]
    loose = apply_bug(LLMBug(function="shipping", original="return 0 if total >= 40 else 5",
                             mutated="return 0 if total > 40 else 5", description="d"), cs)
    assert loose is not None and "\n    return 0 if total > 40 else 5\n" in loose[1]
    sub = apply_bug(LLMBug(function="shipping", original="total >= 40", mutated="total > 41", description="d"), cs)
    assert sub is not None and "return 0 if total > 41 else 5" in sub[1] and (sub[2], sub[3]) == (8, 8)
    assert apply_bug(LLMBug(function="shipping", original="nope", mutated="x", description="d"), cs) is None
    assert apply_bug(LLMBug(function="discount", original="total > 100", mutated="total > 1", description="d"), cs) is None


def test_prompt_contains_request_function_tests_and_lens(tmp_path):
    cs = cs_for(tmp_path)
    msgs = build_prompt(cs, TaskIntent(requirements_text="Free shipping from 40"), "def test_x(): ...", "boundary", 4)
    user = msgs[-1]["content"]
    for part in ("Free shipping from 40", "def shipping(total):", "def test_x(): ...", "boundary"):
        assert part in user


def test_generate_turns_replies_into_mutants(tmp_path):
    cs = cs_for(tmp_path)
    reply = json.dumps({"bugs": [{
        "path": "src/shop/pricing.py", "function": "shipping",
        "original": "return 0 if total >= 40 else 5", "mutated": "return 0 if total > 40 else 5",
        "description": "An order of exactly 40 pays shipping.", "violated_requirement": "Free shipping from 40",
    }]})
    llm = LLMClient(LLMSection(cache=False), None, Budget(60, 0.4), transport=fixed_transport(reply))
    ms, degraded = asyncio.run(generate_llm_mutants(cs, TaskIntent(), "tests", llm, Config()))
    assert not degraded and len(ms) == len(Config().mutate.lenses)
    m = ms[0]
    assert m.source == MutantSource.LLM and m.lens in Config().mutate.lenses and m.llm_call_id
    assert m.violated_requirement == "Free shipping from 40" and m.function_key == "src/shop/pricing.py::shipping"


def test_garbage_replies_degrade(tmp_path):
    cs = cs_for(tmp_path)
    llm = LLMClient(LLMSection(cache=False), None, Budget(60, 0.4), transport=fixed_transport("no json"))
    ms, degraded = asyncio.run(generate_llm_mutants(cs, TaskIntent(), "tests", llm, Config()))
    assert ms == [] and degraded


def test_deadline_in_the_past_returns_quickly_and_degraded(tmp_path):
    import time

    cs = cs_for(tmp_path)

    async def slow(**kw):
        await asyncio.sleep(30)

    llm = LLMClient(LLMSection(cache=False), None, Budget(60, 0.4), transport=slow)
    t0 = time.monotonic()
    ms, degraded = asyncio.run(generate_llm_mutants(cs, TaskIntent(), "tests", llm, Config(),
                                                    deadline=time.monotonic() - 1))
    assert ms == [] and degraded and time.monotonic() - t0 < 5
