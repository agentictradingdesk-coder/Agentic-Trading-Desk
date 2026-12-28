"""T3 extra tests for job_slow_check (tester8, 8 Dec 2026): the lines no T2 test ran.

- a runner.log line holding START or END that is not a runner line is skipped, and the lines after it still count;
- a neighbour with a START and no END whose .status file says it ended takes the status end and seconds
  (or ended minus start when seconds is empty), never "running";
- the file run as a program exits with main's code.
"""
import calendar
import importlib
import runpy
import sys
import time
from pathlib import Path

import pyarrow.parquet as pq

DAY = "20261107"
T0 = calendar.timegm((2026, 11, 8, 1, 0, 0, 0, 0, 0))
NOW = T0 + 1600


def local_stamp(unix):
    """A runner.log time stamp in this Mac's local time, as the runner writes it."""
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(unix))


def iso(unix):
    """UTC ISO with Z, as LOG.txt and --now write it."""
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(unix))


def make_world(root):
    """One step alpha (J30000001 in Q_AA, 300 s) and two Q_NN neighbours with START but no END in runner.log."""
    state, runner, built, out = root / "state", root / "runner", root / "built", root / "out"
    (state / DAY).mkdir(parents=True)
    built.mkdir()
    (state / DAY / "LOG.txt").write_text(
        f"{iso(T0 - 100)} BUILD DAY V1 {DAY}: alpha J30000001 FILED in Q_AA\n")
    aa = runner / "Q_AA" / "logs"
    aa.mkdir(parents=True)
    own = "30000001_judge_LAYERS_alpha_" + DAY
    (aa / f"{own}.status").write_text(
        f"job={own}\nexit=0\nstarted={T0}\nended={T0 + 300}\nseconds=300\nkilled=\nkill_verified=n/a\n")
    (runner / "Q_AA" / "runner.log").write_text(
        f"[{local_stamp(T0)}] START {own}  (free 57016MB)\n"
        f"[{local_stamp(T0 + 300)}] END   {own} exit=0 in 300s  log=x\n")
    nn = runner / "Q_NN" / "logs"
    nn.mkdir(parents=True)
    # finished per its status file, seconds given: label 50
    (nn / "40000001_other.status").write_text(
        f"job=40000001_other\nexit=0\nstarted={T0 + 10}\nended={T0 + 60}\nseconds=50\n")
    # finished per its status file, seconds empty: label is ended minus the runner.log start, 60
    (nn / "40000002_late.status").write_text(
        f"job=40000002_late\nexit=0\nstarted={T0 + 20}\nended={T0 + 80}\nseconds=\n")
    (runner / "Q_NN" / "runner.log").write_text(
        "a note: START of the lane, not a runner line\n"
        f"[{local_stamp(T0 + 10)}] START 40000001_other  (free 1MB)\n"
        "[bad stamp] END   40000001_other exit=0 in 9s\n"
        f"[{local_stamp(T0 + 20)}] START 40000002_late  (free 1MB)\n")
    args = ["--day", DAY, "--now", iso(NOW), "--state-root", str(state), "--runner-root", str(runner),
            "--built-root", str(built), "--out", str(out)]
    return args, out


def test_extra_neighbour_ended_by_status_and_bad_lines_skipped(tmp_path):
    """C5 beside: no-END neighbours ended by their status file carry its seconds; bad lines change nothing."""
    mod = importlib.import_module("job_slow_check")
    args, out = make_world(tmp_path)
    assert mod.main(args) == 0
    rows = pq.ParquetFile(str(out / f"SLOW_{DAY}.parquet")).read().to_pylist()
    assert len(rows) == 1
    assert rows[0]["beside"] == "40000001_other (Q_NN, 50); 40000002_late (Q_NN, 60)"
    assert "running" not in rows[0]["beside"]


def test_extra_run_as_program_exits_with_main_code(tmp_path, monkeypatch):
    """Run as a program, the file exits 0 on a day with a LOG.txt and 2 on a day without one."""
    mod = importlib.import_module("job_slow_check")
    src = Path(mod.__file__)
    args, out = make_world(tmp_path)
    codes = []
    for day in (DAY, "20261101"):
        day_args = list(args)
        day_args[1] = day
        monkeypatch.setattr(sys, "argv", [str(src), *day_args])
        try:
            runpy.run_path(str(src), run_name="__main__")
            codes.append(None)
        except SystemExit as exc:
            codes.append(exc.code)
    assert codes == [0, 2]
    assert (out / f"SLOW_{DAY}.parquet").is_file()
