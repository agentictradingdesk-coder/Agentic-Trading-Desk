"""Proof for the dispute on tests/test_news_drift_v1_1.py::test_real_full_three_random_cells_recounted.

The test's control 2 recount computes state_of(s * e['prior_bps'], ...) for every direction-none event whose move_bps_60 is
measurable, and never leaves out an empty prior_bps. On the full run that raises TypeError (1 * None) inside the test, after
the tool exited 0 (.keeper/real_run.log, line 1084 of the test). The event in the log: ETH, checkpoint 15, t_first 1765324800
(2025-12-10 00:00Z), t_c 1765325700, prior_bps None, move_bps_60 -54.24.
The prior is the price change over (t_c - 900, t_c]. Its start bin ends at 1765324800 = 2025-12-10 00:00:00Z, which by the
guard's day edges (d0, d0+86400] belongs to 2025-12-09. That day is not in ALLOWED_DAYS.parquet for ETH, so guard_v9g.prices
refuses that price and no code can give a number for this prior, while the clock price and the 60 min price are both on
2025-12-10 (allowed), so the move is measurable. Ask Job 2 (control 1) and Example 1 ("empty values left out") leave out what
is not measurable: the test must skip events whose prior_bps is empty, as the tool does (state of an empty prior is unknown).
This program reads the list file itself (plain pyarrow, no guard import) and prints why.
"""
import sys
import time

import pyarrow.parquet as pq

LIST = ('${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/tool_v4/'
        'ALLOWED_DAYS.parquet')
COIN = 'ETH'
T_C = 1765325700
PRIOR_S = 900
DAY_S = 86400


def guard_day(t_end: int) -> str:
    """the day a bin ending at t_end belongs to: (d0, d0+86400]"""
    return time.strftime('%Y-%m-%d', time.gmtime(((t_end - 1) // DAY_S) * DAY_S))


def main() -> int:
    t = pq.ParquetFile(LIST).read(columns=['coin', 'day'])
    pairs = set(zip((str(x) for x in t.column('coin').to_pylist()), (str(x) for x in t.column('day').to_pylist()), strict=True))
    marks = {'prior start': T_C - PRIOR_S, 'clock': T_C, 'move 60 end': T_C + 3600}
    bad = []
    for name, x in marks.items():
        d = guard_day(x)
        ok = (COIN, d) in pairs
        print(f'{name}: bin end {x} ({time.strftime("%Y-%m-%d %H:%M:%SZ", time.gmtime(x))}) belongs to {d}, allowed for {COIN}: {ok}')
        if not ok:
            bad.append(name)
    if bad != ['prior start']:
        print('the prior is not the only refused price: no dispute')
        return 1
    print('only the prior start is on a refused day: prior_bps is empty while move_bps_60 is measurable, so the test must leave '
          'out empty prior_bps instead of computing 1 * None')
    return 0


if __name__ == '__main__':
    sys.exit(main())
