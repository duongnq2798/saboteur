"""Fireworks (OpenAI-compatible) client: budget, cache, JSON extraction, one repair retry."""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import re
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from pydantic import BaseModel, ValidationError

from saboteur.config import LLMSection


class BudgetExceeded(Exception):
    pass


class LLMUnavailable(Exception):
    pass


@dataclass
class Budget:
    max_calls: int
    prove_reserve: float
    used_generate: int = 0
    used_prove: int = 0

    def take(self, phase: str) -> bool:
        if self.used_generate + self.used_prove >= self.max_calls:
            return False
        if phase == "generate":
            if self.used_generate >= self.max_calls - int(self.max_calls * self.prove_reserve):
                return False
            self.used_generate += 1
        else:
            self.used_prove += 1
        return True


@dataclass
class LLMResult:
    call_id: str
    purpose: str
    served_model: str | None = None
    latency_ms: int = 0
    tokens_in: int | None = None
    tokens_out: int | None = None
    cached: bool = False
    parsed: Any = None
    error: str | None = None


_THINK = re.compile(r"<think>.*?</think>", re.S)
_FENCE = re.compile(r"```(?:json)?\s*(.*?)```", re.S)


def parse_json(text: str, schema: type[BaseModel]) -> BaseModel:
    t = _THINK.sub("", text or "")
    if "</think>" in t:
        t = t.split("</think>")[-1]
    t = t.strip()
    m = _FENCE.search(t)
    if m:
        t = m.group(1).strip()
    starts = [i for i in (t.find("{"), t.find("[")) if i >= 0]
    if not starts:
        raise ValueError("no JSON object in the reply")
    obj, _ = json.JSONDecoder().raw_decode(t[min(starts):])
    fields = list(schema.model_fields)
    if isinstance(obj, list) and len(fields) == 1:
        obj = {fields[0]: obj}
    return schema.model_validate(obj)


class LLMClient:
    def __init__(
        self,
        cfg: LLMSection,
        cache_dir: Path | None,
        budget: Budget,
        on_call: Callable[[LLMResult], None] | None = None,
        transport: Callable[..., Any] | None = None,
    ):
        self.cfg = cfg
        self.cache_dir = cache_dir if cfg.cache else None
        self.budget = budget
        self.on_call = on_call
        self._sem = asyncio.Semaphore(cfg.concurrency)
        key = os.environ.get(cfg.api_key_env) or os.environ.get("FIREWORKS_API_KEY")
        if transport is not None:
            self._create = transport
        elif key:
            from openai import AsyncOpenAI

            self._create = AsyncOpenAI(
                api_key=key, base_url=cfg.base_url, timeout=cfg.timeout_s, max_retries=1
            ).chat.completions.create
        else:
            self._create = None
        self.available = self._create is not None

    def _kwargs(self, messages: list[dict], schema: type[BaseModel]) -> dict:
        kw: dict = dict(model=self.cfg.model, messages=messages,
                        temperature=self.cfg.temperature, max_tokens=self.cfg.max_tokens)
        rf = self.cfg.response_format
        if rf == "json_object":
            kw["response_format"] = {"type": "json_object"}
        elif rf == "json_schema":
            kw["response_format"] = {"type": "json_schema",
                                     "json_schema": {"name": schema.__name__, "schema": schema.model_json_schema()}}
        elif rf == "json_object_schema":
            kw["response_format"] = {"type": "json_object", "schema": schema.model_json_schema()}
        return kw

    def _cache_path(self, messages: list[dict], schema: type[BaseModel]) -> Path | None:
        if self.cache_dir is None:
            return None
        key = json.dumps({"model": self.cfg.model, "messages": messages, "schema": schema.model_json_schema(),
                          "temperature": self.cfg.temperature}, sort_keys=True, ensure_ascii=False)
        return self.cache_dir / f"{hashlib.sha256(key.encode('utf-8')).hexdigest()}.json"

    def _emit(self, res: LLMResult) -> None:
        if self.on_call:
            self.on_call(res)

    async def complete_json(self, purpose: str, phase: str, messages: list[dict],
                            schema: type[BaseModel]) -> LLMResult:
        if not self.available:
            raise LLMUnavailable("no API key: set SABOTEUR_API_KEY or FIREWORKS_API_KEY")
        call_id = "c-" + uuid.uuid4().hex[:8]
        cache = self._cache_path(messages, schema)
        if cache is not None and cache.exists():
            try:
                data = json.loads(cache.read_text(encoding="utf-8"))
                res = LLMResult(call_id, purpose, served_model=data.get("served_model"), cached=True,
                                parsed=schema.model_validate(data["parsed"]))
                self._emit(res)
                return res
            except (ValueError, KeyError, ValidationError):
                pass
        msgs = list(messages)
        res = LLMResult(call_id, purpose, error="not called")
        for _attempt in range(2):
            if not self.budget.take(phase):
                raise BudgetExceeded(phase)
            t0 = time.perf_counter()
            try:
                async with self._sem:
                    resp = await self._create(**self._kwargs(msgs, schema))
                text = resp.choices[0].message.content or ""
                usage = getattr(resp, "usage", None)
                res = LLMResult(call_id, purpose, served_model=getattr(resp, "model", None),
                                latency_ms=int((time.perf_counter() - t0) * 1000),
                                tokens_in=getattr(usage, "prompt_tokens", None),
                                tokens_out=getattr(usage, "completion_tokens", None))
            except Exception as e:  # noqa: BLE001 - network or malformed-response errors become a result, never a crash
                res = LLMResult(call_id, purpose, latency_ms=int((time.perf_counter() - t0) * 1000),
                                error=f"{type(e).__name__}: {str(e)[:200]}")
                self._emit(res)
                return res
            try:
                res.parsed = parse_json(text, schema)
            except (ValueError, ValidationError) as e:
                res.error = f"invalid JSON: {str(e)[:300]}"
                self._emit(res)
                msgs = msgs + [
                    {"role": "assistant", "content": text[:4000]},
                    {"role": "user", "content": f"That reply was not valid JSON for the schema ({str(e)[:300]}). "
                                                "Reply again with only the JSON object."},
                ]
                continue
            if cache is not None:
                cache.parent.mkdir(parents=True, exist_ok=True)
                cache.write_text(json.dumps({"served_model": res.served_model, "parsed": res.parsed.model_dump()},
                                            ensure_ascii=False), encoding="utf-8")
            self._emit(res)
            return res
        return res
