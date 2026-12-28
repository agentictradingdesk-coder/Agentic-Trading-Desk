"""T3 extra test for open_log: a code file that cannot be parsed for a reason other than syntax (a null byte) is one
unparsed row at line 0 (decisions.toml: a file that does not parse is one row)."""
from pathlib import Path

import pytest

import open_log


def test_run_child_keeps_the_callers_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPEN_LOG_TEST_MARK", "kept")
    seen = tmp_path / "seen.txt"
    child = tmp_path / "child.py"
    child.write_text(f"import os\nopen({str(seen)!r}, 'w').write(os.environ.get('OPEN_LOG_TEST_MARK', 'lost'))\n",
                     encoding="utf-8")
    logs = tmp_path / "logs"
    logs.mkdir()
    assert open_log.main(["run", "--run-id", "e", "--log-dir", str(logs), "--", str(child)]) == 0
    assert seen.read_text(encoding="utf-8") == "kept"


def test_null_byte_file_is_unparsed_at_line_zero(tmp_path: Path) -> None:
    code = tmp_path / "bad.py"
    code.write_bytes(b"x = 1\x00\n")
    assert open_log.unlogged_calls([code]) == [{"code_file": str(code), "line": 0, "call": "unparsed"}]
