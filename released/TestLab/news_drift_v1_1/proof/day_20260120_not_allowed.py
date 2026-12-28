"""Proof for the dispute on tests/test_news_drift_v1_1.py::test_real_generic_run_recounted.

The test runs the tool on SOL,HYPE for day 20260120 and wants exit 0. The guard's allowed list (guard_v8 loads ONLY
tool_v4/ALLOWED_DAYS.parquet, stamped sha16 8e1dfb3b42cdd117, 580 rows) does not hold that day for SOL or for HYPE, so the
tool must refuse it with exit 2 (ASK and V1.0: a day not in the guard's ALLOWED_CD is refused before any read), and
guard_v9g.prices refuses it too. No code can read that day and stay inside the guard.
This program reads the list file itself (plain pyarrow, no guard import) and prints why.
"""
import hashlib
import sys

import pyarrow.parquet as pq

LIST = ('${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/tool_v4/'
        'ALLOWED_DAYS.parquet')
DAY = '2026-01-20'
COINS = ('SOL', 'HYPE')


def main() -> int:
    with open(LIST, 'rb') as f:
        sha16 = hashlib.sha256(f.read()).hexdigest()[:16]
    t = pq.ParquetFile(LIST).read(columns=['coin', 'day'])
    pairs = set(zip((str(x) for x in t.column('coin').to_pylist()), (str(x) for x in t.column('day').to_pylist()), strict=True))
    days = sorted({d for _c, d in pairs})
    print(f'ALLOWED_DAYS.parquet sha16 {sha16} (guard_v8 stamp 8e1dfb3b42cdd117), {len(pairs)} coin-days, {len(days)} days')
    for c in COINS:
        print(f'({c}, {DAY}) allowed: {(c, DAY) in pairs}')
    before = [d for d in days if d < DAY][-3:]
    after = [d for d in days if d > DAY][:3]
    print(f'nearest allowed days: before {before}, after {after}')
    if any((c, DAY) in pairs for c in COINS):
        print('the day IS allowed for an asked coin: no dispute')
        return 1
    print(f'{DAY} is not allowed for {",".join(COINS)}: the tool must refuse it (exit 2), so the test asking exit 0 is wrong')
    return 0


if __name__ == '__main__':
    sys.exit(main())
