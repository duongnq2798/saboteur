"""Realistic planted bugs from the LLM: one batched call per lens."""
from __future__ import annotations

import asyncio
import textwrap
import time

from pydantic import BaseModel

from saboteur.config import Config
from saboteur.llm import BudgetExceeded, LLMClient
from saboteur.models import ChangedFunction, ChangeSet, Mutant, MutantSource, TaskIntent, mutant_id
from saboteur.mutate.textedit import snippets


class LLMBug(BaseModel):
    function: str
    original: str
    mutated: str
    description: str
    violated_requirement: str | None = None
    path: str | None = None


class LLMBugBatch(BaseModel):
    bugs: list[LLMBug] = []


LENS_GUIDE = {
    "boundary": "off-by-one and boundary mistakes: < versus <=, thresholds, empty or single-item inputs, ranges",
    "error": "error-handling mistakes: missing validation, swallowed exceptions, wrong exception, missing None checks",
    "state": "state and ordering mistakes: updates in the wrong order, stale values, mutating inputs, missing resets",
    "requirement": "plain violations of the user's request: a rule from the request that the code no longer follows",
    "return": "wrong results: wrong variable returned, missing rounding, wrong units, an early return",
}

SYSTEM = (
    "You test a test suite by planting realistic bugs in code that was just changed. "
    "A good bug is small, plausible for a human or an AI to write, changes behaviour, and would NOT be noticed "
    "by the tests you are shown. Never plant a bug in comments, docstrings, log or error messages, or type hints. "
    'Reply with JSON only: {"bugs": [{"path": "...", "function": "...", "original": "...", "mutated": "...", '
    '"description": "...", "violated_requirement": "..." or null}]}'
)


def _function_source(cs: ChangeSet, fn: ChangedFunction) -> str:
    f = cs.file(fn.path)
    return "\n".join((f.new_content or "").split("\n")[fn.start - 1:fn.end]) if f else ""


def build_prompt(cs: ChangeSet, intent: TaskIntent, tests_text: str, lens: str, n: int) -> list[dict]:
    parts = [f"User request:\n{intent.requirements_text or '(not available)'}"]
    for fn in cs.functions:
        if fn.qualname == "<module>":
            continue
        parts.append(
            f"### {fn.path} :: {fn.qualname} (lines {fn.start}-{fn.end}; changed lines {fn.changed_lines})\n"
            f"```python\n{_function_source(cs, fn)}\n```"
        )
    parts.append(f"Related tests:\n```python\n{tests_text}\n```")
    parts.append(
        f"Lens: {lens}: {LENS_GUIDE.get(lens, lens)}.\n"
        f"Plant up to {n} different bugs, using this lens only, that these tests would NOT catch. "
        "`original` must be copied exactly from a changed function (one or more whole lines, or part of one line); "
        "`mutated` is what replaces it. `description` is one plain sentence a non-programmer understands, "
        "describing what goes wrong for a user. `violated_requirement` quotes the part of the request it breaks, or null."
    )
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": "\n\n".join(parts)}]


def _reindent(block: str, indent: str) -> list[str]:
    lines = textwrap.dedent(block.strip("\n")).split("\n")
    return [indent + ln if ln.strip() else ln for ln in lines]


def apply_bug(bug: LLMBug, cs: ChangeSet) -> tuple[ChangedFunction, str, int, int] | None:
    for fn in cs.functions:
        if fn.qualname == "<module>" or bug.function not in (fn.qualname, fn.qualname.split(".")[-1]):
            continue
        if bug.path and bug.path != fn.path:
            continue
        f = cs.file(fn.path)
        if f is None or f.new_content is None:
            continue
        lines = f.new_content.split("\n")
        body = lines[fn.start - 1:fn.end]
        want = [ln.strip() for ln in bug.original.strip("\n").split("\n") if ln.strip()]
        if not want:
            continue
        for i in range(len(body) - len(want) + 1):  # 1) whole-line block, compared without indentation
            window = body[i:i + len(want)]
            if [ln.strip() for ln in window] == want:
                indent = window[0][: len(window[0]) - len(window[0].lstrip())]
                start = fn.start + i
                end = start + len(want) - 1
                new_lines = lines[: start - 1] + _reindent(bug.mutated, indent) + lines[end:]
                return fn, "\n".join(new_lines), start, end
        if len(want) == 1:  # 2) part of exactly one line
            hits = [i for i, ln in enumerate(body) if want[0] in ln]
            if len(hits) == 1:
                ln_no = fn.start + hits[0]
                new_line = lines[ln_no - 1].replace(want[0], bug.mutated.strip(), 1)
                new_lines = lines[: ln_no - 1] + [new_line] + lines[ln_no:]
                return fn, "\n".join(new_lines), ln_no, ln_no
    return None


async def generate_llm_mutants(
    cs: ChangeSet, intent: TaskIntent, tests_text: str, llm: LLMClient, cfg: Config,
    deadline: float | None = None,
) -> tuple[list[Mutant], bool]:
    if not llm.available or not any(fn.qualname != "<module>" for fn in cs.functions):
        return [], not llm.available

    async def one(lens: str):
        try:
            msgs = build_prompt(cs, intent, tests_text, lens, cfg.mutate.llm_bugs_per_lens)
            return lens, await llm.complete_json(f"mutate:{lens}", "generate", msgs, LLMBugBatch)
        except BudgetExceeded:
            return lens, None

    work = asyncio.gather(*(one(lens) for lens in cfg.mutate.lenses))
    if deadline is None:
        results = await work
    else:
        try:
            results = await asyncio.wait_for(work, max(0.1, deadline - time.monotonic()))
        except asyncio.TimeoutError:
            return [], True
    out: list[Mutant] = []
    usable = 0
    for lens, res in results:
        if res is None or res.parsed is None:
            continue
        usable += 1
        for bug in res.parsed.bugs[: cfg.mutate.llm_bugs_per_lens]:
            applied = apply_bug(bug, cs)
            if applied is None:
                continue
            fn, mutated, start, end = applied
            source = cs.file(fn.path).new_content or ""
            orig, mut = snippets(source, mutated, start, end)
            out.append(Mutant(
                id=mutant_id(fn.path, start, orig, mut), path=fn.path, function_key=fn.key,
                start_line=start, end_line=end, original_snippet=orig, mutated_snippet=mut,
                mutated_source=mutated, bug_description=bug.description.strip().split("\n")[0][:300],
                violated_requirement=bug.violated_requirement, source=MutantSource.LLM, lens=lens,
                llm_call_id=res.call_id,
            ))
    return out, usable == 0
