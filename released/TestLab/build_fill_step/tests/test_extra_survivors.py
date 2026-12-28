"""T3 extra tests: catch the planted faults the T2 tests let through (k check, 2026-12-10).

Every test calls the imported module (build_fill_step.main / run_child / last_line), never runpy, so the
planted-fault run maps them. Children are stand-ins written into tmp_path (DESIGN Generic, ARCHITECTURE 12.2).
"""
import os
import stat
import sys
from pathlib import Path

import pytest

import build_fill_step as bfs

DAY = "20261209"
EARLY = "2026-12-10T09:59:59Z"   # before D+1 10:00:00Z (ruling build_fill_step_4 point 1c)
LATE = "2026-12-10T10:00:00Z"    # at D+1 10:00:00Z


def stand_in(path: Path, out: str, code: int, raw: bytes | None = None) -> Path:
    """A python stand-in child that prints `out` (or writes raw bytes) and exits with `code`."""
    body = f"import sys\nsys.stdout.write({out!r})\nsys.exit({code})\n"
    if raw is not None:
        body = f"import sys\nsys.stdout.buffer.write({raw!r})\nsys.exit({code})\n"
    path.write_text(body, encoding="utf-8")
    return path


def run_argv(tmp_path: Path, cache: Path, fill: Path, now: str) -> list[str]:
    return ["run", DAY, "--out-root", str(tmp_path / "R"), "--feed", str(tmp_path / "F"),
            "--refill-tool", str(tmp_path / "T.sh"), "--settings", str(tmp_path / "S.toml"),
            "--now", now, "--cache-tool", str(cache), "--fill-tool", str(fill)]


def test_extra_run_child_runs_executable_non_py_directly(tmp_path):
    """A child that is not a .py file is run as its own program (kills suffix == .py forced or flipped)."""
    sh = tmp_path / "child.sh"
    sh.write_text("#!/bin/sh\necho first\necho 'ZIP_OK all coins'\nexit 5\n", encoding="utf-8")
    os.chmod(sh, stat.S_IRUSR | stat.S_IWUSR | stat.S_IXUSR)
    assert bfs.run_child(sh, []) == (5, "ZIP_OK all coins")


def test_extra_run_child_runs_non_executable_py_with_python(tmp_path):
    """A .py child without an exec bit is run through sys.executable."""
    py = stand_in(tmp_path / "child.py", "a\nB0 fill OK x\n", 0)
    os.chmod(py, stat.S_IRUSR | stat.S_IWUSR)
    rc, line = bfs.run_child(py, [])
    assert (rc, line) == (0, "B0 fill OK x")
    assert isinstance(line, str)


def test_extra_run_child_bad_utf8_is_replaced(tmp_path):
    """Undecodable child bytes are replaced, never raised (errors='replace')."""
    py = stand_in(tmp_path / "child.py", "", 0, raw=b"ok \xff\xfe end\n")
    rc, line = bfs.run_child(py, [])
    assert rc == 0
    assert line.startswith("ok ") and line.endswith(" end")
    assert "�" in line


def test_extra_last_line_empty_text():
    """No non-empty line gives '' (kills dropping the empty-list guard)."""
    assert bfs.last_line("") == ""
    assert bfs.last_line("\n   \n\t\n") == ""
    assert bfs.last_line("a\nb\n\n") == "b"


def test_extra_cache_wait_carries_cache_line(tmp_path, capsys):
    """Cache exit 3: the WAIT line carries the cache last line word for word (ruling 4 point 1c)."""
    cache = stand_in(tmp_path / "cache.py", "checking\nZIP_WAITING BTCUSDT 20261209\n", 3)
    fill = stand_in(tmp_path / "fill.py", "never\n", 0)
    rc = bfs.main(run_argv(tmp_path, cache, fill, EARLY))
    out = capsys.readouterr().out.splitlines()
    assert rc == 3
    assert out == [f"fill {DAY}: CACHE ZIP_WAITING BTCUSDT 20261209",
                   f"fill {DAY}: WAIT FILL_WAITING {DAY} ZIP_WAITING BTCUSDT 20261209"]


def test_extra_late_with_no_detail_has_no_trailing_space(tmp_path, capsys):
    """Fill exit 3 with no WAIT file, at D+1 10:00:00Z: LATE line ends at the day, no trailing space."""
    cache = stand_in(tmp_path / "cache.py", "ZIP_OK\n", 0)
    fill = stand_in(tmp_path / "fill.py", "", 3)
    rc = bfs.main(run_argv(tmp_path, cache, fill, LATE))
    out = capsys.readouterr().out.splitlines()
    assert rc == 4
    assert out == [f"fill {DAY}: CACHE ZIP_OK", f"fill {DAY}: LATE DAY_LATE {DAY}"]


def test_extra_bad_now_names_the_form(tmp_path, capsys):
    """A bad --now is refused with exit 2 and the asked form named on stderr."""
    cache = stand_in(tmp_path / "cache.py", "x\n", 0)
    with pytest.raises(SystemExit) as e:
        bfs.main(run_argv(tmp_path, cache, cache, "2026-12-10 10:00"))
    assert e.value.code == 2
    err = capsys.readouterr().err
    assert "--now must be YYYY-MM-DDTHH:MM:SSZ" in err
    assert err.startswith("usage: build_fill_step run")


def test_extra_feed_is_required(tmp_path, capsys):
    """run without --feed is a usage error, exit 2 (the command line names --feed F)."""
    argv = run_argv(tmp_path, tmp_path / "c.py", tmp_path / "f.py", EARLY)
    i = argv.index("--feed")
    del argv[i:i + 2]
    with pytest.raises(SystemExit) as e:
        bfs.main(argv)
    assert e.value.code == 2
    assert "--feed" in capsys.readouterr().err


def test_extra_help_names_prog_and_run(capsys):
    """--help names the program and what run does."""
    with pytest.raises(SystemExit) as e:
        bfs.main(["--help"])
    assert e.value.code == 0
    out = capsys.readouterr().out
    assert out.startswith("usage: build_fill_step ")
    assert "cache, fill, check D and print one end word" in out
