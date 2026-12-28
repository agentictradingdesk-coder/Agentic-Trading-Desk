"""T3: the small functions one by one, with answers worked out by hand from ARCHITECTURE.md 6.2, 6.5 and 10 and rulings 1 to 3."""
import ctypes
import os
import sys
from types import SimpleNamespace
from typing import Any

import feed_fill_before_build_v1_1 as entry
import ffb_arrival as arrival
import ffb_late as late
import ffb_store as store
import ffb_union as union
import ffb_world as w
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from ffb_world import A, B, MS

D = "20261211"
HOUR = 3_600_000


def ints(*values):
    return np.array(values, dtype=np.int64)


def row(sym, ident, e_ms, recv, seq):
    return {"sym": sym, "id": ident, "E": e_ms, "T": e_ms, "recv": recv, "seq": seq}


def text_of(path):
    with open(path) as f:
        return f.read()


def put(path, text):
    os.makedirs(os.path.dirname(str(path)), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    return str(path)


# ---------- the arithmetic ----------
def test_x_cells_and_filled_rows():
    e = ints(-5, 0, HOUR - 1, HOUR, 22 * HOUR, 23 * HOUR, 24 * HOUR) + 7_000
    assert arrival.cells_of(e, 5, 7_000).tolist() == [0, 0, 0, 1, 22, 22, 22]
    for hour in (-1, 23):
        got = arrival.cells_of(e, hour, 7_000)
        assert got.tolist() == [hour] * 7 and got.dtype == np.int64
    assert arrival.filled_rows(ints(5 * MS, 5 * MS + 1), ints(5, 5)).tolist() == [True, False]


def test_x_medians():
    assert arrival.middle(ints(9, 1, 5)) == (5, 5) and arrival.middle(ints(9, 1, 5, 7)) == (5, 7)
    assert arrival.median_ns(ints(4, 1)) == 2 and arrival.median_ns(ints(8, 1, 3)) == 3
    assert arrival.worst_and_median_ms(ints()) == (None, None)
    assert arrival.worst_and_median_ms(ints(MS, 6 * MS, 2 * MS, 3 * MS)) == (6.0, 2.5)
    assert arrival.worst_and_median_ms(ints(3 * MS)) == (3.0, 3.0)


def test_x_normal_lags_need_20():
    """Ruling 3 point 1: 20 rows are enough, 19 are not; the pool holds the rows of every coin of the cell."""
    full, short = ints(*[7] * 20), ints(*[100] * 19)
    assert arrival.normal_lags({A: full}) == {A: 7}
    assert arrival.normal_lags({A: short}) == {A: None}
    assert arrival.normal_lags({A: full, B: short}) == {A: 7, B: 7}
    assert arrival.normal_lags({A: ints(*[7] * 20), B: ints(*[100] * 19), "C": ints(*[100] * 5)}) == {A: 7, B: 100, "C": 100}
    assert arrival.normal_lags({A: ints(*[7] * 10), B: ints(*[9] * 10)}) == {A: 8, B: 8}


def test_x_wanted_arrival():
    e = ints(1, 1, 1, 1)
    recv = ints(50 * MS, 50 * MS, 50 * MS, 50 * MS)
    wanted, go = arrival.wanted_arrival(e, recv, np.array([True, False, True, True]), ints(3, 3, arrival.NO_LAG, 90 * MS))
    assert wanted.tolist() == [MS + 3, 50 * MS, 50 * MS, 50 * MS] and go.tolist() == [True, False, False, True]


def test_x_recorder_order():
    assert arrival.recorder_order(ints(3, 1, 2), ints(1, 2, 3)).tolist() == [1, 2, 0]
    assert arrival.recorder_order(ints(2, 2, 1), ints(8, 5, 9)).tolist() == [2, 1, 0]
    assert arrival.recorder_order(ints(2, 2, 1), ints(5, 8, 9)).tolist() == [2, 0, 1]
    assert arrival.recorder_order(ints(1, 2, 2, 2), ints(9, 5, 7, 6)).tolist() == [0, 1, 3, 2]


def test_x_settle():
    """The largest wanted so far; 1 ns more where arrival_seq goes back at a tie, and only there."""
    assert arrival.settle(ints(10, 12, 11, 12, 50), ints(10, 20, 30, 40, 50), ints(1, 5, 3, 4, 2)).tolist() == [10, 12, 13, 13, 50]
    assert arrival.settle(ints(10, 10, 10, 11), ints(10, 11, 12, 13), ints(9, 5, 3, 4)).tolist() == [10, 11, 12, 12]
    assert arrival.settle(ints(12, 10, 11), ints(30, 10, 20), ints(3, 1, 2)).tolist() == [12, 10, 11]
    assert arrival.settle(ints(10, 10, 30, 30), ints(10, 20, 30, 40), ints(2, 1, 5, 4)).tolist() == [10, 11, 30, 31]
    assert arrival.settle(ints(10, 10), ints(10, 20), ints(4, 4)).tolist() == [10, 10]


def test_x_order_holds():
    recv, seq = ints(10, 20, 30), ints(1, 2, 3)
    for new, want in (((10, 20, 30), True), ((10, 10, 10), True), ((10, 21, 30), False), ((10, 9, 30), False), ((9, 10, 10), True)):
        assert arrival.order_holds(ints(*new), recv, seq) is want, new
    assert arrival.order_holds(ints(10, 10, 30), recv, ints(2, 1, 3)) is False
    assert arrival.order_holds(ints(10, 11, 30), recv, ints(2, 1, 3)) is True
    assert arrival.order_holds(ints(10, 10, 30), recv, ints(2, 2, 3)) is True


# ---------- paths, marks, manifests ----------
def test_x_low_priority(monkeypatch):
    """Ruling metrics_complete_check_9: one QoS call per worker; any answer but 0 ends the run with its value."""
    calls, answers = [], [0, 1]

    def library(name):
        return SimpleNamespace(pthread_set_qos_class_self_np=lambda *args: calls.append((name, args)) or answers.pop(0))

    monkeypatch.setattr(ctypes, "CDLL", library)
    store.low_priority()
    with pytest.raises(store.Failed) as why:
        store.low_priority()
    assert str(why.value) == "the priority call gave 1, not 0"
    assert calls == [("/usr/lib/libSystem.B.dylib", (0x15, -4))] * 2


def test_x_days_and_names(tmp_path):
    assert store.day_ms("20261211") == 1_796_947_200_000 and store.shift("20261231", 1) == "20270101"
    assert store.shift("20261201", -1) == "20261130"
    assert store.hour_name("trade", 5) == "trade/hour=05.parquet" and store.day_folder("/f", D) == "/f/sealed/day=" + D
    assert store.sha16(put(tmp_path / "x", "abc")) == "ba7816bf8f01cfea"


def test_x_need_files_below_and_link(tmp_path):
    for name in ("b/2", "b/1", "a"):
        put(tmp_path / "r" / name, name)
    root = str(tmp_path / "r")
    assert store.files_below(root) == ["a", "b/1", "b/2"] and store.need(root) == root
    os.symlink(root, str(tmp_path / "way"))
    for _ in range(2):
        store.link(str(tmp_path / "way" / "a"), str(tmp_path / "new" / "deep" / ("l%d" % _)))
    assert os.readlink(str(tmp_path / "new" / "deep" / "l1")) == os.path.realpath(root + "/a")
    os.symlink(root + "/nowhere", root + "/z")
    with pytest.raises(store.Refused) as why:
        store.files_below(root)
    assert str(why.value) == root + "/z is not there"


def test_x_check_root(tmp_path):
    base = str(tmp_path)
    feed = base + "/feed"
    store.check_root(base + "/out")
    store.check_root(base + "/out", feed)
    store.check_root(base + "/feed_two", feed)
    for path in (feed, feed + "/in", base):
        with pytest.raises(store.Refused) as why:
            store.check_root(path, feed)
        assert str(why.value) == "%s lies in, or around, the recorder's root %s" % (path, feed)
    for name in ("feed_union_y26", "lab_days"):
        with pytest.raises(store.Refused) as why:
            store.check_root("%s/%s/x" % (base, name))
        assert str(why.value) == "%s/%s/x lies in a live folder" % (base, name)


def test_x_marks_and_manifest(tmp_path):
    mark = put(tmp_path / "m", "aa  one file\n\nbb  two\n")
    assert store.read_marks(mark) == {"one file": "aa", "two": "bb"}
    put(tmp_path / "x", "abc")
    assert store.check_mark(str(tmp_path), "x", "ba7816bf8f01cfea") == str(tmp_path / "x")
    with pytest.raises(store.Refused) as why:
        store.check_mark(str(tmp_path), "x", "00")
    assert str(why.value) == "%s has sha16 ba7816bf8f01cfea, its mark says 00" % (tmp_path / "x")
    path = put(tmp_path / "sealed" / ("day=" + D) / "MANIFEST.tsv", "a\tb\n1\t\n\n3\t4\n")
    head, lines = store.read_manifest(str(tmp_path), D)
    assert head == ["a", "b"] and lines == [{"a": "1", "b": ""}, {"a": "3", "b": "4"}]
    store.write_manifest(path, head, lines)
    assert text_of(path) == "a\tb\n1\t\n3\t4\n"


# ---------- one parquet file ----------
DEPTH = [row(A, 1, 100, 1000, 1), row(A, 2, 300, 3000, 2), row(A, 3, 50, 500, 3), row(B, 4, 200, 2000, 4)]


def test_x_layout_with_one_coin_per_group(tmp_path):
    """A coin in two row groups, an empty group, and list columns in front of the arrival."""
    tab, path = w.table_of("depth", DEPTH), str(tmp_path / "x.parquet")
    with pq.ParquetWriter(path, tab.schema) as out:
        for piece in (tab.slice(0, 2), tab.slice(2, 1), tab.slice(0, 0), tab.slice(3, 1)):
            out.write_table(piece)
    got, meta = store.layout_of(path), pq.ParquetFile(path).metadata
    full = [k for k in range(meta.num_row_groups) if meta.row_group(k).num_rows]
    assert (got.path, got.rows, got.groups) == (path, 4, {A: full[:2], B: full[2:]})
    assert got.spans == {(A, "E"): (50, 300), (A, "recv_wall_ns"): (500, 3000), (B, "E"): (200, 200), (B, "recv_wall_ns"): (2000, 2000)}
    for low, high, want in ((0, 49, False), (0, 50, True), (300, 400, True), (301, 400, False), (60, 70, True)):
        assert got.reaches(A, "E", low, high) is want, (low, high)
    assert got.reaches("C", "E", 0, 400) is False
    reader = store.Reader()
    assert reader.coin(got, A)["u"].to_pylist() == [1, 2, 3] and reader.coin(got, "C", ["u"]).num_rows == 0
    assert reader.coin(got, B, ["u", "E"]).column_names == ["u", "E"]


def test_x_layout_with_coins_in_one_group(tmp_path):
    """The fill's files: every coin gets the span of the group; without statistics the span is everything."""
    tab = w.table_of("trade", [DEPTH[0], DEPTH[3], DEPTH[2]])
    for name, stats, e, recv in (("s", True, (50, 200), (500, 2000)), ("n", False, store.ANY, store.ANY)):
        path = str(tmp_path / name)
        pq.write_table(tab, path, write_statistics=stats)
        got = store.layout_of(path)
        assert got.groups is None and got.rows == 3
        assert got.spans == {(c, n): v for c in (A, B) for n, v in (("E", e), ("recv_wall_ns", recv))}
        reader = store.Reader()
        assert reader.coin(got, A, ["symbol", "t"])["t"].to_pylist() == [1, 3]
        assert reader.coin(got, A, ["symbol", "E"])["E"].to_pylist() == [100, 50]
        assert reader.coin(got, B)["t"].to_pylist() == [4]
        none = reader.coin(got, "C", ["symbol", "t"])
        assert none.num_rows == 0 and none.column_names == ["symbol", "t"]


def test_x_folded(tmp_path):
    """Ruling 1 point 3b: each row once, also between two late parts; the doubled rows are given back."""
    paths = []
    for name, rows in (("m", DEPTH[:1]), ("p", [DEPTH[0], DEPTH[1]]), ("q", [DEPTH[1], DEPTH[2], DEPTH[2]])):
        paths.append(str(tmp_path / name))
        w.write_sealed(w.table_of("depth", rows), paths[-1])
    main, *parts = [store.layout_of(p) for p in paths]
    source = store.Source("depth", 4, main, parts)
    assert source.files() == [main, *parts] and source.symbols() == {A}
    assert source.reaches(A, "E", 40, 60) is True and source.reaches(A, "E", 400, 600) is False
    tab, n, doubles = store.Reader().folded(source, A, ["symbol", "u", "recv_wall_ns", "arrival_seq"])
    assert tab["u"].to_pylist() == [1, 2, 3] and n == 1 and [d["u"].to_pylist() for d in doubles] == [[1], [2, 3]]


def test_x_numbers_and_columns():
    tab = pa.table({"x": pa.array([5, None], pa.int64())})
    got = store.numbers(tab, "x")
    got[0] = 6
    assert got.tolist() == [6, -1] and tab["x"].to_pylist() == [5, None]
    light = ["symbol", "E", "recv_wall_ns", "arrival_seq"]
    assert store.light_columns("trade", False) == [*light, "T"] and store.light_columns("trade", True) == [*light, "T", "t"]
    assert store.light_columns("depth", False) == light and store.light_columns("depth", True) == [*light, "u"]
    assert store.light_columns("markPrice", True) == light


def test_x_hour_writer_has_the_sealers_settings(tmp_path, monkeypatch):
    """ARCHITECTURE.md 6.2, Writing: zstd level 3, no dictionary, statistics on."""
    seen: list[Any] = []
    monkeypatch.setattr(pq, "ParquetWriter", lambda *args, **more: seen.append((args, more)))
    path, schema = str(tmp_path / "a" / "x"), pa.schema([("x", pa.int64())])
    store.hour_writer(path, schema)
    store.hour_writer(path, schema)
    assert os.path.isdir(str(tmp_path / "a"))
    assert seen == [((path, schema), {"compression": "zstd", "compression_level": 3, "use_dictionary": False,
                                      "write_statistics": True})] * 2


# ---------- the workers of late ----------
def test_x_first_day(tmp_path, monkeypatch):
    assert late.first_day() == "20261210"
    path = put(tmp_path / "answers.toml", "real_days = 'any'\n")
    monkeypatch.setattr(late, "CONTRACT", path)
    for text in ("real_days = 'any'\n", "x = 1\n"):
        put(path, text)
        with pytest.raises(store.Refused) as why:
            late.first_day()
        assert str(why.value) == path + " names no first day in real_days"


def test_x_prove_names_the_hour(tmp_path):
    path = str(tmp_path / "x.parquet")
    w.write_sealed(w.table_of("depth", DEPTH), path)
    source = store.Source("depth", 14, store.layout_of(path), [])
    good = {s: late.digest(store.Reader().coin(source.main, s), "depth") for s in (A, B)}
    assert late.prove(path, source, good) == source.main
    with pytest.raises(store.Failed) as why:
        late.prove(path, source, dict(good, **{B: "x"}))
    assert str(why.value) == "depth BBBUSDT file hour 14: the rows on the disk are not the rows worked out, " + path


def test_x_digest_sees_every_key():
    base = late.digest(w.table_of("depth", DEPTH), "depth")
    for name in ("id", "E", "recv", "seq"):
        rows = [dict(DEPTH[0], **{name: 77}), *DEPTH[1:]]
        assert late.digest(w.table_of("depth", rows), "depth") != base, name
    assert late.digest(w.table_of("depth", DEPTH[::-1]), "depth") != base


def test_x_timed(monkeypatch):
    walls, cpus = [10.0, 13.0], [1.0, 1.5]
    monkeypatch.setattr(late, "time", SimpleNamespace(monotonic=lambda: walls.pop(0), thread_time=lambda: cpus.pop(0)))
    assert late.timed(lambda job: job * 2, 4) == (8, 3.0, 0.5)


class Pool:
    """A pool that works at once and notes what it was asked."""
    made: list[Any] = []

    def __init__(self, *args, **more):
        self.jobs, self.ended = [], []
        Pool.made.append((self, args, more))

    def submit(self, task, *args):
        self.jobs.append((task, args))
        return SimpleNamespace(result=lambda: None if task is store.low_priority else (args[1], 2.0, 0.75))

    def shutdown(self, **more):
        self.ended.append(more)


def test_x_crew(monkeypatch, capsys):
    """ARCHITECTURE.md 6.4: 4 processes, the priority call first, the heaviest task first; rule R6: the seconds are printed."""
    monkeypatch.setattr(Pool, "made", [])
    monkeypatch.setattr(late, "ProcessPoolExecutor", Pool)
    clock = [100.0, 107.0]
    with late.Crew() as crew:
        monkeypatch.setattr(late, "time", SimpleNamespace(monotonic=lambda: clock.pop(0)))
        assert crew.run(late.measure, {"a": 1, "b": 2, "c": 3}, {"a": 5, "b": 9, "c": 7}) == {"a": 1, "b": 2, "c": 3}
    ((pool, args, more),) = Pool.made
    assert args == (4,) and list(more) == ["mp_context"] and more["mp_context"].get_start_method() == "spawn"
    assert pool.jobs == [(store.low_priority, ())] + [(late.timed, (late.measure, n)) for n in (2, 3, 1)]
    assert pool.ended == [{"cancel_futures": True}]
    assert capsys.readouterr().out == "measure: 3 tasks, 7 s; in the workers 6 s, CPU 2 s\n"


# ---------- the entry ----------
def test_x_entry_hands_over(monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(entry, "run_late", lambda *args: calls.append(args))
    monkeypatch.setattr(entry, "run_union", lambda *args: calls.append(args))
    assert entry.main(["late", D, "--out-root", "o", "--feed", "f"]) == 0
    assert entry.main(["late", D, "--out-root", "o", "--feed", "f", "--late-s", "2.5"]) == 0
    assert entry.main(["union", D, "--out-root", "o", "--union-root", "u", "--settings", "s"]) == 0
    assert calls == [(D, "o", "f", 1.0), (D, "o", "f", 2.5), (D, "o", "u", "s")]

    def fails(*_):
        raise store.Failed("a proof")

    monkeypatch.setattr(entry, "run_late", fails)
    capsys.readouterr()
    assert entry.main(["late", D, "--out-root", "o", "--feed", "f"]) == 3
    assert capsys.readouterr().err == "FAILED: a proof\n"


LATE = ["late", D, "--out-root", "o", "--feed", "f"]
UNION = ["union", D, "--out-root", "o", "--union-root", "u", "--settings", "s"]


@pytest.mark.parametrize("argv,said", [
    ([], "the following arguments are required: command"),
    (["late", D, "--feed", "f"], "the following arguments are required: --out-root"),
    (["late", D, "--out-root", "o"], "the following arguments are required: --feed"),
    (["union", D, "--union-root", "u", "--settings", "s"], "the following arguments are required: --out-root"),
    (["union", D, "--out-root", "o", "--settings", "s"], "the following arguments are required: --union-root"),
    (["union", D, "--out-root", "o", "--union-root", "u"], "the following arguments are required: --settings"),
    ([*LATE, "--late", "2"], "unrecognized arguments: --late 2"),
    ([*UNION, "--sett", "2"], "unrecognized arguments: --sett 2"),
    (["late", "2026121", *LATE[2:]], "argument day: D must be YYYYMMDD, got '2026121'"),
    (["late", "2026121x", *LATE[2:]], "argument day: D must be YYYYMMDD, got '2026121x'"),
    (["late", "20261341", *LATE[2:]], "argument day: invalid a_day value: '20261341'"),
])
def test_x_bad_arguments(argv, said, capsys):
    with pytest.raises(SystemExit) as end:
        entry.main(argv)
    assert end.value.code == 2 and capsys.readouterr().err.endswith("error: %s\n" % said)


def test_x_help_says_what_it_does(monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "300")
    with pytest.raises(SystemExit) as end:
        entry.main(["--help"])
    assert end.value.code == 0
    assert "feed_fill_before_build 1.1: late and union, and fill and check passed on to edition 1.0." in capsys.readouterr().out


def test_x_fill_tool(tmp_path, capfd):
    """Ruling 2 point 2, the exact words; the program's own exit code comes back."""
    tool = put(tmp_path / "V1_0" / "tool.py", "import sys\nprint(sys.argv[1:])\nsys.exit(7)\n")
    need = "REFUSED: %s needs --fill-tool FILE once, the program of the released edition\n"
    for argv in (["fill", D], ["fill", D, "--fill-tool"], ["fill", "--fill-tool", tool, "--fill-tool", tool]):
        assert entry.main(argv) == 2 and capfd.readouterr().err == need % "fill"
    through = put(tmp_path / "current" / "tool.py", "")
    assert entry.main(["check", D, "--fill-tool", through]) == 2
    assert capfd.readouterr().err == "REFUSED: --fill-tool must name a version folder, not current: %s\n" % through
    assert entry.main(["check", "--fill-tool", tool, D, "--x", "1"]) == 7
    assert capfd.readouterr().out == "check is done by %s, sha16 %s\n%s\n" % (tool, w.sha16(tool), ["check", D, "--x", "1"])


# ---------- union ----------
def test_x_settings(tmp_path):
    keys = {k: str(tmp_path) for k in ("NIGHTLY_TOOLS", "HOME_CODE", "ROSTER", "PYTHON")}
    body = "".join("%s = %s\n" % pair for pair in keys.items())
    path = put(tmp_path / "s.env", "# words = none\n\n" + body)
    assert union.read_settings(path) == keys
    odd = put(tmp_path / "a=b", "")
    put(path, body.replace("PYTHON = " + str(tmp_path), "PYTHON=" + odd))
    assert union.read_settings(path)["PYTHON"] == odd
    for text, said in ((body.replace("ROSTER", "OTHER"), "ROSTER is missing or leads to no file (None)"),
                       (body.replace("ROSTER = ", "ROSTER = /nowhere"), "ROSTER is missing or leads to no file (/nowhere%s)" % tmp_path),
                       (body + "Z=1\nB=2\n", None)):
        put(path, text)
        with pytest.raises(store.Refused) as why:
            union.read_settings(path)
        want = "the settings file %s: %s" % (path, said) if said else "the settings file %s has unknown keys: B, Z" % path
        assert str(why.value) == want


@pytest.fixture
def children(monkeypatch):
    """Planted programs: each writes 20 lines and a word, and ends with the next planted exit code."""
    box = SimpleNamespace(codes=[], argv=[], ended=0)

    class Child:
        def __init__(self, argv, stdout, stderr):
            box.argv.append(argv)
            stdout.write("".join("line %d\n" % k for k in range(20)))
            stderr.write("the reason\n")

        def wait(self):
            return box.codes.pop(0)

        def terminate(self):
            box.ended += 1

    monkeypatch.setattr(union.subprocess, "Popen", Child)
    return box


def test_x_nightly(tmp_path, children, capsys):
    """ARCHITECTURE.md 6.4 and 6.5: nice 10, the seconds, the last 15 lines of each log, the others ended, nothing more started."""
    nightly = union.Nightly({"PYTHON": "/p/python", "NIGHTLY_TOOLS": "/t"}, str(tmp_path))
    assert nightly.program("feedbook_v1", "feedbook_v3") == "/t/feedbook_v1/feedbook_v3.py"
    children.codes = [0, 2, 5]
    out = "".join("line %d\n" % k for k in range(20))
    assert nightly.run("one", ["a", "b"]) == (0, out) and nightly.run("two", ["c"], allowed=(2,)) == (2, out)
    assert children.argv == [["nice", "-n", "10", "/p/python", "-B", "a", "b"], ["nice", "-n", "10", "/p/python", "-B", "c"]]
    assert capsys.readouterr().out == "one: 0 s, exit 0\ntwo: 0 s, exit 2\n" and children.ended == 0
    with pytest.raises(store.Failed) as why:
        nightly.run("three", ["d"], allowed=(2,))
    assert str(why.value) == "three ended with exit 5:\n%s\nthe reason" % "\n".join("line %d" % k for k in range(5, 20))
    assert children.ended == 3
    with pytest.raises(store.Failed) as why:
        nightly.run("four", ["e"])
    assert str(why.value) == "four was not started, another program had failed" and len(children.argv) == 3
    assert sorted(os.listdir(str(tmp_path))) == ["four.err", "four.out", "one.err", "one.out", "three.err", "three.out", "two.err", "two.out"]


class Told(union.Nightly):
    """Notes every program call; feedbook_v3 of group 1 refuses."""

    def __init__(self, coins):
        super().__init__({"NIGHTLY_TOOLS": "/t", "HOME_CODE": "/h", "ROSTER": "/r", "PYTHON": "/p"}, "/w")
        self.coins, self.calls = coins, {}

    def run(self, name, argv, allowed=()):
        self.calls[name] = (argv, allowed)
        return (2 if name == "feedbook_v3 group 1" else 0), "\n".join(self.coins) + "\n"


def test_x_day_files_calls():
    """FEEDDAY_V3.job.sh lines 57 to 82 as ARCHITECTURE.md 6.2 gives them: four groups, feedbook_v2 for a refused one."""
    told = Told([c + "USDT" for c in "ABCDEF"])
    union.make_day_files(told, D, "/feed", "/out")
    assert told.calls.pop("feedunion_v2 coins_of") == (["-c", union.COINS, "/t/feedunion_v1", "/feed", D], ())
    assert told.calls.pop("feedunion_v2") == (
        ["/t/feedunion_v1/feedunion_v2.py", D, "--feed", "/feed", "--out", "/out", "--workers", "4", "--book",
         "/w/book0,/w/book1,/w/book2,/w/book3", "--derivative", "--home-code", "/h", "--roster", "/r"], ())
    for k, coins in enumerate(("A,E", "B,F", "C", "D")):
        same = [D, "--feed", "/feed", "--out", "/w/book%d" % k, "--home-code", "/h", "--coins", coins, "--no-pack"]
        assert told.calls.pop("feedbook_v3 group %d" % k) == (
            ["/t/feedbook_v1/feedbook_v3.py", *same, "--quote", "USDT", "--depth5", "/feed/sealed"], (2,))
        if k == 1:
            assert told.calls.pop("feedbook_v2 group 1") == (["/t/feedbook_v1/feedbook_v2.py", *same], ())
    assert told.calls == {}
    with pytest.raises(store.Failed) as why:
        union.make_day_files(Told(["AUSDT", "BUSDC"]), D, "/feed", "/out")
    assert str(why.value) == "feedunion_v2 coins_of gave 2 coins with the quotes ['USDC', 'USDT'], one quote wanted"


def test_x_lag_text():
    def cells(*pairs):
        return [{"worst_x": lag, "median_x": lag, "rows": n} for lag, n in pairs]
    assert union.lag_text(cells((None, 5)), "worst_x") == "" and union.lag_text([], "median_x") == ""
    assert union.lag_text(cells((3.0, 1), (9.5, 1), (4.0, 50)), "worst_x") == "9.500000"
    assert union.lag_text(cells((3.0, 1), (9.5, 10), (4.0, 2)), "median_x") == "9.500000"
    assert union.lag_text(cells((1.0, 10), (2.0, 10)), "median_x") == "1.000000"
    assert union.lag_text(cells((1.0, 10), (2.0, 10), (None, 90)), "median_x") == "1.000000"
    assert union.lag_text(cells((1.0, 3), (2.0, 3), (3.0, 3)), "median_x") == "2.000000"


def cell(stream, sym, lag, **counts):
    return {"stream": stream, "symbol": sym, **dict.fromkeys(late.COUNTS, 0), **dict.fromkeys(late.LAGS, lag), **counts}


def test_x_receipts_word_for_word(tmp_path):
    """Design step 7, ruling 1 point 3g, ruling 3 point 1: FIXED by a changed or a folded row, the other day's files left out."""
    root = str(tmp_path)
    for name in ("trades_A_2026-12-11", "trades_B_2026-12-11", "trades_C_2026-12-10", "book_ticker_A_2026-12-11",
                 "derivative_ticker_A_2026-12-11", "quotes_A_2026-12-11"):
        put(tmp_path / "binance-futures" / (name + ".csv.gz"), "")
    union.write_receipts(D, root, [
        cell("trade", "A", 5.0, rows=10, late=3, changed=2, kept=1, filled=4, double=6), cell("trade", "A", 2.0, rows=30),
        cell("trade", "B", None, rows=1), cell("bookTicker", "A", 1.0, rows=2, folded=1), cell("markPrice", "A", 1.0, rows=7),
        cell("depth", "A", 1.0, rows=1), cell("depth5", "A", 3.0, rows=1, changed=1)], {"B"})
    notes = "# " + late.ESTIMATE + ("\n# a median lag here is the middle of the medians per hour, each hour weighted by its rows; "
                                    "filled rows are left out\n")
    head = "\t".join(["stream", "symbol", "status", *late.COUNTS, *late.LAGS]) + "\n"
    five, two, one, empty = "5.000000", "2.000000", "1.000000", ""

    def line(kind, coin, status, counts, lags):
        return "\t".join([kind, coin, status, *(str(n) for n in counts), *lags]) + "\n"

    want = {"trades": line("trades", "A", "FIXED", (40, 3, 2, 1, 4, 0, 6), (five, two, five, two))
            + line("trades", "B", "NO_LATE", (1, 0, 0, 0, 0, 0, 0), (empty,) * 4),
            "book_ticker": line("book_ticker", "A", "FIXED", (2, 0, 0, 0, 0, 1, 0), (one,) * 4),
            "derivative_ticker": line("derivative_ticker", "A", "NO_LATE", (7, 0, 0, 0, 0, 0, 0), (one,) * 4),
            "quotes": line("quotes", "A", "FIXED", (2, 0, 1, 0, 0, 0, 0), ("3.000000", one, "3.000000", one)),
            "liquidations": "", "book_snapshot_25": ""}
    for kind, rows in want.items():
        more = "# open_interest of a moved row is the newest received by its new arrival\n" if kind == "derivative_ticker" else ""
        assert text_of("%s/LATE_%s_%s.tsv" % (root, D, kind)) == notes + more + head + rows, kind
    for kind, rows in (("trades", "trades\tA\tNO_GAP\ntrades\tB\tFILLED\n"), ("book_ticker", "book_ticker\tA\tNOT_FILLED\n")):
        assert text_of("%s/FILL_%s_%s.tsv" % (root, D, kind)) == "# %s\nstream\tsymbol\tstatus\n%s" % (late.ESTIMATE, rows)
    assert len(os.listdir(root)) == 9


def test_x_coins_filled(tmp_path):
    """Ruling 3 point 1: more ids after the fill in at least one hour."""
    head = "coin\thour\tids_binance\tids_recorder\tids_after_fill\tpct_after_fill\n"
    path = put(tmp_path / "c.tsv", head + "A\t1\t9\t5\t5\t1\nA\t2\t9\t5\t6\t1\n\nB\t1\t9\t10\t9\t1\nC\t1\t9\t9\t9\t1\n")
    assert union.coins_filled(path) == {"A"}


def test_x_coins_program_prints_one_coin_per_line(tmp_path):
    """The little program union starts: the nightly's own coins_of, one coin per line."""
    put(tmp_path / "feedunion_v2.py", "def coins_of(feed, day):\n    return [feed, day]\n")
    nightly = union.Nightly({"PYTHON": sys.executable}, str(tmp_path))
    assert nightly.run("x", ["-c", union.COINS, str(tmp_path), "AUSDT", D])[1] == "AUSDT\n%s\n" % D
