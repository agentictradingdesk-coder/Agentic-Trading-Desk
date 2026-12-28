"""Proof for a dispute on tests/test_context_place_fix.py::test_real_example1_place_at_minute_t.

The test asks coin_1h_place at BTC 2026-01-02 12:06Z within 1 point of 28.5 (Sleuth's value) AND asserts that the
test's own 3-second recount place3 (its px_minutes + place3, copied here line for line) is within 1 point of 28.5.
This prints that recount for 12:04, 12:05 and 12:06. If 12:06 is about 26.6, the test asks what no code can give:
the tool's value is checked to 1e-6 against this same recount on other days (test_real_recount_*, passing).
"""
import json
import sys
from pathlib import Path

import numpy as np

S = json.loads((Path(__file__).resolve().parent.parent / 'src' / 'settings.json').read_text())
sys.path.insert(0, S['guard_dir'])
import guard_v9g as G  # noqa: E402  # pyright: ignore[reportMissingImports]

DAY = '2026-01-02'
EX1 = {'12:04': 17.6, '12:05': 30.9, '12:06': 28.5}


def u(day, hhmm='00:00'):
    return int(np.datetime64('%sT%s' % (day, hhmm), 's').astype(np.int64))


def day_of(t):
    return str(np.datetime64(int(t), 's').astype('datetime64[D]'))


def px_minutes(coin, day):
    d0 = u(day)
    start = d0 - 86400 if (coin, day_of(d0 - 86400)) in G.ALLOWED_CD else d0
    tb, p = G.prices(coin, start, d0 + 86400)
    tb, p = np.asarray(tb).astype(np.int64), np.asarray(p, float)
    grid = np.arange(d0 - 86400 + 60, d0 + 86400 + 60, 60, dtype=np.int64)
    hi, lo, cl = np.full(len(grid), np.nan), np.full(len(grid), np.nan), np.full(len(grid), np.nan)
    m = (tb + 59) // 60 * 60
    i = np.searchsorted(grid, m)
    for j in range(len(tb)):
        if not np.isfinite(p[j]):
            continue
        k = i[j]
        hi[k] = p[j] if not np.isfinite(hi[k]) else max(hi[k], p[j])
        lo[k] = p[j] if not np.isfinite(lo[k]) else min(lo[k], p[j])
        if tb[j] == grid[k]:
            cl[k] = p[j]
    return grid, hi, lo, cl


def place3(hi, lo, cl, W, k):
    H, L = hi[k - W:k + 1], lo[k - W:k + 1]
    if not (np.isfinite(H).all() and np.isfinite(L).all() and np.isfinite(cl[k])):
        return None
    h, low = max(H), min(L)
    return 100 * (cl[k] - low) / (h - low) if h > low else np.nan


pg, hi, lo, cl = px_minutes('BTC', DAY)
for hhmm, want in EX1.items():
    p3 = place3(hi, lo, cl, 60, int(np.searchsorted(pg, u(DAY, hhmm))))
    off = None if p3 is None else abs(p3 - want)
    print('%s recount place3 = %s, Sleuth %.1f, off %s, test needs <= 1.0: %s'
          % (hhmm, p3, want, off, off is not None and off <= 1.0))
print('If 12:06 is off by more than 1, the test asserts p3 within 1 of 28.5 on its own recount, which no code changes.')
