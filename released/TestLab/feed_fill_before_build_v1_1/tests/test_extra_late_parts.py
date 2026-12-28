"""T3, ruling 8 (points 3 of the decision and 1 of "What to do"): a late trade part whose every row is in the filled hour already.

The whole run stays inside this process, because worker processes hide lines and planted faults."""
import os

import ffb_late as late
import ffb_world as w
import pyarrow.parquet as pq
import pytest
import test_union_and_fill as unions
from ffb_world import A, B, World, at

P, D, PART = "20261210", "20261211", "2026121114"


@pytest.fixture(autouse=True)
def in_this_process(monkeypatch):
    def no_process(*_, **__):
        raise PermissionError(1, "Operation not permitted")
    monkeypatch.setattr(late, "ProcessPoolExecutor", no_process)


def doubled_world(base):
    """No late row in any main file. Two trades of A and one of B were lost and filled; the late part brings the same three."""
    world = World(base)
    for coin, clock in ((A, "13:31:00"), (A, "13:32:00"), (B, "13:33:00")):
        twin = world.add("trade", coin, at(D, clock), 2000.0, part=PART)
        world.lose(coin, twin["T"], ident=twin["id"])
    return world.seal().fill(D)


def test_x_part_of_doubles_only_gives_an_own_manifest_and_links(tmp_path):
    world = doubled_world(tmp_path)
    out = world.late_ok(D)
    assert "rows 303, late 0, changed 0, kept 0, filled 3, folded 0, double 3; 0 hours written anew, " in out
    for coin, rows, n in ((A, 3, 2), (B, 2, 1)):
        cell = world.cell("trade", coin, 13, D)
        assert [cell[k] for k in ("rows", "late", "changed", "filled", "folded", "double")] == [rows, 0, 0, n, 0, n]

    got = world.done(D, "feed", "sealed", "day=" + D)
    filled = os.path.join(world.out, "fill_" + D, "feed", "sealed", "day=" + D)
    gone = "trade/hour=13.late_by_%s.parquet" % PART
    names = {r for r, what in w.tree(filled).items() if what != "dir"}
    assert gone in names, "the planted part is not in the fill's folder"
    here = {r: what for r, what in w.tree(got).items() if what != "dir"}
    assert set(here) == names - {gone}
    assert [r for r, what in here.items() if not what.startswith("link")] == ["MANIFEST.tsv"]
    assert all(w.sha16(os.path.join(got, r)) == w.sha16(os.path.join(filled, r)) for r in here if r != "MANIFEST.tsv")
    assert not os.path.exists(world.done(D, "LATE_ROWS"))

    head, old = w.manifest(os.path.join(world.feed, "sealed", "day=" + D, "MANIFEST.tsv"))
    new_head, new = w.manifest(os.path.join(got, "MANIFEST.tsv"))
    kept = [line for line in old if line["file"] != "day=%s/%s" % (D, gone)]
    assert new_head == head and len(kept) == len(old) - 1
    for line in kept:
        if line["stream"] == "trade":
            path = os.path.join(got, os.path.relpath(line["file"], "day=" + D))
            line.update(sha16=w.sha16(path), rows=str(pq.ParquetFile(path).metadata.num_rows))
    assert new == kept
    assert w.check_day(world.feed, world.out, D) == 0


def test_x_part_of_doubles_only_stays_no_late_in_the_receipts(tmp_path):
    """Ruling 8 point 3: the status of such a coin is NO_LATE, with its doubles counted."""
    world = doubled_world(tmp_path / "w")
    world.late_ok(D)
    _, settings = unions.nightly(tmp_path)
    root = str(tmp_path / "fu")
    code, out, err = unions.union(world, settings, root)
    assert code == 0, (out, err)
    _, rows = unions.receipt(root, "LATE_%s_trades.tsv" % D)
    assert [(r["symbol"], r["status"], r["folded"], r["double"]) for r in rows] == [(A, "NO_LATE", "0", "2"), (B, "NO_LATE", "0", "1")]
