"""T3: whole runs inside this process. Worker processes hide lines and planted faults, so the crew takes its thread path here
(ARCHITECTURE.md 6.4) and the command is the imported main(). First the strongest T2 cases again, then every printed word."""
import contextlib
import io
import os
import re

import feed_fill_before_build_v1_1 as entry
import ffb_late as late
import ffb_store as store
import ffb_world as w
import pyarrow.parquet as pq
import pytest
import test_late_arrival as arrivals
import test_late_files as files
import test_late_more as more_cases
import test_union_and_fill as unions
from ffb_world import A, B, World, at

P, D, N = "20261210", "20261211", "20261212"
NO_LATE_BEFORE = "NOTE: LATE_%s.ok is not there: the day before did not go through late in this out-root"
FROM_RECORDER = ("NOTE: trade hour 23 of %s was read from the recorder, FILLED_%s.ok is not there; trades of that hour that now arrive "
                 "at or after midnight and can be in both days: %d")


def run_main(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = entry.main([str(a) for a in argv])
        except SystemExit as end:
            code = end.code
    return code, out.getvalue(), err.getvalue()


@pytest.fixture(autouse=True)
def in_this_process(monkeypatch):
    def no_process(*_, **__):
        raise PermissionError(1, "Operation not permitted")
    monkeypatch.setattr(late, "ProcessPoolExecutor", no_process)
    monkeypatch.setattr(w, "run", run_main)


AGAIN = [
    arrivals.test_known_example_1_late_trades_get_the_normal_lag, arrivals.test_known_example_2_no_row_goes_before_the_one_in_front,
    arrivals.test_known_late_s_is_the_callers_and_the_edge_is_not_late, arrivals.test_known_under_20_in_the_whole_stream_the_row_is_kept,
    arrivals.test_known_a_filled_trade_does_not_hold_a_late_one_back, arrivals.test_known_a_filled_trade_with_an_early_e_is_never_late,
    arrivals.test_known_hour_23_is_its_file_and_nothing_else, arrivals.test_known_a_restart_keeps_the_order_for_readers,
    arrivals.test_known_rows_of_the_hour_before_hold_the_next_hour_back, arrivals.test_planted_kept_row_of_hour_22_after_midnight_is_printed,
    arrivals.test_recount_of_two_random_days_by_other_code, files.test_planted_late_part_with_a_new_and_a_filled_trade,
    files.test_planted_same_row_in_a_late_part_of_another_stream, files.test_planted_book_ticker_part_alone_and_the_feed_opens,
    files.test_known_only_the_arrival_changes_in_a_rewritten_hour, files.test_known_manifest_of_the_day_and_of_the_day_before,
    files.test_known_manifest_of_the_day_before_takes_the_filled_trade_hour, more_cases.test_planted_new_arrival_at_exactly_midnight_is_counted,
    unions.test_known_union_receipts_and_day_files, unions.test_planted_a_failed_nightly_program_ends_with_3,
]


@pytest.mark.parametrize("case", AGAIN, ids=lambda f: f.__name__[5:])
def test_x_again(tmp_path, case):
    case(tmp_path)


def notes(out):
    return [line for line in out.splitlines() if line.startswith("NOTE")]


# ---------- what late prints and writes ----------
def test_x_a_quiet_day_word_for_word(tmp_path):
    """150 file hours are read (six streams, 24 hours and hour 23 of the day before), 300 rows, nothing written anew."""
    world = World(tmp_path)
    world.seal().fill(D)
    lines = world.late_ok(D).splitlines()
    assert lines[0] == "no worker process can start ([Errno 1] Operation not permitted): going on in threads"
    took = r"\d{1,2} s; in the workers \d{1,3} s, CPU \d{1,3} s"
    for line, (name, n) in zip(lines[1:5], (("layout_of", 150), ("measure", 150), ("move", 0), ("look_again", 0)), strict=True):
        assert re.fullmatch("%s: %d tasks, %s" % (name, n, took), line), line
    assert lines[5:7] == [NO_LATE_BEFORE % P, FROM_RECORDER % (P, P, 0)] and len(lines) == 8
    last = r"LATE 20261211 done: rows 300, late 0, changed 0, kept 0, filled 0, folded 0, double 0; 0 hours written anew, 0\.00 GB written, \d{1,2} s"
    assert re.fullmatch(last, lines[7]), lines[7]
    assert sorted(os.listdir(world.done(D))) == ["LATE_%s.ok" % D, "LATE_%s.parquet" % D, "feed"]


def test_x_files_of_a_late_day(tmp_path):
    """The exact names; LATE_(D).ok word for word; types, order and the estimate note of LATE_(D).parquet; LATE_ROWS' types."""
    world = files.late_world(tmp_path).seal().fill(D)
    out = world.late_ok(D)
    assert " 3 hours written anew, " in out and "late 3, changed 3, kept 0, filled 1, folded 0, double 0;" in out
    home = world.done(D)
    wrote = sorted(r for r, what in w.tree(home).items() if what != "dir" and not what.startswith("link"))
    sealed = "feed/sealed/day="
    want = ["LATE_%s.parquet" % D, "LATE_ROWS/depth/hour=14.parquet", "LATE_ROWS/markPrice/hour=-1.parquet", "LATE_ROWS/trade/hour=05.parquet",
            sealed + P + "/MANIFEST.tsv", sealed + P + "/markPrice/hour=23.parquet", sealed + D + "/MANIFEST.tsv",
            sealed + D + "/depth/hour=14.parquet", sealed + D + "/trade/hour=05.parquet"]
    assert wrote == sorted([*want, "LATE_%s.ok" % D])
    with open(world.done(D, "LATE_%s.ok" % D)) as f:
        assert f.read() == "".join("%s  %s\n" % (w.sha16(os.path.join(home, r)), r) for r in sorted(want))
    pf = pq.ParquetFile(world.done(D, "LATE_%s.parquet" % D))
    assert pf.schema_arrow.equals(late.TABLE) and pf.schema_arrow.metadata[b"note"].decode() == late.ESTIMATE
    assert pf.metadata.row_group(0).column(0).compression == "ZSTD"
    rows = pf.read().to_pylist()
    keys = [(r["stream"], r["symbol"], r["hour"]) for r in rows]
    assert keys == sorted(keys) and len(set(keys)) == len(keys) == 300
    side = pq.ParquetFile(world.done(D, "LATE_ROWS", "markPrice", "hour=-1.parquet")).read()
    assert side.schema.equals(late.MOVED) and side["symbol"].to_pylist() == [B]


def test_x_both_days_in_one_out_root_give_no_note(tmp_path):
    world = World(tmp_path, days=(D, N))
    world.many("depth", A, at(D, "23:10:00"), 25)
    world.seal()
    world.fill(D).late_ok(D)
    assert notes(world.fill(N).late_ok(N)) == []


def test_x_a_part_sealed_later_is_named_with_both_values(tmp_path):
    """Ruling 3 point 3d and ruling 4: stream, coin, both values and this run's --late-s; "none" where one side has no cell."""
    world = World(tmp_path, days=(D, N))
    world.seal().fill(D).late_ok(D)
    world.add("depth5", B, at(D, "23:50:00"), 900.0, part=N + "00")
    world.add("depth5", "CCCUSDT", at(D, "23:50:00"), 900.0, part=N + "00")
    world.seal().fill(N)
    assert notes(world.late_ok(N, "--late-s", "2")) == [
        "NOTE: hour 23 of %s differs for depth5 %s: %s (this run has --late-s 2.0)" % (D, coin, said) for coin, said in (
            (B, "folded was 0, is 1"), ("CCCUSDT", "folded was none, is 1; double was none, is 0; normal_lag_ms was none, is None"))]


def test_x_kept_rows_of_hour_22_are_counted_in_the_note(tmp_path):
    """Ruling 3 point 4: exactly midnight counts (at or after), one ms before does not."""
    world = World(tmp_path)
    for lag in (4200.0, 4300.0, 4199.999):
        world.add("markPrice", A, at(D, "22:50:00"), lag, part=N + "00")
    world.seal().fill(D)
    assert notes(world.late_ok(D)) == [NO_LATE_BEFORE % P, FROM_RECORDER % (P, P, 0),
                                       "NOTE: markPrice AAAUSDT: rows of hour 22 with no normal lag that keep an arrival at or after midnight: 2"]


def test_x_a_broken_order_ends_with_3(tmp_path, monkeypatch):
    """Design step 5: stream, coin and hour are named, the .part folder stays, no late_(D)."""
    world, _ = arrivals.example_day(tmp_path)
    world.seal().fill(D)
    monkeypatch.setattr(late.arrival, "order_holds", lambda *_: False)
    code, _, err = world.late(D)
    assert (code, err) == (3, "FAILED: trade AAAUSDT file hour 12: the order of the recorder's rows does not hold\n")
    assert sorted(os.listdir(world.out)) == ["fill_" + D, "late_%s.part" % D]


# ---------- the refusals of late, word for word ----------
def refused(world, day=D, late_s=1.0):
    with pytest.raises(store.Refused) as why:
        late.make_plan(day, world.out, world.feed, late_s)
    return str(why.value)


def test_x_refusals_word_for_word(tmp_path):
    world = World(tmp_path, days=(P, D)).seal().fill(P).fill(D)
    out, sealed = world.out, os.path.join(world.feed, "sealed")
    for value in (0.0, -1.0, float("inf")):
        assert refused(world, late_s=value) == "--late-s must be above 0, got %s" % value
    today = late.datetime.now(late.timezone.utc).strftime("%Y%m%d")
    for day in ("20261209", w.shift(today, 1)):
        assert refused(world, day) == "%s is not a day from 20261210 to today" % day
    plan = late.make_plan(D, out, world.feed, 1.5)
    assert (plan.day, plan.before, plan.late_ns) == (D, P, 1_500_000_000)
    for name in ("late_" + D, "late_%s.part" % D):
        os.makedirs(os.path.join(out, name))
        assert refused(world) == "%s/%s is there already; put it away first" % (out, name)
        os.rmdir(os.path.join(out, name))
    for path in ("%s/day=%s/SEALED_%s00.ok" % (sealed, D, D), "%s/day=%s/SEALED_%s23.ok" % (sealed, D, D),
                 "%s/day=%s/SEALED_%s23.ok" % (sealed, P, P), "%s/day=%s/topLongShort/hour=23.parquet" % (sealed, P),
                 "%s/day=%s/depth/hour=23.parquet" % (sealed, P), "%s/fill_%s/FILLED_%s.ok" % (out, D, D)):
        os.rename(path, path + ".away")
        assert refused(world) == path + " is not there"
        os.rename(path + ".away", path)
    mark = "%s/fill_%s/FILLED_%s.ok" % (out, P, P)
    with open(mark) as f:
        lines = f.readlines()
    with open(mark, "w") as f:
        f.writelines(line for line in lines if "hour=23" not in line)
    hour = world.path("trade", P, 23, root="%s/fill_%s/feed" % (out, P))
    assert refused(world) == "%s has sha16 %s, its mark says none" % (hour, w.sha16(hour))


def test_x_today_is_allowed_and_a_part_of_no_stream_of_late_is_not_needed(tmp_path):
    """The last day allowed is today: the refusal is then the missing fill. The late part of topLongShort is not read (ruling 6)."""
    world = World(tmp_path).seal().fill(D)
    today = late.datetime.now(late.timezone.utc).strftime("%Y%m%d")
    assert refused(world, w.shift(today, 0)).endswith("fill_%s/FILLED_%s.ok is not there" % (today, today))
    os.unlink(world.path("topLongShort", P, 23, D + "00"))
    assert world.late(D)[0] == 0


# ---------- union ----------
def test_x_union_word_for_word(tmp_path):
    world = unions.finished(tmp_path / "w")
    _, settings = unions.nightly(tmp_path)
    root = tmp_path / "fu"
    for path in (root, tmp_path / "fu.part"):
        path.write_text("x")
        code, _, err = unions.union(world, settings, root)
        assert (code, err) == (2, "REFUSED: %s must be a new, empty folder, with no %s.part beside it\n" % (root, root))
        path.unlink()
    root.mkdir()
    code, out, err = unions.union(world, settings, root)
    assert (code, err) == (0, "")
    lines = out.splitlines()
    assert sorted(line.split(":")[0] for line in lines[:-1]) == [
        "feedbook_v3 group 0", "feedbook_v3 group 1", "feedunion_v2", "feedunion_v2 coins_of"]
    last = r"UNION 20261211 done: 12 day files in %s; the nightly's programs \d{1,2} s, its own work \d{1,2} s" % re.escape(str(root))
    assert re.fullmatch(last, lines[-1]), lines[-1]
    assert not os.path.exists(str(root) + ".part")


def test_x_union_needs_a_finished_late_day_outside_it(tmp_path):
    world = unions.finished(tmp_path / "w")
    _, settings = unions.nightly(tmp_path)
    home = world.done(D)
    inside = os.path.join(home, "fu")
    assert unions.union(world, settings, inside)[2] == "REFUSED: %s lies in, or around, the recorder's root %s\n" % (inside, home)
    os.unlink(world.path("topLongShort", D, 4))
    gone = world.path("topLongShort", D, 4, root=world.done(D, "feed"))
    assert unions.union(world, settings, tmp_path / "fu")[2] == "REFUSED: %s is not there\n" % gone
    os.unlink(world.done(D, "LATE_%s.ok" % D))
    assert unions.union(world, settings, tmp_path / "fu")[2] == "REFUSED: %s/LATE_%s.ok is not there\n" % (home, D)
    assert not os.path.lexists(str(tmp_path / "fu")) and not os.path.lexists(str(tmp_path / "fu.part"))
