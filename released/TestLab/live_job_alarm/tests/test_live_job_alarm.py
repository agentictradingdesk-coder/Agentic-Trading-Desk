"""Tests of live_job_alarm, written before the code from ASK.md, rulings 1 and 2, the B5 contract and decisions.toml.

The tool is driven through its one command, in this process (main() with sys.argv), so that a fault in any layer is seen.
Every test writes in pytest's temporary folder only; the inbox and the notification are stand-in programs.
"""

import datetime as dt
import json
import os
import random
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

TRUE_PROGRAM = "/usr/bin/true"
RECEIVERS = ["scribe inbox", "testlab inbox", "owner top line", "macos notification"]
AGES_TYPES = {
    "check_t": pa.int64(),
    "job": pa.string(),
    "newest_output_time": pa.string(),
    "age_s": pa.float64(),
    "limit_s": pa.int64(),
    "late": pa.string(),
    "reason": pa.string(),
    "warming_since": pa.string(),
    "alarm_sent_to": pa.string(),
}
SENT_TYPES = {
    "check_t": pa.int64(),
    "job": pa.string(),
    "event": pa.string(),
    "receiver": pa.string(),
    "sent_t": pa.float64(),
    "seconds": pa.float64(),
    "result": pa.string(),
    "message": pa.string(),
}
# The real_sample stores of the card, read where they live.
REAL = {
    "health_parquet": "${HOME_DIR}/volat_lab/paper_run/day=20261212/HEALTH.parquet",
    "health_jsonl": "${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/health/part_main/health_2026-12-12.jsonl",
    "tick_log": "${HOME_DIR}/volat_store/livelayer_shadow/logs/live_inputs_main.out.log",
}
STAND_IN = '''
import json, os, sys, time
from pathlib import Path
here = Path(__file__).resolve()
mode = here.with_suffix(".mode").read_text()
calls = here.with_suffix(".calls")
(calls / f"{time.time_ns()}_{os.getpid()}.json").write_text(json.dumps(sys.argv[1:]))
if mode == "hang":
    time.sleep(120)
sys.exit(7 if mode == "fail" else 0)
'''


def at(text):
    """Unix seconds of a UTC time written as 2026-12-12T14:46:23."""
    return int(dt.datetime.fromisoformat(text + "+00:00").timestamp())


NOW = at("2026-12-12T14:46:23")


def seconds_of(iso):
    """Unix seconds of an ISO 8601 text; a text with no zone is refused."""
    t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    assert t.tzinfo is not None, f"no UTC mark in {iso}"
    return t.timestamp()


def stand_in(path, mode="ok"):
    path.write_text(STAND_IN)
    path.with_suffix(".mode").write_text(mode)
    path.with_suffix(".calls").mkdir()
    return path


def calls_of(program):
    return [json.loads(p.read_text()) for p in sorted(program.with_suffix(".calls").iterdir())]


def job(name, kind, path, cadence=60, publish=60, warmup=600):
    return {
        "job": name,
        "kind": kind,
        "path": str(path),
        "cadence_s": cadence,
        "usual_publish_s": publish,
        "warmup_s": warmup,
    }


def write_jobs(path, rows):
    types = {"job": pa.string(), "kind": pa.string(), "path": pa.string()}
    cols = {k: pa.array([r[k] for r in rows], types.get(k, pa.int64())) for k in rows[0]}
    pq.write_table(pa.table(cols), path)


def tick_line(start):
    """A tick line in the real shape; its number is the START of the minute, in microseconds."""
    return f"tick {start * 1000000} rows 1338 fires 0 ms 84\n"


def write_ticks(path, starts, tail=""):
    path.write_text("funding clock rows 804\n" + "".join(tick_line(s) for s in starts) + tail)


def write_health_lines(path, times, tail=""):
    pad = {"conns": {f"AGG{i}": {"connects": i, "errors": 0} for i in range(150)}}
    rows = [json.dumps({**pad, "utc": f"{dt.datetime.fromtimestamp(t, dt.UTC):%Y-%m-%dT%H:%M:%SZ}", "z": 0}) for t in times]
    path.write_text("".join(r + "\n" for r in rows) + tail)


def write_health_parquet(path, times):
    pq.write_table(pa.table({"t": pa.array(times, pa.int64()), "other": pa.array([0] * len(times))}), path, row_group_size=2)


def write_file_at(path, t):
    path.write_text("layer line\n")
    os.utime(path, (t, t))


class World:
    """A temporary lab: a job table, an out folder and the two stand-in programs."""

    def __init__(self, root, fast=False):
        self.root = root
        self.out = root / "out"
        self.out.mkdir()
        self.src = root / "jobs_out"
        self.src.mkdir()
        self.jobs = root / "JOBS.parquet"
        self.inbox = TRUE_PROGRAM if fast else stand_in(root / "inbox_stand_in.py")
        self.notify = TRUE_PROGRAM if fast else stand_in(root / "notify_stand_in.py")

    def args(self, *more):
        return [
            *("--jobs", str(self.jobs), "--out", str(self.out), "--inbox", str(self.inbox), "--sender", "testlab"),
            *("--to", "scribe,testlab", "--notify", str(self.notify), *more),
        ]

    def check(self, now=NOW):
        """One check at the clock now; returns the exit code."""
        return run_main(self.args("--once", "--now", str(now)))

    def ages(self, day="20261212"):
        return pq.ParquetFile(self.out / f"AGES_{day}.parquet").read().to_pylist()

    def row(self, name, now=NOW, day="20261212"):
        rows = [r for r in self.ages(day) if r["job"] == name and r["check_t"] == now]
        assert len(rows) == 1
        return rows[0]

    def sent(self):
        p = self.out / "SENT.parquet"
        return pq.ParquetFile(p).read().to_pylist() if p.is_file() else []

    def sent_at(self, now):
        return [(r["event"], r["receiver"]) for r in self.sent() if r["check_t"] == now]

    def state(self):
        return json.loads((self.out / "STATE.json").read_text())


def run_main(args):
    """The tool's command in this process: its exit code."""
    import live_job_alarm

    old = sys.argv
    sys.argv = ["live_job_alarm.py", *args]
    try:
        code = live_job_alarm.main()
    except SystemExit as e:
        code = e.code
    finally:
        sys.argv = old
    return 0 if code is None else code


def tool_file():
    import live_job_alarm

    return Path(str(live_job_alarm.__file__)).resolve()


def recount(kind, path, now):
    """The newest output time by separate code: whole bytes and a pattern. Returns (unix s or None, reason when None)."""
    p = Path(path)
    if "%" in str(path):
        for back in (0, 86400):
            got = recount(kind, dt.datetime.fromtimestamp(now - back, dt.UTC).strftime(str(path)), now)
            if got[0] is not None:
                return got
        return got
    if not p.parent.is_dir():
        return None, "NOT_READABLE"
    if not p.is_file():
        return None, "NO_OUTPUT"
    if kind == "file_mtime":
        return p.stat().st_mtime, ""
    if kind == "health_parquet":
        t = pq.ParquetFile(p).read(columns=["t"]).column("t").to_pylist()
        return (float(t[-1]), "") if t else (None, "NO_OUTPUT")
    with p.open("rb") as f:
        f.seek(max(0, p.stat().st_size - 1024 * 1024))
        data = f.read()
    whole = data[: data.rfind(b"\n") + 1]
    if kind == "tick_log":
        found = re.findall(rb"\btick (\d+) ", whole)
        return (int(found[-1]) // 1000000 + 60.0, "") if found else (None, "NO_OUTPUT")
    found = re.findall(rb'"utc": "([^"]+)"', whole)
    return (seconds_of(found[-1].decode()), "") if found else (None, "NO_OUTPUT")


@pytest.fixture
def world(tmp_path):
    return World(tmp_path)


# ---------------------------------------------------------------- known answers


def test_known_example_1_on_time_sends_nothing(world):
    # 14:46:23Z minus the END of the 14:45 minute, 14:46:00Z, is 23 s; the limit is 60 + 60 + 10 = 130 s.
    log = world.src / "coin.log"
    write_ticks(log, [at("2026-12-12T14:44:00"), at("2026-12-12T14:45:00")])
    write_jobs(world.jobs, [job("live_inputs_coin", "tick_log", log)])
    assert world.check() == 0
    r = world.row("live_inputs_coin")
    assert (r["age_s"], r["limit_s"], r["late"], r["reason"]) == (23.0, 130, "no", "OK")
    assert seconds_of(r["newest_output_time"]) == at("2026-12-12T14:46:00")
    assert r["alarm_sent_to"] is None and r["warming_since"] is None
    assert world.sent() == [] and calls_of(world.inbox) == [] and calls_of(world.notify) == []
    assert world.state()["check_t"] == NOW
    assert "live_inputs_coin" not in world.state()["top_line"]


def test_known_example_2_no_output_goes_to_all_four(world):
    write_jobs(world.jobs, [job("live_inputs_main", "tick_log", world.src / "gone.log")])
    assert world.check() == 0
    r = world.row("live_inputs_main")
    assert (r["late"], r["reason"], r["newest_output_time"], r["age_s"]) == ("yes", "NO_OUTPUT", None, None)
    assert all(x in r["alarm_sent_to"] for x in RECEIVERS)
    rows = world.sent()
    assert sorted(x["receiver"] for x in rows) == sorted(RECEIVERS)
    for x in rows:
        assert (x["check_t"], x["job"], x["event"], x["result"]) == (NOW, "live_inputs_main", "late", "ok")
        assert "live_inputs_main" in x["message"] and "no output found" in x["message"]
        assert 0 <= x["seconds"] < 20
        assert abs(x["sent_t"] - time.time()) < 60
    got = calls_of(world.inbox)
    assert sorted(c[2] for c in got) == ["scribe", "testlab"]
    for c in got:
        assert c[:2] == ["send", "testlab"] and c[4] == "--text" and len(c) == 6
        assert "live_inputs_main" in c[5] and "no output found" in c[5]
    shown = calls_of(world.notify)
    assert len(shown) == 1 and "live_inputs_main" in " ".join(shown[0])
    assert "live_inputs_main" in world.state()["top_line"]


def test_known_files_have_the_contract_columns(world):
    write_jobs(world.jobs, [job("b", "tick_log", world.src / "gone"), job("a", "tick_log", world.src / "gone2")])
    assert world.check() == 0 and world.check(NOW + 20) == 0
    ages = pq.ParquetFile(world.out / "AGES_20261212.parquet").schema_arrow
    sent = pq.ParquetFile(world.out / "SENT.parquet").schema_arrow
    assert {f.name: f.type for f in ages} == AGES_TYPES
    assert {f.name: f.type for f in sent} == SENT_TYPES
    assert [(r["check_t"], r["job"]) for r in world.ages()] == [(NOW, "a"), (NOW, "b"), (NOW + 20, "a"), (NOW + 20, "b")]
    beat = pq.ParquetFile(world.out / "HEARTBEAT.parquet").read()
    assert beat.schema.field("check_t").type == pa.int64()
    assert beat.column("check_t").to_pylist() == [NOW + 20]
    text = json.dumps(world.state())
    assert '"a"' in text and '"b"' in text and "NO_OUTPUT" in text


def test_known_each_kind_reads_its_own_output(world):
    s = world.src
    write_ticks(s / "a.log", [NOW - 400, NOW - 200])
    write_health_lines(s / "b.jsonl", [NOW - 160, NOW - 100, NOW - 41])
    write_health_parquet(s / "c.parquet", [NOW - 180, NOW - 120, NOW - 52])
    write_file_at(s / "d.log", NOW - 63)
    kinds = [("a", "tick_log", "a.log"), ("b", "health_jsonl", "b.jsonl")]
    kinds += [("c", "health_parquet", "c.parquet"), ("d", "file_mtime", "d.log")]
    write_jobs(world.jobs, [job(n, k, s / f) for n, k, f in kinds])
    assert world.check() == 0
    # the tick is the START of its minute, so its output time is 60 s later: 200 - 60 = 140 s, over the limit of 130 s
    assert [(r["job"], r["age_s"], r["late"], r["reason"]) for r in world.ages()] == [
        ("a", 140.0, "yes", "OLD"),
        ("b", 41.0, "no", "OK"),
        ("c", 52.0, "no", "OK"),
        ("d", 63.0, "no", "OK"),
    ]


def test_known_equal_to_the_limit_is_on_time(world):
    # limit = 47 + 13 + 10 = 70 s
    for name, age in (("under", 69), ("equal", 70), ("over", 71)):
        write_file_at(world.src / name, NOW - age)
    write_jobs(world.jobs, [job(n, "file_mtime", world.src / n, 47, 13) for n in ("under", "equal", "over")])
    assert world.check() == 0
    assert {r["job"]: (r["late"], r["limit_s"]) for r in world.ages()} == {
        "under": ("no", 70),
        "equal": ("no", 70),
        "over": ("yes", 70),
    }


def test_known_fresh_file_with_an_old_minute_is_late(world):
    old = NOW - 5000
    write_ticks(world.src / "a", [old])
    write_health_lines(world.src / "b", [old])
    write_health_parquet(world.src / "c", [old])
    for n in "abc":
        os.utime(world.src / n, (NOW, NOW))
    kinds = zip("abc", ("tick_log", "health_jsonl", "health_parquet"), strict=True)
    write_jobs(world.jobs, [job(n, k, world.src / n) for n, k in kinds])
    assert world.check() == 0
    assert [(r["age_s"], r["late"]) for r in world.ages()] == [(4940.0, "yes"), (5000.0, "yes"), (5000.0, "yes")]


def test_known_sends_on_change_and_each_ten_minutes(world):
    log = world.src / "main.log"
    write_ticks(log, [NOW - 1000])
    write_jobs(world.jobs, [job("main", "tick_log", log)])
    for step in (0, 20, 580, 600, 620, 1180):
        assert world.check(NOW + step) == 0
    write_ticks(log, [NOW + 1140])
    for step in (1200, 1220):
        assert world.check(NOW + step) == 0
    got = {step: sorted(world.sent_at(NOW + step)) for step in (0, 20, 580, 600, 620, 1180, 1200, 1220)}
    every = {e: sorted((e, r) for r in RECEIVERS) for e in ("late", "still_late", "back")}
    assert got == {0: every["late"], 20: [], 580: [], 600: every["still_late"], 620: [], 1180: [], 1200: every["back"], 1220: []}
    assert len(calls_of(world.inbox)) == 6 and len(calls_of(world.notify)) == 3
    assert world.row("main", NOW + 20)["alarm_sent_to"] is None
    assert "main" not in world.state()["top_line"]


def test_known_late_message_names_job_age_and_limit(world):
    write_file_at(world.src / "x", NOW - 777)
    write_jobs(world.jobs, [job("some_job", "file_mtime", world.src / "x", 61, 12)])
    assert world.check() == 0
    for r in world.sent():
        assert all(w in r["message"] for w in ("some_job", "777", "83"))


def test_known_warm_up_is_late_and_says_since(world):
    log = world.src / "main.log"
    write_ticks(log, [NOW - 1000], "start, reading the parts of the last hours\n")
    write_ticks(world.src / "other.log", [NOW - 1060], "start, reading the parts of the last hours\n" + tick_line(NOW - 1000))
    write_jobs(world.jobs, [job("main", "tick_log", log), job("other", "tick_log", world.src / "other.log")])
    assert world.check() == 0 and world.check(NOW + 120) == 0
    for now in (NOW, NOW + 120):
        r = world.row("main", now)
        assert r["late"] == "yes" and r["age_s"] == now - NOW + 940.0
        assert seconds_of(r["warming_since"]) == NOW
        assert world.row("other", now)["warming_since"] is None
    for r in world.sent():
        assert ("late, warming up since 14:46Z" in r["message"]) == (r["job"] == "main")


def test_known_replay_of_12_december(world):
    # main's newest minute is 12:52, its END 12:53:00Z; limit 130 s; every 20 s; so known by 12:55:30Z and not while on time.
    log = world.src / "live_inputs_main.out.log"
    write_ticks(log, [at("2026-12-12T12:51:00"), at("2026-12-12T12:52:00")])
    write_jobs(world.jobs, [job("live_inputs_main", "tick_log", log)])
    end = at("2026-12-12T12:53:00")
    for step in range(0, 181, 20):
        assert world.check(end + step) == 0
    rows = world.sent()
    assert sorted(r["receiver"] for r in rows) == sorted(RECEIVERS)
    assert {r["check_t"] for r in rows} == {end + 140}
    assert end + 140 <= at("2026-12-12T12:55:30")


def test_known_midnight_reads_the_file_of_the_day_before(world):
    now = at("2026-12-13T00:00:10")
    for day in ("day=20261212", "day=20261213", "day=20261211"):
        (world.src / day).mkdir()
    write_health_lines(world.src / "health_2026-12-12.jsonl", [now - 40])
    write_health_parquet(world.src / "day=20261212" / "HEALTH.parquet", [now - 70])
    write_health_parquet(world.src / "day=20261213" / "HEALTH.parquet", [])
    write_health_lines(world.src / "old_2026-12-11.jsonl", [now - 90000])
    rows = [job("lines", "health_jsonl", world.src / "health_%Y-%m-%d.jsonl")]
    rows += [job("paper", "health_parquet", world.src / "day=%Y%m%d" / "HEALTH.parquet")]
    rows += [job("two_days", "health_jsonl", world.src / "old_%Y-%m-%d.jsonl")]
    write_jobs(world.jobs, rows)
    assert world.check(now) == 0
    got = {r["job"]: (r["age_s"], r["late"], r["reason"]) for r in world.ages("20261213")}
    assert got == {"lines": (40.0, "no", "OK"), "paper": (70.0, "no", "OK"), "two_days": (None, "yes", "NO_OUTPUT")}
    write_health_lines(world.src / "health_2026-12-13.jsonl", [now + 15])
    assert world.check(now + 20) == 0
    assert world.row("lines", now + 20, "20261213")["age_s"] == 5.0


def test_known_tail_of_a_log_is_one_megabyte(world):
    line = "noise line that is no tick\n"
    write_ticks(world.src / "near", [NOW - 100], line * (200 * 1024 // len(line)))
    write_ticks(world.src / "far", [NOW - 100], line * (1200 * 1024 // len(line)))
    write_jobs(world.jobs, [job(n, "tick_log", world.src / n) for n in ("near", "far")])
    assert world.check() == 0
    assert (world.row("near")["age_s"], world.row("near")["late"]) == (40.0, "no")
    assert (world.row("far")["age_s"], world.row("far")["reason"]) == (None, "NO_OUTPUT")


def test_known_half_written_last_line_is_left_out(world):
    write_health_lines(world.src / "h", [NOW - 70, NOW - 30], '{"conns": {"AGG1A~": {"conn')
    write_jobs(world.jobs, [job("h", "health_jsonl", world.src / "h")])
    assert world.check() == 0
    assert world.row("h")["age_s"] == 30.0


def test_known_tick_in_the_middle_of_a_line_as_main_writes_it(world):
    # The real main log (live_inputs_main.out.log, lines 31, 32 and 35) has its tick inside the line, after the memory.
    lines = [
        "between ticks: reads 25 rows 245092 ms each p50 148 max 716\n"
        f"rss 6.09 GB tick {t * 1000000} rows fed 5 lines 7169 feed 26 E3 10 ms, publish delay 2.85 s\n"
        for t in (NOW - 143, NOW - 83)
    ]
    (world.src / "main").write_text("".join(lines) + "between ticks: reads 3 rows 88753 ms each p50 240 max 1340\n")
    # the same log while its next tick line is half written: the cut number is no tick
    (world.src / "cut").write_text("".join(lines) + "rss 6.09 GB tick 17970")
    write_jobs(world.jobs, [job(n, "tick_log", world.src / n) for n in ("main", "cut")])
    assert world.check() == 0
    assert [(r["job"], r["age_s"], r["late"]) for r in world.ages()] == [("cut", 23.0, "no"), ("main", 23.0, "no")]


def test_known_outputs_of_jobs_are_left_as_they_were(world):
    write_ticks(world.src / "a", [NOW - 1000])
    write_health_lines(world.src / "b", [NOW - 30])
    write_health_parquet(world.src / "c", [NOW - 30])
    files = [world.src / n for n in "abc"]
    before = [(p.read_bytes(), p.stat().st_mtime_ns) for p in files]
    kinds = zip("abc", ("tick_log", "health_jsonl", "health_parquet"), strict=True)
    write_jobs(world.jobs, [job(n, k, world.src / n) for n, k in kinds])
    assert world.check() == 0
    assert [(p.read_bytes(), p.stat().st_mtime_ns) for p in files] == before
    assert sorted(p.name for p in world.src.iterdir()) == ["a", "b", "c"]


def test_known_src_names_no_job_member_or_machine():
    text = "\n".join(p.read_text() for p in sorted(tool_file().parent.glob("*.py")))
    for word in ("/Users/", "/Volumes/", "live_inputs", "livelayer", "paper_run", "scribe"):
        assert word not in text


def test_known_loop_checks_until_stopped(world):
    # 70 s old at the start with a limit of 10 s: late at the first check, and one alarm only over the next checks.
    write_file_at(world.src / "x", time.time() - 70)
    write_jobs(world.jobs, [job("x", "file_mtime", world.src / "x", 0, 0)])
    cmd = [sys.executable, "-B", str(tool_file()), *world.args("--check-every", "1")]
    child = subprocess.Popen(cmd, stderr=subprocess.PIPE)
    try:
        end = time.time() + 20
        while time.time() < end and not (world.out / "HEARTBEAT.parquet").is_file():
            time.sleep(0.1)
        time.sleep(3.5)
        child.send_signal(signal.SIGTERM)
        assert child.wait(timeout=20) == 0
    finally:
        if child.poll() is None:
            child.kill()
        child.communicate()
    rows = [r for p in world.out.glob("AGES_*.parquet") for r in pq.ParquetFile(p).read().to_pylist()]
    times = sorted(r["check_t"] for r in rows)
    assert len(set(times)) == len(times) >= 3
    assert abs(times[-1] - time.time()) < 25
    assert all(r["late"] == "yes" for r in rows)
    assert sorted(r["receiver"] for r in world.sent()) == sorted(RECEIVERS)


# ---------------------------------------------------------------- planted wrong inputs


@pytest.mark.parametrize("where", ["ALERTS.tsv", "my_Alert_log.txt", "in_out_dir"])
def test_planted_log_of_alarms_is_refused(world, capfd, where):
    bad = world.out / "x.log" if where == "in_out_dir" else world.src / where
    write_ticks(bad, [NOW - 60])
    before = sorted(p.name for p in world.out.iterdir())
    write_jobs(world.jobs, [job("ok", "tick_log", world.src / "gone"), job("live_inputs_main", "tick_log", bad)])
    assert world.check() == 2
    err = capfd.readouterr().err
    assert "REFUSED" in err and "output" in err.lower() and "alert log" in err.lower()
    assert sorted(p.name for p in world.out.iterdir()) == before
    assert calls_of(world.inbox) == [] and calls_of(world.notify) == []


def test_planted_unreadable_outputs_are_late(world):
    (world.src / "bad.parquet").write_bytes(b"not a parquet file")
    (world.src / "bad.jsonl").write_text("this is no json\n")
    (world.src / "a_folder").mkdir()
    rows = [job("no_folder", "tick_log", world.src / "nowhere" / "x.log")]
    rows += [job("bad_parquet", "health_parquet", world.src / "bad.parquet")]
    rows += [job("bad_json", "health_jsonl", world.src / "bad.jsonl"), job("folder", "tick_log", world.src / "a_folder")]
    write_jobs(world.jobs, rows)
    assert world.check() == 0
    for r in world.ages():
        assert (r["late"], r["reason"], r["age_s"], r["newest_output_time"]) == ("yes", "NOT_READABLE", None, None), r["job"]
    assert len(world.sent()) == 16
    assert all("not readable" in r["message"] for r in world.sent())


def test_planted_empty_outputs_are_no_output(world):
    (world.src / "e.log").write_text("start, reading the parts\nno tick here\n")
    (world.src / "e.jsonl").write_text("")
    write_health_parquet(world.src / "e.parquet", [])
    kinds = [("e.log", "tick_log"), ("e.jsonl", "health_jsonl"), ("e.parquet", "health_parquet"), ("gone", "file_mtime")]
    write_jobs(world.jobs, [job(n, k, world.src / n) for n, k in kinds])
    assert world.check() == 0
    assert [(r["late"], r["reason"], r["age_s"]) for r in world.ages()] == [("yes", "NO_OUTPUT", None)] * 4


def test_planted_failed_send_is_kept_and_tried_again(world):
    world.inbox.with_suffix(".mode").write_text("fail")
    write_jobs(world.jobs, [job("x", "tick_log", world.src / "gone")])
    assert world.check() == 0
    by = {r["receiver"]: r["result"] for r in world.sent()}
    assert by["owner top line"] == by["macos notification"] == "ok"
    for who in ("scribe inbox", "testlab inbox"):
        assert by[who].startswith("failed") and "7" in by[who]
        assert who not in world.row("x")["alarm_sent_to"]
    world.inbox.with_suffix(".mode").write_text("ok")
    assert world.check(NOW + 20) == 0 and world.check(NOW + 40) == 0
    assert sorted(world.sent_at(NOW + 20)) == [("late", "scribe inbox"), ("late", "testlab inbox")]
    assert world.sent_at(NOW + 40) == []
    assert len(world.sent()) == 6


def test_planted_made_up_job_that_stops_is_caught_beside_others(world):
    write_ticks(world.src / "grows", [NOW - 70])
    write_ticks(world.src / "stops", [NOW - 70])
    write_jobs(world.jobs, [job("grows", "tick_log", world.src / "grows"), job("zz_made_up", "tick_log", world.src / "stops")])
    assert world.check() == 0 and world.sent() == []
    write_ticks(world.src / "grows", [NOW - 70, NOW + 230])
    assert world.check(NOW + 300) == 0
    assert {r["job"] for r in world.sent()} == {"zz_made_up"}
    assert "zz_made_up" in world.state()["top_line"] and "grows" not in world.state()["top_line"]


def test_planted_bad_job_tables_exit_3(world, capfd):
    good = job("a", "file_mtime", world.src / "x")
    assert world.check() == 3  # no table
    world.jobs.write_bytes(b"no parquet")
    assert world.check() == 3
    tables = [[good, good], [{**good, "kind": "guess"}]]
    tables += [[{k: v for k, v in good.items() if k != gone}] for gone in good]
    for rows in tables:
        write_jobs(world.jobs, rows)
        assert world.check() == 3, rows
    write_jobs(world.jobs, [good])
    pq.write_table(pq.ParquetFile(world.jobs).read().slice(0, 0), world.jobs)
    assert world.check() == 3
    assert capfd.readouterr().err.strip()
    assert list(world.out.iterdir()) == []


def test_planted_slow_clock_is_refused(world, capfd):
    write_file_at(world.src / "x", NOW)
    write_jobs(world.jobs, [job("a", "file_mtime", world.src / "x")])
    assert run_main(world.args("--once", "--now", str(NOW), "--check-every", "21")) == 3
    assert "check-every" in capfd.readouterr().err
    assert list(world.out.iterdir()) == []
    assert run_main(world.args("--once", "--now", str(NOW), "--check-every", "20")) == 0


# ---------------------------------------------------------------- rules that always hold

JOB_SET = st.lists(st.tuples(st.integers(0, 3000), st.integers(0, 900), st.integers(0, 900)), min_size=1, max_size=5)


@settings(max_examples=15, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(jobs=JOB_SET, later=st.integers(1, 500))
def test_property_late_is_age_over_limit_and_age_grows_with_the_clock(tmp_path_factory, jobs, later):
    w = World(tmp_path_factory.mktemp("prop"), fast=True)
    rows = []
    for i, (age, cadence, publish) in enumerate(jobs):
        write_file_at(w.src / f"j{i}", NOW - age)
        rows.append(job(f"j{i}", "file_mtime", w.src / f"j{i}", cadence, publish))
    write_jobs(w.jobs, rows)
    assert w.check() == 0 and w.check(NOW + later) == 0
    for i, (age, cadence, publish) in enumerate(jobs):
        for now in (NOW, NOW + later):
            r = w.row(f"j{i}", now)
            true_age = age + now - NOW
            assert (r["age_s"], r["limit_s"]) == (true_age, cadence + publish + 10)
            assert (r["late"], r["reason"]) == (("yes", "OLD") if true_age > cadence + publish + 10 else ("no", "OK"))


def test_property_same_files_and_clock_give_the_same_rows(tmp_path):
    (tmp_path / "one").mkdir()
    (tmp_path / "two").mkdir()
    worlds = [World(tmp_path / "one", fast=True), World(tmp_path / "two", fast=True)]
    log = tmp_path / "x.log"
    write_ticks(log, [NOW - 130])
    for w in worlds:
        write_jobs(w.jobs, [job("b", "tick_log", log), job("a", "tick_log", log, 600)])
        assert w.check() == 0
    assert worlds[0].ages() == worlds[1].ages()


# ---------------------------------------------------------------- recount by separate code, and chance


def planted_mix(w, seed):
    """Twelve jobs of all kinds with ages drawn at random; returns the job rows."""
    rng = random.Random(seed)
    rows = []
    for i in range(12):
        kind = ("tick_log", "health_jsonl", "health_parquet", "file_mtime")[i % 4]
        p = w.src / f"f{i}"
        # ages 61 to 660 s, 50 s apart by i so that no two jobs share one
        last = NOW - 61 - 50 * i - rng.randrange(49)
        times = [last - 120, last - 60, last]
        if kind == "tick_log":
            write_ticks(p, times)
        elif kind == "health_jsonl":
            write_health_lines(p, times)
        elif kind == "health_parquet":
            write_health_parquet(p, times)
        else:
            write_file_at(p, last)
        rows.append(job(f"m{i:02d}", kind, p, rng.randrange(400), rng.randrange(60)))
    write_jobs(w.jobs, rows)
    return rows


def share_equal(ages, rows, newest):
    """The judge: the share of rows whose time, age, late and reason equal the recount."""
    by = {r["job"]: r for r in ages}
    good = 0
    for r, t in zip(rows, newest, strict=True):
        age = NOW - t
        late = age > r["cadence_s"] + r["usual_publish_s"] + 10
        got = by[r["job"]]
        want = (t, age, "yes" if late else "no", "OLD" if late else "OK")
        good += (seconds_of(got["newest_output_time"]), got["age_s"], got["late"], got["reason"]) == want
    return good / len(rows)


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_recount_planted_mix_is_equal(tmp_path, seed):
    w = World(tmp_path, fast=True)
    rows = planted_mix(w, seed)
    assert w.check() == 0
    assert share_equal(w.ages(), rows, [recount(r["kind"], r["path"], NOW)[0] for r in rows]) == 1.0
    late = {r["job"] for r in w.ages() if r["late"] == "yes"}
    assert {r["job"] for r in w.sent()} == late and len(w.sent()) == 4 * len(late)


def test_chance_shuffled_output_times_fail_the_judge(tmp_path):
    w = World(tmp_path, fast=True)
    rows = planted_mix(w, 4)
    assert w.check() == 0
    newest = [recount(r["kind"], r["path"], NOW)[0] for r in rows]
    assert share_equal(w.ages(), rows, newest) == 1.0
    random.Random(5).shuffle(newest)
    assert share_equal(w.ages(), rows, newest) < 1.0


# ---------------------------------------------------------------- the real outputs


def real_jobs(paths):
    # a cadence of a day and a limit no live job passes by chance keeps this about the reading, not about sends
    return [job(f"real_{kind}", kind, path, 86400, 0) for kind, path in paths.items()]


def assert_real_equal(w, rows, now):
    """Run one check between two recounts: the live files may grow in between, so the tool's time lies between them."""
    write_jobs(w.jobs, rows)
    before = {r["job"]: recount(r["kind"], r["path"], now) for r in rows}
    assert w.check(now) == 0
    after = {r["job"]: recount(r["kind"], r["path"], now) for r in rows}
    day = f"{dt.datetime.fromtimestamp(now, dt.UTC):%Y%m%d}"
    for r in rows:
        got = w.row(r["job"], now, day)
        assert before[r["job"]][0] is not None, f"no real output to read for {r['job']}"
        t = seconds_of(got["newest_output_time"])
        assert before[r["job"]][0] <= t <= after[r["job"]][0]
        assert got["age_s"] == now - t
        assert got["late"] == ("yes" if now - t > 86410 else "no")


def test_real_outputs_equal_the_recount(tmp_path):
    assert_real_equal(World(tmp_path, fast=True), real_jobs(REAL), int(time.time()))


def test_real_day_edge_reads_the_day_before(tmp_path):
    # ten seconds after the next midnight no file of the new day is there yet, so the real files of today are read
    now = (int(time.time()) // 86400 + 1) * 86400 + 10
    paths = {
        "health_parquet": REAL["health_parquet"].replace("20261212", "%Y%m%d"),
        "health_jsonl": REAL["health_jsonl"].replace("2026-12-12", "%Y-%m-%d"),
    }
    assert_real_equal(World(tmp_path, fast=True), real_jobs(paths), now)


# ---------------------------------------------------------------- speed


def test_speed_one_check_of_nine_real_jobs(tmp_path):
    w = World(tmp_path, fast=True)
    nine = [{**r, "job": f"{r['job']}_{i}", "cadence_s": 10**9} for i in range(3) for r in real_jobs(REAL)]
    write_jobs(w.jobs, nine)
    now = int(time.time())
    assert w.check(now) == 0  # the first call also loads the libraries
    wall, cpu = [], []
    for i in range(1, 6):
        a, b = time.perf_counter(), time.process_time()
        assert w.check(now + i) == 0
        wall.append(time.perf_counter() - a)
        cpu.append(time.process_time() - b)
    assert w.sent() == []
    # the best of five: the limits are for the check itself, not for what else the Mac does
    assert min(wall) < 0.5 and min(cpu) < 0.1


def test_speed_hung_send_is_cut_within_20_s(world):
    world.inbox.with_suffix(".mode").write_text("hang")
    write_jobs(world.jobs, [job("x", "tick_log", world.src / "gone")])
    start = time.time()
    assert world.check() == 0
    assert time.time() - start < 20
    by = {r["receiver"]: r for r in world.sent()}
    for who in ("scribe inbox", "testlab inbox"):
        assert by[who]["result"].startswith("failed") and "timeout" in by[who]["result"]
        assert by[who]["sent_t"] - start < 20
    assert by["owner top line"]["result"] == by["macos notification"]["result"] == "ok"


def test_speed_memory_under_150_mb(tmp_path):
    w = World(tmp_path, fast=True)
    write_jobs(w.jobs, [{**r, "cadence_s": 10**9} for r in real_jobs(REAL)])
    code = (
        "import resource, runpy, sys\n"
        "sys.argv = sys.argv[1:]\n"
        "try:\n    runpy.run_path(sys.argv[0], run_name='__main__')\n"
        "except SystemExit as e:\n    assert not e.code\n"
        "print(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)\n"
    )
    cmd = [sys.executable, "-B", "-c", code, str(tool_file()), *w.args("--once")]
    done = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=True)
    peak = int(done.stdout.split()[-1]) * (1 if sys.platform == "darwin" else 1024)
    assert peak < 150 * 1000 * 1000


# The tool judges the present and reads no price and no reading, so there is no test of a cut-off date (cutoff N/A).
