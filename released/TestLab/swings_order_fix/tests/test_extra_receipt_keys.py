"""T3 (tester3, 2026-12-09): run() in-process, for the planted faults x_run__mutmut_111 and 138.

The receipt must name 'days_out' (the asked days written) and 'secs' (the run's own time, end minus start). Reads and writes
around run() are replaced so it runs anywhere; types copy SWINGS_V0_1 (t int64 unix s minute END, prices float64, point
times int64 with -1 not known). The minute ending at 00:00 of the day belongs to the day before.
"""
import argparse
import types

import numpy as np

import swings_order_fix as S

D = '20260102'
D0 = 1767312000  # 2026-01-02 00:00Z


def small_store():
    """three minutes: 00:00 (day before), 00:01 and 00:02 (day D), every column run() needs"""
    t = np.array([D0, D0 + 60, D0 + 120], np.int64)
    cols = {'t': t, 'close': np.array([10.0, 11.0, 12.0]), 'high': np.array([10.5, 11.5, 12.5]),
            'low': np.array([9.5, 10.5, 11.5])}
    for k, _, _ in S.SIZES:
        for x in S.DIALS:
            cols[f'{x}_{k}'] = np.ones(3)
        for p in S.POINTS:
            cols[f'{p}_px_{k}'] = np.full(3, 10.0)
            cols[f'{p}_t_{k}'] = np.full(3, D0 - 600, np.int64)
    return cols


def fake_clock(times):
    """a stand-in time module whose monotonic() gives the listed times, then keeps the last"""
    left = list(times)

    def monotonic():
        return left.pop(0) if len(left) > 1 else left[0]
    return types.SimpleNamespace(monotonic=monotonic)


def test_extra_receipt_days_out_and_secs(monkeypatch):
    """the receipt has days_out = number of asked days, and secs = end time minus start time"""
    cols = small_store()
    new = {f'{p}_t_{k}': np.array([-1, -1, D0], np.int64) for p in S.POINTS for k, _, _ in S.SIZES}
    seen = {}
    monkeypatch.setattr(S, 'plan_days', lambda *a, **k: ([D], []))
    monkeypatch.setattr(S, 'read_days', lambda *a, **k: cols)
    monkeypatch.setattr(S, 'build', lambda *a, **k: new)
    monkeypatch.setattr(S, 'counts', lambda *a, **k: (0, 0))
    monkeypatch.setattr(S, 'clock_mismatch', lambda *a, **k: 0)
    monkeypatch.setattr(S, 'write_all', lambda *a, **k: ('num.parquet', 1, 0))
    monkeypatch.setattr(S, 'write_receipt', lambda out, rec: seen.update(rec))
    monkeypatch.setattr(S, 'time', fake_clock([100.0, 102.5]))
    args = argparse.Namespace(coin='BTC', days=D, out='unused', link=False)
    assert S.run(args) == 0
    assert seen['days_in'] == 1
    assert seen['days_out'] == 1
    assert seen['secs'] == 2.5
