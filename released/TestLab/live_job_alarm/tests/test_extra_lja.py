"""T3 tests of live_job_alarm: the branches the locked tests do not reach, exact texts, and two budgets of the design.

Every name starts with test_extra_lja, so that one word runs them all. The clock zone is set far from UTC on purpose.
"""

import argparse
import datetime as dt
import json
import os
import runpy
import signal
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import live_job_alarm
import lja_jobs
import lja_judge
import lja_read
import lja_send
import lja_write
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from test_live_job_alarm import NOW, RECEIVERS, World, at, job, run_main, tick_line, tool_file, write_file_at
from test_live_job_alarm import write_health_lines, write_health_parquet, write_jobs, write_ticks

KINDS = frozenset(lja_read.KINDS)


@pytest.fixture(autouse=True)
def zone_far_from_utc(monkeypatch):
    monkeypatch.setenv("TZ", "America/New_York")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


@pytest.fixture
def w(tmp_path):
    return World(tmp_path, fast=True)


def one(kind, path, **more):
    return lja_jobs.Job(**job("x", kind, path, **more))


def read(kind, path, now=NOW):
    return lja_read.newest(one(kind, path), now)


def row(**change):
    base = lja_judge.Age(NOW, "x", "2026-12-12T14:00:00Z", 777.4, 130, "yes", "OLD", None)
    return base._replace(**change)


def names(folder):
    return sorted(p.name for p in folder.iterdir())


# ---------------------------------------------------------------- sends


def test_extra_lja_commands_are_exact():
    text = "main: late; newest output 777 s old; limit 130 s"
    words = ["send", "testlab", "scribe", "Live job alarm: main: late", "--text", text]
    assert lja_send.inbox_command("/a/inbox", "testlab", "scribe", text) == ["/a/inbox", *words]
    assert lja_send.inbox_command("/a/inbox.py", "testlab", "scribe", text) == [sys.executable, "-B", "/a/inbox.py", *words]
    assert lja_send.notify_command("/a/show", text) == ["/a/show", "Live job alarm", text]
    assert lja_send.notify_command("/usr/bin/osascript", text) == [
        *("/usr/bin/osascript", "-e", "on run argv"),
        *("-e", "display notification (item 2 of argv) with title (item 1 of argv)", "-e", "end run"),
        *("Live job alarm", text),
    ]


def test_extra_lja_results_keep_the_order_of_the_commands(tmp_path):
    commands = [["/bin/sh", "-c", "sleep 0.3; exit 7"], [str(tmp_path / "gone")], ["/usr/bin/true"]]
    got = lja_send.send_all(commands, time.monotonic() + 15)
    assert [r.result for r in got] == ["failed: exit 7", "failed: not started, No such file or directory", "ok"]
    assert 0.3 <= got[0].seconds < 15 and all(0 <= r.seconds < 15 for r in got)
    assert all(abs(r.sent_t - time.time()) < 30 for r in got)
    assert lja_send.send_all([], time.monotonic()) == []


def test_extra_lja_a_running_send_is_killed_at_the_cut(monkeypatch):
    real, started = subprocess.Popen, []

    def spy(command, **options):
        started.append((real(command, **options), options))
        return started[-1][0]

    monkeypatch.setattr(lja_send.subprocess, "Popen", spy)
    got = lja_send.send_all([["/bin/sleep", "60"]], time.monotonic() + 0.3)
    child, options = started[0]
    assert got[0].result == "failed: timeout" and 0.3 <= got[0].seconds < 20
    assert child.returncode == -signal.SIGKILL
    assert options == {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "start_new_session": True}


def test_extra_lja_missing_inbox_program_is_a_failed_row(w):
    w.inbox = str(w.root / "no_such_program")
    write_jobs(w.jobs, [job("x", "tick_log", w.src / "gone")])
    assert w.check() == 0
    by = {r["receiver"]: r["result"] for r in w.sent()}
    failed = "failed: not started, No such file or directory"
    assert by == dict(zip(RECEIVERS, (failed, failed, "ok", "ok"), strict=True))
    assert "inbox" not in w.row("x")["alarm_sent_to"]


def test_extra_lja_nine_late_jobs_reach_all_receivers_in_one_check(w):
    write_jobs(w.jobs, [job(f"j{i}", "tick_log", w.src / "gone") for i in range(9)])
    start = time.time()
    assert w.check() == 0
    assert time.time() - start < 20  # the request: within 20 s of the check
    rows = w.sent()
    assert len(rows) == 36 and {r["result"] for r in rows} == {"ok"}
    assert {(r["job"], r["receiver"]) for r in rows} == {(f"j{i}", r) for i in range(9) for r in RECEIVERS}


# ---------------------------------------------------------------- judging and texts


def test_extra_lja_due_table():
    late, on_time, told = row(), row(late="no"), lja_judge.Told
    assert lja_judge.due(late, None) == "late"
    assert lja_judge.due(late, told("back", NOW)) == "late"
    assert lja_judge.due(on_time, None) is None
    assert lja_judge.due(on_time, told("back", NOW - 5000)) is None
    for event in ("late", "still_late"):
        assert lja_judge.due(on_time, told(event, NOW - 20)) == "back"
        assert lja_judge.due(late, told(event, NOW - 599)) is None
        assert lja_judge.due(late, told(event, NOW - 600)) == "still_late"


def test_extra_lja_messages_are_exact():
    message = lja_judge.message
    warm = "2026-12-12T14:46:23Z"
    missing = {"age_s": None, "newest_output_time": None}
    assert message(row(), "late") == "x: late; newest output 777 s old; limit 130 s"
    assert message(row(warming_since=warm), "late") == "x: late, warming up since 14:46Z; newest output 777 s old; limit 130 s"
    assert message(row(warming_since=warm), "still_late").startswith("x: still late, warming up since 14:46Z; newest")
    assert message(row(), "still_late") == "x: still late; newest output 777 s old; limit 130 s"
    assert message(row(age_s=5.0), "back") == "x: back on time; newest output 5 s old; limit 130 s"
    assert message(row(**missing, reason="NO_OUTPUT"), "late") == "x: late; no output found; limit 130 s"
    assert message(row(**missing, reason="NOT_READABLE"), "late") == "x: late; not readable; limit 130 s"


def test_extra_lja_top_line_is_exact():
    fine = row(job="b", late="no")
    gone = row(job="c", age_s=None, reason="NO_OUTPUT")
    assert lja_judge.top_line([row(), fine, gone]) == "LATE: x (newest output 777 s old), c (no output found)"
    assert lja_judge.top_line([fine, fine]) == "live outputs on time: 2 of 2"


def test_extra_lja_warming_keeps_its_first_time_and_ends_when_on_time():
    old = lja_read.Reading(NOW - 1000.0, "", True)
    j = one("tick_log", "/a/b")
    assert lja_judge.judge(j, old, NOW, None).warming_since == "2026-12-12T14:46:23Z"
    assert lja_judge.judge(j, old, NOW, "2026-12-12T14:00:00Z").warming_since == "2026-12-12T14:00:00Z"
    assert lja_judge.judge(j, old._replace(started=False), NOW, "2026-12-12T14:00:00Z").warming_since is None
    assert lja_judge.judge(j, old._replace(output_t=NOW - 9.0), NOW, None).warming_since is None
    assert lja_judge.judge(j, lja_read.Reading(None, "NO_OUTPUT", True), NOW, None).warming_since == "2026-12-12T14:46:23Z"


def test_extra_lja_sent_to_names_only_who_was_reached():
    def sent(name, receiver, result):
        return lja_write.Sent(NOW, name, "late", receiver, float(NOW), 0.1, result, "m")

    rows = [sent("x", "a inbox", "ok"), sent("x", "b inbox", "failed: exit 1"), sent("x", "c", "ok"), sent("y", "d", "ok")]
    assert live_job_alarm._reached("x", rows) == "a inbox 2026-12-12T14:46:23Z; c 2026-12-12T14:46:23Z"
    assert live_job_alarm._reached("x", rows[1:2]) is None


# ---------------------------------------------------------------- reading


def test_extra_lja_start_lines(w):
    log = w.src / "log"
    tick = tick_line(NOW - 100)
    for tail, started in (("START again\n", True), ("start, reading\n", True), ("started\n", False), ("a start\n", False)):
        log.write_text(tick + tail)  # the tick is the very first byte of the log
        assert read("tick_log", log) == (NOW - 40.0, "", started), tail
    log.write_text("start, reading\n" + tick)
    assert read("tick_log", log).started is False
    log.write_text("start, reading\n")
    assert read("tick_log", log) == (None, "NO_OUTPUT", True)


def test_extra_lja_one_line_health_file_and_a_zoneless_utc(w):
    p = w.src / "h.jsonl"
    p.write_text('{"utc": "2026-12-12T14:46:00"}\n')
    assert read("health_jsonl", p) == (float(NOW - 23), "", False)
    p.write_text('{"utc": "2026-12-12T15:46:00+01:00"}\n')
    assert read("health_jsonl", p).output_t == NOW - 23
    p.write_text('{"utc": "2026-12-12T14:46:00Z"}')  # still being written: no whole line yet
    assert read("health_jsonl", p) == (None, "NO_OUTPUT", False)


@pytest.mark.parametrize("line", ["[1]", '{"z": 1}', '{"utc": null}', '{"utc": "noon"}', "ÿ"])
def test_extra_lja_broken_health_lines_are_not_readable(w, line):
    (w.src / "h").write_bytes(line.encode("latin-1") + b"\n")
    assert read("health_jsonl", w.src / "h") == (None, "NOT_READABLE", False)


def test_extra_lja_impossible_values_are_not_readable(w):
    (w.src / "tick").write_text(f"tick {10**30} rows\n")
    pq.write_table(pa.table({"other": [1]}), w.src / "no_t")
    pq.write_table(pa.table({"t": pa.array([None], pa.int64())}), w.src / "null_t")
    (w.src / "folder").mkdir()
    for kind, name in (("tick_log", "tick"), ("health_parquet", "no_t"), ("health_parquet", "null_t"), ("file_mtime", "folder")):
        assert read(kind, w.src / name) == (None, "NOT_READABLE", False), name


def test_extra_lja_only_column_t_of_the_last_row_group_is_read(w, monkeypatch):
    write_health_parquet(w.src / "p", [NOW - 300, NOW - 200, NOW - 100])
    real, asked = pq.ParquetFile.read_row_group, []

    def spy(self, i, **options):
        asked.append((i, options))
        return real(self, i, **options)

    monkeypatch.setattr(pq.ParquetFile, "read_row_group", spy)
    assert read("health_parquet", w.src / "p").output_t == NOW - 100
    assert asked == [(1, {"columns": ["t"]})]


def test_extra_lja_dated_paths_at_the_day_edge(w):
    now = at("2026-12-13T00:00:10")
    path = w.src / "h_%Y%m%d.jsonl"
    write_health_lines(w.src / "h_20261212.jsonl", [now - 40])
    assert read("health_jsonl", path, now).output_t == now - 40
    (w.src / "h_20261213.jsonl").write_text("no json\n")  # today's file is there and broken: yesterday's does not hide it
    assert read("health_jsonl", path, now) == (None, "NOT_READABLE", False)
    # no folder of today yet: yesterday's is read; with no folder of either day it is not readable
    (w.src / "day=20261212").mkdir()
    write_health_parquet(w.src / "day=20261212" / "H", [now - 70])
    assert read("health_parquet", w.src / "day=%Y%m%d" / "H", now).output_t == now - 70
    assert read("health_parquet", w.src / "day=%Y%m%d" / "H", now + 2 * 86400) == (None, "NOT_READABLE", False)


def test_extra_lja_age_and_written_time_agree_to_the_microsecond(w):
    p = w.src / "f"
    p.write_text("x\n")
    ns = (NOW - 20) * 10**9 + 123456789
    os.utime(p, ns=(ns, ns))
    write_jobs(w.jobs, [job("f", "file_mtime", p)])
    assert w.check() == 0
    r = w.row("f")
    t = dt.datetime.fromisoformat(r["newest_output_time"])
    assert t.microsecond in (123456, 123457) and r["age_s"] == NOW - t.timestamp()


# ---------------------------------------------------------------- the job table


def table_of(file, /, **change):
    cols = {k: pa.array([v]) for k, v in job("a", "file_mtime", "/a/b").items()}
    pq.write_table(pa.table({**cols, **change}), file)
    return file


def test_extra_lja_other_text_and_whole_number_types_are_taken(tmp_path):
    p = table_of(tmp_path / "t", job=pa.array(["a"], pa.large_string()), cadence_s=pa.array([7], pa.int32()))
    assert lja_jobs.load(p, KINDS) == [lja_jobs.Job("a", "file_mtime", "/a/b", 7, 60, 600)]
    assert lja_jobs.limit_s(lja_jobs.load(p, KINDS)[0]) == 77


@pytest.mark.parametrize(
    "change",
    [
        {"job": pa.array([None], pa.string())},
        {"cadence_s": pa.array([None], pa.int64())},
        {"usual_publish_s": pa.array([-1])},
        {"kind": pa.array(["guess"])},
    ],
)
def test_extra_lja_bad_rows_are_named(tmp_path, change):
    name = None if "job" in change else "a"
    with pytest.raises(lja_jobs.BadTable) as e:
        lja_jobs.load(table_of(tmp_path / "t", **change), KINDS)
    kinds = "['file_mtime', 'health_jsonl', 'health_parquet', 'tick_log']"
    assert str(e.value) == f"job {name}: repeated, an empty value, seconds below 0, or a kind not in {kinds}"


def test_extra_lja_bad_tables_are_named(tmp_path):
    p = table_of(tmp_path / "t", path=pa.array([5]), cadence_s=pa.array([1.5]))
    with pytest.raises(lja_jobs.BadTable) as e:
        lja_jobs.load(p, KINDS)
    start = f"the job table {p} has no rows, or lacks these columns with their type: "
    assert str(e.value) == start + "['path', 'cadence_s']"
    pq.write_table(pq.ParquetFile(table_of(p)).read().slice(0, 0), p)
    with pytest.raises(lja_jobs.BadTable) as e:
        lja_jobs.load(p, KINDS)
    assert str(e.value) == start + "[]"
    with pytest.raises(lja_jobs.BadTable) as e:
        lja_jobs.load(tmp_path / "gone", KINDS)
    assert str(e.value).startswith(f"the job table {tmp_path / 'gone'} cannot be read: ")


def test_extra_lja_a_link_to_an_alert_log_is_refused(w, capfd):
    (w.src / "ALERTS.tsv").write_text("x\n")
    (w.src / "fine.log").symlink_to(w.src / "ALERTS.tsv")
    write_jobs(w.jobs, [job("x", "tick_log", w.src / "fine.log")])
    assert w.check() == 2
    rule = "a job's age is read from its OUTPUT and not from an alert log"
    assert capfd.readouterr().err == f"REFUSED: job x: {rule}: {w.src / 'fine.log'}\n"
    assert names(w.out) == []


# ---------------------------------------------------------------- the record


def test_extra_lja_files_and_state_are_exact(w, monkeypatch):
    real, moved = os.replace, []

    def spy(a, b):
        moved.append((Path(a).name, Path(b).name))
        real(a, b)

    monkeypatch.setattr(lja_write.os, "replace", spy)
    write_jobs(w.jobs, [job("x", "tick_log", w.src / "gone")])
    assert w.check() == 0
    assert names(w.out) == ["AGES_20261212.parquet", "HEARTBEAT.parquet", "SENT.parquet", "STATE.json"]
    assert set(moved) == {(f".{n}.part", n) for n in names(w.out)}
    assert w.state() == {"check_t": NOW, "top_line": "LATE: x (no output found)", "jobs": w.ages()}
    assert w.state()["jobs"][0]["alarm_sent_to"].count("Z") == 4


def test_extra_lja_a_check_made_again_replaces_its_rows_in_order(w):
    write_file_at(w.src / "f", NOW)
    write_jobs(w.jobs, [job("b", "file_mtime", w.src / "f"), job("a", "file_mtime", w.src / "f")])
    for now in (NOW + 20, NOW, NOW + 20):
        assert w.check(now) == 0
    assert [(r["check_t"], r["job"]) for r in w.ages()] == [(NOW, "a"), (NOW, "b"), (NOW + 20, "a"), (NOW + 20, "b")]


@pytest.mark.parametrize("name", ["SENT.parquet", "AGES_20261212.parquet"])
def test_extra_lja_a_broken_record_is_never_written_over(w, capfd, name):
    write_jobs(w.jobs, [job("x", "tick_log", w.src / "gone")])
    path = w.out / name
    path.write_bytes(b"broken")
    assert w.check() == 3
    assert capfd.readouterr().err.startswith(f"the record {path} cannot be read: ")
    assert path.read_bytes() == b"broken"
    pq.write_table(pa.table({"check_t": [NOW]}), path)
    before = path.read_bytes()
    assert w.check() == 3
    assert capfd.readouterr().err == f"the record {path} has other columns than this tool writes\n"
    assert path.read_bytes() == before and names(w.out) == [name]


# ---------------------------------------------------------------- the command and its loop


@pytest.mark.parametrize("gone", ["--jobs", "--out", "--inbox", "--sender", "--to", "--notify"])
def test_extra_lja_each_setting_is_needed(w, capfd, gone):
    args = w.args("--once")
    i = args.index(gone)
    assert run_main(args[:i] + args[i + 2 :]) == 2
    assert f"the following arguments are required: {gone}\n" in capfd.readouterr().err


def test_extra_lja_bad_clock_settings_exit_3(w, capfd):
    write_file_at(w.src / "f", NOW)
    write_jobs(w.jobs, [job("x", "file_mtime", w.src / "f")])
    for more in (["--now", str(NOW)], ["--once", "--check-every", "0"], ["--once", "--check-every", "21"]):
        assert run_main(w.args(*more)) == 3
        assert capfd.readouterr().err == "--check-every is 1 to 20 seconds, and --now is only for --once\n"
    assert names(w.out) == []
    assert run_main(w.args("--once", "--now", str(NOW), "--check-every", "1")) == 0


def test_extra_lja_help_says_what_it_does(w, capfd):
    assert run_main(["--help"]) == 0
    assert "judges the age of each live job" in capfd.readouterr().out


def test_extra_lja_a_new_out_folder_and_spaces_between_members(w):
    w.out = w.root / "new" / "deep"
    write_jobs(w.jobs, [job("x", "tick_log", w.src / "gone")])
    args = w.args("--once", "--now", str(NOW))
    args[args.index("--to") + 1] = "scribe, testlab"
    assert run_main(args) == 0
    assert sorted(r["receiver"] for r in w.sent()) == sorted(RECEIVERS)


def test_extra_lja_run_as_a_program(w, monkeypatch):
    write_file_at(w.src / "f", time.time())
    write_jobs(w.jobs, [job("x", "file_mtime", w.src / "f")])
    monkeypatch.setattr(sys, "argv", ["live_job_alarm.py", *w.args("--once")])
    start = int(time.time())
    with pytest.raises(SystemExit) as e:
        runpy.run_path(str(tool_file()), run_name="__main__")
    assert e.value.code == 0
    assert start <= w.state()["check_t"] <= time.time()


def test_extra_lja_sends_are_cut_15_s_after_the_check_starts(w, monkeypatch):
    real, left = lja_send.send_all, []

    def spy(commands, cut_at):
        left.append(cut_at - time.monotonic())
        return real(commands, cut_at)

    monkeypatch.setattr(lja_send, "send_all", spy)
    write_jobs(w.jobs, [job("x", "tick_log", w.src / "gone")])
    assert w.check() == 0
    assert len(left) == 1 and 10 < left[0] <= 15  # decisions.toml: 15 s, counted from the start of the check


class Clock:
    """A clock that moves only when the loop waits, and a stop flag set by the tool's own SIGTERM handler."""

    def __init__(self, now, out, checks):
        self.now, self.out, self.left = now, out, checks
        self.waits, self.on_disk, self.handlers, self.stopped = [], [], {}, False

    def is_set(self):
        return self.stopped

    def set(self):
        self.stopped = True

    def wait(self, seconds):
        self.waits.append(round(seconds, 3))
        self.on_disk.append({p.name[5:13]: pq.ParquetFile(p).metadata.num_rows for p in self.out.glob("AGES_*.parquet")})
        self.now += seconds
        self.left -= 1
        if self.left == 0:
            self.handlers[signal.SIGTERM](signal.SIGTERM, None)


def test_extra_lja_loop_over_midnight_until_sigterm(w, monkeypatch):
    clock = Clock(at("2026-12-12T23:59:13") + 0.25, w.out, 6)
    monkeypatch.setattr(live_job_alarm, "time", SimpleNamespace(time=lambda: clock.now, monotonic=time.monotonic))
    monkeypatch.setattr(live_job_alarm, "threading", SimpleNamespace(Event=lambda: clock))
    fake = SimpleNamespace(SIGTERM=signal.SIGTERM, signal=clock.handlers.__setitem__)
    monkeypatch.setattr(live_job_alarm, "signal", fake)
    write_file_at(w.src / "f", at("2026-12-12T23:59:00"))
    write_jobs(w.jobs, [job("x", "file_mtime", w.src / "f")])
    assert run_main(w.args()) == 0  # no --check-every: 20 s
    assert clock.waits[0] == 6.76 and set(clock.waits[1:]) == {20.0}
    midnight = at("2026-12-13T00:00:00")
    assert [r["check_t"] - midnight for r in w.ages("20261212")] == [-47, -40, -20]
    assert [r["check_t"] - midnight for r in w.ages("20261213")] == [0, 20, 40]
    # written at the first check, then at the first check 60 s or more later; the old day is closed at the new one
    assert clock.on_disk == [{"20261212": 1}] * 3 + [{"20261212": 3}] + [{"20261212": 3, "20261213": 2}] * 2


# ---------------------------------------------------------------- budget: the last checks of a full day


def test_speed_extra_lja_a_check_at_the_end_of_a_full_day(w):
    # design: 4,320 checks a day of 9 jobs; one check under 0.5 s wall and 0.1 s processor time, the minute's write included
    write_file_at(w.src / "f", NOW)
    jobs = [one("file_mtime", w.src / "f")._replace(job=f"j{i}") for i in range(9)]
    args = argparse.Namespace(out=str(w.out), to="scribe,testlab", inbox=w.inbox, sender="testlab", notify=w.notify)
    alarm = live_job_alarm.Alarm(args, jobs, NOW)
    day = at("2026-12-12T00:00:00")
    full = [row(check_t=day + 20 * i, job=j.job, late="no", reason="OK")._asdict() for i in range(4320) for j in jobs]
    alarm.ages.table = pa.Table.from_pylist(full, lja_write.AGES)
    wall, cpu = [], []
    for i in range(5):
        alarm.written_t = 0
        a, b = time.perf_counter(), time.process_time()
        alarm.check(NOW + i)
        wall.append(time.perf_counter() - a)
        cpu.append(time.process_time() - b)
    assert len(w.ages()) == 9 * 4325
    assert json.dumps(w.state()).count('"job"') == 9
    assert min(wall) < 0.5 and min(cpu) < 0.1
