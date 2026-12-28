"""T3 after ruling 12: the empty E of a filled trade, inside this process (worker processes hide lines and planted faults)."""
import os

import ffb_late as late
import ffb_store as store
import ffb_world as w
import pyarrow.parquet as pq
import pytest
import test_extra_t3_direct as direct
import test_late_arrival as arrivals
from ffb_world import MS, A, B, World, at

P, D = "20261210", "20261211"
HOUR = 3_600_000


@pytest.fixture
def in_one_process(monkeypatch):
    def no_process(*_, **__):
        raise PermissionError(1, "Operation not permitted")
    monkeypatch.setattr(late, "ProcessPoolExecutor", no_process)
    monkeypatch.setattr(w, "run", direct.run_main)


@pytest.mark.parametrize("apart", (False, True))
def test_x_filled_trades_count_by_their_t_again(tmp_path, in_one_process, apart):
    arrivals.test_known_filled_trades_with_an_empty_e_count_in_the_hour_of_their_t(tmp_path, apart)


def stopped(world):
    """The words on stderr of a late that ends with 3 and leaves no finished folder."""
    world.seal().fill(D)
    code, _, err = world.late(D)
    assert code == 3 and not os.path.exists(world.done(D)), err
    return err


def test_x_empty_e_word_for_word(tmp_path, in_one_process):
    """Three rows of hour 7, one of them in a late part; the other rows of the coin are not counted."""
    world = World(tmp_path)
    for row in [*world.many("trade", A, at(D, "07:40:00"), 2), world.add("trade", A, at(D, "07:50:00"), part=D + "08")]:
        row["E"] = None
    world.lose(A, at(D, "07:45:00"))
    assert stopped(world) == "FAILED: trade AAAUSDT file hour 7: rows with an empty E that are not filled trades: 3\n"


def test_x_empty_e_in_a_doubled_row_is_counted_too(tmp_path, in_one_process):
    world = World(tmp_path)
    row = world.add("depth", B, at(D, "05:40:00"))
    row["E"] = None
    world.parts[("depth", D, 5, D + "06")] = [row]
    assert stopped(world) == "FAILED: depth BBBUSDT file hour 5: rows with an empty E that are not filled trades: 2\n"


def test_x_empty_e_in_hour_23_of_the_day_before(tmp_path, in_one_process):
    world = World(tmp_path)
    world.add("forceOrder", B, at(P, "23:40:00"))["E"] = None
    assert stopped(world) == "FAILED: forceOrder BBBUSDT file hour 23 of the day before: rows with an empty E that are not filled trades: 1\n"


def planted(day_ms):
    """A row of the recorder at 05:00, a filled trade of 07:00, and a row of 09:00 with an empty E that is not filled."""
    five, seven, nine = (day_ms + h * HOUR for h in (5, 7, 9))
    return [{"sym": A, "id": 1, "E": five, "T": five, "recv": (five + 100) * MS, "seq": 1},
            {"sym": A, "id": 2, "E": None, "T": seven, "recv": seven * MS, "seq": 2},
            {"sym": A, "id": 3, "E": None, "T": nine, "recv": (nine + 5) * MS, "seq": 3}]


def test_x_rows_of_marks_the_filled_and_the_clockless():
    day_ms = at(D, "00:00:00")
    for stream, filled, cells, no_clock in (("trade", [False, True, False], [5, 7, 0], [False, False, True]),
                                            ("depth", [False, False, False], [5, 0, 0], [False, True, True])):
        tab = w.table_of(stream, planted(day_ms))
        x = late.rows_of(tab, stream, 5, day_ms)
        assert (x["filled"].tolist(), x["cell"].tolist(), x["no_clock"].tolist()) == (filled, cells, no_clock), stream
        assert int(x["lag"][0]) == 100 * MS and x["seq"].tolist() == [1, 2, 3]
        assert late.rows_of(tab, stream, -1, day_ms)["cell"].tolist() == [-1] * 3
    assert store.empty(w.table_of("trade", planted(day_ms)), "E").tolist() == [False, True, True]


def test_x_layout_leaves_a_row_group_of_empty_e_out(tmp_path):
    """The group of filled trades in front, between and behind: its arrivals count in the span, its E does not."""
    def rows(sym, e, recv):
        return {"sym": sym, "id": recv, "E": e, "T": recv, "recv": recv, "seq": recv}
    full = [[rows(A, 100, 1000), rows(B, 200, 2000)], [rows(A, 50, 1500), rows(B, 150, 1600)]]
    gone = [rows(A, None, 500), rows(B, None, 9000)]
    for place in range(3):
        groups, path = [*full[:place], gone, *full[place:]], str(tmp_path / ("at%d.parquet" % place))
        with pq.ParquetWriter(path, w.SCHEMA["trade"]) as out:
            for group in groups:
                out.write_table(w.table_of("trade", group))
        got = store.layout_of(path)
        assert got.groups is None and got.rows == 6
        assert got.spans == {(c, n): v for c in (A, B) for n, v in (("E", (50, 200)), ("recv_wall_ns", (500, 9000)))}, place


def test_x_layout_of_a_coin_with_empty_e_only(tmp_path):
    path = str(tmp_path / "x.parquet")
    pq.write_table(w.table_of("trade", planted(0)[1:]), path)
    got = store.layout_of(path)
    assert got.groups == {A: [0]} and list(got.spans) == [(A, "recv_wall_ns")]
    assert not got.reaches(A, "E", *store.ANY)
    pq.write_table(w.table_of("trade", planted(0)[1:]), path, write_statistics=False)
    assert store.layout_of(path).spans[(A, "E")] == store.ANY


def test_x_sharing_takes_the_neighbours_that_reach_in():
    """Cell 5 is [05:00, 06:00); hour 23 of either day is nobody's neighbour; cell 0 has no floor and cell 22 no ceiling."""
    day_ms = 7_000

    def source(hour, low, high):
        return store.Source("depth", hour, store.Layout("none", 1, None, {(A, "E"): (low + day_ms, high + day_ms)}), [])

    def hours(cell, *others):
        own = store.Source("depth", cell, store.Layout("none", 1, None, {}), [])
        return [s.hour for s in late.sharing([own, *others], cell, day_ms, A)]
    assert hours(5, source(4, 0, 5 * HOUR), source(6, 6 * HOUR - 1, 7 * HOUR)) == [5, 4, 6]
    assert hours(5, source(4, 0, 5 * HOUR - 1), source(6, 6 * HOUR, 7 * HOUR)) == [5]
    assert hours(5, source(-1, 0, 24 * HOUR), source(23, 0, 24 * HOUR)) == [5]
    assert hours(0, source(1, -HOUR, -1)) == [0, 1] and hours(1, source(2, -HOUR, -1)) == [1]
    assert hours(22, source(3, 30 * HOUR, 31 * HOUR)) == [22, 3] and hours(21, source(3, 30 * HOUR, 31 * HOUR)) == [21]
    for cell in (-1, 23):
        assert hours(cell, source(5, -HOUR, 30 * HOUR)) == [cell]
