from __future__ import annotations

import hashlib
from enum import Enum

from pydantic import BaseModel


class FileKind(str, Enum):
    SOURCE = "source"
    TEST = "test"
    OTHER = "other"


class FileStatus(str, Enum):
    ADDED = "added"
    MODIFIED = "modified"
    DELETED = "deleted"


class InertStatus(str, Enum):
    INERT = "inert"
    NOT_INERT = "not_inert"
    NA = "n/a"


class MutantSource(str, Enum):
    OPERATOR = "operator"
    LLM = "llm"


class MutantStatus(str, Enum):
    KILLED = "killed"
    SURVIVED = "survived"
    INVALID = "invalid"
    NOT_EXERCISED = "not_exercised"
    TIMEOUT = "timeout"
    ERROR = "error"


class ProofStatus(str, Enum):
    PROVEN = "proven"
    UNPROVEN = "unproven"


class Decision(str, Enum):
    BLOCK = "block"
    WARN = "warn"
    PASS = "pass"
    SKIP = "skip"


class ChangeKind(str, Enum):
    FEATURE = "feature"
    BUGFIX = "bugfix"
    REFACTOR = "refactor"
    UNKNOWN = "unknown"


class ChangedFile(BaseModel):
    path: str  # repository-relative, forward slashes
    kind: FileKind
    status: FileStatus
    changed_lines: list[int] = []
    base_content: str | None = None
    new_content: str | None = None


class ChangedFunction(BaseModel):
    path: str
    qualname: str  # "<module>" for module-level changes
    start: int
    end: int
    changed_lines: list[int]

    @property
    def key(self) -> str:
        return f"{self.path}::{self.qualname}"


class ChangeSet(BaseModel):
    files: list[ChangedFile] = []
    functions: list[ChangedFunction] = []
    hash: str = ""
    base_tree: str = ""
    new_tree: str = ""

    def source_files(self) -> list[ChangedFile]:
        return [f for f in self.files if f.kind == FileKind.SOURCE and f.status != FileStatus.DELETED]

    def test_files(self) -> list[ChangedFile]:
        return [f for f in self.files if f.kind == FileKind.TEST]

    def file(self, path: str) -> ChangedFile | None:
        return next((f for f in self.files if f.path == path), None)


class TaskIntent(BaseModel):
    requirements_text: str = ""
    claims: str = ""
    change_kind: ChangeKind = ChangeKind.UNKNOWN


class TestRecord(BaseModel):
    __test__ = False  # not a pytest test class

    nodeid: str
    phase: str  # setup | call | teardown
    outcome: str  # passed | failed | skipped
    exc_type: str | None = None
    message: str | None = None  # first line of the failure, e.g. "AssertionError: assert 5 == 0"
    duration: float = 0.0


_RANK = {"passed": 0, "skipped": 1, "error": 2, "failed": 3}


class RunReport(BaseModel):
    records: list[TestRecord] = []
    collect_errors: list[str] = []
    overlay_loaded: list[str] = []  # norm() paths imported through the overlay loader
    preloaded: list[str] = []  # norm() paths already imported before the overlay was installed
    coverage: dict[str, dict[str, list[int]]] = {}  # nodeid -> norm path -> lines
    import_lines: dict[str, list[int]] = {}  # norm path -> lines run outside any test
    exit_code: int | None = None
    timed_out: bool = False
    wall_s: float = 0.0
    output_tail: str = ""
    report_missing: bool = False

    def outcomes(self) -> dict[str, str]:
        """nodeid -> passed | skipped | error | failed; the worst phase wins."""
        out: dict[str, str] = {}
        for r in self.records:
            if r.outcome == "rerun":  # pytest-rerunfailures intermediate attempt
                continue
            if r.phase == "call":
                v = r.outcome
            elif r.outcome == "failed":
                v = "error"
            elif r.outcome == "skipped":
                v = "skipped"
            else:
                v = "passed"
            prev = out.get(r.nodeid)
            if prev is None or _RANK.get(v, _RANK["error"]) > _RANK.get(prev, _RANK["error"]):
                out[r.nodeid] = v
        return out

    def status_of(self, nodeid: str) -> tuple[str, str | None]:
        status = self.outcomes().get(nodeid)
        if status is None:
            file = nodeid.split("::")[0]
            if any(c and (c == file or nodeid.startswith(c + "::") or file.startswith(c + "/")) for c in self.collect_errors):
                return ("error", "CollectError")
            return ("missing", None)
        exc = next((r.exc_type for r in self.records if r.nodeid == nodeid and r.outcome == "failed"), None)
        return (status, exc)


class InertResult(BaseModel):
    nodeid: str
    status: InertStatus
    detail: str = ""


class UncoveredLines(BaseModel):
    path: str
    lines: list[int]


class Baseline(BaseModel):
    python: list[str] = []
    import_roots: list[str] = []
    related_test_files: list[str] = []
    passing: list[str] = []
    flaky: list[str] = []
    newly_failing: list[str] = []
    preexisting_failures: list[str] = []
    inert: list[InertResult] = []
    uncovered: list[UncoveredLines] = []
    killers: dict[str, list[str]] = {}  # ChangedFunction.key -> nodeids
    test_wall_s: float = 0.0
    skipped_reason: str | None = None


def mutant_id(path: str, start: int, orig: str, mut: str) -> str:
    return "m-" + hashlib.sha1(f"{path}:{start}:{orig}:{mut}".encode("utf-8")).hexdigest()[:8]


class Mutant(BaseModel):
    id: str
    path: str
    function_key: str
    start_line: int
    end_line: int
    original_snippet: str
    mutated_snippet: str
    mutated_source: str
    bug_description: str
    violated_requirement: str | None = None
    source: MutantSource
    lens: str | None = None
    llm_call_id: str | None = None


class MutantResult(BaseModel):
    mutant_id: str
    status: MutantStatus
    killed_by: str | None = None
    exc_type: str | None = None
    wall_s: float = 0.0
    detail: str = ""


class Proof(BaseModel):
    mutant_id: str
    status: ProofStatus
    test_code: str | None = None
    attempts: int = 0
    detail: str = ""
    bug_output: str | None = None  # how the proof failed on the bug, e.g. "AssertionError: assert 5 == 0"


class Hole(BaseModel):
    mutant: Mutant
    proof: Proof


class Verdict(BaseModel):
    decision: Decision
    headline: str = ""
    reasons: list[str] = []
    planted: int = 0  # counted planted bugs: caught + slipped
    caught: int = 0
    slipped: int = 0
    not_counted: int = 0
    newly_failing: list[str] = []
    inert: list[str] = []
    uncovered: list[UncoveredLines] = []
    holes: list[Hole] = []
    unproven: list[Mutant] = []
    round_no: int = 1
    round_summary: str | None = None
    degraded: bool = False
    partial: bool = False
    skip_reason: str | None = None
    run_id: str | None = None
    report_path: str | None = None
