from __future__ import annotations

import os
import tomllib
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class _Section(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SaboteurSection(_Section):
    python: str = "auto"
    pytest_args: list[str] = []
    tests_dirs: list[str] = ["tests"]
    exclude: list[str] = ["migrations/**", "**/migrations/**"]
    time_budget_s: int = 300
    max_rounds: int = 2
    full_suite_under_s: int = 20  # P1; unused in P0


class GateSection(_Section):
    claim_patterns: str | list[str] = "default"


class LLMSection(_Section):
    model: str = "auto"
    base_url: str = "https://api.fireworks.ai/inference/v1"
    api_key_env: str = "SABOTEUR_API_KEY"
    max_calls: int = 60
    prove_reserve: float = 0.4
    concurrency: int = 8
    timeout_s: int = 30
    cache: bool = True
    temperature: float = 0.7
    max_tokens: int = 4096
    response_format: Literal["none", "json_object", "json_schema", "json_object_schema"] = "json_schema"
    tests_context_chars: int = 12000


class MutateSection(_Section):
    lenses: list[str] = ["boundary", "error", "state", "requirement", "return"]
    operators: bool = True
    max_per_function: int = 12
    llm_bugs_per_lens: int = 4
    llm_bugs: bool = True  # False = the Day-2 pivot: operator bugs only, LLM for proofs


class ExecuteSection(_Section):
    workers: int | Literal["auto"] = "auto"

    def resolved_workers(self) -> int:
        if self.workers == "auto":
            return max(1, (os.cpu_count() or 2) - 1)
        return max(1, int(self.workers))


class ProveSection(_Section):
    max_survivors: int = 6
    attempts: int = 2


class VerdictSection(_Section):
    block_on_newly_failing: bool = True
    block_on_inert_tests: bool | Literal["auto"] = "auto"
    block_on_proven_gaps: int = 1
    block_on_uncovered: bool = False
    early_stop_proven: int = 3


class FeedbackSection(_Section):
    include_proof_tests: bool = False


class Config(_Section):
    saboteur: SaboteurSection = Field(default_factory=SaboteurSection)
    gate: GateSection = Field(default_factory=GateSection)
    llm: LLMSection = Field(default_factory=LLMSection)
    mutate: MutateSection = Field(default_factory=MutateSection)
    execute: ExecuteSection = Field(default_factory=ExecuteSection)
    prove: ProveSection = Field(default_factory=ProveSection)
    verdict: VerdictSection = Field(default_factory=VerdictSection)
    feedback: FeedbackSection = Field(default_factory=FeedbackSection)


def load_config(repo: Path) -> Config:
    path = Path(repo) / "saboteur.toml"
    if not path.exists():
        return Config()
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    return Config.model_validate(data)


DEFAULT_TOML = """\
[saboteur]
python = "auto"              # auto | explicit path
pytest_args = []             # re-add needed addopts (Saboteur clears addopts)
tests_dirs = ["tests"]
exclude = ["migrations/**", "**/migrations/**"]
time_budget_s = 300
max_rounds = 2
full_suite_under_s = 20

[gate]
claim_patterns = "default"   # or a list of regexes

[llm]
model = "auto"
base_url = "https://api.fireworks.ai/inference/v1"
api_key_env = "SABOTEUR_API_KEY"   # falls back to FIREWORKS_API_KEY
max_calls = 60
prove_reserve = 0.4
concurrency = 8
timeout_s = 30
cache = true
response_format = "json_schema"     # set from the Day-1 probe

[mutate]
lenses = ["boundary", "error", "state", "requirement", "return"]
operators = true
max_per_function = 12

[execute]
workers = "auto"

[prove]
max_survivors = 6
attempts = 2

[verdict]
block_on_newly_failing = true
block_on_inert_tests = "auto"   # auto | true | false
block_on_proven_gaps = 1
block_on_uncovered = false
early_stop_proven = 3

[feedback]
include_proof_tests = false
"""
