"""T2 tests of guard_compact_log (DAY_GUARD_V9G_V1_3), written before the code from ASK.md, answers.toml, decisions.toml and the
lab owner's rulings testlab/rulings/guard_compact_log_1.md and _2.md (ruling 2 = the 8 decisions; "R2.n" below is its point n).

The guard hooks builtins.open and pyarrow in the process that imports it, so it is never imported here: every case runs in its
own child process, one guard per process, as V1_2's own tests do. Each run gets its own script name, so its program name, and
so its log file LOGD/<program>_<YYYYMMDDTHH>.jsonl, is its own (the file is shared by every process of a program, R2.4). The
same child runs on a copy of V1_2 src in a temp folder (its log goes to that copy's OPENLOG_V9), so the o lines can be compared
with the distinct (store, coin, day, via) of V1_2's rows (ask: Accepted when). Real data only: TABLE and the numbers store under
${DATA_DRIVE}/LAB_DATA/ONE_PLACE, read through the guard as stored. The real read of the sequence reader (ask: Accepted when,
at most 10 KB) is left to V1: it needs scratch copies of the reader and runs longer than a test.
"""
import ast
import calendar
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

V12 = '${HOME_DIR}/volat_release/TestLab/day_guard/DAY_GUARD_V9G_V1_2'
OP = '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/'
TAB = OP + 'TABLE'
DAY = '2025-10-21'
SS9 = OP + 'numbers/SIZESPEED_V0_9/BTC/BTC:C4.S06.parquet'
NUMF = OP + 'numbers/NUM_BTC_dim6_forced.parquet'
REFUSED = '2026-11-30'
HOME = Path(__file__).resolve().parents[1]
TOKEN = uuid.uuid4().hex[:8]
MADE = []
N = [0]
# keys in the ask's order (ask Job point 2, answers.toml output_row, R2.6)
ORDER = {'h': ['k', 't', 'p', 'r', 'g', 'prog', 'sha'], 'o': ['k', 't', 'p', 's', 'c', 'd', 'v'],
         'x': ['k', 't', 'p', 's', 'c', 'd', 'v', 'why'], 'f': ['k', 't', 'p', 'n', 'files', 'cd']}
RX_DATE = re.compile(r'(?<!\d)(19|20)\d{2}-?(0[1-9]|1[0-2])-?(0[1-9]|[12]\d|3[01])(?!\d)')
EX1 = [['layer', 'PX15'], ['layer', 'USCASH'], ['layer', 'EVOL']] * 2 + [['ss9', None]]

CHILD = r'''
import sys, os, json, time, signal
T0 = time.time()
OP = '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/'
TAB = OP + 'TABLE'
DAY = '2025-10-21'
SS9 = OP + 'numbers/SIZESPEED_V0_9/BTC/BTC:C4.S06.parquet'
NUMF = OP + 'numbers/NUM_BTC_dim6_forced.parquet'
REFUSED = '2026-11-30'
G = None
B = None
WR = []
PARQ = []


def load(src):
    global G
    if G is None:
        if src not in sys.path:
            sys.path.insert(0, src)
        import guard_v9g
        G = guard_v9g
    return G


def spy():
    import pandas as pd
    import pyarrow.parquet as pq
    real_open, real_write = os.open, os.write
    fds = {}

    def o(p, flags, *a, **k):
        fd = real_open(p, flags, *a, **k)
        fds[fd] = [os.fsdecode(p), flags]
        return fd

    def w(fd, b):
        p, fl = fds.get(fd, ['?', 0])
        bb = bytes(b)
        WR.append([p, fl, len(bb), bb.count(b'\n'), bb.endswith(b'\n')])
        return real_write(fd, b)
    real_tp, real_wt = pd.DataFrame.to_parquet, pq.write_table

    def tp(self, path=None, *a, **k):
        PARQ.append(str(path))
        return real_tp(self, path, *a, **k)

    def wt(table, where, *a, **k):
        PARQ.append(str(where))
        return real_wt(table, where, *a, **k)
    os.open, os.write = o, w
    pd.DataFrame.to_parquet, pq.write_table = tp, wt


def call(name, f):
    try:
        return [name, 'ok', f()]
    except Exception as e:
        return [name, type(e).__name__, str(e)]


def op(spec):
    kind, a = spec
    if kind == 'layer':
        return int(len(G.open_table('BTC', DAY, layer=a, columns=['minute_t'])))
    if kind == 'raw':
        import pyarrow.parquet as pq
        p = TAB + '/coin=BTC/day=' + DAY.replace('-', '') + '/' + a + '.parquet'
        return int(pq.read_table(p, columns=['minute_t']).num_rows)
    if kind == 'ss9':
        return int(len(G.open_numbers(SS9, 'BTC', DAY, ['r10'])))
    if kind == 'day':
        return int(len(G.open_table(a[0], a[1], layer='USCASH', columns=['minute_t'])))
    raise ValueError(kind)


def init(b):
    global B
    B = b


def task(src, cds):
    B.wait(60)
    load(src)
    out = [call('open', lambda c=c, d=d: op(['day', [c, d]])) for c, d in cds]
    return [os.getpid(), G.LOGD, out]


def held(src, cds, q):
    load(src)
    out = [call('open', lambda c=c, d=d: op(['day', [c, d]])) for c, d in cds]
    q.put([os.getpid(), G.LOGD, out])
    time.sleep(120)


def pool_mode(src, cds, kill):
    import multiprocessing as mp
    ctx = mp.get_context('spawn')
    if kill:
        q = ctx.Queue()
        p = ctx.Process(target=held, args=(src, cds, q))
        p.start()
        got = [q.get(timeout=120)]
        os.kill(got[0][0], signal.SIGKILL)
        p.join(60)
        return got, [p.exitcode]
    b = ctx.Barrier(2)
    pool = ctx.Pool(2, initializer=init, initargs=(b,))
    try:
        got = pool.starmap(task, [(src, cds), (src, cds)], chunksize=1)
    finally:
        pool.close()
        pool.join()
    return got, []


if __name__ == '__main__':
    SRC, MODE = sys.argv[1], sys.argv[2]
    ARG = json.loads(sys.argv[3]) if len(sys.argv) > 3 else None
    res = dict(mode=MODE, t0=T0, pid=os.getpid())
    if MODE in ('ex2', 'kill'):
        got, codes = pool_mode(SRC, [tuple(x) for x in ARG['cds']], MODE == 'kill')
        res.update(workers=got, exitcodes=codes, logd=got[0][1], t1=time.time())
        print(json.dumps(res))
        sys.exit(0)
    spy()
    load(SRC)
    calls = []
    if MODE == 'seq':
        for s in ARG['ops']:
            calls.append(call('op', lambda s=s: op(s)))
    elif MODE == 'ex3':
        import pandas as pd
        import pyarrow.parquet as pq
        last = max(d for c, d in G.ALLOWED_CD if c == 'BTC')
        after = (pd.Timestamp(last) + pd.Timedelta(days=1)).strftime('%Y-%m-%d')
        res['refused_not_allowed'] = ('BTC', REFUSED) not in G.ALLOWED_CD and ('BTC', after) not in G.ALLOWED_CD
        res['after'] = after
        calls.append(call('guard', lambda: G.open_table('BTC', REFUSED)))
        calls.append(call('guard again', lambda: G.open_table('BTC', REFUSED)))
        calls.append(call('raw', lambda: pq.read_table(TAB + '/coin=BTC/day=' + REFUSED.replace('-', '') + '/SIZESPEED.parquet')))
        calls.append(call('cutoff', lambda: G.open_table('BTC', after)))
    elif MODE == 'edge':
        def numbers():
            X = G.open_numbers(NUMF, 'BTC', DAY, ['bn_l.v1'])
            return [int(len(X)), int(X.t.min()), int(X.t.max())]
        calls.append(call('numbers', numbers))
    elif MODE == 'long':
        calls.append(call('meta', lambda: G.open_numbers_meta('SIZESPEED_V0_11', 'BTC', root=ARG['root'])))
    elif MODE == 'clock':
        calls.append(call('first', lambda: op(['layer', 'PX15'])))
        real, seq, n = time.gmtime, list(ARG['times']), [0]

        def fake(*a):
            if a and a[0] is not None:
                return real(a[0])
            i = min(n[0], len(seq) - 1)
            n[0] += 1
            return real(seq[i])
        time.gmtime = fake
        for _ in range(ARG['calls']):
            calls.append(call('check', lambda: G.check(REFUSED, 'x', 'BTC')))
        time.gmtime = real
    nb = len(WR)
    f1 = G.flush()
    f2 = G.flush()
    res.update(t1=time.time(), logd=G.LOGD, run_id=os.environ.get('GUARD_V9_RUNID'), calls=calls, flush=f1, flush_again=f2,
               writes=WR, writes_before_flush=nb, parquet=PARQ)
    print(json.dumps(res))
'''


def _env():
    return {k: v for k, v in os.environ.items() if not k.startswith('GUARD_V9')}


def hour_of(t):
    """R2.1: the file hour is the line's own t, first 13 characters with '-' removed"""
    return t[:13].replace('-', '')


def store_of(path):
    """my own recount of the store (ask Job point 2, R2.3): the folder relative to ONE_PLACE without coin=/day= parts, under
    numbers/ its first two parts, outside ONE_PLACE the folder as stored"""
    folder = os.path.dirname(path)
    if (folder + '/').startswith(OP):
        parts = [x for x in folder[len(OP):].split('/') if x and not x.startswith(('coin=', 'day='))]
        if parts and parts[0] == 'numbers':
            parts = parts[:2]
        return '/'.join(parts)
    return folder


def lines(res, prog):
    """[(hour in the file name, bytes of one line)] of every LOGD/<prog>_<YYYYMMDDTHH>.jsonl (V1_2 _logpath names the file by the
    program's base name without its extension)"""
    rx = re.compile(re.escape(prog) + r'_(\d{8}T\d{2})\.jsonl')
    out = []
    for n in sorted(os.listdir(res['logd'])):
        m = rx.fullmatch(n)
        if m:
            p = os.path.join(res['logd'], n)
            MADE.append(p)
            raw = Path(p).read_bytes()
            assert raw.endswith(b'\n'), n
            out += [(m.group(1), b) for b in raw.split(b'\n')[:-1]]
    return out


def objs(res, prog, pid=None):
    out = []
    for h, b in lines(res, prog):
        o = json.loads(b.decode('utf-8'))
        if pid is None or o.get('p') == pid:
            out.append(dict(o, _hour=h, _bytes=b))
    return out


def clean(o):
    return {k: v for k, v in o.items() if not k.startswith('_')}


def v12_rows(res, prog, pid):
    out = []
    for n in sorted(os.listdir(res['logd'])):
        if n.startswith(prog + '_') and n.endswith(f'_{pid}.jsonl'):
            out += [json.loads(x) for x in Path(res['logd'], n).read_text(encoding='utf-8').splitlines()]
    return out


def v12_key(r):
    return (store_of(r['file']), r['coin'], r['day'], r['via'])


def okey(o):
    return (o['s'], o['c'], o['d'], o['v'])


def masked(calls):
    """a refusal text names its caller as guard_v9g.py:<line>, which moves when lines are added: masked, as V1_2's own test does"""
    return [[n, k, re.sub(r'(\.py):\d+', r'\1:<n>', v) if isinstance(v, str) else v] for n, k, v in calls]


def form_ok(o):
    """one line: compact JSON (R2.6), keys in the ask's order, at most 1,000 bytes with its newline (R2.5), in the file of its
    own hour (R2.1)"""
    b = o['_bytes']
    assert len(b) + 1 <= 1000, len(b)
    assert b.decode('utf-8') == json.dumps(clean(o), separators=(',', ':'))
    assert list(clean(o)) == ORDER[o['k']], list(clean(o))
    assert re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z', o['t'])
    assert o['_hour'] == hour_of(o['t'])
    assert isinstance(o['p'], int)


@pytest.fixture(scope='module')
def src13():
    spec = importlib.util.find_spec('guard_v9g')
    if spec is None or not spec.origin or not os.path.isfile(spec.origin):
        return None
    return Path(spec.origin).parent


@pytest.fixture(scope='module')
def work(tmp_path_factory):
    w = tmp_path_factory.mktemp('gcl')
    v = w / 'v12src'
    v.mkdir()
    for n in ('guard_v9g.py', 'guard_v8.py', 'ALLOWED_DAYS.parquet'):
        shutil.copy2(f'{V12}/src/{n}', v / n)
    yield w
    home = os.path.realpath(HOME)
    for p in set(MADE):
        if os.path.realpath(p).startswith(home + os.sep) and os.path.exists(p):
            os.remove(p)


@pytest.fixture(scope='module')
def get(src13, work):
    cache = {}

    def run(side, mode, arg=None):
        src = src13 if side == 'v13' else work / 'v12src'
        if src is None:
            return None
        key = (side, mode, json.dumps(arg))
        if key not in cache:
            N[0] += 1
            prog = f'gc{mode}{TOKEN}n{N[0]}'
            script = work / (prog + '.py')
            script.write_text(CHILD, encoding='utf-8')
            cmd = [sys.executable, '-B', str(script), str(src), mode] + ([json.dumps(arg)] if arg is not None else [])
            r = subprocess.run(cmd, capture_output=True, text=True, env=_env(), timeout=300)
            out = r.stdout.strip().splitlines()
            res = json.loads(out[-1]) if r.returncode == 0 and out and out[-1].startswith('{') else None
            cache[key] = SimpleNamespace(rc=r.returncode, res=res, err=r.stderr[-3000:], prog=prog, script=script)
        return cache[key]
    return run


def ok(r):
    assert r is not None, 'no code: src/guard_v9g.py is missing'
    assert r.rc == 0 and r.res is not None, r.err
    return r.res


@pytest.fixture(scope='module')
def cds():
    """50 allowed coin-days (V1_2 ALLOWED_DAYS.parquet, copied byte for byte, R2.8) whose USCASH layer is stored"""
    L = pq.ParquetFile(f'{V12}/src/ALLOWED_DAYS.parquet').read(columns=['coin', 'day']).to_pylist()
    got = []
    for c, d in sorted((str(x['coin']), str(x['day'])) for x in L):
        if os.path.exists(f"{TAB}/coin={c}/day={d.replace('-', '')}/USCASH.parquet"):
            got.append([c, d])
    assert len(got) >= 50
    return got[:50]


# ---------------- Example 1: one process, 3 layers twice and one numbers file ----------------
def test_known_example1_four_lines(get):
    r = get('v13', 'seq', {'ops': EX1})
    res = ok(r)
    assert [c[1] for c in res['calls']] == ['ok'] * 7, res['calls']
    os_ = objs(res, r.prog)
    assert [o['k'] for o in os_] == ['h', 'o', 'o', 'f']   # ask Example 1: 4 lines
    for o in os_:
        form_ok(o)
        assert o['p'] == res['pid']
    h, o1, o2, f = os_
    assert [okey(o1), okey(o2)] == [('TABLE', 'BTC', DAY, 'guard'), ('numbers/SIZESPEED_V0_9', 'BTC', DAY, 'guard')]
    assert (f['n'], f['files'], f['cd']) == (7, 4, 1)      # ask Example 1: n 7, files 4, cd 1
    sha = hashlib.sha256(r.script.read_bytes()).hexdigest()[:16]
    assert (h['r'], h['g'], h['prog'], h['sha']) == (res['run_id'], 'guard_v9g', r.prog + '.py', sha)   # V1_2 values


def test_known_flush_returns_file_and_writes_footer_once(get):
    r = get('v13', 'seq', {'ops': EX1})
    res = ok(r)
    os_ = objs(res, r.prog)
    foot = [o for o in os_ if o['k'] == 'f']
    assert len(foot) == 1    # flush() twice and atexit after it: one footer per process (ask Job point 3, R2.7)
    path = os.path.join(res['logd'], f"{r.prog}_{foot[0]['_hour']}.jsonl")
    assert res['flush'] == res['flush_again']
    assert os.path.realpath(res['flush']) == os.path.realpath(path)


def test_known_one_os_write_per_line_on_append(get):
    """ask Job point 1, R2.4: each line one os.write of the whole line on an O_WRONLY|O_APPEND|O_CREAT descriptor; no parquet"""
    r = get('v13', 'seq', {'ops': EX1})
    res = ok(r)
    assert res['parquet'] == []
    w = [x for x in res['writes'] if x[0].endswith('.jsonl')]
    assert w == res['writes'], res['writes']
    need = os.O_WRONLY | os.O_APPEND | os.O_CREAT
    assert all(x[1] & need == need for x in w)
    assert all(x[3] == 1 and x[4] for x in w)
    sizes = sorted(len(o['_bytes']) + 1 for o in objs(res, r.prog))
    assert sorted(x[2] for x in w) == sizes and len(w) == 4
    assert res['writes_before_flush'] == 3   # h, o, o before flush; the footer by flush


def test_known_repeat_opens_one_o_line(get):
    """ask Speed budget: a set lookup per open, one short write per new key: 200 opens of one key give one o line"""
    r = get('v13', 'seq', {'ops': [['layer', 'PX15']] * 200})
    res = ok(r)
    os_ = objs(res, r.prog)
    assert [o['k'] for o in os_] == ['h', 'o', 'f']
    assert (os_[2]['n'], os_[2]['files'], os_[2]['cd']) == (200, 1, 1)
    assert len([x for x in res['writes'] if x[0].endswith('.jsonl')]) == 3


def test_known_guard_and_raw_are_two_keys(get):
    """via is part of the key (ask Job point 2): the same file opened through the guard and raw gives two o lines"""
    r = get('v13', 'seq', {'ops': [['layer', 'PX15'], ['raw', 'PX15'], ['raw', 'PX15']]})
    res = ok(r)
    os_ = objs(res, r.prog)
    assert [o['k'] for o in os_] == ['h', 'o', 'o', 'f']
    assert [okey(o) for o in os_[1:3]] == [('TABLE', 'BTC', DAY, 'guard'), ('TABLE', 'BTC', DAY, 'raw')]
    assert (os_[3]['n'], os_[3]['files'], os_[3]['cd']) == (3, 1, 1)


# ---------------- recount against V1_2's log of the same opens ----------------
def _ops(cds):
    return [['layer', 'PX15'], ['raw', 'USCASH'], ['ss9', None], ['day', cds[0]], ['layer', 'EVOL'], ['day', cds[1]],
            ['layer', 'PX15'], ['day', cds[0]], ['raw', 'USCASH'], ['ss9', None], ['layer', 'USCASH']]


def test_recount_o_lines_equal_v1_2_distinct_keys(get, cds):
    """ask Accepted when: the o lines name exactly the distinct (store, coin, day, via) of the V1_2 log of the same opens; the
    footer counts are recounted from V1_2's rows (n rows, distinct files, distinct coin-days)"""
    arg = {'ops': _ops(cds)}
    r3, r2 = get('v13', 'seq', arg), get('v12', 'seq', arg)
    new, old = ok(r3), ok(r2)
    assert new['calls'] == old['calls']
    rows = [x for x in v12_rows(old, r2.prog, old['pid']) if x['via'] != 'header']
    assert len(rows) == 11
    os_ = objs(new, r3.prog)
    assert [okey(o) for o in os_ if o['k'] == 'o'] == list(dict.fromkeys(v12_key(x) for x in rows))
    f = os_[-1]
    assert f['k'] == 'f'
    assert (f['n'], f['files'], f['cd']) == (len(rows), len({x['file'] for x in rows}), len({(x['coin'], x['day']) for x in rows}))


def _expect(spec):
    kind, a = spec
    if kind == 'layer':
        return ('TABLE', 'BTC', DAY, 'guard'), f"{TAB}/coin=BTC/day=20251021/{a}.parquet", ('BTC', DAY)
    if kind == 'raw':
        return ('TABLE', 'BTC', DAY, 'raw'), f"{TAB}/coin=BTC/day=20251021/{a}.parquet", ('BTC', DAY)
    if kind == 'ss9':
        return ('numbers/SIZESPEED_V0_9', 'BTC', DAY, 'guard'), SS9, ('BTC', DAY)
    c, d = a
    return ('TABLE', c, d, 'guard'), f"{TAB}/coin={c}/day={d.replace('-', '')}/USCASH.parquet", (c, d)


@settings(max_examples=5, deadline=None, suppress_health_check=[HealthCheck.too_slow, HealthCheck.function_scoped_fixture])
@given(st.lists(st.integers(min_value=0, max_value=6), min_size=1, max_size=9))
def test_property_one_o_line_per_new_key(get, cds, picks):
    """ask Job point 2, R2.2: o lines are the keys in first-seen order, h first, f last with n opens, distinct files, distinct
    coin-days; every line in form"""
    pool = [['layer', 'PX15'], ['layer', 'USCASH'], ['raw', 'PX15'], ['raw', 'USCASH'], ['ss9', None], ['day', cds[1]],
            ['day', cds[2]]]
    ops = [pool[i] for i in picks]
    r = get('v13', 'seq', {'ops': ops})
    res = ok(r)
    assert all(c[1] == 'ok' for c in res['calls']), res['calls']
    os_ = objs(res, r.prog)
    for o in os_:
        form_ok(o)
    ex = [_expect(s) for s in ops]
    assert [o['k'] for o in os_] == ['h'] + ['o'] * len(dict.fromkeys(e[0] for e in ex)) + ['f']
    assert [okey(o) for o in os_[1:-1]] == list(dict.fromkeys(e[0] for e in ex))
    f = os_[-1]
    assert (f['n'], f['files'], f['cd']) == (len(ops), len({e[1] for e in ex}), len({e[2] for e in ex}))


# ---------------- the file hour from the line's own t ----------------
def _t(y, mo, d, h, mi, s):
    return calendar.timegm((y, mo, d, h, mi, s, 0, 0, 0))


def test_known_hour_boundary_two_files(get):
    """R2.1: "2026-12-10T06:59:59Z" gives 20261210T06; a line at 15:59:59 and one at 16:00:01 go to two files"""
    t1, t2 = _t(2030, 1, 2, 15, 59, 59), _t(2030, 1, 2, 16, 0, 1)
    r = get('v13', 'clock', {'times': [t1, t2], 'calls': 2})
    res = ok(r)
    assert [c[1] for c in res['calls']] == ['ok', 'NotAllowedDay', 'NotAllowedDay']
    xs = [o for o in objs(res, r.prog) if o['k'] == 'x']
    assert [(o['_hour'], o['t']) for o in xs] == [('20300102T15', '2030-01-02T15:59:59Z'), ('20300102T16', '2030-01-02T16:00:01Z')]


def test_planted_second_clock_read_would_split_line_and_file(get):
    """R2.1: no second clock read: the clock gives 15:59:59 then 16:00:01; the one x line must sit in the 15 file"""
    t1, t2 = _t(2030, 1, 3, 15, 59, 59), _t(2030, 1, 3, 16, 0, 1)
    r = get('v13', 'clock', {'times': [t1, t2], 'calls': 1})
    res = ok(r)
    xs = [o for o in objs(res, r.prog) if o['k'] == 'x']
    assert [(o['_hour'], o['t']) for o in xs] == [('20300103T15', '2030-01-03T15:59:59Z')]
    assert not [o for o in objs(res, r.prog) if o['_hour'] == '20300103T16']


@settings(max_examples=4, deadline=None, suppress_health_check=[HealthCheck.too_slow, HealthCheck.function_scoped_fixture])
@given(st.lists(st.integers(min_value=1_600_000_000, max_value=1_999_999_999), min_size=1, max_size=4))
def test_property_every_line_in_its_own_hour_file(get, times):
    r = get('v13', 'clock', {'times': times, 'calls': len(times)})
    res = ok(r)
    xs = [o for o in objs(res, r.prog) if o['k'] == 'x']
    for o in xs:
        form_ok(o)
    assert sorted(o['t'] for o in xs) == sorted(time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t)) for t in times)


# ---------------- Example 3: refusals as V1_2, x lines with no date ----------------
def test_planted_example3_refused_twice_as_v1_2(get):
    r3, r2 = get('v13', 'ex3'), get('v12', 'ex3')
    new, old = ok(r3), ok(r2)
    assert new['refused_not_allowed'] is True
    assert [c[1] for c in new['calls']] == ['NotAllowedDay'] * 4
    assert masked(new['calls']) == masked(old['calls'])      # ask Example 3: refused exactly as V1_2, both times
    xs = [o for o in objs(new, r3.prog) if o['k'] == 'x']
    assert len(xs) == 4                                       # every refused open, always (ask Job point 2)
    rows = [x for x in v12_rows(old, r2.prog, old['pid']) if x['via'] != 'header']
    assert [o['why'] for o in xs] == [x['reason'] for x in rows]
    assert [(o['c'], o['d'], o['v']) for o in xs] == [('BTC', 'not allowed', v) for v in ('guard', 'guard', 'raw', 'guard')]
    assert xs[2]['s'] == 'TABLE'
    for o in xs:
        form_ok(o)
        text = o['_bytes'].decode('utf-8').replace(o['t'], '')
        assert not RX_DATE.search(text), text                # no date anywhere in the line (ask Example 3)
        assert REFUSED not in text and REFUSED.replace('-', '') not in text


def test_cutoff_day_after_last_allowed_refused_and_logged(get):
    r = get('v13', 'ex3')
    res = ok(r)
    name, kind, text = res['calls'][3]
    assert name == 'cutoff' and kind == 'NotAllowedDay'
    assert not RX_DATE.search(text)
    xs = [o for o in objs(res, r.prog) if o['k'] == 'x']
    after = xs[3]['_bytes'].decode('utf-8').replace(xs[3]['t'], '')
    assert res['after'] not in after and res['after'].replace('-', '') not in after
    assert (xs[3]['c'], xs[3]['d']) == ('BTC', 'not allowed')


def test_planted_long_reason_cut_to_1000_bytes(get, work):
    """ask Job point 1, R2.5: a refusal reason longer than a line holds is cut until the line fits 1,000 bytes; planted: a
    metadata file in a temp numbers store whose 5 time-like column names make V1_2's reason over 1,500 characters"""
    root = work / 'plant' / 'numbers'
    (root / 'SIZESPEED_V0_11').mkdir(parents=True, exist_ok=True)
    cols = {ch * 300 + '_t': np.array([1], np.int64) for ch in 'abcde'}
    pq.write_table(pa.table(cols), root / 'SIZESPEED_V0_11' / 'KINDS_BTC.parquet')
    arg = {'root': str(root)}
    r3, r2 = get('v13', 'long', arg), get('v12', 'long', arg)
    new, old = ok(r3), ok(r2)
    assert new['calls'][0][1] == 'NotMetadata'
    assert masked(new['calls']) == masked(old['calls'])
    full = [x for x in v12_rows(old, r2.prog, old['pid']) if x['via'] != 'header'][0]['reason']
    assert len(full) > 1500
    xs = [o for o in objs(new, r3.prog) if o['k'] == 'x']
    assert len(xs) == 1
    form_ok(xs[0])
    assert full.startswith(xs[0]['why']) and len(xs[0]['why']) < len(full)
    assert xs[0]['why'].startswith('numbers metadata refused: holds time-like columns')
    assert (xs[0]['c'], xs[0]['v']) == ('BTC', 'guard')


# ---------------- the guard's day edge on a real numbers file ----------------
def test_real_numbers_day_edge(get):
    r3, r2 = get('v13', 'edge'), get('v12', 'edge')
    new, old = ok(r3), ok(r2)
    name, kind, val = new['calls'][0]
    assert kind == 'ok', new['calls']
    n, tmin, tmax = val
    d0 = _t(2025, 10, 21, 0, 0, 0)
    assert n > 0 and tmin > d0
    assert tmax == d0 + 86400      # the minute ending at 00:00 of the next day belongs to this day: (d0, d0 + 86400]
    assert new['calls'] == old['calls']
    os_ = objs(new, r3.prog)
    assert [o['k'] for o in os_] == ['h', 'o', 'f']
    assert okey(os_[1]) == ('numbers', 'BTC', DAY, 'guard') == v12_key([x for x in v12_rows(old, r2.prog, old['pid'])][-1])


def test_real_example1_same_answers_as_v1_2(get):
    arg = {'ops': EX1}
    new, old = ok(get('v13', 'seq', arg)), ok(get('v12', 'seq', arg))
    assert new['calls'] == old['calls']
    assert [c[2] for c in new['calls']] == [1440, 1440, 43200, 1440, 1440, 43200, new['calls'][6][2]]
    assert new['calls'][6][2] > 0


# ---------------- Example 2: two spawned pool workers, one file ----------------
def test_known_example2_two_workers_one_file(get, cds):
    r = get('v13', 'ex2', {'cds': cds})
    res = ok(r)
    pids = [w[0] for w in res['workers']]
    assert len(set(pids)) == 2
    assert all(c[1] == 'ok' for w in res['workers'] for c in w[2])
    os_ = objs(res, r.prog)
    assert {o['p'] for o in os_} == set(pids)
    kinds = [o['k'] for o in os_]
    assert (kinds.count('h'), kinds.count('o'), kinds.count('f'), kinds.count('x')) == (2, 100, 2, 0)
    for pid in pids:
        mine = [o for o in os_ if o['p'] == pid]
        assert [o['k'] for o in mine] == ['h'] + ['o'] * 50 + ['f']
        assert sorted(okey(o) for o in mine[1:-1]) == sorted(('TABLE', c, d, 'guard') for c, d in cds)
        assert (mine[-1]['n'], mine[-1]['files'], mine[-1]['cd']) == (50, 50, 50)
        for o in mine:
            form_ok(o)


def test_speed_example2_under_60_s(get, cds):
    """ask Speed budget: tests under 60 s; 2 workers x 50 opens, spawn included"""
    res = ok(get('v13', 'ex2', {'cds': cds}))
    assert res['t1'] - res['t0'] < 60, res['t1'] - res['t0']


# ---------------- Example 4: a killed spawned worker ----------------
def test_known_example4_killed_worker_keeps_lines(get, cds):
    r = get('v13', 'kill', {'cds': cds[:2]})
    res = ok(r)
    (wpid, _, out), = res['workers']
    assert all(c[1] == 'ok' for c in out), out
    assert res['exitcodes'] == [-9]
    mine = objs(res, r.prog, pid=wpid)
    assert [o['k'] for o in mine] == ['h', 'o', 'o']       # no footer (ask Example 4)
    assert [okey(o) for o in mine[1:]] == [('TABLE', c, d, 'guard') for c, d in cds[:2]]
    for o in mine:
        form_ok(o)


# ---------------- everything else as V1_2 ----------------
def test_known_guard_v8_and_list_byte_for_byte(src13):
    assert src13 is not None, 'no code'
    for n in ('guard_v8.py', 'ALLOWED_DAYS.parquet'):     # R2.8
        assert (src13 / n).read_bytes() == Path(f'{V12}/src/{n}').read_bytes(), n


def test_known_only_log_writing_changed(src13):
    """R2.8: in guard_v9g.py only the log writing changes: every other V1_2 function is the same code; _install keeps every
    hook (its own header call may change); every V1_2 module assignment other than ROWS and CURRENT stays"""
    assert src13 is not None and (src13 / 'guard_v9g.py').is_file(), 'no code'
    a = ast.parse(Path(f'{V12}/src/guard_v9g.py').read_text(encoding='utf-8'))
    b = ast.parse((src13 / 'guard_v9g.py').read_text(encoding='utf-8'))

    def tops(t):
        return {n.name: n for n in t.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    A, B = tops(a), tops(b)
    for name, node in A.items():
        if name not in ('_log', 'flush', '_append', '_logpath', '_hour', '_install'):
            assert name in B and ast.dump(B[name]) == ast.dump(node), name

    def hooks(fn):
        return [ast.dump(s) for s in fn.body
                if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Call) and isinstance(s.value.func, ast.Name)
                        and s.value.func.id.startswith('_'))]
    assert '_install' in B and hooks(B['_install']) == hooks(A['_install'])
    have = {ast.dump(n) for n in b.body if isinstance(n, (ast.Assign, ast.If, ast.ImportFrom))}
    for n in a.body:
        if isinstance(n, (ast.Assign, ast.If, ast.ImportFrom)):
            names = {x.id for x in ast.walk(n) if isinstance(x, ast.Name)}
            if not names & {'ROWS', 'CURRENT'}:
                assert ast.dump(n) in have, ast.unparse(n)


def test_known_v1_2_test_same_as_v1_1_passes(src13, work):
    """ask Accepted when: V1_2 tests/test_same_as_v1_1.py with V1_2 as old and this src as new. Its child is run as it is on each
    side; its last pass rule (both logd equal) cannot hold for two src folders, since LOGD is each guard's own folder +
    /OPENLOG_V9 (V1_2 line 26), so logd is checked per side (as guard_hourly_log's T2 test did)"""
    assert src13 is not None, 'no code'
    text = Path(f'{V12}/tests/test_same_as_v1_1.py').read_text(encoding='utf-8')
    child = text.split("CHILD = r'''", 1)[1].split("'''", 1)[0]
    N[0] += 1
    script = work / f'gcsame{TOKEN}n{N[0]}.py'
    script.write_text(child, encoding='utf-8')

    def side(src):
        r = subprocess.run([sys.executable, '-B', str(script), str(src)], capture_output=True, text=True, env=_env(), timeout=280)
        assert r.returncode == 0, r.stderr[-2000:]
        out = json.loads(r.stdout.strip().splitlines()[-1])
        for n in os.listdir(out['logd']):
            if n.startswith(script.stem + '_'):
                MADE.append(os.path.join(out['logd'], n))
        return out
    a, b = side(work / 'v12src'), side(src13)
    keys = sorted(k for k in a if k not in ('run_id', 'logd'))
    assert sorted(k for k in b if k not in ('run_id', 'logd')) == keys
    assert [k for k in keys if a[k] != b[k]] == [], {k: (a[k], b[k]) for k in keys if a[k] != b[k]}
    assert a['allowed_n'] > 0
    assert b['logd'] == os.path.realpath(src13) + '/OPENLOG_V9'


# ---------------- the one command (answers.toml command) ----------------
def _cli(src13, *args):
    N[0] += 1
    run = f'gct{TOKEN}n{N[0]}'
    env = dict(_env(), GUARD_V9_RUNID=run)
    r = subprocess.run([sys.executable, '-B', str(src13 / 'guard_open_check.py'), *args], capture_output=True, text=True,
                       env=env, timeout=120)
    return r, run


def _cli_lines(r, run):
    """the command's file is shared by every guard_open_check run of the hour, so only this run's lines are taken: the header
    whose r is this run's id, and the lines of its pid after it"""
    path = r.stdout.strip().splitlines()[-1]
    assert path.endswith('.jsonl') and re.fullmatch(r'guard_open_check_\d{8}T\d{2}\.jsonl', os.path.basename(path)), path
    got = [json.loads(x) for x in Path(path).read_text(encoding='utf-8').splitlines()]
    i = next(i for i, o in enumerate(got) if o['k'] == 'h' and o['r'] == run)
    return [o for o in got[i:] if o['p'] == got[i]['p']]


def test_real_command_allowed_day(src13):
    assert src13 is not None, 'no code'
    r, run = _cli(src13, '--coin', 'BTC', '--day', DAY)
    assert r.returncode == 0, r.stderr[-2000:]
    got = _cli_lines(r, run)
    assert [o['k'] for o in got] == ['h', 'o', 'f']
    assert okey(got[1]) == ('TABLE', 'BTC', DAY, 'guard')
    assert (got[2]['n'], got[2]['files'], got[2]['cd']) == (1, 1, 1)


def test_planted_command_refused_day(src13):
    assert src13 is not None, 'no code'
    r, run = _cli(src13, '--coin', 'BTC', '--day', REFUSED)
    assert r.returncode == 2, r.stderr[-2000:]
    got = _cli_lines(r, run)
    assert [o['k'] for o in got] == ['h', 'x', 'f']
    assert (got[1]['c'], got[1]['d']) == ('BTC', 'not allowed')
    assert REFUSED not in json.dumps(got[1]) and REFUSED.replace('-', '') not in json.dumps(got[1])


def test_planted_command_bad_arguments(src13):
    assert src13 is not None, 'no code'
    r, _ = _cli(src13)
    assert r.returncode == 2
    assert 'Traceback' not in r.stderr
