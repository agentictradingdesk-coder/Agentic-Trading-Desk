"""T3 (tester3, 2026-12-09): run() in-process on small inputs, for the planted faults x_run__mutmut_111 and 138.

test_real_receipt_fields_and_print covers them on the real store, but the planted-fault run does not take test_real_*;
this one replaces the reads and writes around run() so it runs anywhere. Types copy SWINGS_V0_1: t int64 unix s minute END,
prices and dials float64, point times int64 with -1 not known. The minute ending at 00:00 of the day belongs to the day before.
"""
import argparse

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


def test_extra_run_receipt_minutes_and_print(monkeypatch, capsys):
    """the receipt names 'minutes' = minutes of the asked day only (00:00 not counted), and run prints its summary"""
    cols = small_store()
    new = {f'{p}_t_{k}': np.array([-1, -1, D0], np.int64) for p in S.POINTS for k, _, _ in S.SIZES}
    seen = {}
    monkeypatch.setattr(S, 'plan_days', lambda coin, days: ([D], []))
    monkeypatch.setattr(S, 'read_days', lambda *a, **k: cols)
    monkeypatch.setattr(S, 'build', lambda c: new)
    monkeypatch.setattr(S, 'counts', lambda c, n, keep: (5, 0))
    monkeypatch.setattr(S, 'clock_mismatch', lambda *a: 0)
    monkeypatch.setattr(S, 'write_all', lambda *a: ('num.parquet', 6, 0))
    monkeypatch.setattr(S, 'write_receipt', lambda out, rec: seen.update(rec))
    args = argparse.Namespace(coin='BTC', days=D, out='unused', link=False)
    assert S.run(args) == 0
    assert seen['minutes'] == 2
    assert seen['points_not_known'] == len(S.POINTS) * len(S.SIZES)
    assert seen['lists_out_of_order_v0_1'] == 5 and seen['lists_out_of_order_v0_2'] == 0
    assert capsys.readouterr().out == 'BTC: 2 minutes, bad lists V0_1 5 -> V0_2 0, 6 lines, 0 links\n'
