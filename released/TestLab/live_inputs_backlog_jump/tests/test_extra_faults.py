"""Extra tests of live_inputs_backlog_jump, written at T3 (tester7, 2026-12-12): exact answers per function, the warm start
against the released class, and the turn text of the new runner run on a clock moved by hand."""
import contextlib
import datetime
import hashlib
import io
import json
import os
import runpy
import sys
import time
import types
from pathlib import Path
from typing import Any

import build_runner
import live_inputs_backlog_jump as J
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import test_live_inputs_backlog_jump as T
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

W2 = T.W2  # the locked file puts the released edition on the path before it imports ll_warm_v2
MIN, NOON, MID12, N = T.MIN, T.NOON, T.MID12, T.N
SEC = 1_000_000
DAY = 1440 * MIN
WAIT = 2 * SEC


def sha16(blobs: list[bytes]) -> str:
    return hashlib.sha256(b"".join(hashlib.sha256(b).digest() for b in blobs)).hexdigest()[:16]


@pytest.fixture
def columns_read(monkeypatch):
    """The columns each parquet read asks for."""
    asked: list[Any] = []

    class Spy(pq.ParquetFile):
        def read(self, columns=None, **more):
            asked.append(columns)
            return super().read(columns=columns, **more)

    monkeypatch.setattr(J, "pq", types.SimpleNamespace(ParquetFile=Spy, write_table=pq.write_table))
    return asked


# ---------------------------------------------------------------- names and lines
def test_x_minute_text_and_back():
    assert J.minute_text(NOON + 59_999_999) == "2026-12-12T12:00"
    assert J.minute_us("2026-12-12T12:00") == NOON
    assert J.minute_us("2026-12-12T1:05") is None  # strptime takes it, the form does not
    assert J.minute_us("noon") is None


def test_x_late_line():
    assert J.late_line("coin", NOON, NOON + 140_126_000) == (
        "LATE coin: 2026-12-12T12:00 refused, 140.13 s after its end: an old minute is never published as now")


def test_x_day_names_are_yesterday_and_today():
    assert J.day_names(MID12) == ["20261211", "20261212"]
    assert J.day_names(MID12 - 1) == ["20261210", "20261211"]


# ---------------------------------------------------------------- settings
def conf_file(root: Path, **change: Any) -> Path:
    row = {"process": "main", "n_minutes": 1, "slot_max_age_s": 1, "short_stop_s": 1, "read_parts": "feed"} | change
    path = root / "conf.parquet"
    pq.write_table(pa.Table.from_pylist([row], schema=T.SETTINGS), path)
    return path


def test_x_settings_row_with_limits_of_one_is_taken(tmp_path, columns_read):
    assert J.read_settings(str(conf_file(tmp_path)), "main") == {
        "process": "main", "n_minutes": 1, "slot_max_age_s": 1, "short_stop_s": 1, "read_parts": "feed"}
    assert columns_read == [["process", "n_minutes", "slot_max_age_s", "short_stop_s", "read_parts"]]


@pytest.mark.parametrize("change", [{"n_minutes": 0}, {"slot_max_age_s": 0}, {"short_stop_s": 0}, {"read_parts": None},
                                    {"n_minutes": None}])
def test_x_settings_row_empty_or_under_one_is_refused(tmp_path, change):
    with pytest.raises(ValueError) as got:
        J.read_settings(str(conf_file(tmp_path, **change)), "main")
    assert str(got.value) == "process main has an empty setting or a limit under 1"


def test_x_settings_texts(tmp_path):
    with pytest.raises(ValueError) as got:
        J.read_settings(str(conf_file(tmp_path)), "alarms")
    assert str(got.value) == "process alarms has 0 settings rows, must be 1"
    path = tmp_path / "wrong.parquet"
    pq.write_table(pa.table({"process": ["main"]}), path)
    with pytest.raises(ValueError) as got:
        J.read_settings(str(path), "main")
    assert str(got.value) == ("settings columns must be ['process', 'n_minutes', 'slot_max_age_s', 'short_stop_s', "
                              "'read_parts'] with their types")


# ---------------------------------------------------------------- readers
def test_x_file_names(tmp_path):
    for name in ("TICKS_13.parquet", "TICKS_12.parquet", "TICKS_12.parquet.part", "xTICKS_12.parquet", "TICKS_1.parquet"):
        (tmp_path / name).write_bytes(b"")
    assert J.file_names(str(tmp_path), J.TICKS_FILE) == ["TICKS_12.parquet", "TICKS_13.parquet"]
    assert J.file_names(str(tmp_path / "none"), J.TICKS_FILE) == []


def blob(rows: list[tuple[str, ...]]) -> bytes:
    sink = io.BytesIO()
    cols = [pa.array(c, pa.string()) for c in zip(*rows, strict=True)]
    pq.write_table(pa.Table.from_arrays(cols, schema=T.TEXT5), sink)
    return sink.getvalue()


def test_x_read_turns_exact(columns_read):
    a, b, pub = NOON, NOON + MIN, NOON + 90 * SEC
    one = blob([(str(b), "E3", "1", "12.3456", str(pub)), (str(b), "feed", "1", "700.0", str(pub)),
                (str(b), "depth_feed", "1", "700.0", str(pub)), (str(b), "C1_fine", "1", "700.0", str(pub)),
                (str(a - 1), "E3", "1", "5.0", str(pub))])
    two = blob([(str(b), "C4", "1", "1.0", str(pub)), (str(a), "feed", "1", "9.0", str(pub - 7))])
    assert J.read_turns([one, two], "feed, depth_feed", a) == [(pub - 7, a, pub - 7), (pub, b, pub - 12_346 - 1000)]
    assert columns_read == [["c0", "c1", "c3", "c4"]] * 2


def test_x_newest_published_asks_the_two_days(monkeypatch):
    answers: dict[str, int | None] = {"20261211": NOON - DAY, "20261212": None}
    asked: list[tuple[str, str]] = []

    def last_published(root: str, day: str) -> int | None:
        asked.append((root, day))
        return answers[day]

    monkeypatch.setitem(sys.modules, "ll_selffill_v2", types.SimpleNamespace(last_published=last_published))
    assert J.newest_published("/root", NOON) == NOON - DAY
    assert asked == [("/root", "20261211"), ("/root", "20261212")]
    answers["20261212"] = NOON
    assert J.newest_published("/root", NOON) == NOON
    answers.update({"20261211": None, "20261212": None})
    assert J.newest_published("/root", NOON) is None


def test_x_newest_skipped_reads_the_newest_file_of_each_day(tmp_path, columns_read):
    assert J.newest_skipped(str(tmp_path), NOON) is None
    J.write_skipped(str(tmp_path), [MID12 - 2 * MIN, MID12 - MIN], NOON, "late at publish")
    assert J.newest_skipped(str(tmp_path), NOON) == MID12 - MIN
    J.write_skipped(str(tmp_path), [NOON, NOON + MIN], NOON, "late at publish")
    (tmp_path / "day=20261212" / "SKIPPED_11.parquet").write_bytes(b"not read")
    (tmp_path / "day=20261212" / "SKIPPED_13.parquet.part").write_bytes(b"not read")
    columns_read.clear()
    assert J.newest_skipped(str(tmp_path), NOON) == NOON + MIN
    assert columns_read == [["minute", "status", "skipped_at_us", "why"]] * 2


# ---------------------------------------------------------------- the replay and the recount, called directly
TURNS = [
    (NOON + 3 * SEC, NOON, NOON),                               # read exactly at the minute's end: built
    (NOON + 4 * SEC, NOON + MIN, NOON + MIN - 1),               # the next one has not ended: publishes nothing
    (NOON + 200 * SEC, NOON + MIN, NOON + 170 * SEC),           # read in time, 140 s late at the check: refused
    (NOON + 205 * SEC, NOON + 2 * MIN, NOON + 204 * SEC),
    (NOON + 9 * MIN + SEC, NOON + 3 * MIN, NOON + 9 * MIN),     # 6 min behind: 3 to 8 skipped, 9 built
    (NOON + 10 * MIN + SEC, NOON + 4 * MIN, NOON + 10 * MIN),
]
ROWS = [T.live(NOON, 3.0), T.off(NOON + MIN), T.live(NOON + 2 * MIN, 85.0), *[T.off(NOON + k * MIN) for k in range(3, 9)],
        T.live(NOON + 9 * MIN, 1.0), T.live(NOON + 10 * MIN, 1.0)]


@pytest.mark.parametrize("last", range(12))
def test_x_replay_and_recount_for_every_last_minute(last):
    rows, late = J.replay(TURNS, NOON, NOON + last * MIN, N)
    assert rows == ROWS[:last + 1]
    assert late == ([(NOON + MIN, NOON + 200 * SEC)] if last else [])
    assert J.recount(TURNS, NOON, NOON + last * MIN, N) == ROWS[:last + 1]


def test_x_no_turn_gives_no_row():
    assert J.replay([], NOON, NOON, N) == ([], [])
    assert J.recount([], NOON, NOON, N) == []


# ---------------------------------------------------------------- writers
def test_x_write_whole_under_a_temporary_name(tmp_path, monkeypatch):
    moves: list[tuple[str, str]] = []
    real = os.replace
    monkeypatch.setattr(J.os, "replace", lambda a, b: (moves.append((a, b)), real(a, b)))
    path = str(tmp_path / "x.parquet")
    J.write_whole([T.live(NOON, 1.0)], J.JUMP_SCHEMA, path)
    assert moves == [(path + ".part", path)] and os.listdir(tmp_path) == ["x.parquet"]
    with pq.ParquetFile(path) as pf:
        assert pf.metadata.row_group(0).column(0).compression == "ZSTD"
        assert pf.read().to_pylist() == [T.live(NOON, 1.0)]
    J.write_whole([], J.JUMP_SCHEMA, path)
    with pq.ParquetFile(path) as pf:
        assert pf.metadata.num_rows == 0 and pf.schema_arrow.types == T.JUMP.types


def test_x_write_whole_that_fails_leaves_the_old_file(tmp_path):
    path = tmp_path / "x.parquet"
    path.write_bytes(b"old")
    with pytest.raises((pa.ArrowException, TypeError)):
        J.write_whole([{"minute": "m", "status": "s", "publish_delay_s": "late"}], J.JUMP_SCHEMA, str(path))
    assert os.listdir(tmp_path) == ["x.parquet"] and path.read_bytes() == b"old"


def test_x_write_skipped_sorts_and_leaves_a_whole_file_alone(tmp_path):
    J.write_skipped(str(tmp_path), [NOON + 2 * MIN], NOON, "b")
    J.write_skipped(str(tmp_path), [NOON, NOON + 61 * MIN], NOON + 1, "a")
    folder = tmp_path / "day=20261212"
    assert sorted(os.listdir(folder)) == ["SKIPPED_12.parquet", "SKIPPED_13.parquet"]
    rows = T.skipped_rows(tmp_path, "20261212", "12").to_pylist()
    assert [(r["minute"][-5:], r["why"], r["skipped_at_us"]) for r in rows] == [("12:00", "a", NOON + 1), ("12:02", "b", NOON)]
    before = os.stat(folder / "SKIPPED_12.parquet")
    J.write_skipped(str(tmp_path), [NOON], NOON + 9, "again")
    after = os.stat(folder / "SKIPPED_12.parquet")
    assert (after.st_ino, after.st_mtime_ns) == (before.st_ino, before.st_mtime_ns)


# ---------------------------------------------------------------- the receipt
def test_x_receipt_tool_is_the_nearest_one_above(tmp_path):
    assert J.ancestors("/a/b") == ["/a/b", "/a", "/"]
    start, empty = tmp_path / "a" / "b" / "c", tmp_path / "empty"
    start.mkdir(parents=True)
    empty.mkdir()
    assert J.find_receipt_tool([str(empty), str(start)]) == str(empty / "receipt" / "src" / "receipt.py")
    for base in ("a/testlab/tools", "a/tools", "a", "a/b/testlab/tools"):  # each one is nearer or looked at earlier
        tool = tmp_path / base / "receipt" / "src" / "receipt.py"
        tool.parent.mkdir(parents=True)
        tool.write_text("")
        assert J.find_receipt_tool([str(empty), str(start)]) == str(tool)


def receipt_call(monkeypatch, code: int, tool: str) -> tuple[list[Any], dict[str, Any]]:
    calls: list[Any] = []
    seen: dict[str, Any] = {}

    def fake(cmd, **how):
        calls.append((cmd, how))
        seen["table"] = pq.ParquetFile(cmd[3]).read()
        return types.SimpleNamespace(returncode=code, stdout=" /out/receipt_1.parquet \n", stderr="no room")

    monkeypatch.setattr(J, "RECEIPT_TOOL", tool)
    monkeypatch.setattr(J, "subprocess", types.SimpleNamespace(run=fake))
    return calls, seen


def test_x_run_receipt_command_and_draft(monkeypatch):
    calls, seen = receipt_call(monkeypatch, 0, "")
    starts: list[Any] = []
    monkeypatch.setattr(J, "find_receipt_tool", lambda s: (starts.append(s), "/lab/receipt.py")[1])
    at = datetime.datetime(2026, 12, 12, 13, tzinfo=datetime.timezone.utc)
    row = {"tool": "x", "started_utc": at, "n_cases": 3, "run_s": 1.5}
    assert J.run_receipt(row, "/out") == "/out/receipt_1.parquet"
    assert starts == [[os.path.dirname(os.path.abspath(J.__file__)), os.getcwd()]]
    cmd, how = calls[0]
    assert cmd[:3] == [sys.executable, "-B", "/lab/receipt.py"] and cmd[4:] == ["/out"]
    assert os.path.basename(cmd[3]) == "draft.parquet" and not os.path.exists(os.path.dirname(cmd[3]))
    assert how == {"capture_output": True, "text": True, "timeout": 60, "check": False}
    assert seen["table"].to_pylist() == [row]
    kinds = {f.name: f.type for f in seen["table"].schema}
    assert kinds["tool"] == pa.string() and kinds["n_cases"] == pa.int64() and kinds["run_s"] == pa.float64()
    assert pa.types.is_timestamp(kinds["started_utc"]) and kinds["started_utc"].tz == "UTC"


def test_x_run_receipt_that_fails(monkeypatch):
    calls, _ = receipt_call(monkeypatch, 3, "/named/receipt.py")
    with pytest.raises(OSError) as got:
        J.run_receipt({"tool": "x"}, "/out")
    assert str(got.value) == "receipt tool exit 3: no room"
    assert calls[0][0][2] == "/named/receipt.py"


# ---------------------------------------------------------------- main, in this process
@pytest.fixture
def receipts(monkeypatch):
    """main() with the receipt tool replaced by a recorder and a clock of 2.5 s."""
    got: list[tuple[dict[str, Any], str]] = []
    monkeypatch.setattr(J, "run_receipt", lambda row, folder: (got.append((row, folder)), "RECEIPT")[1])
    ticks = iter([10.0, 12.5])
    monkeypatch.setattr(J, "time", types.SimpleNamespace(perf_counter=lambda: next(ticks), strftime=time.strftime,
                                                         gmtime=time.gmtime, strptime=time.strptime))
    return got


def late_day(root: Path) -> Path:
    return T.plant_day(root, [T.turn(NOON, NOON + 3 * SEC, "500.0"), T.turn(NOON + MIN, NOON + 200 * SEC, "30000.0"),
                              T.turn(NOON + 2 * MIN, NOON + 205 * SEC, "1000.0")])


def test_x_main_prints_and_receipts_exactly(tmp_path, receipts):
    day, conf, out = late_day(tmp_path), T.plant_settings(tmp_path), tmp_path / "new" / "out"
    argv = T.argv_of(day, T.name(NOON), T.name(NOON + 3 * MIN), conf, out)
    began = datetime.datetime.now(datetime.timezone.utc)
    rc, text, err = T.call(argv)
    path = out / "JUMP_main_20261212.parquet"
    assert (rc, err) == (0, "")
    assert text == ("LATE main: 2026-12-12T12:01 refused, 140.00 s after its end: an old minute is never published as now\n"
                    f"{path}\nRECEIPT\nunreached minutes: 1\n")
    assert pq.ParquetFile(path).read().to_pylist() == ROWS[:3]
    (row, folder), = receipts
    started = row.pop("started_utc")
    assert folder == str(out) and row.pop("pass_line_utc") == started
    assert started.tzinfo is datetime.timezone.utc and started.microsecond == 0
    assert -1 <= (started - began).total_seconds() <= 5
    assert row == {
        "tool": "live_inputs_backlog_jump", "check": "replay_equals_recount", "result": "PASS", "n_cases": 3, "n_pass": 3,
        "n_fail": 0, "run_s": 2.5, "tool_fp": sha16([Path(J.__file__).read_bytes()]),
        "input_fp": sha16([(day / "TICKS_12.parquet").read_bytes(), conf.read_bytes(), " ".join(argv[:-1]).encode()]),
        "pass_line": "every minute's status and publish delay equal a separate recount from the same TICKS rows"}


def test_x_main_that_differs_from_the_recount_exits_1(tmp_path, receipts, monkeypatch):
    real = J.recount
    monkeypatch.setattr(J, "recount", lambda *a: [*real(*a)[:1], T.live(NOON + MIN, 9.0), T.off(NOON + 9 * MIN)])
    argv = T.argv_of(late_day(tmp_path), T.name(NOON), T.name(NOON + 2 * MIN), T.plant_settings(tmp_path), tmp_path / "out")
    assert T.call(argv)[0] == 1
    row = receipts[0][0]
    assert (row["result"], row["n_cases"], row["n_pass"], row["n_fail"]) == ("FAIL", 4, 1, 3)


def test_x_main_whose_receipt_fails_exits_3(tmp_path, receipts, monkeypatch):
    def broken(row, folder):
        raise OSError("receipt tool exit 3:\n no  room")
    monkeypatch.setattr(J, "run_receipt", broken)
    argv = T.argv_of(late_day(tmp_path), T.name(NOON), T.name(NOON), T.plant_settings(tmp_path), tmp_path / "out")
    assert T.call(argv) == (3, "", "REFUSED: cannot write the outputs: receipt tool exit 3: no room\n")
    assert receipts == []


def test_x_main_refusal_texts(tmp_path):
    day, conf, out = late_day(tmp_path), T.plant_settings(tmp_path), tmp_path / "out"
    lo, hi, real = T.name(NOON), T.name(NOON + MIN), os.path.realpath(day)

    def text(*a: Any) -> str:
        rc, said, err = T.call(T.argv_of(*a))
        assert (rc, said, out.exists()) == (2, "", False)
        return err

    assert text(day, "noon", hi, conf, out) == "REFUSED: --from noon is no minute (YYYY-MM-DDTHH:MM) of day 20261212\n"
    assert text(day, lo, "2026-12-13T00:00", conf, out) == (
        "REFUSED: --to 2026-12-13T00:00 is no minute (YYYY-MM-DDTHH:MM) of day 20261212\n")
    assert text(day, hi, lo, conf, out) == f"REFUSED: --from {hi} is after --to {lo}\n"
    assert text(tmp_path, lo, hi, conf, out) == f"REFUSED: --ticks-day {tmp_path} is no day=YYYYMMDD folder\n"
    plain = tmp_path / "day=20261210"
    plain.write_text("a file, no folder")
    assert text(plain, lo, hi, conf, out) == f"REFUSED: --ticks-day {plain} is no day=YYYYMMDD folder\n"
    bare = tmp_path / "e" / "x" / "day=20261212"
    bare.mkdir(parents=True)
    assert text(bare, lo, hi, conf, out) == f"REFUSED: no sealed TICKS file in {os.path.realpath(bare)}\n"
    store = os.path.dirname(os.path.dirname(real))
    link = tmp_path / "link"
    link.symlink_to(store)
    assert text(day, lo, hi, conf, link / "new") == f"REFUSED: --out {link / 'new'} is inside the live store {store}\n"
    (day / "TICKS_13.parquet").write_bytes(b"no parquet")
    assert text(day, lo, hi, conf, out).startswith("REFUSED: ")


def test_x_arguments_keep_their_full_names(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["other"])
    argv = T.argv_of(tmp_path, "a", "b", tmp_path, tmp_path)
    got = J.parse_args(argv)
    assert vars(got) == {"process": "main", "ticks_day": str(tmp_path), "first": "a", "last": "b", "settings": str(tmp_path),
                         "out": str(tmp_path)}
    rc, _, err = T.call(["--proc", *argv[1:]])
    assert rc == 2 and err.startswith("usage: live_inputs_backlog_jump ") and "--process" in err.splitlines()[-1]


@pytest.mark.parametrize("module", [J, build_runner])
def test_x_run_as_a_program(module, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["prog", "only one"])
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(str(module.__file__), run_name="__main__")
    assert stop.value.code == 2 and capsys.readouterr().err


# ---------------------------------------------------------------- the warm start against the released class
def facts(thing: Any, root: Path) -> dict[str, str]:
    plain = (int, float, str, list, dict, tuple, type(None))
    return {k: repr(v).replace(str(root), "ROOT") for k, v in vars(thing).items() if isinstance(v, plain)}


def one_start(root: Path, make: Any, age_s: int | None, planned: bool, lineage: str | None) -> Any:
    import lk_l4_slots as slots
    home, t0, said = root / "main", MID12 * 1000, []
    if age_s is not None:
        path = slots.Slots(str(home), "main_slot_%s.pkl", version="V", fork=False).write(t0, lambda: {"lineage": lineage})
        os.utime(path, ns=(t0, t0))
    if planned:
        slots.downtime_begin(str(home), "a planned stop", t0, "V")
    warm = make(str(root), said.append)
    state, info = warm.start(t0 + (age_s or 60) * 10**9)
    files: dict[str, Any] = {}
    for p in sorted(root.rglob("*")):
        if p.is_file():
            text = "" if p.suffix == ".pkl" else p.read_text().replace(str(root), "ROOT")
            files[str(p.relative_to(root))] = json.loads(text) if p.suffix == ".json" else text
    own = facts(warm, root)
    own.pop("short_stop_s", None)
    assert warm.info == info and own.pop("info")  # compared below as a dict: the order of its keys is no fact
    told = {k: repr(v).replace(str(root), "ROOT") for k, v in info.items()}
    return (repr(state), told, [s.replace(str(root), "ROOT") for s in said], own,
            facts(warm.slots, root), facts(warm.parts, root), files)


@pytest.mark.parametrize(("age_s", "planned", "lineage"), [
    (None, False, None), (60, False, "77"), (60, False, None), (500, True, "77"), (601, True, "77"), (3000, False, "77")])
@pytest.mark.parametrize("more", [{}, {"slot_s": 30.5, "planned_gap_s": 600, "max_s": 17}])
def test_x_one_limit_for_both_starts_as_the_released_class(tmp_path, age_s, planned, lineage, more):
    """With slot_max_age_s = short_stop_s the new start must be the released one: state, info, log line, fields, files."""
    def new(root, log):
        return W2.WarmTwoLimits(root, "main", "V", slot_max_age_s=120, short_stop_s=120, log=log, **more)

    def old(root, log):
        return W2.warm1.Warm(root, "main", "V", max_gap_s=120, log=log, **more)
    got = one_start(tmp_path / "n", new, age_s, planned, lineage)
    want = one_start(tmp_path / "o", old, age_s, planned, lineage)
    for a, b in zip(got, want, strict=True):
        assert a == b


def test_x_warm_limits_are_whole_seconds_and_say_is_print(tmp_path):
    warm = W2.WarmTwoLimits(str(tmp_path), "main", "V", slot_max_age_s=7200, short_stop_s=120)
    assert (warm.max_gap_s, warm.short_stop_s, warm.planned_gap_s, warm.slot_s) == (7200, 120, 7200, 60.0)
    assert warm.say is print


# ---------------------------------------------------------------- the runner builder
def planted(changes: Any, side: int) -> str:
    return "# é\n" + "\n#\n".join(c[side] for c in changes)


def test_x_builder_makes_every_change_and_nothing_else(tmp_path):
    old, new = tmp_path / "old.py", tmp_path / "new.py"
    old.write_bytes(planted(build_runner.CHANGES, 0).encode())
    assert build_runner.main([str(old), str(new)]) == 0
    assert new.read_bytes() == planted(build_runner.CHANGES, 1).encode()


def test_x_builder_refusal_texts(tmp_path, capsys):
    old, new = tmp_path / "old.py", tmp_path / "new.py"
    usage = "REFUSED: usage: build_runner.py RELEASED_RUNNER NEW_FILE\n"
    for argv in ([], [str(old)], [str(old), str(new), "x"]):
        assert build_runner.main(argv) == 2 and capsys.readouterr().err == usage
    assert build_runner.main([str(old), str(new)]) == 2
    assert capsys.readouterr().err == f"REFUSED: old.py: [Errno 2] No such file or directory: '{old}'\n"
    start = build_runner.WARM[0].strip()[:100]
    for text, times in ((planted([c for c in build_runner.CHANGES if c != build_runner.WARM], 0), 0),
                        (planted([*build_runner.CHANGES, build_runner.WARM], 0), 2)):
        old.write_text(text, encoding="utf-8")
        assert build_runner.main([str(old), str(new)]) == 2
        assert capsys.readouterr().err == f"REFUSED: old.py: found {times} times, must be once: {start}\n"
        assert not new.exists()
    turn = build_runner.TURN
    old.write_text(planted([c for c in build_runner.CHANGES if c != turn], 0), encoding="utf-8")
    assert build_runner.main([str(old), str(new)]) == 2
    assert capsys.readouterr().err == "REFUSED: old.py: found 0 times, must be once: day_step(u)\n"


def test_x_builder_never_writes_over_a_file(tmp_path, capsys):
    old = tmp_path / "old.py"
    old.write_bytes(planted(build_runner.CHANGES, 0).encode())
    before = old.read_bytes()
    assert build_runner.main([str(old), str(old)]) == 2
    assert capsys.readouterr().err.startswith("REFUSED: old.py: [Errno 17]") and old.read_bytes() == before


# ---------------------------------------------------------------- the loop of the new runner, on a clock moved by hand
LOOP = ("while now() < END:\n    u = nextm\n    if now() < u + wait:\n        CLOCK[0] = u + wait\n        continue\n"
        + build_runner.TURN[1] + "    work(u)\n" + build_runner.PUBLISH[1]
        + "        f.write('x')\n    with fh(u, 'TICKS') as f:\n        f.write('x')\n    LASTU[0] = u\n    nextm += MIN\n")


def loop(root: Path, last: int, start: int, end: int, reads: list[int], works: list[int], fail: int = 0) -> dict[str, Any]:
    """The text build_runner puts into the runner (start, turn, publish check) between stand-ins for the runner's reads and
    work, whose lengths are given. Not the runner itself: no feed, no values."""
    clock, reads, works, broken = [start], list(reads), list(works), [fail]
    seen: dict[str, Any] = {"pub": [], "ticks": [], "work": [], "fed": [], "said": [], "gaps": []}

    def now() -> int:
        return clock[0]

    def feed() -> int:
        seen["read_start"] = clock[0]
        clock[0] += reads.pop(0) if reads else SEC // 10
        return 1

    def work(u: int) -> None:
        seen["work"].append((u, seen["read_start"]))
        clock[0] += works.pop(0) if works else SEC

    def day_step(u: int) -> None:
        while u >= ns["d0"] + DAY:
            ns["d0"] += DAY

    def write_skipped(*a: Any) -> None:
        if broken[0]:
            broken[0] -= 1
            raise OSError("no room")
        J.write_skipped(*a)

    @contextlib.contextmanager
    def fh(u: int, kind: str):
        seen["pub" if kind == "export" else "ticks"].append((u, clock[0]))
        yield io.StringIO()

    rule = types.SimpleNamespace(**(vars(J) | {"newest_published": lambda *_: last, "write_skipped": write_skipped}))
    ns: dict[str, Any] = {
        "J": rule, "MIN": MIN, "JN": N, "wait": WAIT, "now": now, "CLOCK": clock, "END": end, "out": str(root), "time": time,
        "nextm": (start // MIN + 1) * MIN, "gnext": 0, "LASTU": [None], "FIRST": [True], "hl": [last], "d0": last // DAY * DAY,
        "feed": feed, "feed_hl": lambda: 0, "feed_book": lambda: 0, "feed_tl": lambda: 0, "feed_depth": lambda: 0,
        "tl_flush": lambda: None, "gap_record": seen["gaps"].append, "day_step": day_step, "work": work, "fh": fh,
        "print": lambda *a, **_: seen["said"].append(" ".join(map(str, a)))}
    exec(compile(build_runner.START[1], "START", "exec"), ns)  # noqa: S102
    ns["feed_skipped"] = lambda lo, hi, first: seen["fed"].append((lo, hi, first))
    exec(compile(LOOP, "LOOP", "exec"), ns)  # noqa: S102
    seen["skipped"] = [r for p in sorted(root.glob("day=*/SKIPPED_*.parquet")) for r in pq.ParquetFile(p).read().to_pylist()]
    return seen


def check_loop(seen: dict[str, Any], last: int) -> None:
    """Never late, never read too early, one status per minute, and every skipped minute fed to the state once."""
    assert seen["pub"] == seen["ticks"]
    assert all(0 <= at - u <= N * MIN for u, at in seen["pub"])
    assert all(read >= u + WAIT for u, read in seen["work"])
    both = sorted([T.name(u) for u, _ in seen["pub"]] + [r["minute"] for r in seen["skipped"]])
    assert both == [T.name(last + (k + 1) * MIN) for k in range(len(both))]
    state = sorted([u for u, _ in seen["work"]] + [m for lo, hi, _ in seen["fed"] for m in range(lo, hi, MIN)])
    assert state == [last + (k + 1) * MIN for k in range(len(state))]


def test_x_loop_start_of_12_dec_reads_again_then_publishes_the_newest(tmp_path):
    """Behind from 12:53, a read of 1237 s from 13:56: 14:16 is picked at 14:16:37, but that read began before it ended, so
    the rows are read again (40 s) and 14:16 goes out 82 s late; 12:53 to 14:15 are marked."""
    last, start = NOON + 52 * MIN, NOON + 116 * MIN
    seen = loop(tmp_path, last, start, NOON + 141 * MIN, [1237 * SEC, 40 * SEC], [5 * SEC])
    check_loop(seen, last)
    assert seen["pub"][0] == (NOON + 136 * MIN, NOON + 136 * MIN + 82 * SEC)
    assert [(u - NOON) // MIN for u, _ in seen["pub"]] == [136, 137, 138, 139, 140]
    assert all(at - u < 23 * SEC + WAIT for u, at in seen["pub"][1:])
    assert len(seen["skipped"]) == 83 and {r["why"] for r in seen["skipped"]} == {"behind at start"}
    assert seen["said"] == ["JUMP main: 12:53 to 14:15 not built live, newest minute ticked"]
    assert seen["fed"] == [(last + MIN, NOON + 136 * MIN, True)] and seen["gaps"] == [NOON + 136 * MIN]


def test_x_loop_late_at_publish_is_marked_and_the_next_minute_goes_out(tmp_path):
    seen = loop(tmp_path, NOON, NOON + MIN, NOON + 5 * MIN, [], [SEC, 150 * SEC])
    check_loop(seen, NOON)
    assert [(u - NOON) // MIN for u, _ in seen["pub"]] == [1, 3, 4]
    assert [(r["minute"][-5:], r["why"]) for r in seen["skipped"]] == [("12:02", "late at publish")]
    assert T.OLD in seen["said"][0] and len(seen["said"]) == 1


def test_x_loop_falls_behind_over_midnight(tmp_path):
    last = MID12 - 4 * MIN
    seen = loop(tmp_path, last, last + MIN, MID12 + 10 * MIN, [SEC, 400 * SEC], [])
    check_loop(seen, last)
    assert {r["why"] for r in seen["skipped"]} == {"behind in the loop"}
    fed = [((lo - MID12) // MIN, (hi - MID12) // MIN) for lo, hi, _ in seen["fed"]]
    first = (seen["pub"][1][0] - MID12) // MIN  # the first minute out after the jump
    assert fed == [(-3, -3), (-2, 0), (0, first)] and first > 0  # the start (no gap), the old day's minutes, the new day's


def test_x_loop_a_skipped_file_that_fails_is_tried_again(tmp_path):
    seen = loop(tmp_path, NOON, NOON + 10 * MIN, NOON + 14 * MIN, [], [], fail=2)
    check_loop(seen, NOON)
    assert sum(s.startswith("SKIPPED not written, tried again") for s in seen["said"]) == 2


@given(gap=st.integers(1, 200 * 60), reads=st.lists(st.integers(0, 900), max_size=8), works=st.lists(st.integers(0, 200), max_size=8))
@settings(max_examples=15, deadline=None, suppress_health_check=[HealthCheck.too_slow])
def test_x_loop_property(tmp_path_factory, gap, reads, works):
    """Any start gap, reads and work, in whole seconds, started 20 minutes before midnight."""
    last = MID12 - 20 * MIN
    start = last + gap * SEC
    seen = loop(tmp_path_factory.mktemp("loop"), last, start, start + 60 * MIN, [r * SEC for r in reads], [w * SEC for w in works])
    check_loop(seen, last)
