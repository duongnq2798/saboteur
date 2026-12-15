"""Prove that a bug that slipped through matters: a test that passes on the code and fails on the bug."""
from __future__ import annotations

import ast
import asyncio
import shutil
import tempfile
import time
from pathlib import Path
from typing import Callable

from pydantic import BaseModel

from saboteur.config import Config
from saboteur.execute import INVALID_EXC
from saboteur.llm import BudgetExceeded, LLMClient
from saboteur.models import Baseline, ChangeSet, Hole, Mutant, MutantSource, Proof, ProofStatus, TaskIntent
from saboteur.paths import norm
from saboteur.related import import_prefixes, module_name
from saboteur.runner import run_pytest


class ProofCandidate(BaseModel):
    test_code: str


FORBIDDEN_MODULES = {"socket", "subprocess", "requests", "urllib", "urllib3", "http", "httpx", "shutil", "ctypes",
                     "importlib", "multiprocessing", "ftplib", "smtplib", "webbrowser", "builtins", "sys", "asyncio", "pty",
                     "signal", "sqlite3"}
FORBIDDEN_CALLS = {"eval", "exec", "__import__", "compile", "breakpoint", "input", "getattr", "setattr", "delattr",
                   "globals", "vars"}
OS_FORBIDDEN = {"system", "popen", "remove", "unlink", "rmdir", "removedirs", "rename", "replace", "kill", "killpg",
                "fork", "execv", "execve", "execl", "execlp", "execvp", "spawnl", "spawnv", "startfile", "chmod",
                "chown", "truncate", "makedirs", "mkdir", "open", "write", "symlink", "link"}
PATH_WRITES = {"write_text", "write_bytes", "unlink", "rmdir", "touch", "mkdir", "chmod", "symlink_to", "hardlink_to",
               "rename"}

PROOF_SYSTEM = (
    "You write one pytest test that exposes a specific bug. The test must PASS on the current code and FAIL "
    "on the buggy version, with an assert. Use only the standard library and pytest; the fixtures tmp_path, "
    "monkeypatch and capsys are allowed, no others. No network, no subprocesses, no file writes outside tmp_path. "
    'Reply with JSON only: {"test_code": "<the complete test file>"}'
)


def _mode_writes(call: ast.Call) -> bool:
    mode = call.args[1] if len(call.args) > 1 else next((k.value for k in call.keywords if k.arg == "mode"), None)
    if mode is None:
        return False
    if isinstance(mode, ast.Constant) and isinstance(mode.value, str):
        return any(c in mode.value for c in "wax+")
    return True  # a computed mode is treated as a write


def _uses_tmp_path(node: ast.AST) -> bool:
    return any(isinstance(n, ast.Name) and n.id == "tmp_path" for n in ast.walk(node))


def _attr_open_writes(call: ast.Call) -> bool:
    for k in call.keywords:
        if k.arg == "mode":
            v = k.value
            return not (isinstance(v, ast.Constant) and isinstance(v.value, str)) or any(c in v.value for c in "wax+")
    for a in call.args[:2]:
        if isinstance(a, ast.Constant) and isinstance(a.value, str) and a.value \
                and set(a.value) <= set("rwxabtU+") and any(c in a.value for c in "wax+"):
            return True
    return False


def safety_problem(code: str) -> str | None:
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"does not parse ({e.msg})"
    tests = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test")]
    if len(tests) != 1:
        return "must define exactly one test function"
    parents = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] in FORBIDDEN_MODULES:
                    return f"imports {a.name}"
                if a.name == "os" and a.asname:
                    return f"imports os as {a.asname}"
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if mod.split(".")[0] in FORBIDDEN_MODULES:
                return f"imports {mod}"
            if mod == "os":
                for a in node.names:
                    if a.name == "*":
                        return "imports os.*"
                    if a.name in OS_FORBIDDEN:
                        return f"imports os.{a.name}"
        elif isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name) and f.id in FORBIDDEN_CALLS:
                return f"calls {f.id}"
            if isinstance(f, ast.Name) and f.id == "open" and _mode_writes(node) \
                    and not any(_uses_tmp_path(a) for a in node.args[:1]):
                return "writes a file outside tmp_path"
            if isinstance(f, ast.Attribute):
                owner = ast.unparse(f.value)
                if owner == "os" and f.attr in OS_FORBIDDEN:
                    return f"calls os.{f.attr}"
                if f.attr in PATH_WRITES and not _uses_tmp_path(f.value):
                    return f"calls .{f.attr}() outside tmp_path"
                if f.attr == "open" and owner != "os" and _attr_open_writes(node) and not _uses_tmp_path(f.value) \
                        and not any(_uses_tmp_path(a) for a in node.args[:1]):
                    return "writes a file outside tmp_path"
        elif isinstance(node, ast.Name) and node.id == "__builtins__":
            return "touches __builtins__"
        elif isinstance(node, ast.Name) and node.id == "os" and not isinstance(parents.get(node), ast.Attribute):
            return "uses os indirectly"
    return None


def build_proof_prompt(m: Mutant, cs: ChangeSet, intent: TaskIntent, module: str | None, attempt: int) -> list[dict]:
    f = cs.file(m.path)
    lines = (f.new_content or "").split("\n") if f else []
    fn = next((x for x in cs.functions if x.key == m.function_key), None)
    if fn and fn.qualname != "<module>":
        src = "\n".join(lines[fn.start - 1:fn.end])
    else:
        src = "\n".join(lines[max(0, m.start_line - 6):m.end_line + 5])
    how = f"import it with `from {module} import ...`" if module else f"the file is {m.path}"
    parts = [
        f"User request:\n{intent.requirements_text or '(not available)'}",
        f"Code under test ({m.path}; {how}):\n```python\n{src}\n```",
        f"The bug replaces:\n```python\n{m.original_snippet}\n```\nwith:\n```python\n{m.mutated_snippet}\n```",
        f"What goes wrong: {m.bug_description}"
        + (f"\nRequirement it breaks: {m.violated_requirement}" if m.violated_requirement else ""),
        f"Write `test_saboteur_proof`: it passes on the code above and fails on the bug. (Variant {attempt + 1}.)",
    ]
    return [{"role": "system", "content": PROOF_SYSTEM}, {"role": "user", "content": "\n\n".join(parts)}]


async def check_candidate(code: str, m: Mutant, baseline: Baseline, repo: Path, workdir: Path,
                          timeout_s: float) -> tuple[bool, str]:
    d = Path(tempfile.mkdtemp(prefix="saboteur-proof-"))
    try:
        ini = d / "pytest.ini"
        ini.write_text("[pytest]\n", encoding="utf-8")
        (d / "test_saboteur_proof.py").write_text(code, encoding="utf-8", newline="\n")
        common = dict(cwd=d, rootdir=d, targets=["test_saboteur_proof.py"], workdir=workdir,
                      import_roots=baseline.import_roots, timeout_s=timeout_s, ini_file=ini)
        for seed in ("0", "1"):
            r = await run_pytest(baseline.python, hashseed=seed, **common)
            if r.timed_out:
                return False, "timed out on the original code"
            outcomes = r.outcomes()
            if not outcomes or any(s != "passed" for s in outcomes.values()):
                exc = next((x.exc_type for x in r.records if x.outcome == "failed"), None)
                exc = exc or ("CollectError" if r.collect_errors else "no test ran")
                return False, f"does not pass on the original code ({exc})"
        r = await run_pytest(baseline.python, overlay={str(repo / m.path): m.mutated_source}, **common)
        if r.timed_out:
            return False, "timed out on the bug"
        if norm(repo / m.path) not in r.overlay_loaded:
            return False, "the bug's code was never loaded"
        fails = [x for x in r.records if x.phase == "call" and x.outcome == "failed"]
        if fails and fails[0].exc_type not in INVALID_EXC:
            return True, fails[0].message or fails[0].exc_type or "failed"
        return False, "does not fail on the bug"
    finally:
        shutil.rmtree(d, ignore_errors=True)


async def prove_one(m: Mutant, cs: ChangeSet, intent: TaskIntent, baseline: Baseline, repo: Path,
                    llm: LLMClient, cfg: Config, workdir: Path) -> Proof:
    module = module_name(m.path, import_prefixes(repo))

    async def ask(i: int):
        try:
            return await llm.complete_json(f"prove:{m.id}:{i}", "prove",
                                           build_proof_prompt(m, cs, intent, module, i), ProofCandidate)
        except BudgetExceeded:
            return None

    replies = await asyncio.gather(*(ask(i) for i in range(cfg.prove.attempts)))
    attempts, last = 0, "no usable candidate"
    timeout = max(20.0, 3 * baseline.test_wall_s)
    for res in replies:
        if res is None or res.parsed is None:
            continue
        attempts += 1
        code = res.parsed.test_code
        problem = safety_problem(code)
        if problem:
            last = f"rejected: {problem}"
            continue
        ok, why = await check_candidate(code, m, baseline, repo, workdir, timeout)
        if ok:
            return Proof(mutant_id=m.id, status=ProofStatus.PROVEN, test_code=code, attempts=attempts,
                         detail="passes on the code and fails on the bug", bug_output=why)
        last = why
    return Proof(mutant_id=m.id, status=ProofStatus.UNPROVEN, attempts=attempts, detail=last)


async def prove_survivors(
    survivors: list[Mutant], cs: ChangeSet, intent: TaskIntent, baseline: Baseline, repo: Path, llm: LLMClient,
    cfg: Config, workdir: Path, deadline: float,
    on_start: Callable[[Mutant], None] | None = None,
    on_finish: Callable[[Mutant, Proof], None] | None = None,
) -> tuple[list[Hole], list[Mutant], bool]:
    order = sorted(survivors, key=lambda m: (m.violated_requirement is None, m.source != MutantSource.LLM))
    chosen = order[: cfg.prove.max_survivors]
    holes: list[Hole] = []
    unproven: list[Mutant] = list(order[cfg.prove.max_survivors:])
    if not chosen or not llm.available:
        return holes, unproven + chosen, False
    by_id = {m.id: m for m in chosen}

    async def run(m: Mutant) -> Proof:
        if on_start:
            on_start(m)
        try:
            p = await prove_one(m, cs, intent, baseline, repo, llm, cfg, workdir)
        except Exception as e:  # noqa: BLE001 - a broken proof attempt is "unproven", never a crash
            p = Proof(mutant_id=m.id, status=ProofStatus.UNPROVEN, detail=f"{type(e).__name__}: {e}")
        if on_finish:
            on_finish(m, p)
        return p

    tasks = [asyncio.create_task(run(m)) for m in chosen]
    finished: set[str] = set()
    partial = False
    try:
        for fut in asyncio.as_completed(tasks, timeout=max(0.0, deadline - time.monotonic())):
            p = await fut
            finished.add(p.mutant_id)
            if p.status == ProofStatus.PROVEN:
                holes.append(Hole(mutant=by_id[p.mutant_id], proof=p))
            else:
                unproven.append(by_id[p.mutant_id])
            if len(holes) >= cfg.verdict.early_stop_proven:
                break
    except asyncio.TimeoutError:
        partial = True
    finally:
        for t in tasks:
            if not t.done():
                t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
    unproven += [m for m in chosen if m.id not in finished]
    return holes, unproven, partial
