"""late: late parts, links, MANIFEST.tsv, marks, the refusals and the proof. Rulings 1 and 3, ASK.md design steps 1, 5 and 6."""
import importlib.util
import multiprocessing.process
import os
import shutil
import sys

import ffb_world as w
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from ffb_world import A, B, MS, World, at

P, D = "20261210", "20261211"
FEEDCOMMON = ("${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/tools/feedcommon_v1/"
              "feedcommon_v1.py")


def feed_reader():
    """The nightly's own definition of a sealed hour (feedcommon_v1), loaded without writing beside it."""
    spec = importlib.util.spec_from_file_location("feedcommon_v1_read", FEEDCOMMON)
    assert spec is not None and spec.loader is not None
    old, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = old
    return module


def late_world(base):
    """A day with late rows in two streams, a filled trade, and hour 23 of the day before with a late row."""
    world = World(base)
    for stream, hour in (("trade", "05"), ("depth", "14")):
        world.many(stream, A, at(D, hour + ":10:00"), 25)
        world.add(stream, A, at(D, hour + ":20:00"), 30.0)
    world.many("markPrice", B, at(P, "23:10:00"), 25)
    world.add("markPrice", B, at(P, "23:20:00"), 9.0)
    world.lose(B, at(D, "05:40:00"))
    return world


# ---------- late parts ----------
def test_planted_late_part_with_a_new_and_a_filled_trade(tmp_path):
    """Ruling 1, planted case 3: one row added, double = 1, ids once; the filled row stays and not the late part's."""
    world = World(tmp_path)
    world.many("trade", A, at(D, "13:10:00"), 25)
    new = world.add("trade", A, at(D, "13:30:00"), 2000.0, part="2026121114")
    twin = world.add("trade", A, at(D, "13:31:00"), 2000.0, part="2026121114")
    world.lose(A, twin["T"], ident=twin["id"])
    world.seal().fill(D)
    world.late_ok(D)
    tab = w.load_rows(world.result("trade", D, 13))
    ids = tab["t"].to_pylist()
    assert len(ids) == len(set(ids)) == 29 and {new["id"], twin["id"]} <= set(ids)
    got = world.arrivals("trade", D, 13)
    assert got[new["id"]] == new["E"] * MS + 100 * MS and got[twin["id"]] == twin["T"] * MS
    cell = world.cell("trade", A, 13, D)
    assert [cell[k] for k in ("rows", "filled", "folded", "double")] == [28, 1, 1, 1]
    assert w.check_day(world.feed, world.out, D) == 1


def test_planted_same_row_in_a_late_part_of_another_stream(tmp_path):
    """Ruling 1 point 3b: left out only when symbol, arrival, arrival_seq and id are the same; the same u alone is not enough."""
    world = World(tmp_path)
    row = world.add("bookTicker", A, at(D, "13:30:00"), 0.2)
    world.parts[("bookTicker", D, 13, "2026121114")] = [dict(row), dict(row, recv=row["recv"] + 1000, seq=row["seq"] + 1),
                                                        dict(row, sym=B)]
    world.seal().fill(D)
    world.late_ok(D)
    assert [world.cell("bookTicker", c, 13, D)[k] for c in (A, B) for k in ("rows", "folded", "double")] == [3, 1, 1, 2, 1, 0]


def test_planted_book_ticker_part_alone_and_the_feed_opens(tmp_path):
    """Ruling 1, planted case 4: no late row elsewhere; the part's line is gone and feedcommon_v1 finds every hour."""
    world = World(tmp_path)
    world.many("bookTicker", A, at(D, "17:10:00"), 25)
    world.add("bookTicker", A, at(D, "17:59:00"), 700.0, part="2026121118")
    world.seal().fill(D)
    world.late_ok(D)
    folder = world.done(D, "feed", "sealed", "day=" + D)
    _, lines = w.manifest(os.path.join(folder, "MANIFEST.tsv"))
    assert not [ln for ln in lines if ln["kind"] == "late" and ln["stream"] in w.STREAMS]
    assert not os.path.lexists(os.path.join(folder, "bookTicker", "hour=17.late_by_2026121118.parquet"))
    reader, feed = feed_reader(), world.done(D, "feed")
    for stream in w.STREAMS:
        for day, hour in [(P, 23)] + [(D, h) for h in range(24)]:
            assert reader.hour_files(feed, D if day == D else P, stream, hour) == [world.result(stream, day, hour, D)]
    regular = [r for r, what in w.tree(folder).items() if not what.startswith("link") and what != "dir"]
    assert sorted(regular) == ["MANIFEST.tsv", "bookTicker/hour=17.parquet"]


# ---------- what is written, what is a link ----------
def test_known_a_day_with_nothing_late_is_all_links(tmp_path):
    """Ruling 1 point 3e: every file of D is a link to what fill left, MANIFEST.tsv too, and reads the same."""
    world = World(tmp_path)
    world.lose(A, at(D, "03:10:00"))
    world.seal().fill(D)
    world.late_ok(D)
    got, want = (os.path.join(r, "sealed", "day=" + D) for r in (world.done(D, "feed"), os.path.join(world.out, "fill_" + D, "feed")))
    names = {r for r, what in w.tree(want).items() if what != "dir"}
    assert {r for r, what in w.tree(got).items() if what != "dir"} == names
    assert all(os.path.islink(os.path.join(got, r)) for r in names)
    assert all(w.sha16(os.path.join(got, r)) == w.sha16(os.path.join(want, r)) for r in names)
    assert w.check_day(world.feed, world.out, D) == 0


def test_known_only_the_arrival_changes_in_a_rewritten_hour(tmp_path):
    """Every other column, its type, one row group per symbol, and the compression as the recorder stored them."""
    world = late_world(tmp_path).seal().fill(D)
    world.late_ok(D)
    for stream, source in (("depth", world.path("depth", D, 14)),
                           ("trade", world.path("trade", D, 5, root=os.path.join(world.out, "fill_" + D, "feed")))):
        hour = 14 if stream == "depth" else 5
        path = world.result(stream, D, hour)
        new, old = w.load_rows(path), w.load_rows(source)
        assert not os.path.islink(path) and new.schema.equals(old.schema)
        rest = [c for c in old.column_names if c != "recv_wall_ns"]
        order = [("symbol", "ascending"), ("arrival_seq", "ascending")]
        assert new.sort_by(order).select(rest).equals(old.sort_by(order).select(rest))
        assert new["recv_wall_ns"].to_pylist() != old["recv_wall_ns"].to_pylist()
        groups = [pq.ParquetFile(path).read_row_group(k, columns=["symbol"])["symbol"].unique().to_pylist()
                  for k in range(pq.ParquetFile(path).metadata.num_row_groups)]
        assert groups == [[A], [B]], stream
        if stream == "depth":
            assert pq.ParquetFile(path).metadata.row_group(0).column(0).compression == "ZSTD"


def test_known_manifest_of_the_day_and_of_the_day_before(tmp_path):
    """Ruling 1 points 3c and 3d: new sha16 and rows where written, the fill's for trades, the rest as the recorder wrote it."""
    world = late_world(tmp_path)
    world.add("depth", A, at(D, "14:30:00"), 3000.0, part="2026121115")
    world.seal().fill(D)
    world.late_ok(D)
    with open(os.path.join(world.out, "fill_" + D, "FILLED_%s.ok" % D)) as f:
        marks = {ln.split()[1]: ln.split()[0] for ln in f}
    sealed = world.done(D, "feed", "sealed")
    head, old = w.manifest(os.path.join(world.feed, "sealed", "day=" + D, "MANIFEST.tsv"))
    new_head, new = w.manifest(os.path.join(sealed, "day=" + D, "MANIFEST.tsv"))
    kept = [ln for ln in old if not (ln["kind"] == "late" and ln["stream"] in w.STREAMS)]
    assert new_head == head == w.HEAD and [ln["file"] for ln in new] == [ln["file"] for ln in kept]
    assert len(kept) == len(old) - 1 and [ln["file"] for ln in new if ln["kind"] == "late"], "topLongShort's part stays listed"
    for got, was in zip(new, kept):
        path, want = os.path.join(sealed, got["file"]), dict(was)
        if got["stream"] == "trade":
            want.update(sha16=marks["feed/sealed/" + got["file"]], rows=str(pq.ParquetFile(path).metadata.num_rows))
        if not os.path.islink(path):
            want.update(sha16=w.sha16(path), rows=str(pq.ParquetFile(path).metadata.num_rows),
                        late_rows="1" if got["stream"] == "depth" else "0")
        assert got == want
    _, before = w.manifest(os.path.join(sealed, "day=" + P, "MANIFEST.tsv"))
    _, source = w.manifest(os.path.join(world.feed, "sealed", "day=" + P, "MANIFEST.tsv"))
    assert [ln["file"] for ln in before] == [ln["file"] for ln in source if ln["kind"] == "main" and ln["hour"] == P + "23"]
    for ln in before:
        path = os.path.join(sealed, ln["file"])
        assert (ln["sha16"], ln["rows"]) == (w.sha16(path), str(pq.ParquetFile(path).metadata.num_rows))
    files = {r for r, what in w.tree(os.path.join(sealed, "day=" + P)).items() if what != "dir"}
    assert files == {"MANIFEST.tsv", "SEALED_%s23.ok" % P} | {s + "/hour=23.parquet" for s in w.STREAMS + ("topLongShort",)}


def test_known_manifest_of_the_day_before_takes_the_filled_trade_hour(tmp_path):
    """Ruling 3 point 3a: the sha16 of FILLED_(D-1).ok and the true row count, the lost trade included."""
    world = World(tmp_path, days=(P, D))
    lost = world.lose(A, at(P, "23:15:00"))
    world.seal().fill(P).fill(D)
    world.late_ok(D)
    filled = world.path("trade", P, 23, root=os.path.join(world.out, "fill_" + P, "feed"))
    _, lines = w.manifest(world.done(D, "feed", "sealed", "day=" + P, "MANIFEST.tsv"))
    line = [ln for ln in lines if ln["stream"] == "trade"][0]
    assert (line["sha16"], line["rows"]) == (w.sha16(filled), "3")
    assert lost["id"] in world.arrivals("trade", P, 23, D)


def test_known_ok_names_the_sha16_of_every_file_written(tmp_path):
    """Design step 6: LATE_(D).ok is there, with each regular file of the run, and no .part folder is left."""
    world = late_world(tmp_path).seal().fill(D)
    world.late_ok(D)
    name = "LATE_%s.ok" % D
    with open(world.done(D, name)) as f:
        lines = [ln.split() for ln in f if ln.strip()]
    wrote = {r: what for r, what in w.tree(world.done(D)).items() if what != "dir" and not what.startswith("link") and r != name}
    assert len(wrote) >= 7
    for rel, sha in wrote.items():
        assert [1 for words in lines if sha in words and any(x == rel or x.endswith("/" + rel) for x in words)], rel
    assert not [x for x in os.listdir(world.out) if x.endswith(".part")]


def test_known_caught_counts_hold_after_late(tmp_path):
    """Accepted when 2: distinct trade ids per coin and hour of T in late_(D)/feed equal ids_after_fill of CAUGHT_(D).tsv."""
    world = late_world(tmp_path).seal().fill(D)
    world.late_ok(D)
    with open(os.path.join(world.out, "fill_" + D, "CAUGHT_%s.tsv" % D)) as f:
        want = {tuple(ln.split("\t")[:2]): int(ln.split("\t")[4]) for ln in f.read().splitlines()[1:]}
    ids = {}
    for hour in range(24):
        tab = w.load_rows(world.result("trade", D, hour), ["symbol", "t", "T"])
        for sym, t, ms in zip(*[tab[c].to_pylist() for c in ("symbol", "t", "T")]):
            ids.setdefault((sym, str((ms // 1000 - w.day_s(D)) // 3600)), set()).add(t)
    assert {k: len(v) for k, v in ids.items()} == want


def test_property_two_runs_give_the_same_bytes_and_sources_stay(tmp_path):
    """The same day into two out-roots: byte-identical files (N5); the recorder's root and the fill stay as they were."""
    trees = []
    for name in ("one", "two"):
        world = late_world(tmp_path / name).seal().fill(D)
        before = (w.tree(world.feed), w.tree(os.path.join(world.out, "fill_" + D)))
        world.late_ok(D)
        assert (w.tree(world.feed), w.tree(os.path.join(world.out, "fill_" + D))) == before
        assert sorted(os.listdir(world.base)) == ["feed_v2", "out"]
        assert sorted(os.listdir(world.out)) == ["fill_" + D, "late_" + D]
        trees.append({r: what for r, what in w.tree(world.done(D)).items() if not what.startswith("link")})
    assert trees[0] == trees[1]


# ---------- refusals ----------
def _no_mark(world):
    os.unlink(os.path.join(world.out, "fill_" + D, "FILLED_%s.ok" % D))


def _spoil(day):
    def change(world):
        path = world.path("trade", day, 23, root=os.path.join(world.out, "fill_" + day, "feed"))
        tab = w.load_rows(path)
        os.unlink(path)
        pq.write_table(tab.slice(0, 1), path)
    return change


def _there(name):
    return lambda world: os.makedirs(os.path.join(world.out, name))


def _dangling(world):
    os.unlink(world.path("topLongShort", D, 4))


def _listed_part(world):
    os.unlink(world.path("depth5", D, 9, "2026121110"))


def _move_out(world, *where):
    new = os.path.join(*where)
    os.makedirs(os.path.dirname(new), exist_ok=True)
    shutil.move(world.out, new)
    world.out = new


def _by_link(world):
    _move_out(world, world.base, "lab_days", "out")
    os.symlink(world.out, os.path.join(world.base, "plain"))
    world.out = os.path.join(world.base, "plain")


REFUSALS = {
    "no_filled_mark": (_no_mark, "FILLED_" + D), "sha16_of_the_day": (_spoil(D), "hour=23"),
    "sha16_of_the_day_before": (_spoil(P), "hour=23"), "late_there_already": (_there("late_" + D), "late_" + D),
    "half_done_run": (_there("late_%s.part" % D), "late_" + D), "link_to_no_file": (_dangling, "hour=04"),
    "listed_part_not_there": (_listed_part, "hour=09"),
    "out_root_in_the_recorder": (lambda x: _move_out(x, x.feed, "out"), ""),
    "out_root_in_feed_union": (lambda x: _move_out(x, x.base, "feed_union_y26", "out"), ""),
    "out_root_in_lab_days": (lambda x: _move_out(x, x.base, "lab_days", "out"), ""),
    "out_root_linked_into_lab_days": (_by_link, ""),
}


@pytest.mark.parametrize("case", sorted(REFUSALS))
def test_planted_refusals_write_nothing(tmp_path, case):
    """ASK.md example 3, design step 1 and ruling 3 point 3a: REFUSED, exit 2, the disk as it was; the file is named."""
    change, named = REFUSALS[case]
    world = World(tmp_path, days=(P, D))
    world.add("depth5", A, at(D, "09:30:00"), 3000.0, part="2026121110")
    world.seal().fill(P).fill(D)
    change(world)
    before = w.tree(tmp_path)
    code, out, err = world.late(D)
    assert code == 2 and "REFUSED" in err and named in err, (code, out, err)
    assert w.tree(tmp_path) == before


def test_planted_late_s_must_be_above_zero(tmp_path):
    """ARCHITECTURE.md 7.1: --late-s is above 0."""
    world = World(tmp_path, quiet=False).seal().fill(D)
    before = w.tree(tmp_path)
    for value in ("0", "-1", "nan"):
        assert world.late(D, "--late-s", value)[0] == 2, value
    assert w.tree(tmp_path) == before


# ---------- the proof inside late ----------
@pytest.mark.parametrize("fault", ["lost", "doubled", "turned"])
def test_planted_fault_on_the_disk_fails_the_proof(tmp_path, monkeypatch, fault):
    """Design step 5: a rewritten hour that loses, doubles or turns rows on its way to the disk ends with exit 3, no LATE_(D).ok.

    The fault sits in pyarrow's writer. No worker process can start here, so the tool goes on in threads (ARCHITECTURE.md 6.4)."""
    world = late_world(tmp_path).seal().fill(D)
    real, hits = pq.ParquetWriter.write_table, []

    def broken(self, table, *args, **more):
        if {"arrival_seq", "recv_wall_ns"} <= set(table.column_names) and table.num_rows > 5:
            hits.append(table.num_rows)
            if fault == "lost":
                table = table.slice(1)
            elif fault == "doubled":
                table = pa.concat_tables([table, table.slice(0, 1)])
            else:
                place = table.column_names.index("recv_wall_ns")
                turned = pa.array(table["recv_wall_ns"].to_pylist()[::-1], type=pa.int64())
                table = table.set_column(place, "recv_wall_ns", turned)
        return real(self, table, *args, **more)

    def no_process(self):
        raise PermissionError(1, "Operation not permitted")

    monkeypatch.setattr(pq.ParquetWriter, "write_table", broken)
    monkeypatch.setattr(multiprocessing.process.BaseProcess, "start", no_process)
    code, out, err = world.late(D)
    assert hits, "the planted fault was never reached"
    assert code == 3 and any(s in err for s in ("trade", "depth", "markPrice")), (code, out, err)
    assert not [n for _, _, files in os.walk(world.out) for n in files if n == "LATE_%s.ok" % D]
    assert not os.path.exists(world.done(D))
