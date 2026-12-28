"""T3 extra tests for job_slow_check (tester8, 8 Dec 2026): planted faults the first T3 run left alive.

- a .status file with no started line, or a negative exit, is read as it is written;
- a runner.log END line counts (with or without "exit= in Ns"), and a line that is not utf-8 does not stop the read;
- the local-time cache keeps the value it returns;
- a neighbour with START and no END whose full name holds several "_" is matched to its status file by its number;
- --built-root is required (the design: every root an argument);
- the printed summary: seconds written "N s", and only steps with ratio >= 2 count toward "beside N slow steps".
"""
import calendar
import importlib
import time

import pytest

T0 = calendar.timegm((2026, 11, 8, 1, 0, 0, 0, 0, 0))


def local_stamp(unix):
    """A runner.log time stamp in this Mac's local time, as the runner writes it."""
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(unix))


def mod():
    """The tool's module, from src/ on the path the keeper sets."""
    return importlib.import_module("job_slow_check")


def lane_with_status(root, lane, name, text):
    """A runner root holding one lane whose logs/ has one .status file."""
    logs = root / lane / "logs"
    logs.mkdir(parents=True)
    (logs / f"{name}.status").write_text(text)
    return mod().Runner(root)


def test_extra_status_without_started_line(tmp_path):
    """A .status with no started line gives start None and still its end, seconds and exit."""
    runner = lane_with_status(tmp_path, "Q_AA", "30000001_judge_x",
                              f"job=30000001_judge_x\nexit=0\nended={T0 + 300}\nseconds=300\n")
    assert mod().job_times(runner, "Q_AA", "30000001", T0 + 999) == (None, T0 + 300, 300, "no", 0)


def test_extra_status_negative_exit(tmp_path):
    """exit=-9 (killed) is read as -9, not dropped."""
    runner = lane_with_status(tmp_path, "Q_AA", "30000002_judge_x",
                              f"job=30000002_judge_x\nexit=-9\nstarted={T0}\nended={T0 + 50}\nseconds=50\n")
    assert mod().job_times(runner, "Q_AA", "30000002", T0 + 999) == (T0, T0 + 50, 50, "no", -9)


def test_extra_runner_log_end_lines(tmp_path):
    """END lines set end and seconds: 'in Ns' when written, else end minus start; a non utf-8 byte is skipped."""
    p = tmp_path / "runner.log"
    p.write_bytes(
        (f"[{local_stamp(T0)}] START 50000001_judge_a_b  (free 1MB)\n"
         f"[{local_stamp(T0 + 40)}] END   50000001_judge_a_b exit=0 in 37s  log=x\n").encode()
        + b"\xff\xfe junk line\n"
        + (f"[{local_stamp(T0 + 10)}] START 50000002_judge_c  (free 1MB)\n"
           f"[{local_stamp(T0 + 70)}] END   50000002_judge_c\n").encode())
    jobs = mod().read_runner_log(p, {})
    assert jobs == {"50000001_judge_a_b": [T0, T0 + 40, 37], "50000002_judge_c": [T0 + 10, T0 + 70, 60]}


def test_extra_local_time_cache_keeps_value():
    """The cache holds the UTC seconds it returned, so a second call reads the same number."""
    cache = {}
    stamp = local_stamp(T0)
    got = mod().local_to_utc(stamp, cache)
    assert got == T0
    assert cache == {stamp: T0}
    assert mod().local_to_utc(stamp, cache) == T0


def test_extra_neighbour_long_name_ended_by_status(tmp_path):
    """A START-only neighbour named 60000001_judge_LAYERS_x takes its status end and seconds, not 'running'."""
    runner = lane_with_status(tmp_path, "Q_NN", "60000001_judge_LAYERS_x",
                              f"job=60000001_judge_LAYERS_x\nexit=0\nstarted={T0}\nended={T0 + 90}\nseconds=90\n")
    (tmp_path / "Q_NN" / "runner.log").write_text(
        f"[{local_stamp(T0)}] START 60000001_judge_LAYERS_x  (free 1MB)\n")
    assert mod().neighbours(runner, T0 + 5000) == [(T0, T0 + 90, "60000001_judge_LAYERS_x", "Q_NN", "90")]


def test_extra_built_root_required(tmp_path):
    """Leaving out --built-root is refused by the command line."""
    with pytest.raises(SystemExit):
        mod().parse_args(["--day", "20261107", "--state-root", str(tmp_path), "--runner-root", str(tmp_path),
                          "--out", str(tmp_path)])


def row(step, seconds, ratio, beside):
    """One output row as build_rows writes it."""
    return {"step": step, "job": "1", "seconds": seconds, "running": "no", "ref_seconds": None,
            "ratio": ratio, "beside": beside}


def test_extra_summary_lines(capsys):
    """Seconds print as 'N s' or '-'; a shared neighbour is named only when two steps at ratio >= 2 share it."""
    both = "70000001_a (Q_X, 5); 70000002_b (Q_Y, 6)"
    rows = [row("s1", 300, 2.0, both), row("s2", None, 2.0, "70000001_a (Q_X, 5)"),
            row("s3", 10, 1.9, both), row("s4", 10, 1.0, both)]
    mod().print_summary(rows, "20261107", "20261106")
    lines = capsys.readouterr().out.splitlines()
    assert lines[1] == "s1  J1  300 s  x2.0  running no"
    assert lines[2] == "s2  J1  -  x2.0  running no"
    assert [x for x in lines if x.startswith("beside")] == ["beside 2 slow steps: 70000001_a (Q_X, 5)"]
