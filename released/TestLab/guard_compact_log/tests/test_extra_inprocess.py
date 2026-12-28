"""T3 extra tests of guard_compact_log: the guard imported IN this process, so the line count and planted faults see its code.

The guard hooks builtins.open, io.open, os.listdir, os.scandir, numpy.load and pyarrow / pandas readers when it is imported.
The module fixture saves every one of them first and puts them back at its end (and removes the guard's flags and modules), so the
other test files run unhooked. Each test sends the log to its own temp folder (LOGD set on the module) with a fresh per-process record
(_PROC), and reads the lines back. Line kinds and keys: ask Job point 2 and ruling guard_compact_log_2 points 2 to 7.
Real stores only where the guard reads data: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE (TABLE, numbers, the PX price file).
Adapted from guard_hourly_log tests/test_extra_inprocess.py (its parent edition V1_2).
"""
import builtins
import hashlib
import importlib
import io
import json
import multiprocessing.util as MU
import os
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq
import pytest

ONE = '${DATA_DRIVE}/LAB_DATA/ONE_PLACE'
TAB = ONE + '/TABLE'
NUMF = ONE + '/numbers/NUM_BTC_dim6_forced.parquet'
DAY = '2025-10-21'
D0 = 1761004800                      # 2025-10-21T00:00:00Z
REFUSED = '2026-11-30'
HOOKED = [(pq, 'read_table'), (pq, 'ParquetFile'), (pq, 'read_schema'), (pq, 'read_metadata'), (pq, 'read_pandas'),
          (pq, 'ParquetDataset'), (pd, 'read_parquet'), (np, 'load'), (builtins, 'open'), (io, 'open'), (os, 'listdir'),
          (os, 'scandir'), (ds, 'dataset')]
FLAGS = ('_guard_v9_on', '_guard_v9g_on')
RX_T = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$')


def _read(p):
    with open(p, encoding='utf-8') as fh:
        return [json.loads(x) for x in fh.read().splitlines()]


@pytest.fixture(scope='module')
def G():
    for m in ('guard_v9g', 'guard_v8'):
        sys.modules.pop(m, None)
    saved = [(o, n, getattr(o, n)) for o, n in HOOKED]
    had_env = 'GUARD_V9_RUNID' in os.environ
    builtins._guard_v9_on = True                     # another guard already on: the import is refused before anything is hooked
    try:
        with pytest.raises(ImportError, match='another guard hook'):
            importlib.import_module('guard_v9g')
    finally:
        del builtins._guard_v9_on
        sys.modules.pop('guard_v9g', None)
    assert [getattr(o, n) for o, n, _ in saved] == [f for _, _, f in saved]
    g = importlib.import_module('guard_v9g')
    header = g.CURRENT
    proc = g._PROC
    try:
        yield SimpleNamespace(mod=g, header=header, proc=proc)
    finally:
        proc.foot = True                              # no footer from atexit / Finalize into src/OPENLOG_V9 after the tests
        for o, n, f in saved:
            setattr(o, n, f)
        for fl in FLAGS:
            if hasattr(builtins, fl):
                delattr(builtins, fl)
        for m in ('guard_v9g', 'guard_v8'):
            sys.modules.pop(m, None)
        if not had_env:
            os.environ.pop('GUARD_V9_RUNID', None)
        if header and os.path.isfile(header) and all(x['p'] == os.getpid() for x in _read(header)):
            os.remove(header)


@pytest.fixture
def log(G, tmp_path, monkeypatch):
    d = tmp_path / 'openlog'
    monkeypatch.setattr(G.mod, 'LOGD', str(d))
    monkeypatch.setattr(G.mod, '_PROC', G.mod._Proc())

    def lines(kinds='ox'):
        if not d.is_dir():
            return []
        out = []
        for n in sorted(os.listdir(d)):
            out += _read(d / n)
        return [x for x in out if x['k'] in kinds]
    return lines


def last(log, kinds='ox'):
    r = dict(log(kinds)[-1])
    assert r.pop('p') == os.getpid() and RX_T.match(r.pop('t'))
    return r


# ---------------- import, header, hooks ----------------
def test_extra_import_writes_header_and_hooks(G):
    g = G.mod
    assert builtins._guard_v9_on is True and builtins._guard_v9g_on is True
    assert builtins.open.__wrapped_v9__ is not None and io.open is builtins.open
    assert pq.read_table.__wrapped_v9__ and np.load.__wrapped_v9__ and os.listdir.__wrapped_v9__ and ds.dataset.__wrapped_v9__
    assert pd.read_parquet.__wrapped_v9__ and pq.ParquetFile.__wrapped_v9__ and pq.read_schema.__wrapped_v9__
    assert pq.read_metadata.__wrapped_v9__ and os.scandir.__wrapped_v9__ and pq.read_pandas.__wrapped_v9__ and pq.ParquetDataset.__wrapped_v9__
    assert G.header is not None and G.header.endswith('.jsonl')
    assert os.path.dirname(G.header) == os.path.dirname(os.path.abspath(g.__file__)) + '/OPENLOG_V9'
    mine = [x for x in _read(G.header) if x['p'] == os.getpid()]
    h = mine[0]
    assert list(h) == ['k', 't', 'p', 'r', 'g', 'prog', 'sha'] and h['k'] == 'h' and h['g'] == 'guard_v9g'
    assert h['r'] == os.environ['GUARD_V9_RUNID'] == g.RUN_ID and RX_T.match(h['t'])
    assert (h['prog'], h['sha']) == g._prog() and G.proc.prog == h['prog'] and G.proc.head is True
    assert os.path.basename(G.header) == f"{os.path.splitext(h['prog'])[0]}_{h['t'][:13].replace('-', '')}.jsonl"
    assert len([x for x in mine if x['k'] == 'h']) == 1
    assert g.ROWS == [] and g.MAX_LINE == 1000 and g.ONE == ONE + '/'


def test_extra_install_twice_changes_nothing(G):
    before = builtins.open
    G.mod._install()
    assert builtins.open is before


def test_extra_install_hooks_read_parquet_and_finalize(G, tmp_path):
    g = G.mod
    f = tmp_path / 'plain.parquet'
    pq.write_table(pa.table({'a': pa.array([5, 6], pa.int64())}), f)
    assert pd.read_parquet(f, columns=['a']).a.tolist() == [5, 6]
    fins = [x for x in MU._finalizer_registry.values() if getattr(x, '_callback', None) is g.flush]
    assert len(fins) == 1 and fins[0]._key[0] == 100


# ---------------- the per-process record ----------------
def test_extra_mine_new_process(G, monkeypatch):
    g = G.mod
    old = g._Proc()
    old.pid = -1
    old.head = True
    monkeypatch.setattr(g, '_PROC', old)
    P = g._mine()
    assert P is not old and P is g._PROC and P.pid == os.getpid()
    assert (P.prog, P.head, P.foot, P.n, P.seen, P.files, P.cd) == ('', False, False, 0, set(), set(), set())
    assert g._mine() is P


def test_extra_now_form(G):
    assert RX_T.match(G.mod._now())


def test_extra_store(G):
    s = G.mod._store
    assert s(f'{TAB}/coin=BTC/day=20251021/SIZESPEED.parquet') == 'TABLE'
    assert s(f'{TAB}/coin=BTC/day=<not allowed>/SIZESPEED.parquet') == 'TABLE'
    assert s(f'{ONE}/numbers/SIZESPEED_V0_9/coin=BTC/day=20251021/x.parquet') == 'numbers/SIZESPEED_V0_9'
    assert s(f'{ONE}/numbers/A/B/C/f.parquet') == 'numbers/A'
    assert s(NUMF) == 'numbers'
    assert s(f'{ONE}/a/b/c/f') == 'a/b/c'
    assert s(f'{ONE}/f') == ''
    assert s('${DATA_DRIVE}/LAB_DATA/ONE_PLACEX/f') == '${DATA_DRIVE}/LAB_DATA/ONE_PLACEX'
    assert s('/other/x/f') == '/other/x' and s('') == '' and s('rel/f') == 'rel'


def test_extra_line_form_and_cut(G):
    g = G.mod
    assert g._line({'k': 'o', 'a': 1, 'b': 'x y'}) == b'{"k":"o","a":1,"b":"x y"}\n'
    o = {'k': 'x', 't': 'T', 'why': 'w' * 2000}
    b = g._line(o)
    assert len(b) == 1000 and b.endswith(b'"}\n') and json.loads(b)['why'] == 'w' * (1000 - 1 - len(b'{"k":"x","t":"T","why":""}'))
    b = g._line({'k': 'x', 'why': 'é' * 900})
    assert len(b) <= 1000 and b.endswith(b'\n') and ('é' * 900).startswith(json.loads(b)['why'])
    fit = {'k': 'x', 'why': 'q' * (1000 - 1 - len(b'{"k":"x","why":""}'))}
    assert len(g._line(dict(fit))) == 1000 and json.loads(g._line(dict(fit)))['why'] == fit['why']
    big = {'k': 'x', 's': 'S' * 1200, 'why': 'abc'}
    b = g._line(big)
    assert json.loads(b) == {'k': 'x', 's': 'S' * 1200, 'why': ''}
    nowhy = {'k': 'o', 's': 'S' * 1200}
    assert g._line(nowhy) == json.dumps(nowhy, separators=(',', ':')).encode() + b'\n'


def test_extra_head_once_and_footer_once(G, log):
    g = G.mod
    P = g._mine()
    assert g.flush() == g.CURRENT and g.CURRENT.startswith(g.LOGD + '/')
    a = log('hf')
    assert [x['k'] for x in a] == ['h', 'f'] and a[0]['t'] == a[1]['t']
    assert list(a[1]) == ['k', 't', 'p', 'n', 'files', 'cd'] and (a[1]['n'], a[1]['files'], a[1]['cd']) == (0, 0, 0)
    assert P.head and P.foot
    assert g.flush() == g.CURRENT and len(log('hf')) == 2
    g._head(P)
    g._head()
    assert len(log('hf')) == 2


def test_extra_hour_and_logpath(G, monkeypatch):
    g = G.mod
    assert g._hour('2030-01-02T15:59:59Z') == '20300102T15'
    monkeypatch.setattr(g, 'LOGD', '/L')
    assert g._logpath('abc.py', '2030-01-02T16:00:01Z') == '/L/abc_20300102T16.jsonl'
    assert g._logpath('a.b.py', '2030-01-02T16:00:01Z') == '/L/a.b_20300102T16.jsonl'


def test_extra_append_one_write_per_line(G, log, monkeypatch):
    g = G.mod
    P = SimpleNamespace(prog='p.py')
    g._append(b'{"a":1}\n', '2030-01-02T15:00:00Z', P)
    g._append(b'{"a":2}\n', '2030-01-02T15:59:59Z', P)
    g._append(b'{"a":3}\n', '2030-01-02T16:00:00Z', P)
    p = Path(g.LOGD) / 'p_20300102T15.jsonl'
    assert p.read_bytes() == b'{"a":1}\n{"a":2}\n'
    assert (Path(g.LOGD) / 'p_20300102T16.jsonl').read_bytes() == b'{"a":3}\n'
    assert g.CURRENT == str(Path(g.LOGD) / 'p_20300102T16.jsonl') and g._depth() == 0
    seen = []
    real_open = os.open

    def spy(path, flags, mode=0o777):
        seen.append((flags, mode, g._depth()))
        return real_open(path, flags, mode)
    monkeypatch.setattr(os, 'open', spy)
    g._append(b'{"a":4}\n', '2030-01-02T15:00:00Z', P)
    assert seen == [(os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644, 1)]
    assert p.read_bytes() == b'{"a":1}\n{"a":2}\n{"a":4}\n'


def test_extra_log_lines_keys_and_masking(G, log):
    g = G.mod
    g._log(f'{TAB}/coin=BTC/day=20261130/SIZESPEED.parquet', 'BTC', REFUSED, False, f'no {REFUSED} here', 'raw')
    r = log()[-1]
    assert list(r) == ['k', 't', 'p', 's', 'c', 'd', 'v', 'why']
    assert last(log) == {'k': 'x', 's': 'TABLE', 'c': 'BTC', 'd': 'not allowed', 'v': 'raw', 'why': 'no <date> here'}
    g._log('/a/2025-10-21/f', None, None, False, 'x', 'raw')
    assert last(log) == {'k': 'x', 's': '/a/<date>', 'c': '', 'd': '', 'v': 'raw', 'why': 'x'}
    g._log('/a/2025-10-21/f', None, None, False, 'x', 'raw')
    assert len(log('x')) == 3
    g._log('/a/2025-10-21/f', 'BTC', DAY, True, 'ok 2025-10-21', 'guard')
    r = log()[-1]
    assert list(r) == ['k', 't', 'p', 's', 'c', 'd', 'v']
    assert last(log) == {'k': 'o', 's': '/a/2025-10-21', 'c': 'BTC', 'd': DAY, 'v': 'guard'}
    g._log('/a/2025-10-21/g', 'BTC', DAY, True, 'ok', 'guard')
    assert len(log('o')) == 1
    g._log('/a/2025-10-21/g', 'BTC', DAY, True, 'ok', 'raw')
    g._log('/a/2025-10-21/g', 'ETH', DAY, True, 'ok', 'raw')
    g._log('/a/2025-10-21/g', 'ETH', '2025-10-24', True, 'ok', 'raw')
    g._log('/b/g', 'ETH', '2025-10-24', True, 'ok', 'raw')
    assert [(x['s'], x['c'], x['d'], x['v']) for x in log('o')] == [('/a/2025-10-21', 'BTC', DAY, 'guard'), ('/a/2025-10-21', 'BTC', DAY, 'raw'),
                                                                     ('/a/2025-10-21', 'ETH', DAY, 'raw'), ('/a/2025-10-21', 'ETH', '2025-10-24', 'raw'),
                                                                     ('/b', 'ETH', '2025-10-24', 'raw')]
    g._log('/a/2025-10-21/f', None, '', True, 'ok', 'raw')
    assert last(log)['d'] == '' and last(log)['c'] == ''
    g._log('', 'BTC', 'd', False, 'r', 'guard')
    assert last(log)['d'] == 'not allowed'
    P = g._mine()
    assert P.n == 11 and len(P.files) == 6
    assert P.cd == {('BTC', 'not allowed'), ('', ''), ('BTC', DAY), ('ETH', DAY), ('ETH', '2025-10-24')}
    g.flush()
    assert last(log, 'f') == {'k': 'f', 'n': 11, 'files': 6, 'cd': 5}
    assert [x['k'] for x in log('hoxf')][0] == 'h' and len(log('h')) == 1


def test_extra_log_long_reason_line_fits(G, log):
    g = G.mod
    g._log('/a/f', 'BTC', 'd', False, 'r' * 3000, 'raw')
    p = Path(g.CURRENT)
    raw = p.read_bytes().splitlines(keepends=True)[-1]
    assert len(raw) == 1000 and json.loads(raw)['why'].startswith('rrr')


def test_extra_prog_sha_failure_gives_empty(G, monkeypatch):
    g = G.mod

    def boom(*a):
        raise OSError('no')
    monkeypatch.setattr(g, 'hashlib', SimpleNamespace(sha256=boom))
    name, s = g._prog()
    assert s == '' and name and g._depth() == 0


def test_extra_prog_env_name(G, monkeypatch, tmp_path):
    g = G.mod
    f = tmp_path / 'prog_x.py'
    f.write_bytes(b'print(1)\n')
    monkeypatch.setenv('GUARD_V9_PROG', str(f))
    assert g._prog() == ('prog_x.py', hashlib.sha256(b'print(1)\n').hexdigest()[:16])
    monkeypatch.setenv('GUARD_V9_PROG', str(tmp_path / 'missing.py'))
    assert g._prog() == ('missing.py', '')


def test_extra_prog_from_main_module(G, monkeypatch, tmp_path):
    g = G.mod
    f = tmp_path / 'main_y.py'
    f.write_bytes(b'x = 2\n')
    monkeypatch.delenv('GUARD_V9_PROG', raising=False)
    monkeypatch.setattr(sys.modules['__main__'], '__file__', str(f), raising=False)
    assert g._prog() == ('main_y.py', hashlib.sha256(b'x = 2\n').hexdigest()[:16])
    monkeypatch.delattr(sys.modules['__main__'], '__file__')
    assert g._prog()[0] == os.path.basename(g._main)


def test_extra_header_names_program_and_run(G, log, monkeypatch, tmp_path):
    g = G.mod
    f = tmp_path / 'my_prog.py'
    f.write_bytes(b'pass\n')
    monkeypatch.setenv('GUARD_V9_PROG', str(f))
    monkeypatch.setenv('GUARD_V9_RUNID', 'run_abc')
    g._log('/a/f', 'BTC', DAY, True, 'ok', 'raw')
    h = log('h')[0]
    assert h['prog'] == 'my_prog.py' and h['r'] == 'run_abc' and h['sha'] == hashlib.sha256(b'pass\n').hexdigest()[:16]
    assert os.path.basename(g.CURRENT) == f"my_prog_{h['t'][:13].replace('-', '')}.jsonl"
    monkeypatch.delenv('GUARD_V9_RUNID')
    monkeypatch.setattr(g, '_PROC', g._Proc())
    g._head()
    assert log('h')[-1]['r'] == g.RUN_ID


def test_extra_forms(G, monkeypatch):
    g = G.mod
    F, ap = g._forms('a/../b')
    assert ap == os.path.abspath('b') and F[0] == 'a/../b' and len(F) == len(set(F))

    def boom(p):
        raise OSError('x')
    monkeypatch.setattr(os.path, 'realpath', boom)
    F, ap = g._forms('q')
    assert F == ['q', os.path.abspath('q')]


# ---------------- the judge ----------------
def test_extra_judge_kinds(G, log):
    g = G.mod
    assert g._judge(5) is None and log() == []
    assert g._judge(['/a', '/b']) is None and log() == []
    with pytest.raises(g.Superseded, match=r'^REFUSED: a withdrawn store \(gate_v3 R3 list\)$'):
        g._judge('/x/PQ5/f.parquet')
    assert last(log) == {'k': 'x', 's': '/x/PQ5', 'c': '', 'd': '', 'v': 'raw', 'why': 'withdrawn store'}
    with pytest.raises(g.Superseded):
        g._judge(['/ok', '/x/EV85F/f'])
    p = f'{TAB}/coin=BTC/day=20251021/SIZESPEED.parquet'
    assert g._judge(p) is None
    assert last(log) == {'k': 'o', 's': 'TABLE', 'c': 'BTC', 'd': DAY, 'v': 'raw'}
    with pytest.raises(g.NotAllowedDay, match=rf'^REFUSED: a TABLE coin-day that is not one of the {len(g.ALLOWED)} allowed days \(open-log hook\)$'):
        g._judge(f'{TAB}/coin=BTC/day=20261130/SIZESPEED.parquet')
    assert last(log) == {'k': 'x', 's': 'TABLE', 'c': 'BTC', 'd': 'not allowed', 'v': 'raw', 'why': 'coin-day not allowed'}
    with pytest.raises(g.NotAllowedDay, match=r'^REFUSED: listing the TABLE days \(open-log hook\)$'):
        g._judge(TAB)
    assert last(log) == {'k': 'x', 's': '', 'c': '', 'd': '', 'v': 'raw', 'why': 'listing of TABLE days'}
    with pytest.raises(g.NotAllowedDay):
        g._judge(TAB + '/coin=BTC/')
    with pytest.raises(g.RawAllDays, match=r'^REFUSED: a file of the numbers store or PX_ read without the guard; use guard_v9g.open_numbers / open_numbers_meta / prices$'):
        g._judge(NUMF)
    assert last(log) == {'k': 'x', 's': 'numbers', 'c': '', 'd': '', 'v': 'raw', 'why': 'all-days file read without the guard'}
    with g._guard('BTC', DAY):
        assert g._judge('/d/PX_BTC.npy') is None
    assert last(log) == {'k': 'o', 's': '/d', 'c': 'BTC', 'd': DAY, 'v': 'guard'}
    n = len(log())
    assert g._judge(b'/plain/file') is None and g._judge(Path('/plain/x')) is None and len(log()) == n


def test_extra_guard_context_nesting(G):
    g = G.mod
    assert not g._inguard()
    with g._guard('ETH', 'd1'):
        assert g._inguard() and g._tl.coin == 'ETH' and g._tl.day == 'd1'
        with g._guard():
            assert g._tl.g == 2 and g._tl.coin == ''
        assert g._tl.g == 1
    assert not g._inguard() and g._depth() == 0


def test_extra_hooked_readers(G, log, tmp_path):
    g = G.mod
    f = tmp_path / 'w.txt'
    with open(f, 'w') as fh:
        fh.write('a')
    assert log() == []
    with open(f) as fh:
        assert fh.read() == 'a'
    assert g._rmode((str(f), 'rb'), {}) is True and g._rmode((str(f),), {'mode': 'a'}) is False and g._rmode((str(f),), {}) is True
    assert g._rmode((str(f), 'r+'), {}) is False and g._rmode((str(f), 'x'), {}) is False and g._rmode((str(f), 'w'), {}) is False
    cwd = os.getcwd()
    try:
        os.chdir(tmp_path)
        assert 'w.txt' in os.listdir()
        assert 'w.txt' in [e.name for e in os.scandir()]
    finally:
        os.chdir(cwd)
    with pytest.raises(g.NotAllowedDay):
        os.listdir(TAB)
    with pytest.raises(g.NotAllowedDay):
        pq.ParquetFile(f'{TAB}/coin=BTC/day=20261130/SIZESPEED.parquet')
    with pytest.raises(g.NotAllowedDay):
        pd.read_parquet(path=f'{TAB}/coin=BTC/day=20261130/SIZESPEED.parquet', columns=['minute_t'])
    with pytest.raises(g.RawAllDays):
        np.load('/d/PX_BTC.npy')
    assert g._depth() == 0


def test_extra_wrap_default_and_mode(G, log):
    g = G.mod
    seen = []

    def f(*a, **k):
        seen.append((a, k, g._depth()))
        return 'r'
    w = g._wrap(f, default=TAB)
    assert w.__wrapped_v9__ is f
    with pytest.raises(g.NotAllowedDay):
        w()
    assert seen == []
    w2 = g._wrap(f, g._rmode)
    assert w2(TAB, 'w') == 'r' and seen[-1] == ((TAB, 'w'), {}, 1)
    with pytest.raises(g.NotAllowedDay):
        w2(TAB, 'r')
    w3 = g._wrap(f)
    for key in ('source', 'path', 'file', 'where'):
        with pytest.raises(g.NotAllowedDay):
            w3(**{key: TAB})
    assert w3(other=TAB) == 'r'
    g._tl.d = 1
    try:
        assert w3(TAB) == 'r' and seen[-1][2] == 2
    finally:
        g._tl.d = 0
    assert g._depth() == 0


# ---------------- the guard's own functions ----------------
def test_real_extra_open_table_and_rows(G, log):
    g = G.mod
    X = g.open_table('BTC', DAY, columns=['minute_t'])
    assert len(X) > 0 and list(X.columns) == ['minute_t']
    assert last(log) == {'k': 'o', 's': 'TABLE', 'c': 'BTC', 'd': DAY, 'v': 'guard'}
    assert g.metadata_rows('BTC', '20251021') == len(X)
    assert g.path('BTC', DAY) == f'{TAB}/coin=BTC/day=20251021/SIZESPEED.parquet'
    assert g.path('BTC', DAY, 'L', root='/r') == '/r/coin=BTC/day=20251021/L.parquet'
    assert g.check(DAY) == DAY and g.check('20251021', 'w', 'BTC') == DAY
    assert g._depth() == 0 and not g._inguard() and len(log('o')) == 1
    g.flush()
    assert last(log, 'f') == {'k': 'f', 'n': 2, 'files': 1, 'cd': 1}


def test_extra_path_runs_guard_v8_path_under_the_guard(G, log, monkeypatch):
    g = G.mod
    seen = []

    def spy(*a):
        seen.append((a, g._tl.coin, g._tl.day, g._inguard()))
        return 'P'
    monkeypatch.setattr(g.G8, 'path', spy)
    assert g.path('BTC', DAY) == 'P'
    assert g.path('ETH', '20251021', 'L', root='/r') == 'P'
    assert seen == [(('BTC', DAY, 'SIZESPEED', None), 'BTC', DAY, True), (('ETH', '20251021', 'L', '/r'), 'ETH', '20251021', True)]
    assert log() == [] and not g._inguard()


def test_extra_path_refused_is_logged_with_coin(G, log):
    g = G.mod
    with pytest.raises(g.NotAllowedDay) as e:
        g.path('BTC', REFUSED, 'L')
    assert str(e.value).startswith(f'REFUSED: a day that is not one of the {len(g.ALLOWED)} allowed days (L BTC); caller ')
    assert last(log) == {'k': 'x', 's': '', 'c': 'BTC', 'd': 'not allowed', 'v': 'guard', 'why': 'refused by guard_v8: NotAllowedDay'}


def test_extra_caller_names_the_callers_frame(G):
    g = G.mod
    with pytest.raises(g.NotAllowedDay) as e:
        g.G8.check('x', 'w')
    assert re.search(r'; caller test_extra_inprocess\.py:\d+ test_extra_caller_names_the_callers_frame$', str(e.value)), str(e.value)


def test_extra_check_refused_logged_without_date(G, log):
    g = G.mod
    with pytest.raises(g.NotAllowedDay) as e:
        g.check(REFUSED, 'w', 'BTC')
    assert e.value.__class__ is g.NotAllowedDay and e.value.__cause__ is None and e.value.__suppress_context__
    assert '2026' not in str(e.value) and '<date>' not in str(e.value)
    assert str(e.value).startswith(f'REFUSED: a day that is not one of the {len(g.ALLOWED)} allowed days (w); caller ')
    assert last(log) == {'k': 'x', 's': '', 'c': 'BTC', 'd': 'not allowed', 'v': 'guard', 'why': 'refused by guard_v8: NotAllowedDay'}
    with pytest.raises(g.NotAllowedDay) as e:
        g.check('x', 'on 2026-11-30')
    assert '<date>' in str(e.value)
    with pytest.raises(g.NotAllowedDay):
        g.open_table('BTC', '1999-01-01')
    assert last(log)['why'] == 'refused by guard_v8: NotAllowedDay' and last(log)['c'] == 'BTC'
    assert len(log('x')) == 3


def test_extra_g_hook_refusal_not_logged_twice(G, log):
    g = G.mod

    def f():
        raise g.NotAllowedDay('REFUSED: x 2025-10-21 (open-log hook)')

    def h():
        raise g.Superseded('REFUSED: a withdrawn store (gate_v3 R3 list)')
    with pytest.raises(g.NotAllowedDay, match=r'^REFUSED: x <date> \(open-log hook\)$'):
        g._g(f, 'BTC', None)
    with pytest.raises(g.Superseded):
        g._g(h, 'BTC', 'd')
    assert log() == []

    def k():
        raise g.Superseded('REFUSED: other')
    with pytest.raises(g.Superseded, match='^REFUSED: other$'):
        g._g(k, None, None)
    assert last(log) == {'k': 'x', 's': '', 'c': '', 'd': 'not allowed', 'v': 'guard', 'why': 'refused by guard_v8: Superseded'}
    assert g._g(lambda: (g._tl.coin, g._tl.day, g._inguard()), None, 5) == ('', '5', True)
    assert g._g(lambda: g._tl.day, 'BTC', None) == ''
    assert g._g(lambda *a, **kw: (a, kw), 'BTC', DAY, 1, z=2) == ((1,), {'z': 2})

    def v():
        raise ValueError('plain')
    with pytest.raises(ValueError):
        g._g(v, 'BTC', DAY)


def test_extra_open_cache(G, log, tmp_path):
    g = G.mod
    f = tmp_path / 'c.parquet'
    pq.write_table(pa.table({'a': pa.array([1, 2], pa.int64())}), f)
    X = g.open_cache(str(f), DAY, 'BTC', columns=['a'])
    assert X.a.tolist() == [1, 2] and list(X.columns) == ['a']
    with pytest.raises(g.Superseded, match=r'^REFUSED: a withdrawn store \(gate_v3 R3 list\)$'):
        g.open_cache('/x/EV5/c.parquet', DAY, 'BTC')
    assert last(log) == {'k': 'x', 's': '/x/EV5', 'c': 'BTC', 'd': '', 'v': 'guard', 'why': 'withdrawn store'}
    with pytest.raises(g.NotAllowedDay):
        g.open_cache(str(f), REFUSED, 'BTC')
    with pytest.raises(g.Superseded):
        g.open_cache(g.V4 + '/EV5/x/BTC_2025-10-24.parquet', '2025-10-24')


def test_real_extra_open_numbers_day_edge(G, log):
    g = G.mod
    X = g.open_numbers(NUMF, 'BTC', DAY, ['bn_l.v1'])
    assert list(X.columns) == ['t', 'bn_l.v1'] and X.t.min() > D0 and X.t.max() == D0 + 86400
    assert last(log) == {'k': 'o', 's': 'numbers', 'c': 'BTC', 'd': DAY, 'v': 'guard'}
    with pytest.raises(g.NotAllowedDay):
        g.open_numbers(NUMF, 'BTC', REFUSED)


def test_real_extra_prices(G, log):
    g = G.mod
    ends, px = g.prices('BTC', D0 + 3600, D0 + 4200)
    assert len(ends) == 200 and ends[0] == D0 + 3603 and ends[-1] == D0 + 4200 and np.isfinite(px).any()
    r = last(log)
    assert r == {'k': 'o', 's': g.G8.PXD, 'c': 'BTC', 'd': '', 'v': 'guard'}
    with pytest.raises(g.NotAllowedDay):
        g.prices('BTC', D0 - 86400 * 400, D0 - 86400 * 400 + 30)
    assert last(log) == {'k': 'x', 's': '', 'c': 'BTC', 'd': 'not allowed', 'v': 'guard', 'why': 'refused by guard_v8: NotAllowedDay'}


# ---------------- numbers metadata ----------------
def test_extra_meta_files(G):
    g = G.mod
    got = g.meta_files('/R')
    assert got == [f'/R/SIZESPEED_V0_11/KINDS_{c}[.parquet]' for c in sorted(g.COINS)]
    assert g.meta_files()[0] == f'{g.NUM}/SIZESPEED_V0_11/KINDS_{sorted(g.COINS)[0]}[.parquet]'


def _meta_root(tmp_path, name, table=None, coin='BTC'):
    root = tmp_path / name / 'numbers'
    (root / 'SIZESPEED_V0_11').mkdir(parents=True)
    if table is not None:
        pq.write_table(table, root / 'SIZESPEED_V0_11' / f'KINDS_{coin}.parquet')
    return root


def _meta_refused(g, log, root, why, store='SIZESPEED_V0_11', coin='BTC'):
    with pytest.raises(g.NotMetadata) as e:
        g.open_numbers_meta(store, coin, root)
    assert str(e.value) == f'REFUSED: {why} (guard_v9g.open_numbers_meta)'
    r = last(log)
    assert r['why'] == 'numbers metadata refused: ' + why and r['k'] == 'x' and r['v'] == 'guard' and r['d'] == ''
    return r


def test_extra_meta_refusals(G, log, tmp_path, monkeypatch):
    g = G.mod
    ok = pa.table({'kind': ['A', 'B'], 'n': pa.array([3, 4], pa.int64()), 'on': [True, False]})
    other = tmp_path / 'other'
    other.mkdir()
    r = _meta_refused(g, log, other, 'the root is not a numbers store')
    assert r['s'] == f'{other}/SIZESPEED_V0_11' and r['c'] == 'BTC'
    root = _meta_root(tmp_path, 'a', ok)
    r = _meta_refused(g, log, root, 'not a named metadata file of the numbers store (allowed: SIZESPEED_V0_11/KINDS_{coin})', store='X')
    assert r['s'] == f'{root}/X'
    _meta_refused(g, log, root, f'coin not one of the {len(g.COINS)} coins of the allowed list', coin='ZZZQ')
    empty = _meta_root(tmp_path, 'b')
    r = _meta_refused(g, log, empty, 'no such metadata file')
    assert r['s'] == f'{empty}/SIZESPEED_V0_11'
    folder = _meta_root(tmp_path, 'c')
    (folder / 'SIZESPEED_V0_11' / 'KINDS_BTC').mkdir()
    r = _meta_refused(g, log, folder, 'a folder (day partitions), not one metadata file')
    assert r['s'] == f'{folder}/SIZESPEED_V0_11'
    link = _meta_root(tmp_path, 'd')
    pq.write_table(ok, tmp_path / 'elsewhere.parquet')
    os.symlink(tmp_path / 'elsewhere.parquet', link / 'SIZESPEED_V0_11' / 'KINDS_BTC.parquet')
    _meta_refused(g, log, link, 'the file links outside its place')
    broken = _meta_root(tmp_path, 'e')
    os.symlink(tmp_path / 'gone.parquet', broken / 'SIZESPEED_V0_11' / 'KINDS_BTC.parquet')
    _meta_refused(g, log, broken, 'the file links outside its place')
    tl = _meta_root(tmp_path, 'f', pa.table({'minute_t': pa.array([1], pa.int64()), 'w': pa.array([1], pa.timestamp('s')),
                                              'k': ['a'], 'dd': pa.array([1], pa.duration('s'))}))
    _meta_refused(g, log, tl, 'holds time-like columns (minute rows): minute_t, w, dd')
    with pytest.raises(g.NotMetadata, match=r'^REFUSED: holds time-like columns \(minute rows\): x20251021 \(guard_v9g.open_numbers_meta\)$'):
        g.open_numbers_meta('SIZESPEED_V0_11', 'BTC', _meta_root(tmp_path, 'nd', pa.table({'x20251021': [1]})))
    assert last(log)['why'] == 'numbers metadata refused: holds time-like columns (minute rows): x<date>'
    six = _meta_root(tmp_path, 'g', pa.table({'utc': [1], 'a_day': [1], 'b_t': [1], 'c': pa.array([1], pa.date32()), 'e': pa.array([1], pa.time32('s')),
                                               'f': [1], 'g_ts': [1]}))
    _meta_refused(g, log, six, 'holds time-like columns (minute rows): utc, a_day, b_t, c, e')
    monkeypatch.setattr(g, 'MAX_META_ROWS', 1)
    _meta_refused(g, log, _meta_root(tmp_path, 'h', ok), '2 rows: more than 1, not a metadata file')
    monkeypatch.setattr(g, 'MAX_META_ROWS', 2)
    assert len(g.open_numbers_meta('SIZESPEED_V0_11', 'BTC', _meta_root(tmp_path, 'h2', ok))) == 2
    for nm, v in (('s', 1_500_000_000), ('ms', 2_000_000_000_000), ('neg', -1_700_000_000), ('f', 1.6e9)):
        _meta_refused(g, log, _meta_root(tmp_path, 'u' + nm, pa.table({'v': [v]})), 'holds unix times in its values (column v)')
    _meta_refused(g, log, _meta_root(tmp_path, 'dv', pa.table({'s': ['on 2025-10-21'], 'n': [1]})), 'holds a date in its values (column s)')
    assert g._depth() == 0 and not g._inguard()


def test_extra_meta_reads_one_file(G, log, tmp_path):
    g = G.mod
    t = pa.table({'kind': ['A', None], 'n': pa.array([3, 4], pa.int64()), 'on': [True, False], 'big': [2_000_000_001, 1_499_999_999],
                  'ms': [1_499_999_999_999, 2_000_000_000_001], 'txt': ['20251', 'x']})
    root = _meta_root(tmp_path, 'ok', t)
    X = g.open_numbers_meta('SIZESPEED_V0_11', 'BTC', str(root))
    assert X.to_dict('list') == t.to_pandas().to_dict('list')
    assert last(log) == {'k': 'o', 's': f'{root}/SIZESPEED_V0_11', 'c': 'BTC', 'd': '', 'v': 'guard'}
    assert len(log()) == 1 and g._depth() == 0 and not g._inguard()
    bare = _meta_root(tmp_path, 'bare')
    pq.write_table(t, bare / 'SIZESPEED_V0_11' / 'KINDS_BTC')
    assert len(g.open_numbers_meta('SIZESPEED_V0_11', 'BTC', bare)) == 2
    assert last(log)['s'] == f'{bare}/SIZESPEED_V0_11' and len(log('o')) == 2


def test_extra_meta_default_root(G, log, monkeypatch, tmp_path):
    g = G.mod
    root = _meta_root(tmp_path, 'n', pa.table({'k': ['a']}))
    monkeypatch.setattr(g, 'NUM', str(root))
    assert g.open_numbers_meta('SIZESPEED_V0_11', 'BTC').k.tolist() == ['a']


def test_extra_timelike_type(G):
    g = G.mod
    assert [g._timelike_type(t) for t in (pa.timestamp('s'), pa.date32(), pa.date64(), pa.time32('s'), pa.time64('us'), pa.duration('s'))] == [True] * 6
    assert [g._timelike_type(t) for t in (pa.int64(), pa.string(), pa.float64(), pa.bool_())] == [False] * 4


# ---------------- cache metadata ----------------
def _cache(tmp_path, store, name, n=3):
    d = tmp_path / store
    d.mkdir(exist_ok=True)
    pq.write_table(pa.table({'a': pa.array(range(n), pa.int64())}), d / name)
    return d / name


def _cache_refused(g, log, p, d, coin, exc, why):
    with pytest.raises(exc) as e:
        g.metadata_cache(p, d, coin)
    assert str(e.value) == f'REFUSED: {why} (guard_v9g.metadata_cache)'
    r = last(log)
    assert r['why'] == 'cache metadata refused: ' + why and r['k'] == 'x' and r['v'] == 'guard' and r['c'] == coin
    return r


def test_extra_metadata_cache(G, log, tmp_path, monkeypatch):
    g = G.mod
    monkeypatch.setattr(g, 'V4', str(tmp_path))
    good = _cache(tmp_path, 'EV9', f'BTC_{DAY}.parquet', 3)
    assert g.metadata_cache(str(good), '20251021', 'BTC') == 3
    assert last(log) == {'k': 'o', 's': os.path.dirname(os.path.realpath(good)), 'c': 'BTC', 'd': DAY, 'v': 'guard'}
    assert g._depth() == 0 and not g._inguard()
    for s in ('EV9P17', 'NONUM_WORDS_V8', 'NONUM_V7_WORDS'):
        assert g.metadata_cache(_cache(tmp_path, s, f'BTC_{DAY}.parquet', 2), DAY, 'BTC') == 2
    assert len(log('o')) == 4
    r = _cache_refused(g, log, good, REFUSED, 'BTC', g.NotAllowedDay, f'a coin-day that is not one of the {len(g.ALLOWED)} allowed days (cache metadata)')
    assert r['d'] == 'not allowed'
    _cache_refused(g, log, good, DAY, 'ZZZQ', g.NotAllowedDay, f'a coin-day that is not one of the {len(g.ALLOWED)} allowed days (cache metadata)')
    other = _cache(tmp_path, 'OTHER', f'BTC_{DAY}.parquet')
    r = _cache_refused(g, log, other, DAY, 'BTC', g.NotMetadata, 'not a file of the cache stores (EV9, EV9P17, NONUM_WORDS_V8, NONUM_V7_WORDS)')
    assert r['d'] == ''
    deep = tmp_path / 'deep' / 'EV9'
    deep.mkdir(parents=True)
    pq.write_table(pa.table({'a': [1]}), deep / f'BTC_{DAY}.parquet')
    _cache_refused(g, log, deep / f'BTC_{DAY}.parquet', DAY, 'BTC', g.NotMetadata, 'not a file of the cache stores (EV9, EV9P17, NONUM_WORDS_V8, NONUM_V7_WORDS)')
    why = 'the file name is not <coin>_<day>.parquet of the coin-day asked'
    _cache_refused(g, log, _cache(tmp_path, 'EV9', f'ETH_{DAY}.parquet'), DAY, 'BTC', g.NotAllowedDay, why)
    _cache_refused(g, log, _cache(tmp_path, 'EV9', 'BTC_2025-10-24.parquet'), DAY, 'BTC', g.NotAllowedDay, why)
    _cache_refused(g, log, _cache(tmp_path, 'EV9', f'BTC_{DAY}.pq'), DAY, 'BTC', g.NotAllowedDay, why)
    missing = tmp_path / 'EV9' / f'BTC_{DAY}.parquet'
    missing.unlink()
    _cache_refused(g, log, missing, DAY, 'BTC', g.NotMetadata, 'no such cache file (or not one plain file)')
    missing.mkdir()
    _cache_refused(g, log, missing, DAY, 'BTC', g.NotMetadata, 'no such cache file (or not one plain file)')


def test_extra_cache_no_day_text(G, log):
    g = G.mod
    with pytest.raises(g.NotMetadata, match=r'^REFUSED: on <date> \(guard_v9g.metadata_cache\)$'):
        g._cache_no('/p', 'BTC', 'on 2025-10-21', g.NotMetadata)
    assert last(log)['d'] == '' and last(log)['why'] == 'cache metadata refused: on <date>'
    with pytest.raises(g.NotAllowedDay):
        g._cache_no('/p', 'BTC', 'x', g.NotAllowedDay)
    assert last(log)['d'] == 'not allowed'


# ---------------- the one command, in this process ----------------
def test_extra_command_parse(G):
    import guard_open_check as C
    assert C.parse(['--coin', 'BTC', '--day', DAY]) == ('BTC', DAY)
    assert C.parse(['--day', DAY, '--coin', 'BTC']) == ('BTC', DAY)
    assert C.parse([]) is None and C.parse(['--coin', 'BTC']) is None
    assert C.parse(['--coin', 'BTC', '--day', DAY, '--x']) is None
    assert C.parse(['--coin', 'BTC', '--day', DAY, '--x', 'y']) is None
    assert C.parse(['--coin', 'BTC', '--day', '']) is None and C.parse(['--coin', '', '--day', DAY]) is None
    assert C.parse(['--coin', 'BTC', '--x', DAY]) is None and C.parse(['--coin', 'BTC', '--coin', 'ETH']) is None


def test_real_extra_command_main(G, log, capsys):
    import guard_open_check as C
    assert C.main(['--coin', 'BTC', '--day', DAY]) == 0
    out, err = capsys.readouterr()
    assert out == G.mod.CURRENT + '\n' and err == ''
    assert out.strip().startswith(G.mod.LOGD + '/') and last(log) == {'k': 'o', 's': 'TABLE', 'c': 'BTC', 'd': DAY, 'v': 'guard'}
    assert [x['k'] for x in log('hoxf')] == ['h', 'o', 'f']
    assert C.main(['--coin', 'BTC', '--day', REFUSED]) == 2
    out, err = capsys.readouterr()
    assert err.startswith('REFUSED: ') and out == G.mod.CURRENT + '\n'
    assert last(log)['k'] == 'x'
    n = len(log('hoxf'))
    assert C.main(['--coin', 'BTC']) == 2
    out, err = capsys.readouterr()
    assert out == '' and err == C.USAGE + '\n' and len(log('hoxf')) == n
