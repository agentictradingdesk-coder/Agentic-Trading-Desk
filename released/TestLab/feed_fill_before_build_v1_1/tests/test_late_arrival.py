"""late: which row moves, to when, and in which of two days it ends. Answers worked out by hand from ASK.md and rulings 1 and 3."""
import os
import re
import tempfile

import ffb_world as w
import numpy as np
import pytest
from ffb_world import A, B, MS, World, at
from hypothesis import given, settings
from hypothesis import strategies as st

P, D, N = "20261210", "20261211", "20261212"
NOT_TRADE = w.STREAMS[1:]


def example_day(base, second_lag=0.1, third="12:00:03", third_lag=40.0):
    """The planted hour of ASK.md: four trades after 12:00:01, thirty more from 12:30 on."""
    world = World(base, streams=NOT_TRADE)
    rows = [world.add("trade", A, at(D, "12:00:01")), world.add("trade", A, at(D, "12:00:02"), second_lag),
            world.add("trade", A, at(D, third), third_lag), world.add("trade", A, at(D, "12:00:04"), 39.5)]
    rows += world.many("trade", A, at(D, "12:30:00"), 30)
    return world, rows


def ran(world, *days):
    world.seal()
    out = ""
    for day in days or (D,):
        world.fill(day)
        out = world.late_ok(day)
    return out


def about(out, *words):
    """The printed lines that hold every word."""
    return [line for line in out.splitlines() if all(word in line for word in words)]


# ---------- known answers ----------
def test_known_example_1_late_trades_get_the_normal_lag(tmp_path):
    """ASK.md example 1."""
    world, rows = example_day(tmp_path)
    ran(world)
    got = world.arrivals("trade", D, 12)
    want = {r["id"]: r["recv"] for r in rows}
    want[rows[2]["id"]], want[rows[3]["id"]] = at(D, "12:00:03.1") * MS, at(D, "12:00:04.1") * MS
    assert got == want and len(got) == 34
    assert sorted(got, key=lambda t: got[t]) == [r["id"] for r in rows]
    moved = w.load_rows(world.done(D, "LATE_ROWS", "trade", "hour=12.parquet")).to_pylist()
    assert sorted((r["symbol"], r["id"], r["E"], r["recv_before_ns"], r["recv_after_ns"]) for r in moved) == sorted(
        (A, r["id"], r["E"], r["recv"], want[r["id"]]) for r in rows[2:4])
    cell = world.cell("trade", A, 12, D)
    assert [cell[k] for k in ("rows", "late", "changed", "kept", "filled", "folded", "double")] == [34, 2, 2, 0, 0, 0, 0]
    lags = [cell[w.lag_name(cell, a, b)] for a, b in (("worst", "before"), ("worst", "after"), ("median", "before"), ("median", "after"))]
    assert np.allclose(lags + [cell["normal_lag_ms"]], [40000.0, 100.0, 100.0, 100.0, 100.0], atol=1e-6)


def test_known_example_2_no_row_goes_before_the_one_in_front(tmp_path):
    """ASK.md example 2: 12:00:02.9, not 12:00:02.15."""
    world, rows = example_day(tmp_path, second_lag=0.9, third="12:00:02.05", third_lag=1.1)
    ran(world)
    got = world.arrivals("trade", D, 12)
    assert got[rows[1]["id"]] == got[rows[2]["id"]] == at(D, "12:00:02.9") * MS
    assert got[rows[3]["id"]] == at(D, "12:00:04.1") * MS


def test_known_every_stream_is_moved_by_its_own_lag(tmp_path):
    """Ruling 3 point 1: all six streams go by E, each with the lag of its own stream, coin and hour."""
    world, late = World(tmp_path), {}
    for k, stream in enumerate(w.STREAMS):
        for c, coin in enumerate((A, B)):
            lag = 0.05 * (k + 1) + 0.3 * c
            world.many(stream, coin, at(D, "08:00:00"), 25, lag)
            late[(stream, coin)] = (world.add(stream, coin, at(D, "08:10:00"), 7.0, t_ms=at(D, "08:09:58")), lag)
    ran(world)
    for (stream, coin), (row, lag) in late.items():
        tab = w.load_rows(world.result(stream, D, 8), ["symbol", "E", "recv_wall_ns"]).to_pylist()
        got = [r["recv_wall_ns"] for r in tab if (r["symbol"], r["E"]) == (coin, row["E"])]
        assert got == [row["E"] * MS + round(lag * 1000) * MS], (stream, coin)


def test_known_late_s_is_the_callers_and_the_edge_is_not_late(tmp_path):
    """A row is late when its lag is over --late-s: at exactly 1 s it stays; with 2.5 the 2 s row stays too."""
    for late_s, moved in (("1", ["two", "three"]), ("2.5", ["three"])):
        world = World(tmp_path / late_s.replace(".", "_"))
        world.many("bookTicker", A, at(D, "06:00:00"), 25)
        rows = {"one": world.add("bookTicker", A, at(D, "06:10:00"), 1.0), "two": world.add("bookTicker", A, at(D, "06:20:00"), 2.0),
                "three": world.add("bookTicker", A, at(D, "06:30:00"), 3.0)}
        world.seal().fill(D)
        world.late_ok(D, "--late-s", late_s)
        got = world.arrivals("bookTicker", D, 6)
        assert [k for k, r in rows.items() if got[r["id"]] != r["recv"]] == moved, late_s


def test_known_under_20_on_time_rows_the_lag_of_all_coins(tmp_path):
    """19 on-time and 10 filled rows of a coin: the median over all coins (ruling 1, planted case 2); with 20 its own."""
    for n, lag in ((18, 0.4), (19, 0.2)):
        world = World(tmp_path / str(n))
        world.many("trade", A, at(D, "09:00:00"), n, 0.2)
        world.many("trade", B, at(D, "09:00:00"), 60, 0.4)
        for k in range(10):
            world.lose(A, at(D, "09:20:00") + k * 1000)
        row = world.add("trade", A, at(D, "09:40:00"), 30.0)
        ran(world)
        assert world.cell("trade", A, 9, D)["filled"] == 10
        assert world.arrivals("trade", D, 9)[row["id"]] == row["E"] * MS + round(lag * 1000) * MS, "%d on-time rows" % (n + 1)


def test_known_under_20_in_the_whole_stream_the_row_is_kept(tmp_path):
    """Ruling 3 point 1: 19 on-time rows of all coins together give no lag; the late row stays and counts as kept."""
    for n, kept in ((17, 1), (18, 0)):
        world = World(tmp_path / str(n))
        world.many("depth", B, at(D, "09:00:00"), n)
        row = world.add("depth", A, at(D, "09:40:00"), 30.0)
        ran(world)
        cell = world.cell("depth", A, 9, D)
        assert (cell["late"], cell["kept"], cell["changed"]) == (1, kept, 1 - kept)
        assert (cell["normal_lag_ms"] is None) == bool(kept)
        assert (world.arrivals("depth", D, 9)[row["id"]] == row["recv"]) == bool(kept)


def test_known_a_filled_trade_does_not_hold_a_late_one_back(tmp_path):
    """Ruling 1 point 2c, planted case 1: the late trade gets 12:00:03.1 although a filled one stands at 12:00:20."""
    world, rows = example_day(tmp_path)
    lost = [world.lose(A, at(D, "12:00:20")), world.lose(A, at(D, "12:00:42"))]
    ran(world)
    got = world.arrivals("trade", D, 12)
    assert got[rows[2]["id"]] == at(D, "12:00:03.1") * MS
    assert [got[r["id"]] for r in lost] == [r["T"] * MS for r in lost]
    cell = world.cell("trade", A, 12, D)
    assert (cell["rows"], cell["filled"], cell["late"], cell["changed"]) == (36, 2, 2, 2)


def test_known_a_filled_trade_with_an_early_e_is_never_late(tmp_path):
    """Ruling 1 point 2b: the filled row keeps T as its arrival whatever its E says."""
    world, _ = example_day(tmp_path)
    lost = world.lose(A, at(D, "12:00:20"))
    lost["E"] = at(D, "12:00:10")
    ran(world)
    assert world.arrivals("trade", D, 12)[lost["id"]] == lost["T"] * MS
    cell = world.cell("trade", A, 12, D)
    assert (cell["late"], cell["kept"]) == (2, 0)
    assert abs(cell[w.lag_name(cell, "worst", "after")] - 100.0) < 1e-6


LOST = {0: ("00:00.000", "59:59.999"), 5: ("00:00.000", "20:15.000", "59:59.999"), 22: ("00:00.000", "10:00.000", "50:00.000", "59:59.999"),
        23: ("00:00.000", "10:00.000", "30:00.000", "50:00.000", "59:59.999")}


@pytest.mark.parametrize("apart", (False, True), ids=("in_the_row_group_of_the_recorder", "in_a_row_group_of_their_own"))
def test_known_filled_trades_with_an_empty_e_count_in_the_hour_of_their_t(tmp_path, apart):
    """Ruling 12 point 1: rows and filled are right in every hour, and filled adds up to what fill added. Hour 5 is also written anew."""
    world = World(tmp_path)
    world.many("trade", A, at(D, "05:10:00"), 25)
    late = world.add("trade", A, at(D, "05:20:00"), 30.0)
    lost = {hour: [world.lose(A, at(D, "%02d:%s" % (hour, clock))) for clock in clocks] for hour, clocks in LOST.items()}
    lost[5].append(world.lose(B, at(D, "05:40:00")))
    world.seal().fill(D, apart=apart)
    for hour in range(24):
        groups = w.pq.ParquetFile(world.path("trade", D, hour, root=os.path.join(world.out, "fill_" + D, "feed")))
        empty = [groups.read_row_group(k, columns=["E"])["E"].null_count for k in range(groups.metadata.num_row_groups)]
        assert empty == ([0, len(lost[hour])] if apart and hour in lost else [len(lost.get(hour, []))]), "the planting itself"
    world.late_ok(D)
    total = 0
    for hour in range(-1, 24):
        for coin, quiet in ((A, 27 if hour == 5 else 1), (B, 1)):
            cell, n = world.cell("trade", coin, hour, D), sum(r["sym"] == coin for r in lost.get(hour, []))
            assert (cell["rows"], cell["filled"]) == (quiet + n, n), (coin, hour)
            moved = int((coin, hour) == (A, 5))
            assert (cell["late"], cell["changed"], cell["kept"]) == (moved, moved, 0), (coin, hour)
            assert abs(cell[w.lag_name(cell, "worst", "after")] - 100.0) < 1e-6, (coin, hour)
            total += cell["filled"]
    _, caught = w.manifest(os.path.join(world.out, "fill_" + D, "CAUGHT_%s.tsv" % D))
    assert total == sum(int(r["ids_after_fill"]) - int(r["ids_recorder"]) for r in caught) == 15
    for hour, rows in lost.items():
        tab = w.load_rows(world.result("trade", D, hour), ["t", "T", "E", "recv_wall_ns"]).to_pylist()
        got = sorted((r["t"], r["T"], r["recv_wall_ns"]) for r in tab if r["E"] is None)
        assert got == sorted((r["id"], r["T"], r["T"] * MS) for r in rows), "hour %d: E stays empty, T is the arrival" % hour
    assert world.arrivals("trade", D, 5)[late["id"]] == at(D, "05:20:00.1") * MS


@pytest.mark.parametrize("stream, coin, hour, n, part", [
    ("trade", B, 5, 2, None), ("trade", A, 7, 3, "2026121108"), ("depth", A, 22, 4, None), ("markPrice", B, 0, 2, None)])
def test_planted_an_empty_e_that_is_not_a_filled_trade_stops_late(tmp_path, stream, coin, hour, n, part):
    """Ruling 12 point 2: exit 3, one line with stream, coin, file hour and number of rows, and no LATE_(D).ok."""
    world = World(tmp_path)
    world.many(stream, coin, at(D, "%02d:10:00" % hour), 25)
    for row in world.many(stream, coin, at(D, "%02d:40:00" % hour), n, part=part):
        row["E"] = None
    world.lose(A, at(D, "05:30:00"))
    world.seal().fill(D)
    code, out, err = world.late(D)
    assert code == 3, "exit %s\n%s\n%s" % (code, out, err)
    named = [ln for ln in about(err, stream, coin) if re.search(r"(?<!\d)0?%d(?!\d)" % hour, ln) and re.search(r"(?<!\d)%d(?!\d)" % n, ln)]
    assert named, err
    assert [p for p in w.tree(world.out) if os.path.basename(p) == "LATE_%s.ok" % D] == []


def test_known_hour_23_is_its_file_and_nothing_else(tmp_path):
    """Ruling 3 point 2: E after midnight in file 23 counts in 23; E of hour 23 in file 22 counts in 22 and takes its lag."""
    world = World(tmp_path, days=(D, N))
    world.many("depth", A, at(D, "22:10:00"), 30, 0.2)
    world.many("depth", A, at(D, "23:10:00"), 30, 0.6)
    early = world.add("depth", A, at(D, "23:00:00.020"), 5.0, file=(D, 22))
    over = world.add("depth", A, at(N, "00:00:00.030"), 4.0, file=(D, 23))
    world.seal()
    for day in (D, N):
        world.fill(day)
        world.late_ok(day)
    assert world.arrivals("depth", D, 22)[early["id"]] == early["E"] * MS + 200 * MS
    for run_day in (D, N):
        assert world.arrivals("depth", D, 23, run_day)[over["id"]] == over["E"] * MS + 600 * MS
    assert [world.cell("depth", A, h, D)["rows"] for h in (22, 23)] == [32, 32]
    assert world.cell("depth", A, -1, N)["rows"] == 32 and world.cell("depth", A, 0, N)["rows"] == 1


def test_known_a_restart_keeps_the_order_for_readers(tmp_path):
    """arrival_seq begins again: the second of two rows at one new arrival is set 1 ns later (ruling 3 point 5)."""
    world = World(tmp_path)
    world.many("bookTicker", A, at(D, "07:00:00"), 25)
    one = world.add("bookTicker", A, at(D, "07:10:00"), 20.0, seq=9_000_000_000_000)
    two = world.add("bookTicker", A, at(D, "07:09:59.500"), 21.0, seq=5)
    three = world.add("bookTicker", A, at(D, "07:09:59.700"), 21.5, seq=6)
    ran(world)
    got = world.arrivals("bookTicker", D, 7)
    first = one["E"] * MS + 100 * MS
    assert [got[r["id"]] for r in (one, two, three)] == [first, first + 1, first + 1]


def test_known_rows_of_the_hour_before_hold_the_next_hour_back(tmp_path):
    """The running maximum goes on over the file hours: a kept on-time row of hour 10 stands in front of one of hour 11."""
    world = World(tmp_path)
    for hour in ("10", "11"):
        world.many("depth", A, at(D, hour + ":20:00"), 25)
    front = world.add("depth", A, at(D, "10:59:59.900"), 0.95)
    row = world.add("depth", A, at(D, "11:00:00.100"), 5.0)
    ran(world)
    assert world.arrivals("depth", D, 11)[row["id"]] == front["recv"]


# ---------- around midnight, and the fill of the day before ----------
def test_planted_trade_of_2359_is_in_exactly_one_day(tmp_path):
    """Ruling 1, planted case 5, and its point 3f: received after midnight behind an on-time row of 00:00."""
    world = World(tmp_path, days=(D, N))
    for day, hour in ((D, "23"), (N, "00")):
        world.many("trade", A, at(day, hour + ":10:00"), 25)
    ahead = world.add("trade", A, at(N, "00:00:01"))
    row = world.add("trade", A, at(D, "23:59:50"), 20.0)
    ran(world, D, N)
    here, there = world.received_in(D, D), world.received_in(N, N)
    assert (here.count(row["id"]), there.count(row["id"])) == (1, 0)
    assert (here.count(ahead["id"]), there.count(ahead["id"])) == (0, 1)
    assert world.arrivals("trade", D, 23, D) == world.arrivals("trade", D, 23, N)


def lost_and_late(base, n=1):
    """n trades of 23:59:59.9x the fill of D added that also sit in a late part; E plus the lag is after midnight."""
    world = World(base, days=(D, N))
    world.many("trade", A, at(D, "23:10:00"), 25, 0.3)
    rows = []
    for k in range(n):
        rows.append(world.add("trade", A, at(D, "23:59:59.900") + k, 90.0, part="2026121200"))
        world.lose(A, rows[-1]["T"], ident=rows[-1]["id"])
    return world, rows


def test_planted_filled_trade_also_in_a_late_part_is_in_its_day_only(tmp_path):
    """Ruling 3, planted case 1: late for both days in one out-root."""
    world, (row,) = lost_and_late(tmp_path)
    ran(world, D, N)
    assert world.received_in(D, D).count(row["id"]) == 1
    assert world.received_in(N, N).count(row["id"]) == 0
    for hour, day in ((23, D), (-1, N)):
        cell = world.cell("trade", A, hour, day)
        assert (cell["double"], cell["folded"], cell["filled"]) == (1, 0, 1)


def test_planted_without_the_fill_of_the_day_before_the_number_is_printed(tmp_path):
    """Ruling 3 point 3b, planted case 2: exit 0 and the number of trades of that hour that now arrive after midnight."""
    for n in (1, 3):
        world, rows = lost_and_late(tmp_path / str(n), n)
        world.seal().fill(N)
        out = world.late_ok(N)
        lines = [ln for ln in out.splitlines() if "trade" in ln.lower()]
        assert any(re.search(r"(?<![\w.:])%d(?![\w.:]*\w)" % n, ln) for ln in lines), out
        assert {r["id"] for r in rows} <= set(world.received_in(N, N))


def test_planted_second_copy_of_a_trade_is_gone_with_the_fill(tmp_path):
    """Ruling 3, planted case 3: the recorder wrote a trade twice, the second copy received after midnight."""
    world = World(tmp_path, days=(D, N))
    world.many("trade", A, at(D, "23:10:00"), 25)
    first = world.add("trade", A, at(D, "23:59:59.800"))
    world.add("trade", A, at(D, "23:59:59.800"), 0.5, ident=first["id"])
    ran(world, D, N)
    assert world.received_in(D, D).count(first["id"]) == 1
    assert world.received_in(N, N).count(first["id"]) == 0


def test_planted_late_part_sealed_after_the_run_of_the_day_before_is_printed(tmp_path):
    """Ruling 3 point 3d, planted case 4: late for N names stream and coin, and only that cell."""
    world = World(tmp_path, days=(D, N))
    out = ran(world, D, N)
    assert about(out, A) == [] and about(out, B) == []
    again = World(tmp_path / "again", days=(D, N))
    again.seal().fill(D).late_ok(D)
    again.add("depth5", B, at(D, "23:50:00"), 900.0, part="2026121200")
    again.seal().fill(N)
    out = again.late_ok(N)
    lines = about(out, "depth5", B)
    assert len(lines) >= 1 and any(re.search(r"\b0\b", ln) and re.search(r"\b1\b", ln) for ln in lines), out
    assert about(out, A) == []


def test_planted_kept_row_of_hour_22_after_midnight_is_printed(tmp_path):
    """Ruling 3 point 4, file hour 22 of D: one kept row after midnight gives the line, one just before gives none."""
    for e, lag, part, count in (("22:50:00", 4201.0, "2026121200", 1), ("22:50:00", 4199.9, "2026121123", 0)):
        world = World(tmp_path / str(count))
        world.add("markPrice", A, at(D, e), lag, part=part)
        out = ran(world)
        assert world.cell("markPrice", A, 22, D)["kept"] == 1
        assert len(about(out, "markPrice", A)) == count, out


# ---------- rules that always hold, and the recount ----------
LAGS = st.one_of(st.integers(50, 900), st.integers(1001, 50_000))
ROWS = st.lists(st.tuples(st.sampled_from([A, A, B]), st.sampled_from([0, 11, 12, 22, 23]), st.integers(0, 3_599_999), LAGS),
                min_size=1, max_size=120)


def random_world(base, stream, rows, lost):
    """Rows received more than 60 s after their hour go to a late part, as the recorder seals them."""
    world = World(base, coins=(A, B))
    for coin, hour, ms, lag in rows:
        if ms + lag > 3_660_000:
            world.add(stream, coin, at(D, "%02d:00:00" % hour) + ms, lag / 1000, part=True)
        else:
            world.add(stream, coin, at(D, "%02d:00:00" % hour) + ms, lag / 1000)
    for coin, hour, ms, _ in lost:
        world.lose(coin, at(D, "%02d:00:00" % hour) + ms)
    return world


@settings(max_examples=6, deadline=None)
@given(stream=st.sampled_from(w.STREAMS), rows=ROWS, lost=ROWS)
def test_property_order_stays_and_nothing_comes_later(stream, rows, lost):
    """Any day: the same ids, no row later than it was, the recorder's order kept by (arrival, arrival_seq), filled rows still."""
    with tempfile.TemporaryDirectory() as base:
        world = random_world(os.path.join(base, "w"), stream, rows, lost)
        ran(world)
        column = w.ID_OF[stream]
        for coin in (A, B):
            before, after = [], []
            for hour in range(24):
                parts = [world.path(stream, D, hour, p) for s, _, h, p in world.parts if (s, h) == (stream, hour)]
                main = world.path(stream, D, hour)
                if stream == "trade":
                    main = world.path(stream, D, hour, root=os.path.join(world.out, "fill_" + D, "feed"))
                names = list(dict.fromkeys(["symbol", column, "recv_wall_ns", "arrival_seq"] + (["T"] if stream == "trade" else [])))
                for path, box in [(p, before) for p in [main] + parts] + [(world.result(stream, D, hour), after)]:
                    box += [r for r in w.load_rows(path, names).to_pylist() if r["symbol"] == coin]
            assert sorted(r[column] for r in before) == sorted(r[column] for r in after)
            old = {(r[column], r["arrival_seq"]): r["recv_wall_ns"] for r in before}
            own = [r for r in after if stream != "trade" or old[(r[column], r["arrival_seq"])] != r["T"] * MS]
            assert all(r["recv_wall_ns"] <= old[(r[column], r["arrival_seq"])] for r in after)
            assert len(after) - len(own) == (sum(c == coin for c, *_ in lost) if stream == "trade" else 0)
            assert all(r["recv_wall_ns"] == r["T"] * MS for r in after if r not in own)
            by_old = sorted(own, key=lambda r: (old[(r[column], r["arrival_seq"])], r["arrival_seq"]))
            by_new = sorted(own, key=lambda r: (r["recv_wall_ns"], r["arrival_seq"]))
            assert [r["arrival_seq"] for r in by_old] == [r["arrival_seq"] for r in by_new]


def test_recount_of_two_random_days_by_other_code(tmp_path):
    """Every file, LATE_ROWS and LATE_(D).parquet of two days in one out-root against the recount in ffb_world (seed fixed)."""
    rng = np.random.default_rng(20261213)
    world = World(tmp_path, days=(D, N))
    for stream in w.STREAMS:
        for day, hour in world.hours:
            for coin, n in ((A, 30), (B, int(rng.integers(0, 25)))):
                for ms in rng.integers(0, 3_600_000, n).tolist():
                    lag = float(rng.choice([0.08, 0.1, 0.15, 0.9, 1.0, 3.0, 45.0, 700.0], p=[.2, .3, .2, .05, .05, .1, .08, .02]))
                    over = ms + lag * 1000 > 3_660_000
                    world.add(stream, coin, at(day, "%02d:00:00" % hour) + ms, lag, part=over or None)
    for day in (D, N):
        for hour in range(24):
            world.lose(A, at(day, "%02d:15:00" % hour) + int(rng.integers(0, 60_000)))
    ran(world, D, N)
    assert w.check_day(world.feed, world.out, D) > 100
    assert w.check_day(world.feed, world.out, N) > 100


# ---------- the cut-off ----------
def test_cutoff_a_day_before_20261210_is_refused(tmp_path):
    """The days allowed are 20261210 to today (ASK.md, Data it reads): 20261209 is refused, 20261210 runs."""
    world = World(tmp_path, days=("20261209", "20261210"))
    world.seal().fill("20261209").fill("20261210")
    before = w.tree(tmp_path)
    code, _, err = world.late("20261209")
    assert code == 2 and "REFUSED" in err and w.tree(tmp_path) == before
    world.late_ok("20261210")


def test_cutoff_an_hour_that_is_not_sealed_is_refused(tmp_path):
    """Sealed hours only: without the mark of hour 23 of D, or of the day before, nothing is written."""
    for day in (D, P):
        world = World(tmp_path / day, quiet=False).seal().fill(D)
        name = "SEALED_%s23.ok" % day
        os.unlink(os.path.join(world.feed, "sealed", "day=" + day, name))
        before = w.tree(tmp_path)
        code, _, err = world.late(D)
        assert code == 2 and "REFUSED" in err and w.tree(tmp_path) == before
