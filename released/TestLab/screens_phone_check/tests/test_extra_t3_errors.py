"""T3 extra tests of screens_phone_check (tester2, 2026-12-10): lines 455-456, the error exit when the browser cannot start.

A browser that cannot start stops the run with an error message and a nonzero exit other than 0, never a PASS
(answers.toml receipt_fields). The browser is named by SCREENS_PHONE_CHECK_CHROME (src), so a missing file and a
program that stops at once stand in for a broken Chromium; no port is opened.
"""
import os
import subprocess

from test_screens_phone_check import NODE, TOOL, last_line


def run_with_chrome(chrome, out):
    """Run the tool on a local base with the given browser path; returns the finished process."""
    env = dict(os.environ, SCREENS_PHONE_CHECK_CHROME=str(chrome))
    args = [NODE, str(TOOL), "--base", "http://127.0.0.1:9", "--out", str(out), "--sizes", "375x812",
            "--tabs", "/project/", "--wait-s", "0"]
    return subprocess.run(args, capture_output=True, text=True, timeout=120, env=env)


def test_extra_missing_browser_is_error_exit_3(tmp_path):
    out = tmp_path / "out"
    p = run_with_chrome(tmp_path / "no_such_chrome", out)
    assert p.returncode == 3
    line = last_line(p.stdout)
    assert line.startswith("ERROR: the browser cannot start: ")
    assert line.endswith(", no PASS")
    assert "PASS:" not in p.stdout
    assert not (out / "faults.tsv").exists()


def test_extra_browser_that_stops_is_error_exit_3(tmp_path):
    fake = tmp_path / "fake_chrome.sh"
    fake.write_text("#!/bin/sh\nexit 7\n")
    fake.chmod(0o755)
    out = tmp_path / "out"
    p = run_with_chrome(fake, out)
    assert p.returncode == 3
    assert last_line(p.stdout) == "ERROR: the browser stopped at start, code 7, no PASS"
    assert "PASS:" not in p.stdout
    assert not (out / "faults.tsv").exists()
