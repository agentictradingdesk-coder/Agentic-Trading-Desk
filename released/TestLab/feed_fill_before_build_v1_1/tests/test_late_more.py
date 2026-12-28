"""late: the planted cases of ruling 6 point 2 and ruling 4 point 2, asked for after the first lock of the T2 tests.

Locked with the reopen of ruling 7."""
import os
import re

import ffb_world as w
import pytest
from ffb_world import A, World, at

P, D, N = "20261210", "20261211", "20261212"


def whole_day_manifest(world):
    """Gives the day before the manifest of a whole day: main lines of hours 0 to 22 and one late line, none with a file."""
    path = os.path.join(world.feed, "sealed", "day=" + P, "MANIFEST.tsv")
    head, lines = w.manifest(path)
    gone = []
    for hour in range(23):
        for ln in [x for x in lines if x["kind"] == "main"]:
            gone.append(dict(ln, hour="%s%02d" % (P, hour), file=ln["file"].replace("hour=23", "hour=%02d" % hour)))
        if hour == 11:
            name = "day=%s/bookTicker/hour=11.late_by_%s12.parquet" % (P, P)
            gone.append(dict(gone[-1], stream="bookTicker", kind="late", file=name, late_rows="1"))
    with open(path, "w") as f:
        f.write("".join("\t".join(row) + "\n" for row in [head] + [[ln[c] for c in head] for ln in gone + lines]))
    return [ln["file"] for ln in gone], [ln["file"] for ln in lines if ln["kind"] == "main"]


def world_with_a_late_row(base):
    world = World(base)
    world.many("bookTicker", A, at(P, "23:10:00"), 25)
    world.add("bookTicker", A, at(P, "23:20:00"), 9.0)
    return world


def at_midnight(base):
    """Two trades whose new arrival is 23:59:59.999 of D and five whose new arrival is 00:00:00 of N; no fill of D."""
    world = World(base, days=(D, N))
    world.many("trade", A, at(D, "23:10:00"), 25, 0.3)
    before = [world.add("trade", A, at(D, "23:59:59.699"), 90.0, part="2026121200") for _ in range(2)]
    exact = [world.add("trade", A, at(D, "23:59:59.700"), 90.0, part="2026121200") for _ in range(5)]
    world.seal().fill(N)
    return world, before, exact


def test_planted_manifest_of_a_whole_day_before_is_no_refusal(tmp_path):
    """Ruling 6 point 2: lines of hours 0 to 22 of the day before without files: exit 0, only hour 23's main lines stay."""
    world = world_with_a_late_row(tmp_path)
    world.seal().fill(D)
    gone, hour_23 = whole_day_manifest(world)
    assert len(gone) == 23 * 7 + 1 and not [f for f in gone if os.path.lexists(os.path.join(world.feed, "sealed", f))]
    world.late_ok(D)
    _, lines = w.manifest(world.done(D, "feed", "sealed", "day=" + P, "MANIFEST.tsv"))
    assert [ln["file"] for ln in lines] == hour_23 and len(hour_23) == 7
    for rel, what in w.tree(world.done(D)).items():
        assert not any(rel.endswith(f) for f in gone), rel
        if what != "dir" and not rel.endswith(".parquet"):
            with open(world.done(D, rel)) as f:
                text = f.read()
            assert not [f for f in gone if f in text], rel
    assert w.check_day(world.feed, world.out, D) == 1


@pytest.mark.parametrize("kind", ["main", "late"])
def test_planted_listed_hour_23_of_the_day_before_not_there_is_refused(tmp_path, kind):
    """Ruling 6 point 2: a listed bookTicker file of hour 23 of the day before that is not there: REFUSED, nothing written."""
    world = world_with_a_late_row(tmp_path)
    part = D + "00"
    world.add("bookTicker", A, at(P, "23:30:00"), 1900.0, part=part)
    world.seal().fill(D)
    whole_day_manifest(world)
    os.unlink(world.path("bookTicker", P, 23, part if kind == "late" else None))
    before = w.tree(tmp_path)
    code, out, err = world.late(D)
    assert code == 2 and "REFUSED" in err and "bookTicker" in err and "hour=23" in err, (code, out, err)
    assert w.tree(tmp_path) == before


def test_planted_new_arrival_at_exactly_midnight_is_counted(tmp_path):
    """Ruling 4 point 2: without the fill of the day before, 00:00:00.000 counts in the printed number, 23:59:59.999 does not."""
    world, before, exact = at_midnight(tmp_path)
    out = world.late_ok(N)
    got = world.arrivals("trade", D, 23, N)
    assert {got[r["id"]] for r in exact} == {w.day_s(N) * w.SEC}
    assert {got[r["id"]] for r in before} == {w.day_s(N) * w.SEC - w.MS}
    lines = [ln for ln in out.splitlines() if "trade" in ln.lower()]
    assert any(re.search(r"(?<![\w.:])5(?![\w.:]*\w)", ln) for ln in lines), out
    there = world.received_in(N, N)
    assert {r["id"] for r in exact} <= set(there) and not {r["id"] for r in before} & set(there)
