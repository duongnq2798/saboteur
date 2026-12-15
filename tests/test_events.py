import json
import re

from saboteur.events import EventLog, read_events
from saboteur.models import Decision, Hole, Mutant, MutantSource, Proof, ProofStatus, Verdict
from saboteur.report import HONESTY, write_report


def test_envelope_and_sequence(tmp_path):
    log = EventLog(tmp_path / "runs", run_id="r1")
    assert log.emit("run.started", {"a": 1}) == 1
    assert log.emit("gate.decision", {}, parent_id=1) == 2
    ev = read_events(log.path)
    assert [e["seq"] for e in ev] == [1, 2]
    assert ev[0]["v"] == 1 and ev[0]["run_id"] == "r1" and ev[0]["type"] == "run.started"
    assert ev[1]["parent_id"] == 1 and isinstance(ev[0]["ts"], float)


def test_keys_are_redacted(tmp_path):
    log = EventLog(tmp_path / "runs", run_id="r2")
    log.emit("llm.call", {"api_key": "sk-secret-123", "note": "token fw_ABCDEFGHIJKLMNOPQRST"})
    raw = log.path.read_text(encoding="utf-8")
    assert "sk-secret-123" not in raw and "fw_ABCDEFGHIJKLMNOPQRST" not in raw and "[redacted]" in raw


def test_null_and_list_values_stay_valid_json(tmp_path):
    log = EventLog(tmp_path / "runs", run_id="r4")
    log.emit("llm.call", {"api_key": None, "tokens": ["a", "b"]})
    ev = read_events(log.path)
    assert len(ev) == 1  # the line is not dropped as invalid JSON
    assert ev[0]["data"]["api_key"] is None
    assert ev[0]["data"]["tokens"] == ["[redacted]", "[redacted]"]


def test_bearer_token_is_redacted(tmp_path):
    log = EventLog(tmp_path / "runs", run_id="r5")
    log.emit("http.error", {"message": "Authorization: Bearer sk-abcdefgh123"})
    assert "sk-abcdefgh123" not in log.path.read_text(encoding="utf-8")


def test_free_text_api_key_is_redacted(tmp_path):
    log = EventLog(tmp_path / "runs", run_id="r6")
    log.emit("llm.error", {"message": "Incorrect API key provided: sk-abc12345"})
    assert "sk-abc12345" not in log.path.read_text(encoding="utf-8")


def test_bare_sk_and_fw_tokens_are_redacted(tmp_path):
    log = EventLog(tmp_path / "runs", run_id="r7")
    log.emit("note", {"msg": "saw sk-abc12345 and tokenfw_ABCDEFGHIJKLMNOPQRST in output"})
    raw = log.path.read_text(encoding="utf-8")
    assert "sk-abc12345" not in raw and "fw_ABCDEFGHIJKLMNOPQRST" not in raw


def test_read_events_skips_broken_lines(tmp_path):
    p = tmp_path / "events.jsonl"
    p.write_text('{"seq": 1}\nnot json\n{"seq": 2}\n', encoding="utf-8")
    assert [e["seq"] for e in read_events(p)] == [1, 2]


def test_report_is_self_contained_and_escaped(tmp_path):
    log = EventLog(tmp_path / "runs", run_id="r3")
    log.emit("run.started", {})
    evil = "</script><img src=x onerror=alert(1)>"
    m = Mutant(id="m-1", path="a.py", function_key="a.py::f", start_line=2, end_line=2, original_snippet="x",
               mutated_snippet="y", mutated_source="", bug_description=evil, source=MutantSource.LLM)
    v = Verdict(decision=Decision.BLOCK, headline="Your tests caught 1 of 2 planted bugs.", planted=2, caught=1,
                slipped=1, holes=[Hole(mutant=m, proof=Proof(mutant_id="m-1", status=ProofStatus.PROVEN))])
    html = write_report(log.dir, v, log.path).read_text(encoding="utf-8")
    assert "<img src=x" not in html
    assert "1 of 2" in html and HONESTY in html
    assert "http://" not in html and "https://" not in html  # works offline: no external resources
    blob = re.search(r'<script type="application/json" id="saboteur-data">(.*?)</script>', html, re.S).group(1)
    data = json.loads(blob)
    assert data["verdict"]["holes"][0]["mutant"]["bug_description"] == evil
    assert data["events"][0]["type"] == "run.started"


def test_report_redacts_verdict_secrets(tmp_path):
    log = EventLog(tmp_path / "runs", run_id="r8")
    log.emit("run.started", {})
    m = Mutant(id="m-2", path="a.py", function_key="a.py::f", start_line=2, end_line=2, original_snippet="x",
               mutated_snippet="y", mutated_source="", bug_description="leaked sk-abc12345 in a message",
               source=MutantSource.LLM)
    v = Verdict(decision=Decision.BLOCK, headline="Your tests caught 0 of 1 planted bugs.", planted=1, caught=0,
                slipped=1, holes=[Hole(mutant=m, proof=Proof(mutant_id="m-2", status=ProofStatus.PROVEN))])
    html = write_report(log.dir, v, log.path).read_text(encoding="utf-8")
    assert "sk-abc12345" not in html and "[redacted]" in html
