"""T3 extra tests (tester5, 2026-12-11) of lab owner ruling 19 (testlab/rulings/screens_phone_check_19.md).

Every way out stops the browser the run started and removes the temp profile it made, with the same exit code as before;
nothing that is not the run's own is stopped. The browser is a small script that writes its process number and then
becomes either the real Chromium or a sleep that never answers (that one opens no port).
The run gets its own process group, so "no process is left" is asked of the whole group, browser helpers too.
"""
import os
import signal
import subprocess
import time
from pathlib import Path

import pytest

from test_screens_phone_check import NODE, TOOL

CHROME = Path.home().joinpath("Library", "Caches", "ms-playwright", "chromium_headless_shell-1255",
                              "chrome-headless-shell-mac-arm64", "chrome-headless-shell")
SLEEPER = "exec /bin/sleep 120"
REAL = f'exec "{CHROME}" "$@"'
LIMIT_SIGNAL = "limit"


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def group_alive(pgid):
    """Any process left in the group; a not yet reaped one (PermissionError on macOS) still counts."""
    try:
        os.killpg(pgid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def wait_for(ask, seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if ask():
            return True
        time.sleep(0.05)
    return bool(ask())


class Run:
    """One run of the tool in its own temp folder and process group."""

    def __init__(self, root, body, limit_s=None):
        self.temp = root / "t"
        self.temp.mkdir()
        self.pid_file = root / "browser.pid"
        fake = root / "browser.sh"
        fake.write_text(f'#!/bin/sh\necho $$ > "{self.pid_file}.new"\nmv "{self.pid_file}.new" "{self.pid_file}"\n{body}\n')
        fake.chmod(0o755)
        env = dict(os.environ, SCREENS_PHONE_CHECK_CHROME=str(fake), TMPDIR=str(self.temp))
        if limit_s is not None:
            env["SCREENS_PHONE_CHECK_LIMIT_S"] = str(limit_s)
        args = [NODE, str(TOOL), "--base", "http://127.0.0.1:9", "--out", str(root / "out"), "--sizes", "375x812",
                "--tabs", "about:blank", "--wait-s", "100"]
        self.proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env,
                                     start_new_session=True)

    def profiles(self):
        return [p for p in self.temp.iterdir() if p.name.startswith("screens_phone_check_")]

    def browser_pid(self):
        """Wait for the browser; proves it and its profile were there before the run ended."""
        assert wait_for(self.pid_file.exists, 30), "the browser was never started"
        pid = int(self.pid_file.read_text())
        assert alive(pid)
        assert len(self.profiles()) == 1
        return pid

    def stop_all(self):
        try:
            os.killpg(self.proc.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
        self.proc.communicate(timeout=30)


def end_and_check(run, how, settle_s):
    """End the run (by a signal, or wait for its limit); then nothing of it is left. Returns (exit code, stdout)."""
    try:
        pid = run.browser_pid()
        if how != LIMIT_SIGNAL:
            time.sleep(settle_s)
            run.proc.send_signal(how)
        so, _ = run.proc.communicate(timeout=60)
        assert wait_for(lambda: not alive(pid), 10), "the browser is still running"
        assert wait_for(lambda: not group_alive(run.proc.pid), 10), "a process of the run is still running"
        assert run.profiles() == []
        return run.proc.returncode, so
    finally:
        run.stop_all()


@pytest.mark.parametrize("body,settle_s", [(SLEEPER, 0.2), (REAL, 3)], ids=["sleeper", "real"])
def test_extra_sigterm_stops_browser_and_profile(body, settle_s, tmp_path):
    rc, so = end_and_check(Run(tmp_path, body), signal.SIGTERM, settle_s)
    assert rc == -signal.SIGTERM
    assert "PASS:" not in so


@pytest.mark.parametrize("how", [signal.SIGINT, signal.SIGHUP], ids=["SIGINT", "SIGHUP"])
def test_extra_other_signals_stop_browser_and_profile(how, tmp_path):
    rc, _ = end_and_check(Run(tmp_path, SLEEPER), how, 0.2)
    assert rc == -how


@pytest.mark.parametrize("body,limit_s", [(SLEEPER, 3), (REAL, 8)], ids=["sleeper", "real"])
def test_extra_run_limit_stops_browser_and_profile(body, limit_s, tmp_path):
    rc, so = end_and_check(Run(tmp_path, body, limit_s), LIMIT_SIGNAL, 0)
    assert rc == 3
    assert f"ERROR: the run passed its limit of {limit_s} s, no PASS" in so
    assert "PASS:" not in so


def test_extra_error_stops_browser_and_profile(tmp_path):
    """A browser that stops by itself: exit 3 as before, and the profile is gone."""
    run = Run(tmp_path, "exit 7")
    so, _ = run.proc.communicate(timeout=60)
    assert run.proc.returncode == 3
    assert "ERROR: the browser stopped at start, code 7, no PASS" in so
    assert run.profiles() == []
    assert not group_alive(run.proc.pid)


def test_extra_nothing_of_another_run_is_stopped(tmp_path):
    """Another run's browser and profile, left behind in the same temp folder, stay as they were."""
    run = Run(tmp_path, f"while [ ! -e '{tmp_path}/go' ]; do sleep 0.1; done; exit 7")
    other = run.temp / "screens_phone_check_other"
    other.mkdir()
    (other / "keep").write_text("kept")
    sleeper = subprocess.Popen(["/bin/sh", "-c", "sleep 60; :", "sh", f"--user-data-dir={other}"], start_new_session=True)
    try:
        (tmp_path / "go").write_text("")
        run.proc.communicate(timeout=60)
        assert run.profiles() == [other]
        assert (other / "keep").read_text() == "kept"
        assert sleeper.poll() is None
    finally:
        run.stop_all()
        os.killpg(sleeper.pid, signal.SIGKILL)
        sleeper.wait(timeout=10)


def test_extra_profile_that_cannot_be_removed_is_said(tmp_path):
    """A clean-up that fails is said on stderr, and the exit code stays 3."""
    run = Run(tmp_path, 'chmod 555 "$TMPDIR"\nexit 7')
    try:
        so, se = run.proc.communicate(timeout=60)
    finally:
        run.temp.chmod(0o755)
    assert run.proc.returncode == 3
    assert "PASS:" not in so
    left = run.profiles()
    assert len(left) == 1
    assert f"WARNING: the browser's temp folder {left[0]} is not removed: " in se


def test_extra_limit_of_zero_is_no_limit_given(tmp_path):
    """A limit of 0 s is not taken: the run ends by the browser's own error, not by a limit."""
    run = Run(tmp_path, "sleep 1\nexit 7", limit_s=0)
    so, _ = run.proc.communicate(timeout=60)
    assert run.proc.returncode == 3
    assert "ERROR: the browser stopped at start, code 7, no PASS" in so
