"""feed_day_move, T2 (tester3, 8 Dec 2026): the day edge on a byte copy of the real sealed day 20261123.

The tool reads no market row (answers.toml real_days), so the guard's own edge (a minute ending at 00:00 belongs to the
day before, guard_v9g.open_numbers: day D is (d0, d0 + 86400]) shows here as the sealer's folder: the hour that ends at
00:00 of D+1 is hour 23 of D, kept in day=D/STREAM/hour=23.parquet with manifest hour D23, and it moves with day D,
never with D+1. A day is finished only once today UTC is past it (00:00 of D+1 has come)."""
import datetime
import os
import shutil

import test_feed_day_move as base

DAY = "20261123"
DAY_S = 86400


def test_real_day_edge_00_00_hour_23_moves_with_its_day(tmp_path):
    lab = base.make_lab(tmp_path)
    shutil.copytree(base.REAL_SEALED / f"day={DAY}", lab["src"] / f"day={DAY}")
    d = lab["src"] / f"day={DAY}"
    rc = base.recount(d)
    d0 = int(datetime.datetime(2026, 11, 23, tzinfo=datetime.timezone.utc).timestamp())
    end = datetime.datetime.fromtimestamp(d0 + DAY_S, tz=datetime.timezone.utc)
    assert end.strftime("%Y%m%d %H:%M") == "20261124 00:00"
    hours = {r["hour"] for r in rc["mrows"]}
    assert f"{DAY}23" in hours, "the hour ending at 00:00 of D+1 is D's hour 23"
    assert all(h.startswith(DAY) for h in hours), "no hour of D+1 in day D"
    h23 = [r for r in rc["mrows"] if r["hour"] == f"{DAY}23"]
    sizes = {r["file"]: os.path.getsize(lab["src"] / r["file"]) for r in h23}
    assert (d / f"SEALED_{DAY}23.ok").is_file()
    r = base.run(lab, "--day", DAY)
    assert r.returncode == 0, r.stdout + r.stderr
    rows = base.rows_of(lab)
    assert [(x["day"], x["result"]) for x in rows] == [(DAY, "MOVED")]
    assert rows[0]["files"] == 69 and rows[0]["sha_checked"] == 58
    for f, n in sizes.items():
        assert os.path.getsize(lab["dest"] / f) == n
    assert base.sha_matches(lab["dest"], h23) == len(h23)
    assert sorted(os.listdir(lab["dest"])) == [f"day={DAY}"]
