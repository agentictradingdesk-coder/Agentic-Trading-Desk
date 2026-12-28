"""yday_high_fix T3 extra tests (tester4, 9 Dec 2026): planted faults that survived the T2 tests.

The T2 checks share one module-scoped run (fixture base), so mutmut ties one_day/build to the first test only; each test here
runs the tool itself on a small planted world (World and run_tool of tests/test_yday_high_fix.py).
Claims: output t is int64 unix seconds; a minute whose previous day is not allowed or that has no mid gives its reason in why;
the receipt holds coin, days_in, days_out, rows, nan_rows, prices_read (the 3-second prices read) and out_path; the run writes
into an --out folder that already exists; the REG file is read for t only (only the columns named, design speed budget).
"""

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from test_yday_high_fix import D16, D17, E17, World, args_of, d0_of, rows_of, run_tool

NO_MID = E17 + 7200


def run_two(tmp_path, out=None):
    """D16 (its previous day 15 Feb is not allowed) and D17 (previous day allowed), with one minute of D17 without a mid"""
    w = World(tmp_path, [D16, D17], no_mid=[NO_MID])
    asked = []
    real_open = w.guard.open_numbers

    def open_numbers(p, coin, d, columns=None):
        asked.append((str(p).rsplit("/", 1)[-1], None if columns is None else list(columns)))
        return real_open(p, coin, d, columns)

    w.guard.open_numbers = open_numbers
    code = run_tool(w, args_of(w, [D16, D17], out=out))
    return w, code, asked


def test_extra_sv_output_t_is_int64(tmp_path):
    w, code, _ = run_two(tmp_path)
    assert code == 0
    sch = pq.read_schema(w.out / f"{w.coin}.parquet")
    assert sch.field("t").type == pa.int64()
    ts = [r["t"] for r in rows_of(w.out / f"{w.coin}.parquet")]
    assert all(isinstance(t, int) for t in ts)


def test_extra_sv_why_names_previous_day_and_no_mid(tmp_path):
    w, code, _ = run_two(tmp_path)
    assert code == 0
    by_t = {r["t"]: r for r in rows_of(w.out / f"{w.coin}.parquet")}
    d16 = [r for t, r in by_t.items() if d0_of(D16) < t <= E17]
    assert len(d16) > 1400 and all(r["why"] for r in d16)
    assert by_t[NO_MID]["why"]
    assert not by_t[NO_MID + 60]["why"]


def test_extra_sv_receipt_fields(tmp_path):
    w, code, _ = run_two(tmp_path)
    assert code == 0
    rec = pq.ParquetFile(w.out / f"{w.coin}_receipt.parquet").read().to_pylist()
    assert len(rec) == 1
    r = rec[0]
    rows = rows_of(w.out / f"{w.coin}.parquet")
    assert r["coin"] == w.coin
    assert r["days_in"] == 2 and r["days_out"] == 2
    assert r["rows"] == len(rows)
    assert r["nan_rows"] == sum(1 for x in rows if x["why"])
    # 16 Feb: its own day only (previous day not allowed); 17 Feb: 16 Feb and itself; 28800 bins of 3 s per day
    assert r["prices_read"] == 3 * 28800
    assert str(r["out_path"]).endswith(f"{w.coin}.parquet")
    assert str(r["out_path"]) == str(w.out / f"{w.coin}.parquet")


def test_extra_sv_out_folder_already_there(tmp_path):
    out = tmp_path / "already"
    out.mkdir()
    w, code, _ = run_two(tmp_path / "w", out=out)
    assert code == 0
    assert (out / f"{w.coin}.parquet").exists()


def test_extra_sv_reg_read_for_t_only(tmp_path):
    _, code, asked = run_two(tmp_path)
    assert code == 0
    reg = [cols for name, cols in asked if name.startswith("REG_")]
    assert reg
    for cols in reg:
        assert cols is not None and set(cols) <= {"t", "C11.S01", "C11.S02", "C11.S06", "C11.S07"}


def test_extra_sv_today_levels_before_first_price_is_nan():
    import yday_high_fix as tool

    ends = np.array([100, 103], dtype=np.int64)
    usd = np.array([2.0, 3.0])
    th, tl = tool.today_levels(ends, usd, np.array([50, 101, 200], dtype=np.int64))
    assert th.dtype == np.float64 and tl.dtype == np.float64
    assert np.isnan(th[0]) and np.isnan(tl[0])
    assert th[1:].tolist() == [2.0, 3.0] and tl[1:].tolist() == [2.0, 2.0]
