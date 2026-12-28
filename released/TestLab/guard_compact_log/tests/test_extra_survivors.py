"""T3 extra tests of guard_compact_log: kill the planted faults that survived the first T3 check, in process and without real data.

The planted-fault run leaves test_real_* out, so every function the real tests alone call (open_numbers, the command's main) is
also run here on planted files in tmp_path or with guard_v8 spied. Fixtures copied from tests/test_extra_inprocess.py (pytest
fixtures are not shared by import). Rules: guard_v8 check refuses a coin-day outside ALLOWED_CD when a coin is given, the numbers
day is (d0, d0+86400] (ask Job point 4: every refusal and the day edges as in V1_2), numbers metadata refuses unix times in
1.5e9..2.0e9 seconds with both ends in (V1_2 open_numbers_meta).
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


def test_extra_check_passes_the_coin_to_guard_v8(g):
    assert g.check(DAY, 'w', 'BTC') == DAY
    with pytest.raises(g.NotAllowedDay):
        g.check(DAY, 'w', 'ZZZQ')                     # allowed day, coin not in ALLOWED_CD: refused only if the coin reaches G8
    assert g.G8.check(DAY) == DAY
    with pytest.raises(g.NotAllowedDay):
        g.G8.check(DAY, 'w', 'ZZZQ')


def test_extra_path_root_and_default(g):
    assert g.path('BTC', DAY, 'L', root='/r') == '/r/coin=BTC/day=20251021/L.parquet'
    assert g.path('BTC', DAY) == f'{g.G8.TAB}/coin=BTC/day=20251021/SIZESPEED.parquet'
    assert g.G8.path('BTC', DAY, 'L', '/q') == '/q/coin=BTC/day=20251021/L.parquet'


def test_extra_open_cache_keeps_kw_and_coin(g, tmp_path):
    f = tmp_path / 'c.parquet'
    pq.write_table(pa.table({'a': pa.array([1, 2], pa.int64()), 'b': ['x', 'y']}), f)
    X = g.open_cache(str(f), DAY, 'BTC', columns=['a'])
    assert list(X.columns) == ['a'] and X.a.tolist() == [1, 2]
    assert list(g.open_cache(str(f), DAY, 'BTC').columns) == ['a', 'b']
    with pytest.raises(g.NotAllowedDay):
        g.open_cache(str(f), DAY, 'ZZZQ')
    Y = g.G8.open_cache(str(f), DAY, 'BTC', columns=['b'])
    assert list(Y.columns) == ['b']


def test_extra_meta_upper_unix_edge_refused(g, tmp_path):
    for nm, v in (('top', 2_000_000_000), ('low', 1_500_000_000), ('mstop', 2_000_000_000_000), ('mslow', 1_500_000_000_000)):
        root = tmp_path / nm / 'numbers'
        (root / 'SIZESPEED_V0_11').mkdir(parents=True)
        pq.write_table(pa.table({'v': pa.array([v], pa.int64())}), root / 'SIZESPEED_V0_11' / 'KINDS_BTC.parquet')
        with pytest.raises(g.NotMetadata, match=r'^REFUSED: holds unix times in its values \(column v\) \(guard_v9g.open_numbers_meta\)$'):
            g.open_numbers_meta('SIZESPEED_V0_11', 'BTC', str(root))


def test_extra_open_table_default_layer(g, monkeypatch):
    seen = []

    def spy(*a):
        seen.append(a)
        return 'T'
    monkeypatch.setattr(g.G8, 'open_table', spy)
    assert g.open_table('BTC', DAY) == 'T'
    assert g.open_table('ETH', DAY, 'L', ['x'], [('a', '=', 1)], '/r') == 'T'
    assert seen == [('BTC', DAY, 'SIZESPEED', None, None, None), ('ETH', DAY, 'L', ['x'], [('a', '=', 1)], '/r')]


def _numbers(tmp_path):
    f = tmp_path / 'num.parquet'
    t = pa.array([D0 - 1, D0, D0 + 1, D0 + 43200, D0 + 86400, D0 + 86401], pa.int64())
    pq.write_table(pa.table({'t': t, 'a': pa.array(range(6), pa.float64()), 'b': pa.array(range(10, 16), pa.int64())}), f)
    return str(f)


def test_extra_open_numbers_day_edges_planted(g, tmp_path):
    f = _numbers(tmp_path)
    X = g.open_numbers(f, 'BTC', DAY, ['a'])
    assert list(X.columns) == ['t', 'a'] and X.t.tolist() == [D0 + 1, D0 + 43200, D0 + 86400] and X.a.tolist() == [2.0, 3.0, 4.0]
    Y = g.open_numbers(f, 'BTC', '20251021', ['t', 'b'])
    assert list(Y.columns) == ['t', 'b'] and Y.b.tolist() == [12, 13, 14]
    Z = g.open_numbers(f, 'BTC', DAY)
    assert list(Z.columns) == ['t', 'a', 'b'] and Z.t.tolist() == [D0 + 1, D0 + 43200, D0 + 86400]
    W = g.G8.open_numbers(f, 'BTC', DAY, ['b', 'a'])
    assert list(W.columns) == ['t', 'b', 'a'] and len(W) == 3
    with pytest.raises(g.NotAllowedDay):
        g.open_numbers(f, 'BTC', REFUSED)
    with pytest.raises(g.NotAllowedDay):
        g.open_numbers(f, 'ZZZQ', DAY)


def test_extra_command_main_spied(G, g, monkeypatch, capsys):
    import guard_open_check as C
    seen = []

    def spy(*a):
        g.G8.check(a[1], 'spy', a[0])                 # the real open_table checks the coin-day first
        seen.append(a)
        return 'T'
    monkeypatch.setattr(g.G8, 'open_table', spy)
    monkeypatch.setitem(sys.modules, 'guard_v9g', g)
    assert C.main(['--coin', 'BTC', '--day', DAY]) == 0
    out, err = capsys.readouterr()
    assert seen == [('BTC', DAY, 'SIZESPEED', None, None, None)]
    assert out == g.CURRENT + '\n' and err == '' and g.CURRENT.startswith(g.LOGD + '/')
    monkeypatch.setattr(g, '_PROC', g._Proc())
    assert C.main(['--coin', 'BTC', '--day', REFUSED]) == 2
    out, err = capsys.readouterr()
    assert err.startswith('REFUSED: a day that is not one of the ') and err.endswith('\n') and out == g.CURRENT + '\n'
    assert len(seen) == 1

    def sup(*a):
        raise g.Superseded('REFUSED: other')
    monkeypatch.setattr(g.G8, 'open_table', sup)
    monkeypatch.setattr(g, '_PROC', g._Proc())
    assert C.main(['--day', DAY, '--coin', 'BTC']) == 2
    out, err = capsys.readouterr()
    assert err == 'REFUSED: other\n' and out == g.CURRENT + '\n'
    assert C.main(['--coin', 'BTC']) == 2
    out, err = capsys.readouterr()
    assert out == '' and err == C.USAGE + '\n'
