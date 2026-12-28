"""T3 tests of live_job_alarm for ruling 4: the loop lives through an outage of open files and tells everyone afterwards.

The loop runs in this process with a planted clock. The outage is planted (errno 23, 24 or 5 raised where a file or a
program would be opened), and once real: the limit of open files of this process is put at what is open already.
What must be in the record is worked out here from the ruling's words, by separate code.
"""

import datetime as dt
import errno
import gc
import importlib.util
import os
import resource
import signal
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import live_job_alarm
import lja_judge
import pyarrow.parquet as pq
import pytest
from test_live_job_alarm import NOW, RECEIVERS, World, at, job, run_main, tool_file, write_file_at, write_jobs

DAYTIME = at("2026-12-12T14:46:20")
MIDNIGHT = at("2026-12-13T00:00:00")
OWN = ("AGES", "SENT", "STATE", "HEARTBEAT")
ALL = ("read", "send", *OWN)
TOP = "owner top line"
MISSED = "back on time, late runs with an alarm that did not arrive: "


def iso(t):
    return f"{dt.datetime.fromtimestamp(t, dt.UTC):%Y-%m-%dT%H:%M:%SZ}"


class Outage:
    """What cannot be opened now: names of ALL, "open <record>" for reading a table, or "real" for the process limit."""

    def __init__(self, monkeypatch, src):
        self.down, self.no, self.commands = frozenset(), errno.ENFILE, []
        self.limit = resource.getrlimit(resource.RLIMIT_NOFILE)
        path_open, write_text, write_table = Path.open, Path.write_text, pq.write_table
        parquet_file, popen = pq.ParquetFile, subprocess.Popen

        def opened(path, *a, **k):
            if path.parent == src:
                self.stop("read")
            return path_open(path, *a, **k)

        def text_written(path, *a, **k):
            if path.name == ".STATE.json.part":
                self.stop("STATE")
            return write_text(path, *a, **k)

        def table_written(table, where, **k):
            self.stop(self.store(where))
            return write_table(table, where, **k)

        def table_opened(where, **k):
            self.stop(f"open {self.store(where)}")
            return parquet_file(where, **k)

        def started(command, **k):
            self.commands.append(command)
            self.stop("send")
            return popen(command, **k)

        monkeypatch.setattr(Path, "open", opened)
        monkeypatch.setattr(Path, "write_text", text_written)
        monkeypatch.setattr(pq, "write_table", table_written)
        monkeypatch.setattr(pq, "ParquetFile", table_opened)
        monkeypatch.setattr(subprocess, "Popen", started)

    @staticmethod
    def store(where):
        """AGES for .AGES_20261212.parquet.part, SENT for SENT.parquet."""
        return Path(where).name.lstrip(".").partition(".")[0].partition("_")[0]

    def stop(self, what):
        if what in self.down:
            raise OSError(self.no, os.strerror(self.no))

    def put(self, down=()):
        """Sets what is down from now on; nothing named: all works."""
        was, self.down = self.down, frozenset(down)
        if "real" in self.down and "real" not in was:
            gc.collect()
            with open(os.devnull, "rb") as f:
                free = f.fileno()  # the lowest free number: all below it are open
            resource.setrlimit(resource.RLIMIT_NOFILE, (free, self.limit[1]))
        elif "real" in was and "real" not in self.down:
            resource.setrlimit(resource.RLIMIT_NOFILE, self.limit)


@pytest.fixture
def w(tmp_path):
    return World(tmp_path, fast=True)


@pytest.fixture
def outage(w, monkeypatch):
    o = Outage(monkeypatch, w.src)
    yield o
    o.put()


class Script:
    """A clock that moves only when the loop waits. Before check i it calls step(i, check_t); after the last, SIGTERM."""

    def __init__(self, start, checks, step):
        self.now, self.checks, self.step = start + 0.01, checks, step
        self.i, self.handlers, self.stopped = 0, {}, False

    def begin(self):
        self.step(0, int(self.now))
        return self

    def is_set(self):
        return self.stopped

    def set(self):
        self.stopped = True

    def wait(self, seconds):
        self.now += seconds
        self.i += 1
        if self.i == self.checks:
            self.handlers[signal.SIGTERM](signal.SIGTERM, None)
        else:
            self.step(self.i, int(self.now))


def run_loop(w, monkeypatch, script, tool=live_job_alarm):
    """The exit code of the loop, one check each 20 s of the script's clock."""
    monkeypatch.setitem(sys.modules, "live_job_alarm", tool)
    monkeypatch.setattr(tool, "time", SimpleNamespace(time=lambda: script.now, monotonic=time.monotonic))
    monkeypatch.setattr(tool, "threading", SimpleNamespace(Event=script.begin))
    monkeypatch.setattr(tool, "signal", SimpleNamespace(SIGTERM=signal.SIGTERM, signal=script.handlers.__setitem__))
    return run_main(w.args())


def plant_jobs(w, names):
    """Jobs with a limit of 5 + 5 + 10 = 20 s."""
    for n in names:
        write_file_at(w.src / n, NOW)
    write_jobs(w.jobs, [job(n, "file_mtime", w.src / n, 5, 5) for n in names])


def touch(w, name, t):
    os.utime(w.src / name, (t, t))


def beat(w):
    return pq.ParquetFile(w.out / "HEARTBEAT.parquet").read()["check_t"].to_pylist()


def outage_case(w, outage, monkeypatch, start, down, tool=live_job_alarm):
    """Seven checks, 20 s apart, the outage at checks 1 to 4. Job a is old from check 1 on, b at checks 1 to 4, c never."""
    plant_jobs(w, "abc")
    beats = []

    def step(i, t):
        outage.put(down if 1 <= i <= 4 else ())
        if i == 5:
            beats.extend(beat(w))
        for n, old in (("a", i >= 1), ("b", 1 <= i <= 4), ("c", False)):
            touch(w, n, start - 1000 if old else t - 5)

    return run_loop(w, monkeypatch, Script(start, 7, step), tool), beats


def wanted(start, down, why):
    """The rows of AGES (check_t, job, late, reason) and of SENT (check_t, job, event, receiver, result, message)."""
    real = "real" in down
    blind = real or "read" in down
    late_jobs = "abc" if blind else "ab"

    def reason(n, i):
        if blind and 1 <= i <= 4:
            return "NOT_READABLE"
        return "OLD" if (n == "a" and i >= 1) or (n == "b" and 1 <= i <= 4) else "OK"

    def found(n, i):
        ages = {"NOT_READABLE": "not readable", "OLD": f"newest output {1000 + 20 * i} s old", "OK": "newest output 5 s old"}
        return ages[reason(n, i)]

    first, back = iso(start + 20), iso(start + 100)
    runs = [f"{n}: first late {first}, back on time {back}, {found(n, 4)}" for n in late_jobs[1:]]
    joint = "; ".join([f"{MISSED}{len(runs)}", *runs])
    sent = []
    for r in RECEIVERS:
        failed = real or ("STATE" if r == TOP else "send") in down
        result = f"failed: {why}" if r == TOP else f"failed: not started, {why}"
        for i in range(1, 5) if failed else (1,):
            for n in late_jobs:
                text = f"{n}: late; {found(n, i)}; limit 20 s; first late {first}"
                sent.append((start + 20 * i, n, "late", r, result if failed else "ok", text))
        if failed:
            text = f"a: late; newest output 1100 s old; limit 20 s; first late {first}"
            sent.append((start + 100, "a", "late", r, "ok", text))
        for n in late_jobs[1:]:
            text = joint if failed else f"{n}: back on time; newest output 5 s old; limit 20 s"
            sent.append((start + 100, n, "back", r, "ok", text))
    rows = [(i, n, reason(n, i)) for i in range(7) for n in "abc"]
    return [(start + 20 * i, n, "no" if why_not == "OK" else "yes", why_not) for i, n, why_not in rows], sorted(sent)


def sent_rows(w):
    return sorted(tuple(r[k] for k in ("check_t", "job", "event", "receiver", "result", "message")) for r in w.sent())


def check_case(w, start, down, why, beats, err):
    """The whole record after outage_case, and the lines on stderr."""
    ages, sent = wanted(start, down, why)
    days = sorted({iso(t)[:10].replace("-", "") for t, *_ in ages})
    assert sent_rows(w) == sent
    got = {d: [(r["check_t"], r["job"], r["late"], r["reason"]) for r in w.ages(d)] for d in days}
    assert got == {d: [a for a in ages if iso(a[0])[:10].replace("-", "") == d] for d in days}
    reached = {(r["check_t"], r["job"]) for d in days for r in w.ages(d) if r["alarm_sent_to"]}
    assert reached == {(s[0], s[1]) for s in sent if s[4] == "ok"}
    stores = {"AGES": [f"AGES_{d}.parquet" for d in days], "STATE": ["STATE.json"]}
    files = {o: stores.get(o, [f"{o}.parquet"]) for o in OWN}
    assert sorted(p.name for p in w.out.iterdir()) == sorted(f for o in OWN for f in files[o])
    assert beat(w) == [start + 120] and w.state()["check_t"] == start + 120
    assert w.state()["top_line"] == "LATE: a (newest output 1120 s old)"  # the missed runs were shown once, at check 5
    broken = OWN if "real" in down else [o for o in OWN if o in down]
    assert beats == [start if "HEARTBEAT" in broken else start + 80]  # a stale heartbeat is the crew's sign
    lines = err.splitlines()
    assert sorted(x.partition(",")[0] for x in lines) == sorted(
        f"{f}: {word}" for o in broken for f in files[o] for word in ("failing", "works again")
    )
    assert all(why in x for x in lines if ": failing" in x)


@pytest.mark.parametrize("start", [DAYTIME, MIDNIGHT - 60], ids=["daytime", "midnight"])
@pytest.mark.parametrize("down", [*((x,) for x in ALL), ALL], ids=[*ALL, "all"])
def test_extra_lja_outage_of_open_files(w, outage, monkeypatch, capfd, start, down):
    code, beats = outage_case(w, outage, monkeypatch, start, down)
    assert code == 0
    check_case(w, start, down, os.strerror(errno.ENFILE), beats, capfd.readouterr().err)


@pytest.mark.parametrize("start", [DAYTIME, MIDNIGHT - 60], ids=["daytime", "midnight"])
def test_extra_lja_outage_with_the_real_limit_of_the_process(w, outage, monkeypatch, capfd, start):
    code, beats = outage_case(w, outage, monkeypatch, start, ("real",))
    assert code == 0
    check_case(w, start, ("real",), os.strerror(errno.EMFILE), beats, capfd.readouterr().err)


@pytest.mark.parametrize("down", [("STATE",), ("HEARTBEAT",), ("AGES",), ("SENT",), ALL], ids=lambda d: "_".join(d))
def test_extra_lja_outage_case_catches_the_old_fault(w, outage, monkeypatch, tmp_path, down):
    """A copy of the tool whose check() lets the OSError out, as before ruling 4, falls over in the same case."""
    copy = tmp_path / "live_job_alarm.py"
    old = "\n\ndef _let_out(self, name, write):\n    write()\n\n\nAlarm._try = _let_out\n"
    copy.write_text(tool_file().read_text() + old)
    spec = importlib.util.spec_from_file_location("live_job_alarm", copy)
    assert spec is not None and spec.loader is not None
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    with pytest.raises(OSError) as e:
        outage_case(w, outage, monkeypatch, DAYTIME, down, tool)
    assert e.value.errno == errno.ENFILE


# ---------------------------------------------------------------- at the start


def start_case(w, outage, monkeypatch, down):
    """A job late since DAYTIME in the record; ten minutes later the loop starts in an outage of two checks."""
    plant_jobs(w, "x")
    touch(w, "x", DAYTIME - 1000)
    assert w.check(DAYTIME) == 0
    script = Script(DAYTIME + 600, 4, lambda i, _t: outage.put(down if i < 2 else ()))
    return run_loop(w, monkeypatch, script)


@pytest.mark.parametrize(
    ("down", "no"),
    [*(((f"open {s}",), n) for s in ("JOBS", "SENT", "AGES") for n in (errno.ENFILE, errno.EMFILE)), (("real",), errno.EMFILE)],
)
def test_extra_lja_outage_at_the_start_waits(w, outage, monkeypatch, capfd, down, no):
    outage.no = no
    assert start_case(w, outage, monkeypatch, down) == 0
    assert [r["check_t"] - DAYTIME for r in w.ages()] == [0, 640, 660]
    late = f"x: late; newest output 1000 s old; limit 20 s; first late {iso(DAYTIME)}"
    still = f"x: still late; newest output 1640 s old; limit 20 s; first late {iso(DAYTIME)}"
    rows = [(DAYTIME, "x", "late", r, "ok", late) for r in RECEIVERS]
    rows += [(DAYTIME + 640, "x", "still_late", r, "ok", still) for r in RECEIVERS]
    assert sent_rows(w) == sorted(rows)
    lines = capfd.readouterr().err.splitlines()
    assert len(lines) == 2 and lines[0].startswith("start: failing, the ") and lines[1] == "start: works again"
    assert os.strerror(no) in lines[0]


@pytest.mark.parametrize("store", ["JOBS", "SENT", "AGES"])
def test_extra_lja_outage_other_errors_at_the_start_end_with_3(w, outage, monkeypatch, store):
    outage.no = errno.EIO
    assert start_case(w, outage, monkeypatch, (f"open {store}",)) == 3
    outage.put()
    assert [r["check_t"] for r in w.ages()] == [DAYTIME] and len(w.sent()) == 4


# ---------------------------------------------------------------- the edges of ruling 4


def test_extra_lja_outage_once_sends_first_and_exits_1(w, outage):
    plant_jobs(w, "x")
    touch(w, "x", NOW - 1000)
    outage.put(OWN)
    assert w.check() == 1
    assert len(outage.commands) == 3  # two inboxes and the notification
    assert list(w.out.iterdir()) == []


def test_extra_lja_outage_that_lasts_to_the_end_exits_1(w, outage, monkeypatch):
    plant_jobs(w, "x")
    assert run_loop(w, monkeypatch, Script(DAYTIME, 2, lambda _i, _t: outage.put(OWN))) == 1


def test_extra_lja_outage_then_a_restart_still_tells_the_missed_run(w, outage, monkeypatch):
    plant_jobs(w, "x")

    def step(i, t):
        outage.put(("send",) if i else ())
        touch(w, "x", DAYTIME - 1000 if i else t - 5)

    assert run_loop(w, monkeypatch, Script(DAYTIME, 2, step)) == 0
    outage.put()
    touch(w, "x", DAYTIME + 55)
    assert w.check(DAYTIME + 60) == 0
    run = f"x: first late {iso(DAYTIME + 20)}, back on time {iso(DAYTIME + 60)}, newest output 1020 s old"
    texts = dict.fromkeys(RECEIVERS, f"{MISSED}1; {run}")
    texts[TOP] = "x: back on time; newest output 5 s old; limit 20 s"  # the top line did show that x was late
    got = {r["receiver"]: r["message"] for r in w.sent() if r["check_t"] == DAYTIME + 60 and r["result"] == "ok"}
    assert got == texts
    assert w.check(DAYTIME + 70) == 0 and w.sent_at(DAYTIME + 70) == []


def test_extra_lja_outage_with_two_late_runs_of_one_job(w, outage, monkeypatch):
    plant_jobs(w, "x")

    def step(i, t):
        outage.put(("send",) if 1 <= i <= 4 else ())
        touch(w, "x", DAYTIME - 1000 if i in (1, 3) else t - 5)

    assert run_loop(w, monkeypatch, Script(DAYTIME, 7, step)) == 0
    one = f"x: first late {iso(DAYTIME + 20)}, back on time {iso(DAYTIME + 40)}, newest output 1020 s old"
    two = f"x: first late {iso(DAYTIME + 60)}, back on time {iso(DAYTIME + 80)}, newest output 1060 s old"
    rows = [r for r in w.sent() if r["receiver"] == "testlab inbox"]
    assert [(r["check_t"] - DAYTIME, r["event"], r["result"] == "ok") for r in rows] == [
        *((20, "late", False), (40, "back", False), (60, "late", False), (80, "back", False), (100, "back", True)),
    ]
    assert rows[1]["message"] == f"{MISSED}1; {one}"
    assert rows[4]["message"] == f"{MISSED}2; {one}; {two}"


def test_extra_lja_outage_a_broken_file_of_the_new_day_is_left(w, monkeypatch, capfd):
    plant_jobs(w, "x")
    path = w.out / "AGES_20261213.parquet"
    path.write_bytes(b"broken")
    script = Script(MIDNIGHT - 20, 3, lambda _i, t: touch(w, "x", t - 5))
    assert run_loop(w, monkeypatch, script) == 1
    assert path.read_bytes() == b"broken"
    assert [r["check_t"] for r in w.ages("20261212")] == [MIDNIGHT - 20] and beat(w) == [MIDNIGHT + 20]
    lines = capfd.readouterr().err.splitlines()
    assert len(lines) == 1 and lines[0].startswith(f"{path.name}: failing, the record {path} cannot be read: ")


def test_extra_lja_outage_a_line_that_cannot_be_printed_is_let_go(monkeypatch):
    def refuse(_text):
        raise OSError(errno.ENFILE, os.strerror(errno.ENFILE))

    monkeypatch.setattr(sys, "stderr", SimpleNamespace(write=refuse, flush=lambda: None))
    trouble = live_job_alarm.Trouble()
    trouble.note("STATE.json", "why")
    assert trouble.now == {"STATE.json"}
    trouble.note("STATE.json", None)
    assert trouble.now == set()


def test_extra_lja_outage_texts_with_the_first_late_time_are_exact():
    row = lja_judge.Age(NOW, "x", None, None, 130, "yes", "NO_OUTPUT", "2026-12-12T14:46:23Z")
    end = "; no output found; limit 130 s; first late 2026-12-12T14:46:20Z"
    assert lja_judge.message(row, "late", DAYTIME) == f"x: late, warming up since 14:46Z{end}"
    assert lja_judge.message(row, "still_late", DAYTIME) == f"x: still late, warming up since 14:46Z{end}"
    assert lja_judge.missed_message([]) == ""
