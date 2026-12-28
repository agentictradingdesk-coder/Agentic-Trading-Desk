"""Tests of live_inputs_backlog_jump, written before the code (tester7, T2, 2026-12-12).

Every expected value comes from the claims in answers.toml, ruling 2 (testlab/rulings/live_inputs_backlog_jump_2.md) or
ASK.md. The function names are those of ARCHITECTURE.md 6.1 and 6.2. The contract leaves their arguments open; the tests
fix them here (all clocks int64 microseconds UTC, a minute is named by its END):
- pick_minute(next_due_us, now_us, n_minutes) -> (minute to tick, list of the minutes skipped)
- may_publish(minute_us, now_us, n_minutes) -> bool
- read_is_whole(read_start_us, minute_us, wait_us) -> bool
- first_due(newest_published_us, newest_skipped_us) -> minute; one of the two may be None (nothing there yet)
- write_skipped(export_root, minutes_us, skipped_at_us, why): rows go to export_root/day=YYYYMMDD/SKIPPED_HH.parquet, the
  day and hour of the minute, as the runner's own fh(u, name) places TICKS_HH and export_HH (minute 00:00 in its own day)
- jump_line(process, minutes_us) -> the log line of one jump
- main(argv) -> exit code (or SystemExit with it). On stdout: one line "unreached minutes: <count>". When the replay refuses
  a late minute, the words "an old minute is never published as now" are printed (stdout or stderr).
- ll_warm_v2.WarmTwoLimits(state_dir=, proc=, version=, slot_max_age_s=, short_stop_s=, log=), then .start(now_ns) as Warm
- ll_warm_v2.depth_limit_s(depth_s=, short_stop_s=, slot_max_age_s=) -> seconds
- build_runner.main([released runner, new file]) -> 0 written, 2 REFUSED and nothing written

Which recorded turns count: the contract says the command "replays the recorded turns of the runner from --from to --to", so
a turn whose own minute (c0) is before --from is left out. Ruling 2's result for 12 Dec holds only this way: the late turns
of 12:51 and 12:52 were published at 12:58:47 and 13:17:43, and if they counted, 12:58 and 13:17 would be built_live.

Not tested here, as ruling 2 point 2 says the replay cannot prove it: the values of the first 30 minutes after a jump
against V0_14_15, and the WARM start under 120 s. Both need the replay on a stopped copy of the state folder (B7).
The TICKS of 3 Nov 2026 are not in the store (looked 2026-12-12: no TICKS file in day=20261103), so the ask's Example 1 is
planted from its own log line (live_inputs_main.out.log line 32).
"""
import ast
import calendar
import contextlib
import hashlib
import io
import os
import subprocess
import sys
import time
from decimal import Decimal
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

sys.dont_write_bytecode = True  # the released edition is only read
EDITION = "${HOME_DIR}/volat_release/Live/live_inputs/LIVE_LIVE_INPUTS_V0_14_15/code"
sys.path.append(EDITION)  # in the edition the new files sit beside ll_warm_v1.py and ll_selffill_v2.py

import build_runner  # noqa: E402
import live_inputs_backlog_jump as J  # noqa: E402
import ll_warm_v2 as W2  # noqa: E402

# real_sample: ${HOME_DIR}/volat_store/livelayer_shadow/export_inputs/day=20261212/TICKS_12.parquet
DAY12 = "${HOME_DIR}/volat_store/livelayer_shadow/export_inputs/day=20261212"
DAY11 = "${HOME_DIR}/volat_store/livelayer_shadow/export_inputs/day=20261211"
RUNNER = Path(EDITION) / "ll_inputs_run_v5.py"
MIN = 60_000_000
MID12 = 1797033600000000  # 2026-12-12T00:00, the c0 of a real TICKS row
NOON = MID12 + 720 * MIN
N = 2  # decisions: ruling 2, N = 2 minutes for main
SLOT_MAX, SHORT = 7200, 120  # decisions: ruling 2, the two limits in seconds
READS = "feed,depth_feed"  # ARCHITECTURE.md 10, the parts the runner times around its reads
OLD = "an old minute is never published as now"
TEXT5 = pa.schema([(f"c{i}", pa.string()) for i in range(5)])  # as stored: every TICKS column is text
JUMP = pa.schema([("minute", pa.string()), ("status", pa.string()), ("publish_delay_s", pa.float64())])
SKIP = pa.schema([("minute", pa.string()), ("status", pa.string()), ("skipped_at_us", pa.int64()), ("why", pa.string())])
SETTINGS = pa.schema([("process", pa.string()), ("n_minutes", pa.int64()), ("slot_max_age_s", pa.int64()),
                      ("short_stop_s", pa.int64()), ("read_parts", pa.string())])
PARTS = ["feed", "E3", "E2", "book", "trades_liq", "C1", "C2", "depth_feed", "D3", "E1", "RETX", "CTX", "C4"]


def name(us: int) -> str:
    return time.strftime("%Y-%m-%dT%H:%M", time.gmtime(us // 1_000_000))


def day_of(us: int) -> str:
    return time.strftime("%Y%m%d", time.gmtime(us // 1_000_000))


def turn(minute: int, pub: int, work_ms: str = "0.0", read_ms: str = "900000.0") -> list[tuple[str, ...]]:
    """One recorded turn as the runner writes it: 13 rows. All the work sits in C4; the reads must not count as work."""
    ms = {"C4": work_ms, "feed": read_ms, "depth_feed": read_ms}
    return [(str(minute), p, "25", ms.get(p, "0.0"), str(pub)) for p in PARTS]


def plant_day(root: Path, turns: list[list[tuple[str, ...]]], day: str = "20261212") -> Path:
    """A day folder of sealed TICKS files, each row in the file of its minute's hour."""
    folder = root / "livelayer" / "export_inputs" / f"day={day}"
    folder.mkdir(parents=True)
    hours: dict[str, list[tuple[str, ...]]] = {}
    for row in (r for t in turns for r in t):
        hours.setdefault(time.strftime("%H", time.gmtime(int(row[0]) // 1_000_000)), []).append(row)
    for hh, rows in hours.items():
        cols = [pa.array(c, pa.string()) for c in zip(*rows, strict=True)]
        pq.write_table(pa.Table.from_arrays(cols, schema=TEXT5), folder / f"TICKS_{hh}.parquet", compression="zstd")
    return folder


def plant_settings(root: Path, n: int = N, process: str = "main", rows: int = 1) -> Path:
    path = root / f"settings_{process}_{n}_{rows}.parquet"
    row = {"process": process, "n_minutes": n, "slot_max_age_s": SLOT_MAX, "short_stop_s": SHORT, "read_parts": READS}
    other = dict(row, process="other", n_minutes=59, read_parts="C4")
    pq.write_table(pa.Table.from_pylist([other] + [row] * rows, schema=SETTINGS), path)
    return path


def call(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = J.main(argv)
        except SystemExit as stop:
            rc = stop.code
    return int(rc or 0), out.getvalue(), err.getvalue()


def argv_of(day: str | Path, lo: str, hi: str, conf: Path, out: Path, process: str = "main") -> list[str]:
    return ["--process", process, "--ticks-day", str(day), "--from", lo, "--to", hi, "--settings", str(conf),
            "--out", str(out)]


def run(root: Path, day: str | Path, lo: str, hi: str, n: int = N) -> tuple[list[dict[str, Any]], str, str]:
    """A good call: exit 0, exactly the JUMP file and one receipt in the out folder; the rows and the printed text."""
    out = root / f"out_{time.monotonic_ns()}"
    out.mkdir()
    rc, text, err = call(argv_of(day, lo, hi, plant_settings(root, n), out))
    assert rc == 0, err
    files = sorted(os.listdir(out))
    want = f"JUMP_main_{Path(day).name[4:]}.parquet"
    assert len(files) == 2 and files[0] == want and files[1].startswith("receipt_"), files
    table = pq.ParquetFile(out / want).read()
    assert table.schema.names == JUMP.names and table.schema.types == JUMP.types
    return table.to_pylist(), text, err


def recount(day: str | Path, lo: str, hi: str, n: int = N) -> tuple[list[dict[str, Any]], int]:
    """A separate count, minute by minute instead of turn by turn: for each minute, the first turn left whose rows were all
    read at or after its end decides it. Calls nothing of the tool."""
    turns: dict[tuple[int, int], int] = {}
    for path in sorted(Path(day).glob("TICKS_[0-9][0-9].parquet")):
        cols = pq.ParquetFile(path).read(columns=["c0", "c1", "c3", "c4"]).to_pydict()
        for c0, part, ms, c4 in zip(cols["c0"], cols["c1"], cols["c3"], cols["c4"], strict=True):
            if part != "C1_fine" and int(c0) >= day_us(lo):  # the recorded turns from --from on
                key = (int(c4), int(c0))
                turns[key] = turns.get(key, 0) + (0 if part in READS.split(",") else int(Decimal(ms) * 1000))
    left = [(pub - work, pub) for (pub, _), work in sorted(turns.items())]
    rows, unreached, jump_to = [], 0, 0
    first = int(day_us(lo))
    for m in range(first, int(day_us(hi)) + MIN, MIN):
        while left and left[0][0] < m:
            left.pop(0)
        if not left:
            unreached += 1
            continue
        read_end, pub = left[0]
        if read_end - m > n * MIN:
            jump_to = read_end // MIN * MIN
        if m < jump_to:
            rows.append({"minute": name(m), "status": "not_built_live", "publish_delay_s": None})
            continue
        left.pop(0)
        live = pub - m <= n * MIN
        rows.append({"minute": name(m), "status": "built_live" if live else "not_built_live",
                     "publish_delay_s": (pub - m) / 1e6 if live else None})
    return rows, unreached


def day_us(minute: str) -> int:
    return calendar.timegm(time.strptime(minute, "%Y-%m-%dT%H:%M")) * 1_000_000


def same(got: list[dict[str, Any]], want: list[dict[str, Any]]) -> None:
    assert [(r["minute"], r["status"]) for r in got] == [(r["minute"], r["status"]) for r in want]
    assert [r["publish_delay_s"] for r in got] == pytest.approx([r["publish_delay_s"] for r in want], abs=1e-6)


def off(m: int) -> dict[str, Any]:
    return {"minute": name(m), "status": "not_built_live", "publish_delay_s": None}


def live(m: int, delay: float) -> dict[str, Any]:
    return {"minute": name(m), "status": "built_live", "publish_delay_s": delay}


# ---------------------------------------------------------------- the rule
@pytest.mark.parametrize("behind_us", [0, 1, MIN, N * MIN - 1, N * MIN])
def test_known_rule_keeps_the_next_minute_up_to_n_minutes_exactly(behind_us):
    assert J.pick_minute(NOON, NOON + behind_us, N) == (NOON, [])


@pytest.mark.parametrize(("behind_us", "n", "skipped"), [
    (2 * MIN + 1, 2, 2),            # one microsecond over N: the minutes due at 0 and 1 are skipped
    (3 * MIN, 2, 3), (3 * MIN - 1, 2, 2),
    (3 * MIN, 3, 0), (3 * MIN + 1, 3, 3),  # the ask's examples call the rule with 3
    (85 * MIN, 2, 85), (85 * MIN + 59_999_999, 2, 85),
])
def test_known_rule_jumps_to_the_newest_ended_minute(behind_us, n, skipped):
    picked, gone = J.pick_minute(NOON, NOON + behind_us, n)
    assert picked == NOON + skipped * MIN
    assert list(gone) == [NOON + k * MIN for k in range(skipped)]


def test_known_rule_over_midnight():
    due = MID12 - 2 * MIN  # 23:58 of 11 Dec
    picked, gone = J.pick_minute(due, MID12 + 3 * MIN + 5, N)
    assert name(picked) == "2026-12-12T00:03"
    assert [name(m) for m in gone] == ["2026-12-11T23:58", "2026-12-11T23:59", "2026-12-12T00:00", "2026-12-12T00:01",
                                       "2026-12-12T00:02"]


def test_known_rule_never_goes_back_when_the_next_minute_has_not_ended():
    assert J.pick_minute(NOON, NOON - 30_000_000, N) == (NOON, [])


def test_known_publish_check_at_n_minutes_and_one_microsecond_more():
    assert J.may_publish(NOON, NOON + 9_000_000, N) is True
    assert J.may_publish(NOON, NOON + N * MIN, N) is True
    assert J.may_publish(NOON, NOON + N * MIN + 1, N) is False
    assert J.may_publish(NOON, NOON + 3 * MIN, 3) is True
    assert J.may_publish(NOON, NOON + 5_079_780_000, 3) is False  # ask, Example 2: 5079.78 s


def test_known_read_condition_needs_the_minute_end_plus_the_wait():
    wait = 2_000_000
    assert J.read_is_whole(NOON + wait, NOON, wait) is True
    assert J.read_is_whole(NOON + wait + 1, NOON, wait) is True
    assert J.read_is_whole(NOON + wait - 1, NOON, wait) is False
    assert J.read_is_whole(NOON, NOON, wait) is False


def test_known_first_due_is_after_the_later_of_published_and_skipped():
    assert J.first_due(NOON, NOON + 7 * MIN) == NOON + 8 * MIN
    assert J.first_due(NOON + 7 * MIN, NOON) == NOON + 8 * MIN
    assert J.first_due(NOON, NOON) == NOON + MIN
    assert J.first_due(NOON, None) == NOON + MIN
    assert J.first_due(None, NOON) == NOON + MIN


def test_known_jump_line_names_the_first_and_last_skipped_minute():
    first = NOON + 53 * MIN
    line = J.jump_line("main", [first + k * MIN for k in range(63)])
    assert line == "JUMP main: 12:53 to 13:55 not built live, newest minute ticked"  # ask, Steps inside the tool 4
    assert J.jump_line("coin", [NOON]) == "JUMP coin: 12:00 to 12:00 not built live, newest minute ticked"


# ---------------------------------------------------------------- the SKIPPED file
def skipped_rows(root: Path, day: str, hh: str) -> pa.Table:
    return pq.ParquetFile(root / f"day={day}" / f"SKIPPED_{hh}.parquet").read()


def test_known_skipped_file_one_row_per_minute_in_its_own_hour_and_day(tmp_path):
    for day in ("20261211", "20261212"):
        (tmp_path / f"day={day}").mkdir()
    at = MID12 + 2 * MIN + 7
    J.write_skipped(tmp_path, [MID12 - MIN, MID12, MID12 + MIN], at, "behind in the loop")
    assert sorted(os.listdir(tmp_path / "day=20261211")) == ["SKIPPED_23.parquet"]
    assert sorted(os.listdir(tmp_path / "day=20261212")) == ["SKIPPED_00.parquet"]
    old, new = skipped_rows(tmp_path, "20261211", "23"), skipped_rows(tmp_path, "20261212", "00")
    assert new.schema.names == SKIP.names and new.schema.types == SKIP.types
    want = {"status": "not_built_live", "skipped_at_us": at, "why": "behind in the loop"}
    assert old.to_pylist() == [{"minute": "2026-12-11T23:59"} | want]
    assert new.to_pylist() == [{"minute": "2026-12-12T00:00"} | want, {"minute": "2026-12-12T00:01"} | want]


def test_known_skipped_file_is_added_to_and_never_has_a_minute_twice(tmp_path):
    (tmp_path / "day=20261212").mkdir()
    J.write_skipped(tmp_path, [NOON, NOON + MIN], NOON + 5 * MIN, "behind at start")
    J.write_skipped(tmp_path, [NOON + MIN, NOON + 2 * MIN], NOON + 6 * MIN, "late at publish")
    rows = skipped_rows(tmp_path, "20261212", "12").to_pylist()
    assert [(r["minute"], r["why"], r["skipped_at_us"]) for r in rows] == [
        ("2026-12-12T12:00", "behind at start", NOON + 5 * MIN), ("2026-12-12T12:01", "behind at start", NOON + 5 * MIN),
        ("2026-12-12T12:02", "late at publish", NOON + 6 * MIN)]
    assert os.listdir(tmp_path / "day=20261212") == ["SKIPPED_12.parquet"]  # no temporary name left


def test_known_skipped_file_is_not_written_when_nothing_is_skipped(tmp_path):
    J.write_skipped(tmp_path, [], NOON, "behind in the loop")
    assert os.listdir(tmp_path) == []


# ---------------------------------------------------------------- the replay on planted days
def test_known_example_1_normal_tick_of_3_nov(tmp_path):
    tick = 1793719260000000  # ask, Example 1; the work is the sum of the log line's parts after the reads, 456 ms
    day = plant_day(tmp_path, [turn(tick, tick + 2_970_000, "456.0", "170.0")], "20261103")
    rows, text, err = run(tmp_path, day, "2026-11-03T15:21", "2026-11-03T15:21", n=3)
    same(rows, [live(tick, 2.97)])
    assert "unreached minutes: 0" in text.splitlines()
    assert OLD not in text + err


def test_known_replay_jump_then_normal_then_unreached(tmp_path):
    m = [NOON + k * MIN for k in range(9)]
    day = plant_day(tmp_path, [
        turn(m[0], m[0] + 3_000_000, "500.0"),
        turn(m[1], m[5] + 10_000_000, "4000.0"),   # 4 min behind when read: 1 to 4 skipped, 5 ticked, 10 s late
        turn(m[2], m[5] + 11_000_000, "300.0"),    # 6 has not ended: this turn publishes nothing
        turn(m[3], m[6] + 2_500_000, "300.0"),
    ])
    rows, text, _ = run(tmp_path, day, name(m[0]), name(m[8]))
    same(rows, [live(m[0], 3.0), off(m[1]), off(m[2]), off(m[3]), off(m[4]), live(m[5], 10.0), live(m[6], 2.5)])
    assert "unreached minutes: 2" in text.splitlines()


def test_known_replay_exactly_n_minutes_is_built_one_microsecond_more_is_not(tmp_path):
    day = plant_day(tmp_path / "a", [turn(NOON, NOON + N * MIN)])
    same(run(tmp_path, day, name(NOON), name(NOON))[0], [live(NOON, 120.0)])
    day = plant_day(tmp_path / "b", [turn(NOON, NOON + N * MIN + 1)])
    rows, _, _ = run(tmp_path, day, name(NOON), name(NOON + 2 * MIN))
    same(rows, [off(NOON), off(NOON + MIN), live(NOON + 2 * MIN, 0.000001)])


def test_known_replay_stops_at_to_even_when_the_jump_goes_further(tmp_path):
    day = plant_day(tmp_path, [turn(NOON, NOON + 30 * MIN + 1_000_000, "10.0")])
    rows, text, _ = run(tmp_path, day, name(NOON), name(NOON + 4 * MIN))
    same(rows, [off(NOON + k * MIN) for k in range(5)])
    assert "unreached minutes: 0" in text.splitlines()


def test_planted_late_at_publish_is_refused_and_the_rule_asked_again(tmp_path):
    """Read in time (110 s) but 30 s of work: 140 s late at the publish check, over 120 s. The contract gives one turn one
    publish, so the next minute is taken by the next turn."""
    day = plant_day(tmp_path, [turn(NOON, NOON + 140_000_000, "30000.0"),
                               turn(NOON + MIN, NOON + 150_000_000, "1000.0")])
    rows, text, err = run(tmp_path, day, name(NOON), name(NOON + MIN))
    same(rows, [off(NOON), live(NOON + MIN, 90.0)])
    assert OLD in text + err


def test_planted_machine_too_slow_publishes_nothing_and_marks_every_minute(tmp_path):
    turns = [turn(NOON + k * MIN, NOON + (4 * k + 4) * MIN, "200000.0") for k in range(3)]
    rows, _, _ = run(tmp_path, plant_day(tmp_path, turns), name(NOON), name(NOON + 8 * MIN))
    same(rows, [off(NOON + k * MIN) for k in range(9)])


def test_planted_c1_fine_rows_are_no_minute(tmp_path):
    fine = [(str(NOON + 5 * MIN), "C1_fine", "52", "3.0", str(NOON + 5 * MIN + 40_000)),
            (str(NOON + 5_000_000), "C1_fine", "52", "3.0", str(NOON + 5_040_000))]
    day = plant_day(tmp_path, [turn(NOON, NOON + 3_000_000, "400.0"), fine])
    rows, text, _ = run(tmp_path, day, name(NOON), name(NOON + 5 * MIN))
    same(rows, [live(NOON, 3.0)])
    assert "unreached minutes: 5" in text.splitlines()


def test_planted_late_turn_of_a_minute_before_from_is_left_out(tmp_path):
    """The turn of 11:58, published inside the window, belongs to the time before --from: it decides nothing."""
    day = plant_day(tmp_path, [turn(NOON - 2 * MIN, NOON + 5 * MIN + 1_000_000, "10.0"),
                               turn(NOON, NOON + 9 * MIN + 1_000_000, "10.0")])
    rows, _, _ = run(tmp_path, day, name(NOON), name(NOON + 9 * MIN))
    same(rows, [off(NOON + k * MIN) for k in range(9)] + [live(NOON + 9 * MIN, 1.0)])


def test_known_n_comes_from_the_settings_row_of_the_process(tmp_path):
    day = plant_day(tmp_path, [turn(NOON, NOON + 150_000_000)])
    same(run(tmp_path, day, name(NOON), name(NOON), n=3)[0], [live(NOON, 150.0)])
    same(run(tmp_path, day, name(NOON), name(NOON), n=2)[0], [off(NOON)])


def test_known_receipt_counts_the_minutes_checked(tmp_path):
    day = plant_day(tmp_path, [turn(NOON, NOON + 10 * MIN + 1_000_000, "10.0")])
    out = tmp_path / "out"
    out.mkdir()
    rc, _, err = call(argv_of(day, name(NOON), name(NOON + 10 * MIN), plant_settings(tmp_path), out))
    assert rc == 0, err
    (path,) = out.glob("receipt_*.parquet")
    row = pq.ParquetFile(path).read().to_pylist()[0]
    assert (row["tool"], row["result"]) == ("live_inputs_backlog_jump", "PASS")
    assert (row["n_cases"], row["n_pass"], row["n_fail"]) == (11, 11, 0)
    assert len(row["tool_fp"]) == len(row["input_fp"]) == 16 and row["run_s"] >= 0


def test_known_same_input_gives_the_same_rows(tmp_path):
    day = plant_day(tmp_path, [turn(NOON, NOON + 7 * MIN, "900.0"), turn(NOON + MIN, NOON + 8 * MIN + 1, "900.0")])
    a = run(tmp_path, day, name(NOON), name(NOON + 8 * MIN))[0]
    b = run(tmp_path, day, name(NOON), name(NOON + 8 * MIN))[0]
    assert a == b and len(a) == 8  # 0 to 5 skipped, 6 and 7 built, 8 not reached


def test_cutoff_later_turns_change_no_earlier_minute(tmp_path):
    """A minute is decided by the turns up to its own publish time: turns recorded later change no row before them."""
    early = [turn(NOON, NOON + 4 * MIN + 2_000_000, "700.0"), turn(NOON + MIN, NOON + 5 * MIN + 2_000_000, "700.0")]
    late = [turn(NOON + 2 * MIN, NOON + 30 * MIN, "90000.0")]
    a = run(tmp_path, plant_day(tmp_path / "a", early), name(NOON), name(NOON + 20 * MIN))[0]
    b = run(tmp_path, plant_day(tmp_path / "b", early + late), name(NOON), name(NOON + 20 * MIN))[0]
    assert len(a) == 6 and b[:6] == a and len(b) == 21


# ---------------------------------------------------------------- refused calls
def refused(argv: list[str], out: Path, word: str) -> None:
    rc, text, err = call(argv)
    assert rc == 2, (rc, err)
    assert text == ""
    lines = err.splitlines()
    assert len(lines) == 1 and lines[0].startswith("REFUSED"), err
    assert word in lines[0]
    assert not out.exists() or os.listdir(out) == []


@pytest.mark.parametrize(("lo", "hi", "word"), [
    ("2026-12-12T12:05", "2026-12-12T12:04", "--from"),   # the wrong order
    ("2026-12-11T23:59", "2026-12-12T12:04", "--from"),   # no minute of that day
    ("2026-12-12T12:00", "2026-12-13T00:00", "--to"),     # 00:00 belongs to the day it names in this store
    ("2026-12-12T12:00:30", "2026-12-12T12:04", "--from"),  # no minute
    ("2026-12-12T12:00", "noon", "--to"),
])
def test_planted_bad_window_is_refused(tmp_path, lo, hi, word):
    day = plant_day(tmp_path, [turn(NOON, NOON + 3_000_000)])
    out = tmp_path / "out"
    refused(argv_of(day, lo, hi, plant_settings(tmp_path), out), out, word)


def test_planted_process_without_exactly_one_settings_row_is_refused(tmp_path):
    day, out = plant_day(tmp_path, [turn(NOON, NOON + 3_000_000)]), tmp_path / "out"
    refused(argv_of(day, name(NOON), name(NOON), plant_settings(tmp_path), out, "alarms"), out, "alarms")
    refused(argv_of(day, name(NOON), name(NOON), plant_settings(tmp_path, rows=2), out), out, "main")


def test_planted_day_without_a_sealed_ticks_file_is_refused(tmp_path):
    day, out = tmp_path / "store" / "day=20261212", tmp_path / "out"
    day.mkdir(parents=True)
    (day / "TICKS_12.r20261212T115937_23615.arrow").write_bytes(b"")  # the open hour's part is not sealed
    (day / "TICKS_12.tsv").write_text("")
    refused(argv_of(day, name(NOON), name(NOON), plant_settings(tmp_path), out), out, "TICKS")


def test_planted_folder_that_is_no_day_is_refused(tmp_path):
    day, out = plant_day(tmp_path, [turn(NOON, NOON + 3_000_000)]), tmp_path / "out"
    other = day.rename(day.parent / "today")
    refused(argv_of(other, name(NOON), name(NOON), plant_settings(tmp_path), out), out, "--ticks-day")


@pytest.mark.parametrize("where", ["", "new", "../new"])
def test_planted_out_folder_inside_the_live_store_is_refused(tmp_path, where):
    day = plant_day(tmp_path, [turn(NOON, NOON + 3_000_000)])
    before = sorted(str(p) for p in day.parent.rglob("*"))
    rc, text, err = call(argv_of(day, name(NOON), name(NOON), plant_settings(tmp_path), day / where))
    assert (rc, text) == (2, "") and err.startswith("REFUSED") and "--out" in err and len(err.splitlines()) == 1
    assert sorted(str(p) for p in day.parent.rglob("*")) == before


@pytest.mark.parametrize("gone", ["--process", "--ticks-day", "--from", "--to", "--settings", "--out"])
def test_planted_missing_argument_is_refused(tmp_path, gone):
    argv = argv_of(tmp_path, name(NOON), name(NOON), tmp_path / "s", tmp_path / "out")
    at = argv.index(gone)
    rc, text, err = call(argv[:at] + argv[at + 2:])
    assert (rc, text) == (2, "") and gone in err.splitlines()[-1]  # the usage lines above name every argument
    assert not (tmp_path / "out").exists()


# ---------------------------------------------------------------- random clocks and random days
@given(due=st.integers(0, 3_000_000), behind=st.integers(-5 * MIN, 400 * MIN), n=st.integers(1, 30))
@settings(max_examples=300, deadline=None)
def test_property_rule(due, behind, n):
    due_us = MID12 + due * MIN
    now = due_us + behind
    picked, gone = J.pick_minute(due_us, now, n)
    assert list(gone) == list(range(due_us, picked, MIN))  # every minute between, once, in order
    if behind <= n * MIN:
        assert picked == due_us
    else:
        assert picked % MIN == 0 and 0 <= now - picked < MIN
        assert J.may_publish(picked, now, n)
    assert J.may_publish(due_us, now, n) == (behind <= n * MIN)


day_turns = st.lists(st.tuples(st.integers(0, 300_000), st.integers(0, 200_000)), min_size=1, max_size=12)


@given(steps=day_turns, n=st.integers(1, 4))
@settings(max_examples=12, deadline=None, suppress_health_check=[HealthCheck.too_slow])
def test_property_replay_equals_the_recount_and_never_publishes_late(tmp_path_factory, steps, n):
    """Gaps and work in ms. Work above the gap gives turns whose reads ended before the last publish; the rule must hold."""
    root, pub, turns = tmp_path_factory.mktemp("prop"), NOON, []
    for k, (gap, work) in enumerate(steps):
        pub += gap * 1000 + 1
        turns.append(turn(NOON + k * MIN, pub, f"{work}.0"))
    day = plant_day(root, turns)
    lo, hi = name(NOON), name(NOON + 40 * MIN)
    rows, text, _ = run(root, day, lo, hi, n)
    want, unreached = recount(day, lo, hi, n)
    same(rows, want)
    assert f"unreached minutes: {unreached}" in text.splitlines()
    assert len(rows) + unreached == 41 and len({r["minute"] for r in rows}) == len(rows)
    for r in rows:
        assert (r["publish_delay_s"] is None) == (r["status"] == "not_built_live")
        assert r["publish_delay_s"] is None or 0 <= r["publish_delay_s"] <= n * 60


@given(due=st.integers(0, 500), behind=st.integers(0, 90 * MIN), n=st.integers(1, 5))
@settings(max_examples=100, deadline=None)
def test_recount_rule_by_walking_the_minutes(due, behind, n):
    """The same answer by walking a list of minutes one by one, with no division."""
    minutes = [MID12 + k * MIN for k in range(due, due + 95)]
    now = minutes[0] + behind
    ended = [m for m in minutes if m <= now]
    want = (minutes[0], []) if now - minutes[0] <= n * MIN else (ended[-1], ended[:-1])
    picked, gone = J.pick_minute(minutes[0], now, n)
    assert (picked, list(gone)) == want


# ---------------------------------------------------------------- the two limits of a start
def start_after(tmp_path: Path, age_s: int, planned: bool = False) -> tuple[Any, dict[str, Any]]:
    """A slot written by the kit's own writer age_s seconds before the start, then the new class starts."""
    import lk_l4_slots as slots
    home = tmp_path / "main"
    t0 = MID12 * 1000
    path = slots.Slots(str(home), "main_slot_%s.pkl", version="V", fork=False).write(t0, lambda: {"lineage": str(t0)})
    assert path is not None
    os.utime(path, ns=(t0, t0))
    if planned:
        slots.downtime_begin(str(home), "a planned stop", t0, "V")
    warm = W2.WarmTwoLimits(state_dir=str(tmp_path), proc="main", version="V", slot_max_age_s=SLOT_MAX, short_stop_s=SHORT,
                            log=lambda _: None)
    return warm.start(t0 + age_s * 1_000_000_000)


@pytest.mark.parametrize(("age_s", "kind", "stop"), [
    (60, "WARM", "short"), (120, "WARM", "short"), (121, "WARM", "unplanned"),
    (1225, "WARM", "unplanned"),  # the stop of 12 Dec (ruling 2 point 1)
    (7200, "WARM", "unplanned"), (7201, "COLD", "unplanned"),
])
def test_known_start_loads_by_one_limit_and_names_by_the_other(tmp_path, age_s, kind, stop):
    state, info = start_after(tmp_path, age_s)
    assert info["kind"] == kind and (state is not None) == (kind == "WARM")
    assert info["downtime"].startswith(f"DOWNTIME END {stop}: down {age_s} s")


def test_known_planned_stop_is_still_named_planned(tmp_path):
    state, info = start_after(tmp_path, 1225, planned=True)
    assert state is not None and info["kind"] == "WARM"
    assert info["downtime"].startswith("DOWNTIME END planned")


def test_known_depth_slot_limit_is_the_larger_of_the_two():
    assert W2.depth_limit_s(depth_s=900, short_stop_s=SHORT, slot_max_age_s=SLOT_MAX) == 7200  # not 8100 (ruling 2)
    assert W2.depth_limit_s(depth_s=900, short_stop_s=SHORT, slot_max_age_s=600) == 1020


# ---------------------------------------------------------------- the runner of the next edition
def test_known_new_runner_is_made_from_the_released_one(tmp_path):
    before = hashlib.sha256(RUNNER.read_bytes()).hexdigest()
    new = tmp_path / "runner_new.py"
    assert build_runner.main([str(RUNNER), str(new)]) == 0
    assert hashlib.sha256(RUNNER.read_bytes()).hexdigest() == before
    assert os.listdir(tmp_path) == ["runner_new.py"]
    text = new.read_text()
    called = {getattr(n.func, "attr", getattr(n.func, "id", "")) for n in ast.walk(ast.parse(text)) if isinstance(n, ast.Call)}
    assert {"pick_minute", "may_publish", "read_is_whole", "first_due", "write_skipped", "jump_line", "WarmTwoLimits",
            "depth_limit_s"} <= called
    assert "ticked now (known late)" not in text and "int(DEPTH_S) + warm.max_gap_s" not in text
    assert text.index("may_publish(") < text.index("with fh(u, 'export')") < text.index("with fh(u, 'TICKS')")


@pytest.mark.parametrize("change", [
    lambda t: t.replace("int(DEPTH_S) + warm.max_gap_s", "int(DEPTH_S)"),  # an old text is not there
    lambda t: t + "\n" + t,                                                # every old text is there twice
])
def test_planted_runner_whose_old_text_is_not_found_once_is_refused(tmp_path, capsys, change):
    other, new = tmp_path / "other.py", tmp_path / "new.py"
    other.write_text(change(RUNNER.read_text()))
    assert build_runner.main([str(other), str(new)]) == 2
    assert capsys.readouterr().err.startswith("REFUSED")
    assert not new.exists()


# ---------------------------------------------------------------- the real store
def test_real_12_dec_jumps_to_14_17(tmp_path):
    """Ruling 2 point 2: 12:53 to 14:16 not_built_live, 14:17 the first built_live, about 39.8 s late."""
    stamp = os.stat(DAY12 + "/TICKS_12.parquet")
    rows, text, _ = run(tmp_path, "${HOME_DIR}/volat_store/livelayer_shadow/export_inputs/day=20261212",
                        "2026-12-12T12:53", "2026-12-12T14:17")
    assert len(rows) == 85
    same(rows[:84], [off(NOON + k * MIN) for k in range(53, 137)])
    assert (rows[84]["minute"], rows[84]["status"]) == ("2026-12-12T14:17", "built_live")
    assert round(rows[84]["publish_delay_s"], 1) == 39.8
    assert "unreached minutes: 0" in text.splitlines()
    after = os.stat(DAY12 + "/TICKS_12.parquet")
    assert (after.st_mtime_ns, after.st_size, after.st_ino) == (stamp.st_mtime_ns, stamp.st_size, stamp.st_ino)


def test_real_day_edge_midnight_is_in_the_folder_of_the_day_it_names(tmp_path):
    """The runner stores minute 00:00 in the day it names (ARCHITECTURE.md 5.3), unlike the guard's market days."""
    for day in (DAY11, DAY12):
        first = f"{day[-8:-4]}-{day[-4:-2]}-{day[-2:]}T00:00"
        rows, _, _ = run(tmp_path, day, first, first[:-1] + "3")
        want, _ = recount(day, first, first[:-1] + "3")
        same(rows, want)
        assert rows[0]["minute"] == first and [r["status"] for r in rows] == ["built_live"] * 4
    out = tmp_path / "out"
    refused(argv_of(DAY11, "2026-12-11T23:59", "2026-12-12T00:00", plant_settings(tmp_path), out), out, "--to")


def test_real_recount_of_12_dec_from_midnight(tmp_path):
    rows, text, _ = run(tmp_path, DAY12, "2026-12-12T00:00", "2026-12-12T14:51")
    want, unreached = recount(DAY12, "2026-12-12T00:00", "2026-12-12T14:51")
    same(rows, want)
    assert f"unreached minutes: {unreached}" in text.splitlines()
    assert len(rows) + unreached == 892
    assert {r["status"] for r in rows} == {"built_live", "not_built_live"}


def test_real_command_runs_as_its_own_process(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    cmd = [sys.executable, "-B", str(J.__file__)]
    cmd += argv_of(DAY12, "2026-12-12T12:53", "2026-12-12T14:17", plant_settings(tmp_path), out)
    env = dict(os.environ, PYTHONPATH=EDITION)
    done = subprocess.run(cmd, capture_output=True, text=True, timeout=300, env=env, check=False)
    assert done.returncode == 0, done.stderr
    assert (out / "JUMP_main_20261212.parquet").is_file()


# ---------------------------------------------------------------- speed
def test_speed_rule_adds_under_one_ms_to_a_turn():
    """Ask, Speed budget: under 1 ms added to one turn, here with a backlog of 85 minutes."""
    start = time.perf_counter()
    for k in range(1000):
        picked, _ = J.pick_minute(NOON, NOON + 85 * MIN + k, N)
        J.read_is_whole(NOON + 85 * MIN + k, picked, 2_000_000)
        J.may_publish(picked, NOON + 85 * MIN + k, N)
    assert (time.perf_counter() - start) / 1000 < 0.001


def test_speed_real_day_replay(tmp_path):
    start = time.perf_counter()
    run(tmp_path, DAY12, "2026-12-12T00:00", "2026-12-12T14:51")
    assert time.perf_counter() - start < 300  # rule R11: over 5 minutes means redesign
