"""approval_checks on the real stores (T2; claims C9, C17): the real sample, read where it lives, and the real reader.

${HOME_DIR}/volat_lab/example/PICKS.parquet (coin, t, size_rank, other_rank, r, ...) and
${DATA_DRIVE}/example/OLD_BASE.parquet (coin, t, day, size_rank, live, ...).
Strategy 1's own rule program is not given (ARCHITECTURE.md section 19): the rules here are planted, the rows real.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import helpers_ac as H
import pyarrow.parquet as pq
import pytest

HONEST = "${HOME_DIR}/volat_lab/example/PICKS.parquet"
OLD_BASE = "${DATA_DRIVE}/example/OLD_BASE.parquet"

# the rule on the honest trades: how many earlier trades of the base it sees and their sum; a moment on a whole minute is picked
EARLIER = '''
tab = pq.read_table(a.bases + "/honest.parquet", columns=["size_rank", "t"])
give(picked=t % 60 == 0, n_seen=float(tab.num_rows), total=float(sum(tab["size_rank"].to_pylist())))
'''
# the old way: the size rank of the moment as the base holds it
LOOK_UP = '''
tab = pq.read_table(a.bases + "/cases.parquet", columns=["coin", "t", "size_rank"]).to_pylist()
mine = [r["size_rank"] for r in tab if r["coin"] == a.coin and r["t"] == t]
give(picked=bool(mine) and mine[0] > 0.5, size_rank=mine[0] if mine else float("nan"))
'''
EDGE = '''
sys.path.insert(0, FLAG)
import numpy as np
import onefmt_open as O

s = O.minute_close(20260314, "TAO")
x = O.read("A1.S08", "v", 20260315, ["TAO"])
b = O.price_bins(20260314, ["TAO"], fields=("te", "px"))["TAO"]
end = float(s.get(1773532800, np.nan))
give(picked=t >= 1773532800, end=end, n=float(np.isfinite(s.to_numpy(float)).sum()), steps=float(np.isfinite(x).sum()),
     bins=float(len(b["te"])))
'''
# the recount, in a process of its own: the same reader uncut, cut here by the stamps
TRUTH = '''
import json, sys
sys.path.insert(0, sys.argv[1])
import numpy as np
import onefmt_open as O
end = 1773532800
s = O.minute_close(20260314, "TAO")
x = O.read("A1.S08", "v", 20260315, ["TAO"])[0]
every = O.step("A1.S08", 20260315)
te = O.price_bins(20260314, ["TAO"], fields=("te", "px"))["TAO"]["te"]
rows = []
for t in (end, end + 61, end - 1, end - 61):
    known = s[s.index <= t]
    last = float(s[end]) if t >= end else None
    rows.append({"coin": "TAO", "t": t, "picked": t >= end, "end": None if last is None or last != last else last,
                 "n": float(np.isfinite(known.to_numpy(float)).sum()),
                 "steps": float(sum(np.isfinite(v) and end + k * every <= t for k, v in enumerate(x))),
                 "bins": float((te <= t * 1_000_000).sum())})
print(json.dumps(rows))
'''


@pytest.fixture
def lab(tmp_path):
    return H.Lab(tmp_path)


def real_rows(path, columns):
    """The named columns of a real table, read where it lives."""
    with pq.ParquetFile(path) as f:
        return f.read(columns=columns).to_pylist()


def honest_moments(lab, known):
    """T: every 17th real honest trade (picked) and the half minute after it (refused); known(row_t, t) says what is seen."""
    trades = sorted(real_rows(HONEST, ["coin", "t", "size_rank"]), key=lambda r: (r["t"], r["coin"]))
    assert len(trades) == 136
    rows = []
    for one in trades[8::17]:
        for t in (one["t"], one["t"] + 30):
            sizes = [r["size_rank"] for r in trades if known(r["t"], t)]
            rows.append({"coin": one["coin"], "t": t, "picked": t % 60 == 0, "n_seen": float(len(sizes)),
                         "total": float(sum(sizes))})
    assert sum(r["picked"] for r in rows) == 8
    H.plant(lab.in_ / "T.parquet", rows)
    (lab.in_ / "bases").mkdir()
    os.symlink(HONEST, lab.in_ / "bases" / "honest.parquet")
    lab.rule(EARLIER)


def test_real_c17_honest_trades_pass(lab):
    """Real moments ranked against the earlier honest trades only: PASS."""
    honest_moments(lab, lambda row_t, t: row_t < t)
    lab.is_pass(lab.later(), "later")


def test_real_c17_honest_trades_with_the_moment_itself_fail(lab):
    """The same, the moment's own trade among the base (known at t, not before): the 8 trades differ, the 8 others do not."""
    honest_moments(lab, lambda row_t, t: row_t <= t)
    said = lab.later()
    lab.is_fail(said, "later", "same")
    assert "8 of 16 moments differ" in said.out


def test_real_c17_the_old_base_fails(lab):
    """An older base, made with hindsight: size_rank looked up in it is nothing before the moment, and it holds rows that were not live."""
    old = real_rows(OLD_BASE, ["coin", "t", "size_rank", "live"])
    live = [r for r in old if r["live"]]
    high, low = [r for r in live if r["size_rank"] > 0.5][::900][:3], [r for r in live if r["size_rank"] <= 0.5][::900][:3]
    assert len(high) == len(low) == 3
    H.plant(lab.in_ / "T.parquet", [{"coin": r["coin"], "t": r["t"], "picked": r["size_rank"] > 0.5, "size_rank": r["size_rank"]}
                                    for r in high + low])
    (lab.in_ / "bases").mkdir()
    os.symlink(OLD_BASE, lab.in_ / "bases" / "cases.parquet")
    lab.rule(LOOK_UP)
    said = lab.later()
    lab.is_fail(said, "later", "same", "not live")
    assert "6 of 6 moments differ" in said.out
    assert lab.rows("later")["not live"]["value"] == sum(r["live"] is False for r in old) > 0


def test_real_c9_the_day_edge_through_the_real_reader(lab):
    """The minute ending 15 March 2026 00:00 is of 14 March: known at 00:00:00, not a second before; the store's step 0 of the
    15th is stamped 00:00:00. The truth is the same reader, uncut, cut here by its stamps."""
    folder = str(Path(H.REAL_READER).parent)
    done = subprocess.run([sys.executable, "-B", "-c", TRUTH, folder], capture_output=True, text=True, timeout=120, check=False)
    assert done.returncode == 0, done.stderr[-800:]
    rows = json.loads(done.stdout)
    assert rows[0]["end"] is not None and rows[0]["n"] > rows[3]["n"] and rows[2]["end"] is None
    H.plant(lab.in_ / "T.parquet", rows)
    H.plant(lab.in_ / "bases" / "some.parquet", [{"t": 1773500000, "x": 1.0}])
    lab.rule(EDGE, flag=folder)
    lab.set(READER_PATH=H.REAL_READER)
    lab.is_pass(lab.later(), "later")


def test_real_clocks_on_the_real_results(lab):
    """The real r of the 136 trades, as clocks 0 to 55 of one table (each clock a tenth of a cost lower): the recount agrees."""
    trades = real_rows(HONEST, ["coin", "t", "r"])
    rows = [{"clock": c, "coin": r["coin"], "t": r["t"], "day": H.day_of(r["t"]), "r": r["r"] - c / 50,
             "oldest_reading_s": 2.0, "oldest_reading": "book"} for c in H.CLOCKS for r in trades]
    said = lab.check("clocks", rows)
    want, eleven, twelve = H.recount_clocks(rows)
    H.same_lines(lab.rows("clocks"), want)
    assert said.code == (1 if "FAIL" in {r for _, r in want.values()} else 0)
    assert said.number("to report: the mean of the 12 clocks") == pytest.approx(twelve, abs=1e-3)
    assert said.number("mean of the 11 clocks") == pytest.approx(eleven, abs=1e-3)

