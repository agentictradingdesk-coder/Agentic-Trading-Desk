#!/usr/bin/env python3
"""Make the real input an analysis tool takes: a cut of one coin-day of the lab's own stores, read ONLY through
guard_v9g, exactly as a caller would cut it (TESTLAB seat, 8 Dec 2026). A sample for test_real_* tests, never a store.

usage: python3 -B testlab/keeper/make_real_cut.py COIN YYYY-MM-DD
writes testlab/real_cases/cuts/CUT_<COIN>_<YYYYMMDD>.parquet, one row per minute of the lab day (minute ends in
(d0, d0+86400]):
  coin (text), t (UTC timestamp, the minute END, as minute_t in the big table), minute_t (int64 unix s),
  move_1m_pct: 100 * (log price at t - log price at t-60), from guard_v9g.prices (3-second bins labelled by their end),
  cost_buy_10k, cost_sell_10k: Binance cost to buy / sell $10k (NUM_<COIN>_dim7_book b_cbuy.v1 / b_csell.v1, as stored),
  and every '.v1' reading (the one-minute value) of NUM_<COIN>_{dim7_book, dim4_volume, dim5_positions, dim6_forced,
  price_words} as stored, named <store>.<reading>.
Refused by the guard: a coin-day not in ALLOWED_CD, anything on or after 1 Jun 2026.
"""
import datetime, os, sys
import numpy as np, pandas as pd
G = "${HOME_DIR}/volat_release/TestLab/day_guard/current/src"  # released day guard (9 Dec 2026)
N = "${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/"
sys.path.insert(0, G)
import guard_v9g as g

coin, day = sys.argv[1], sys.argv[2]
d0 = int(datetime.datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc).timestamp())
if day >= "2026-06-01" or (coin, day) not in {(c, str(x)[:10]) for c, x in g.ALLOWED_CD}:
    sys.exit(f"REFUSED: {coin} {day} is not an allowed coin-day")
out = None
for dim in ("dim7_book", "dim4_volume", "dim5_positions", "dim6_forced", "price_words"):
    p = f"{N}NUM_{coin}_{dim}.parquet"
    if not os.path.exists(p):
        continue
    d = g.open_numbers(p, coin, day)
    d = d.to_pandas() if hasattr(d, "to_pandas") else d
    keep = [c for c in d.columns if c.endswith(".v1")]
    d = d[["t"] + keep].rename(columns={c: f"{dim}.{c[:-3]}" for c in keep})
    out = d if out is None else out.merge(d, on="t", how="outer")
out = out.rename(columns={"t": "minute_t"}).sort_values("minute_t")
out = out[(out.minute_t > d0) & (out.minute_t <= d0 + 86400)]
tb, lpx = g.prices(coin, d0 + 1, d0 + 86400)          # bins ending in (d0, d0+86400], labelled by their end
lp = pd.Series(np.asarray(lpx, dtype=float), index=np.asarray(tb, dtype=np.int64))
mt = out.minute_t.to_numpy(dtype=np.int64)
now = lp.reindex(mt).to_numpy()
before = lp.reindex(mt - 60).to_numpy()                # the first minute's start bin is the day before: left empty
out.insert(1, "move_1m_pct", 100.0 * (now - before))
out.insert(0, "coin", coin)
out.insert(1, "t", pd.to_datetime(out.minute_t, unit="s", utc=True))
if "dim7_book.b_cbuy" in out:
    out["cost_buy_10k"] = out["dim7_book.b_cbuy"]
    out["cost_sell_10k"] = out["dim7_book.b_csell"]
dst = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "real_cases", "cuts")
os.makedirs(dst, exist_ok=True)
f = os.path.join(dst, f"CUT_{coin}_{day.replace('-', '')}.parquet")
if os.path.exists(f):
    sys.exit(f"exists, kept: {f}")
out.to_parquet(f, index=False)
print(f, out.shape, int(out.move_1m_pct.notna().sum()), "moves")
