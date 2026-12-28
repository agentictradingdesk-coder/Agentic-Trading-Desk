"""T3 extra test of screens_phone_check (tester2, 2026-12-10, ruling 9 point 2): the unexpected-error exit (lines 455-456).

A browser path that does not exist makes the browser start fail inside the run: the tool prints one ERROR line ending
", no PASS", exits 3 and writes nothing (the contract's exit 3: the browser or a page failed). No local port is needed.
"""
from test_screens_phone_check import run_tool, last_line


def test_extra_missing_browser_exit_3(tmp_path, monkeypatch):
    """SCREENS_PHONE_CHECK_CHROME naming no file: ERROR line, exit 3, no PASS, nothing written."""
    monkeypatch.setenv("SCREENS_PHONE_CHECK_CHROME", str(tmp_path / "no_such_browser"))
    out = tmp_path / "out"
    rc, so, se, _ = run_tool(["--base", "http://127.0.0.1:9", "--out", str(out), "--tabs", "/x/"], timeout=60)
    assert rc == 3, so + se
    line = last_line(so)
    assert line.startswith("ERROR: the browser cannot start: ")
    assert line.endswith(", no PASS")
    assert "PASS:" not in so
    assert not out.exists()
