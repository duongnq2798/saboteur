import sys
from pathlib import Path

from saboteur.pyenv import candidate_pythons, find_project_python


def test_configured_interpreter_without_pytest_gives_none(tmp_path):  # Review Focus 1
    fake = tmp_path / "not-python.exe"
    fake.write_text("", encoding="utf-8")
    assert find_project_python(tmp_path, str(fake)) is None


def test_venv_comes_first(tmp_path):
    (tmp_path / ".venv" / "bin").mkdir(parents=True)
    (tmp_path / ".venv" / "bin" / "python").write_text("", encoding="utf-8")
    assert candidate_pythons(tmp_path, "auto")[0] == [str(tmp_path / ".venv" / "bin" / "python")]


def test_current_interpreter_is_accepted_and_resolved(tmp_path):
    got = find_project_python(tmp_path, sys.executable)
    assert got is not None and len(got) == 1 and Path(got[0]).exists()
