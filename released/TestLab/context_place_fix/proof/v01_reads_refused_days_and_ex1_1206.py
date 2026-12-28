"""Proof for the dispute on tests/test_context_place_fix.py (builder2, 2026-12-09):
test_real_shift_equals_v01_minute_after, test_real_ranks_recomputed_in_range and test_real_example1_place_at_minute_t
ask what no code reading through guard_v9g can give.

1. V0_1 (context_v0_1.load, size_speed_v0_4.grid) reads MID_<COIN>.parquet RAW with pd.read_parquet on a continuous minute grid
   2025-09-10 .. 2026-06-01, so its 3d / 7d windows and its 30 / 90-day frozen ranks include days that are NOT in
   guard_v9g.ALLOWED_CD. V0_2 must read every day through guard_v9g.open_numbers, which refuses those days (NotAllowedDay /
   RawAllDays). This script prints, for BTC, how many of the days that V0_1's windows and ranks reach before the test days are
   refused by the guard. Any refused day there means V0_2 cannot equal V0_1 shifted by one minute (tolerance 1e-3) nor sit within
   2 rank points of it, whatever its code.
2. Example 1 at 12:06Z: the test's own 3-second recount (px_minutes + place3, copied unchanged below) is printed beside
   Sleuth's 28.5. If it is more than 1 point away, the test's second assert (p3 within 1 of want) fails for any code, and the
   first assert cannot be met by a tool that equals the recount (which test_real_recount_* demand to 1e-6).
Run: python -B proof/v01_reads_refused_days_and_ex1_1206.py
"""
import sys

import numpy as np

GUARD_DIR = '${HOME_DIR}/volat_release/TestLab/day_guard/current/src'
sys.path.insert(0, GUARD_DIR)
import guard_v9g as G  # noqa: E402

COIN = 'BTC'
EX1_DAY = '2026-01-02'


def u(day, hhmm='00:00'):
    return int(np.datetime64(day + 'T' + hhmm, 's').astype(np.int64))


def day_of(t0):
    return str(np.datetime64(int(t0), 's').astype('datetime64[D]'))


def px_minutes(day):
    """copied from the locked test"""
    d0 = u(day)
    start = d0 - 86400 if (COIN, day_of(d0 - 86400)) in G.ALLOWED_CD else d0
    tb, p = G.prices(COIN, start, d0 + 86400)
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
    """copied from the locked test"""
    if k - W < 0:
        return None
    H, L = hi[k - W:k + 1], lo[k - W:k + 1]
    if not (np.isfinite(H).all() and np.isfinite(L).all() and np.isfinite(cl[k])):
        return None
    h, low = max(H), min(L)
    return 100 * (cl[k] - low) / (h - low) if h > low else np.nan


def refused_before(day, ndays):
    d0 = u(day)
    back = [day_of(d0 - 86400 * i) for i in range(1, ndays + 1)]
    return [d for d in back if (COIN, d) not in G.ALLOWED_CD]


def main():
    days = sorted(d for c, d in G.ALLOWED_CD if c == COIN)
    print('BTC allowed days in guard_v9g.ALLOWED_CD: %d (%s .. %s)' % (len(days), days[0], days[-1]))
    for nd, what in ((3, '3d window'), (7, '7d window'), (30, '30-day rank (1h, 4h, 24h)'), (90, '90-day rank (3d, 7d)')):
        r = refused_before(EX1_DAY, nd + 1)
        print('%s of %s reaches %d days back: %d refused by the guard, V0_1 read them raw: %s'
              % (what, EX1_DAY, nd + 1, len(r), ', '.join(r[:12]) + (' ...' if len(r) > 12 else '')))
    r90 = refused_before(EX1_DAY, 91)
    if not r90:
        print('no refused day in the 91 days before: proof part 1 does not hold')
    try:
        G.open_numbers(G.NUM + '/MID_%s.parquet' % COIN, COIN, r90[0] if r90 else EX1_DAY, ['t', 'mid'])
        print('open_numbers on a refused day: allowed (proof part 1 does not hold)')
    except Exception as exc:  # the guard's own refusal is the proof
        print('open_numbers on a refused day: %s: %s' % (type(exc).__name__, exc))
    pg, hi, lo, cl = px_minutes(EX1_DAY)
    for hhmm, want in (('12:04', 17.6), ('12:05', 30.9), ('12:06', 28.5)):
        p3 = place3(hi, lo, cl, 60, int(np.searchsorted(pg, u(EX1_DAY, hhmm))))
        print('Example 1 %s: test recount place3 = %s, Sleuth = %.1f, within 1 point: %s'
              % (hhmm, 'None' if p3 is None else '%.2f' % p3, want, p3 is not None and abs(p3 - want) <= 1.0))


if __name__ == '__main__':
    main()
