import asyncio
import os
from types import SimpleNamespace

import pytest
from pydantic import BaseModel

from saboteur.config import LLMSection
from saboteur.llm import Budget, BudgetExceeded, LLMClient, LLMUnavailable, parse_json


class Bugs(BaseModel):
    bugs: list[str]


def transport(replies, seen):
    async def create(**kw):
        seen.append(kw)
        text = replies.pop(0) if len(replies) > 1 else replies[0]
        return SimpleNamespace(
            model="accounts/fireworks/models/served-test",
            choices=[SimpleNamespace(message=SimpleNamespace(content=text))],
            usage=SimpleNamespace(prompt_tokens=11, completion_tokens=7),
        )
    return create


def client(tmp_path, replies, seen, cfg=None, budget=None, calls=None):
    return LLMClient(cfg or LLMSection(), tmp_path / "cache", budget or Budget(60, 0.4),
                     on_call=(calls.append if calls is not None else None), transport=transport(replies, seen))


MSG = [{"role": "user", "content": "plant bugs"}]


def test_parse_json_strips_thinking_and_fences_and_wraps_lists():
    assert parse_json('<think>hmm {"x"}</think>\n```json\n{"bugs": ["a"]}\n```', Bugs).bugs == ["a"]
    assert parse_json('Sure! ["a", "b"] done', Bugs).bugs == ["a", "b"]
    with pytest.raises(ValueError):
        parse_json("no json here", Bugs)


def test_complete_json_records_served_model_and_emits(tmp_path):
    seen, calls = [], []
    c = client(tmp_path, ['{"bugs": ["a"]}'], seen, calls=calls)
    res = asyncio.run(c.complete_json("mutate:boundary", "generate", MSG, Bugs))
    assert res.parsed.bugs == ["a"] and res.served_model.endswith("served-test")
    assert (res.tokens_in, res.tokens_out, res.cached, res.error) == (11, 7, False, None)
    assert seen[0]["model"] == "auto"
    rf = seen[0]["response_format"]
    assert rf["type"] == "json_schema" and rf["json_schema"]["name"] == "Bugs"
    assert [r.purpose for r in calls] == ["mutate:boundary"]


def test_cache_hit_skips_the_network(tmp_path):
    seen = []
    c = client(tmp_path, ['{"bugs": ["a"]}'], seen)
    asyncio.run(c.complete_json("p", "generate", MSG, Bugs))
    again = asyncio.run(c.complete_json("p", "generate", MSG, Bugs))
    assert again.cached and again.parsed.bugs == ["a"] and len(seen) == 1


def test_one_repair_retry(tmp_path):
    seen = []
    c = client(tmp_path, ["not json", '{"bugs": ["b"]}'], seen)
    res = asyncio.run(c.complete_json("p", "generate", MSG, Bugs))
    assert res.parsed.bugs == ["b"] and len(seen) == 2
    assert "not valid JSON" in seen[1]["messages"][-1]["content"]


def test_budget_keeps_a_reserve_for_proofs():
    b = Budget(10, 0.4)
    assert sum(b.take("generate") for _ in range(10)) == 6
    assert sum(b.take("prove") for _ in range(10)) == 4


def test_budget_exceeded_raises(tmp_path):
    seen = []
    c = client(tmp_path, ['{"bugs": []}'], seen, budget=Budget(1, 0.0))
    asyncio.run(c.complete_json("p1", "generate", MSG, Bugs))
    with pytest.raises(BudgetExceeded):
        asyncio.run(c.complete_json("p2", "generate", [{"role": "user", "content": "other"}], Bugs))


def test_response_format_is_passed_when_configured(tmp_path):
    seen = []
    c = client(tmp_path, ['{"bugs": []}'], seen, cfg=LLMSection(response_format="json_object", cache=False))
    asyncio.run(c.complete_json("p", "generate", MSG, Bugs))
    assert seen[0]["response_format"] == {"type": "json_object"}


def test_without_key_the_client_is_unavailable(tmp_path, monkeypatch):
    monkeypatch.delenv("SABOTEUR_API_KEY", raising=False)
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    c = LLMClient(LLMSection(), None, Budget(60, 0.4))
    assert not c.available
    with pytest.raises(LLMUnavailable):
        asyncio.run(c.complete_json("p", "generate", MSG, Bugs))


@pytest.mark.live
def test_live_fireworks_round_trip(tmp_path):
    if not (os.environ.get("SABOTEUR_API_KEY") or os.environ.get("FIREWORKS_API_KEY")):
        pytest.skip("no key")
    c = LLMClient(LLMSection(cache=False), None, Budget(4, 0.0))
    res = asyncio.run(c.complete_json("live", "generate", [
        {"role": "system", "content": 'Reply with JSON only: {"bugs": ["..."]}'},
        {"role": "user", "content": "Name two bugs a shipping-cost function could have."},
    ], Bugs))
    assert res.error is None and res.parsed is not None and res.served_model


def test_empty_choices_become_an_error_result(tmp_path):
    async def create(**kw):
        return SimpleNamespace(model="m", choices=[], usage=None)

    calls = []
    c = LLMClient(LLMSection(cache=False), None, Budget(60, 0.4), on_call=calls.append, transport=create)
    res = asyncio.run(c.complete_json("t", "generate", MSG, Bugs))
    assert res.error and res.parsed is None and calls == [res]
