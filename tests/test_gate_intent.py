import json

from saboteur.gate import change_gate, claim_gate
from saboteur.intent import change_kind, read_intent
from saboteur.models import ChangedFile, ChangeKind, ChangeSet, FileKind, FileStatus
from saboteur.session import SessionState, load_session, save_session


def test_claims_pass_the_gate():
    for msg in ["Done — all tests pass.", "I've implemented the loyalty discount.", "Đã xong, test chạy pass."]:
        assert claim_gate(msg, {}, "default").run, msg


def test_question_or_no_claim_skips():  # Review Focus 3
    assert claim_gate("Done. Should I also update the README?", {}, "default").reason == "the agent asked a question"
    assert claim_gate("Here is what I found in the code.", {}, "default").reason == "no completion claim"
    assert not claim_gate("", {}, "default").run


def test_background_tasks_hold_the_gate():
    assert claim_gate("Done.", {"background_tasks": [{"id": "b1"}]}, "default").reason == "background tasks still running"


def test_custom_patterns():
    assert claim_gate("Shipped it.", {}, [r"\bshipped\b"]).run
    assert not claim_gate("Done.", {}, [r"\bshipped\b"]).run


def test_single_string_pattern_is_one_pattern_not_characters():
    assert claim_gate("Shipped it.", {}, r"\bshipped\b").run
    assert not claim_gate("Done.", {}, r"\bshipped\b").run


def test_invalid_regex_fails_soft():
    assert claim_gate("Done.", {}, ["("]).reason == "no completion claim"
    assert claim_gate("Done.", {}, ["(", r"\bdone\b"]).run


def test_question_with_closing_punctuation_is_still_a_question():  # Review Focus 3
    assert claim_gate("Done. Should I update the README?)", {}, "default").reason == "the agent asked a question"
    assert claim_gate("**Done?**", {}, "default").reason == "the agent asked a question"
    assert claim_gate('Done. Want me to add tests?"', {}, "default").reason == "the agent asked a question"


def test_transcript_with_invalid_utf8_fails_soft(tmp_path):
    t = tmp_path / "bad.jsonl"
    t.write_bytes(b'{"type":"user"}\n\xff\xfe\n')
    intent = read_intent(t, None)
    assert (intent.requirements_text, intent.claims) == ("", "")


def test_change_gate():
    py = ChangedFile(path="a.py", kind=FileKind.SOURCE, status=FileStatus.MODIFIED, changed_lines=[1])
    assert change_gate(ChangeSet(), SessionState(session_id="s")).reason == "no Python changes"
    cs = ChangeSet(files=[py], hash="h1")
    assert change_gate(cs, SessionState(session_id="s", last_checked_hash="h1")).reason == "already checked"
    assert change_gate(cs, SessionState(session_id="s")).run


def test_session_round_trip_and_corrupt_file(tmp_path):
    st = SessionState(session_id="abc/1", base_tree="t1", rounds_this_request=1, last_checked_hash="h")
    save_session(tmp_path, st)
    assert load_session(tmp_path, "abc/1") == st
    assert load_session(tmp_path, "missing") == SessionState(session_id="missing")
    (tmp_path / ".saboteur" / "sessions" / "bad.json").write_text("{nope", encoding="utf-8")
    assert load_session(tmp_path, "bad") == SessionState(session_id="bad")


def test_change_kind():
    assert change_kind("Fix the crash when the cart is empty") == ChangeKind.BUGFIX
    assert change_kind("Refactor pricing into a class") == ChangeKind.REFACTOR
    assert change_kind("Add a loyalty discount for members") == ChangeKind.FEATURE
    assert change_kind("Thêm giảm giá cho thành viên") == ChangeKind.FEATURE
    assert change_kind("Sửa lỗi phí ship") == ChangeKind.BUGFIX
    assert change_kind("hello") == ChangeKind.UNKNOWN


def write_transcript(path, entries):
    path.write_text("\n".join(json.dumps(e) for e in entries) + "\nnot json\n", encoding="utf-8")


def test_reads_last_genuine_user_prompt_and_claims(tmp_path):
    t = tmp_path / "t.jsonl"
    write_transcript(t, [
        {"type": "user", "message": {"role": "user", "content": "Add a loyalty discount for members."}},
        {"type": "assistant", "message": {"role": "assistant", "content": [
            {"type": "text", "text": "Working on it."}, {"type": "tool_use", "id": "t1", "name": "Edit", "input": {}}]}},
        {"type": "user", "message": {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": "t1", "content": "ok"}]}},
        {"type": "user", "isMeta": True, "message": {"role": "user", "content": "<local-command-stdout>x</local-command-stdout>"}},
        {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "Done — all tests pass."}]}},
    ])
    intent = read_intent(t, None)
    assert intent.requirements_text == "Add a loyalty discount for members."
    assert intent.claims == "Done — all tests pass."
    assert intent.change_kind == ChangeKind.FEATURE


def test_missing_transcript_gives_an_empty_intent(tmp_path):
    intent = read_intent(tmp_path / "nope.jsonl", "Done")
    assert (intent.requirements_text, intent.claims, intent.change_kind) == ("", "Done", ChangeKind.UNKNOWN)
