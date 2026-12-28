"""T3 extra tests of guard_compact_log: prices and metadata_rows, which only test_real_* called, run here on planted files in tmp_path
and with guard_v8 spied, so the planted-fault run (which leaves test_real_* out) reaches them.

Rules (ask Job point 4: every refusal and the day edges as in V1_2; guard_v8.py docstring lines 6 to 8): price bin i ends at
G0 + 3 (i + 1); prices(coin, t_from, t_to) returns the bins ending in (t_from, t_to] and their prices; a bin ending at x belongs to the
day of x - 1 s; any bin in a coin-day not allowed raises NotAllowedDay before the file is read. metadata_rows gives the row count of
<root>/coin=<c>/day=<YYYYMMDD>/<layer>.parquet after the coin-day check. Fixtures copied from tests/test_extra_survivors.py.
"""
import builtins
import importlib
import io
import os
import sys
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq
import pytest

DAY = '2025-10-21'
D0 = 1761004800                      # 2025-10-21T00:00:00Z
REFUSED = '2026-11-30'
HOOKED = [(pq, 'read_table'), (pq, 'ParquetFile'), (pq, 'read_schema'), (pq, 'read_metadata'), (pq, 'read_pandas'),
          (pq, 'ParquetDataset'), (pd, 'read_parquet'), (np, 'load'), (builtins, 'open'), (io, 'open'), (os, 'listdir'),
          (os, 'scandir'), (ds, 'dataset')]
FLAGS = ('_guard_v9_on', '_guard_v9g_on')


@pytest.fixture(scope='module')
def G():
    for m in ('guard_v9g', 'guard_v8'):
        sys.modules.pop(m, None)
    saved = [(o, n, getattr(o, n)) for o, n in HOOKED]
    had_env = 'GUARD_V9_RUNID' in os.environ
    g = importlib.import_module('guard_v9g')
    header = g.CURRENT
    proc = g._PROC
    try:
        yield SimpleNamespace(mod=g, header=header, proc=proc)
    finally:
        proc.foot = True
        for o, n, f in saved:
            setattr(o, n, f)
        for fl in FLAGS:
            if hasattr(builtins, fl):
                delattr(builtins, fl)
        for m in ('guard_v9g', 'guard_v8'):
            sys.modules.pop(m, None)
        if not had_env:
            os.environ.pop('GUARD_V9_RUNID', None)
        if header and os.path.isfile(header):
            with open(header, encoding='utf-8') as fh:
                mine = all(f'"p":{os.getpid()},' in x for x in fh.read().splitlines())
            if mine:
                os.remove(header)


@pytest.fixture
def g(G, tmp_path, monkeypatch):
    monkeypatch.setattr(G.mod, 'LOGD', str(tmp_path / 'openlog'))
    monkeypatch.setattr(G.mod, '_PROC', G.mod._Proc())
    return G.mod


def _px(tmp_path, g):
    """PX_BTC.npy whose value at bin i is i + 0.5, long enough to hold every bin of 2025-10-21 and the day after."""
    i_end = (D0 + 2 * 86400 - g.G8.G0) // 3 + 10
    np.save(tmp_path / 'PX_BTC.npy', np.arange(i_end, dtype=float) + 0.5)
    return str(tmp_path)


def test_extra_prices_planted_bins_and_values(g, tmp_path):
    pxd = _px(tmp_path, g)
    i0 = (D0 - g.G8.G0) // 3
    ends, p = g.prices('BTC', D0, D0 + 30, pxd)
    assert ends.tolist() == [D0 + 3 * k for k in range(1, 11)]
    assert p.dtype == np.float64 and p.tolist() == [i0 + k + 0.5 for k in range(10)]
    ends, p = g.prices('BTC', str(D0 + 86400 - 6), float(D0 + 86400), pxd)   # the bin ending at 24:00 is the day it ends
    assert ends.tolist() == [D0 + 86400 - 3, D0 + 86400] and len(p) == 2
    assert p.tolist() == [(D0 + 86400 - g.G8.G0) // 3 - 2 + 0.5, (D0 + 86400 - g.G8.G0) // 3 - 1 + 0.5]
    with pytest.raises(g.RawAllDays):                                  # guard_v8 alone is a raw PX_ read, refused by the hook
        g.G8.prices('BTC', D0, D0 + 30, pxd)


def test_extra_prices_refused_before_read(g, tmp_path):
    pxd = _px(tmp_path, g)
    r0 = int(pd.Timestamp(REFUSED, tz='UTC').timestamp())
    for f in (g.prices, g.G8.prices):
        with pytest.raises(g.NotAllowedDay, match=r'^REFUSED: the price range reaches 1 day\(s\) that are not allowed; caller '):
            f('BTC', r0, r0 + 30, pxd)
        with pytest.raises(g.NotAllowedDay, match=r'^REFUSED: the price range reaches 1 day\(s\) that are not allowed; caller '):
            f('ZZZQ', D0, D0 + 30, str(tmp_path / 'none'))       # coin not allowed: refused, no file looked for


def test_extra_prices_passes_args_and_default_dir(g, monkeypatch):
    seen = []

    def spy(*a):
        seen.append(a)
        return 'P'
    monkeypatch.setattr(g.G8, 'prices', spy)
    assert g.prices('BTC', D0, D0 + 30) == 'P'
    assert g.prices('ETH', D0 + 3, D0 + 9, '/x') == 'P'
    assert seen == [('BTC', D0, D0 + 30, g.G8.PXD), ('ETH', D0 + 3, D0 + 9, '/x')]


def test_extra_metadata_rows_planted(g, tmp_path):
    root = tmp_path / 'TABLE'
    (root / 'coin=BTC' / 'day=20251021').mkdir(parents=True)
    pq.write_table(pa.table({'a': pa.array([1, 2, 3], pa.int64())}), root / 'coin=BTC' / 'day=20251021' / 'L.parquet')
    pq.write_table(pa.table({'a': pa.array([1, 2], pa.int64())}), root / 'coin=BTC' / 'day=20251021' / 'SIZESPEED.parquet')
    assert g.metadata_rows('BTC', DAY, 'L', str(root)) == 3
    assert g.metadata_rows('BTC', '20251021', root=str(root)) == 2
    assert g.G8.metadata_rows('BTC', DAY, 'L', str(root)) == 3
    with pytest.raises(g.NotAllowedDay):
        g.metadata_rows('ZZZQ', DAY, 'L', str(root))
    with pytest.raises(g.NotAllowedDay):
        g.metadata_rows('BTC', REFUSED, 'L', str(root))


def test_extra_metadata_rows_passes_args(g, monkeypatch):
    seen = []

    def spy(*a):
        seen.append(a)
        return 7
    monkeypatch.setattr(g.G8, 'metadata_rows', spy)
    assert g.metadata_rows('BTC', DAY) == 7
    assert g.metadata_rows('ETH', DAY, 'L', '/r') == 7
    assert seen == [('BTC', DAY, 'SIZESPEED', None), ('ETH', DAY, 'L', '/r')]
