"""kit_v1.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026): the planted world of the live layer's proofs, shared by
equality_scenario_v1.py (the change gate, DESIGN 5.1) and the gap tests (test_gaps_v1.py G1-G5). It reads the home it is given and never
imports the live layer's code itself (each caller does, from the edition under test).
  WORLD    feed (the recorder's files, written by the exact planted kit tree/team/LIVELAYER/code/test_livelayer_v1_feed_v5.py: Sim,
           trade_row, liq_row, planted), the feed roster X, Y, Z (Z = ZZUSDT), the A1 rosters (ROSTER_20261019: X, Y; ROSTER_20261026, the
           planted Monday: X, Y, Z), a BUILT lab-day root with one PCT24 table (day 20261024; day 20261025's planted during the run),
           out, state, spill, pct_cache
  CLOCK    D0 = Mon 26 Oct 2026 00:00Z; COLD at 23:50:00 (T0), the kill at 23:58:10 (T_KILL), the seal child after 00:05, the new
           PCT table at 00:02:00 (T_PCT), the end at 00:20:00 (T1); the shadow stepped on the 250 ms grid
  FEED     X, Y, Z trades and liquidations (planted, seed 26) with: a GAP (X ids n..n+4 never recorded, the Router's GAP mark written when
           the next id arrives), 3 NA rows (Y, price 0 and amount 0), two late rows (X, exchange time 20 s and 700 s before receipt: a
           LATE correction and one beyond the keep; eight more 596.5-603.5 s back, across the keep's edge, 00:11:40-00:11:47), a twin (an
           X trade received again 1 s later: the id dedupe), a 30 s trade-writer stall (23:53:20-23:53:50), the liq stream silent from
           00:00:00 to 00:16:05 but one row at 00:00:00.3 (A1's market silence, 960 s: at 00:16:00 it is 959.7 s), liquidation bursts
           (X SELL at 23:54:00, Z BUY at 00:16:30; 30 rows of 50 each in 15 s)
  SERVICE  the settings of settings_shadow_v8.json (engine live, c22, c0_mode tl, ind, flow, bands; w floor 2 s, cap 5 s) with the
           world's folders, and the live service's environment only: the settings' env block (set by load_settings) and the plist's
           LIVELAYER_LAB_DAYS, LIVELAYER_REAL_ROOT; every other LIVELAYER_* is removed, so the path defaults the service runs on are the
           ones exercised (DESIGN R4).
  V1.4     (LIVE4_LL 6 Nov 2026) a home with code/ll_l1_inputs.py is V1.4: its settings add bands_seed (world/history/PCT24_SEED_20261024
           .arrow, planted from the same rows as the BUILT table of day 20261024, with the seed's metadata), and its service environment
           has no LIVELAYER_LAB_DAYS (V1.4 refuses it: ll_l1_inputs); an older home keeps V1_3_6's (its bands read the BUILT root)."""
import calendar
import hashlib
import importlib.util
import json
import os
import pickle
import subprocess
import sys

NS = 1_000_000_000
MS = 1_000_000
US = 1_000_000
D0 = calendar.timegm((2026, 10, 26, 0, 0, 0)) * NS             # Monday: Z joins the A1 roster this day
T0 = D0 - 600 * NS                                               # COLD start, Sun 23:50:00
T_KILL = D0 - 110 * NS                                           # the kill and the WARM start, 23:58:10
T_PCT = D0 + 120 * NS                                            # day 20261025's PCT24 table appears (LAB1's build), 00:02:00
T1 = D0 + 1200 * NS                                              # the end, 00:20:00
STALL = ('trade', D0 - 400 * NS, D0 - 370 * NS)                  # the trade writer stalls 30 s, 23:53:20-23:53:50
STEP_NS = 250 * MS
SEED = 26
ROSTER_FEED = 'coin,binance_symbol\nX,XUSDT\nY,YUSDT\nZ,ZZUSDT\n'
A1_ROSTERS = {'ROSTER_20261019.csv': 'coin,binance_symbol\nX,XUSDT\nY,YUSDT\n', 'ROSTER_20261026.csv': ROSTER_FEED}
SERVICE_ENV_KEYS = ('LIVELAYER_C22', 'LIVELAYER_SCOUT_ALARMS', 'LIVELAYER_LAB3', 'LIVELAYER_FEED_CODE', 'LIVELAYER_E_PX2')
KIT_REL = os.path.join('tree', 'team', 'LIVELAYER', 'code', 'test_livelayer_v1_feed_v5.py')
EDGES = ('0_1', '1', '5') + tuple(str(5 * k) for k in range(2, 20)) + ('99', '99_9')


def v14(home):
    """True for a V1.4 home (the input kinds module is there)"""
    return os.path.isfile(os.path.join(home, 'code', 'll_l1_inputs.py'))


def seed_path(world):
    return os.path.join(world, 'history', 'PCT24_SEED_20261024.arrow')


PLANT_SEED = r'''
import sys, json
f, day, rows = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
import pyarrow as pa
t = pa.Table.from_pylist(rows).replace_schema_metadata({'source_day': day, 'made_by': 'kit_v1 plant_seed (planted)'})
with pa.OSFile(f, 'wb') as sink, pa.ipc.new_file(sink, t.schema) as w:
    w.write_table(t)
print('SEED planted', day)
'''


def plant_seed(world, day=20261024):
    """V1.4: the band seed of the planted world: the BUILT table's rows of day (pct_rows), as the release history/ seed is made"""
    os.makedirs(os.path.dirname(seed_path(world)), exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k not in ('LL_LOADED_DIR', 'PYTHONPATH')}
    rows = [dict(r, n=100) for r in pct_rows(day)]
    r = subprocess.run([sys.executable, '-B', '-c', PLANT_SEED, seed_path(world), str(day), json.dumps(rows)], capture_output=True, text=True, env=env)
    if r.returncode != 0:
        raise RuntimeError('seed plant failed: %s' % (r.stdout + r.stderr)[-600:])


def sha16_file(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def edition(home):
    """('code', entry) for V1.2 and later (code/ by layer), ('tree', entry) for V1.0-V1.1; entry relative to the home"""
    if os.path.isfile(os.path.join(home, 'code', 'livelayer_v1_shadow_v21.py')):                # V1.5 (LIVE4 26 Nov): the A02N edition
        return 'code', os.path.join('code', 'livelayer_v1_shadow_v21.py')
    if os.path.isfile(os.path.join(home, 'code', 'livelayer_v1_shadow_v18.py')):
        return 'code', os.path.join('code', 'livelayer_v1_shadow_v18.py')
    if os.path.isfile(os.path.join(home, 'tree', 'team', 'LIVELAYER', 'code', 'livelayer_v1_shadow_v18.py')):
        return 'tree', os.path.join('tree', 'team', 'LIVELAYER', 'code', 'livelayer_v1_shadow_v18.py')
    raise SystemExit('REFUSED: no livelayer_v1_shadow_v18.py in %s (code/ or tree/team/LIVELAYER/code/)' % home)


def code_dirs(home):
    """the folders the edition's own LIVELAYER modules must come from (relative to the home)"""
    if edition(home)[0] == 'code':
        return ('code',)
    return tuple(os.path.join('tree', 'team', 'LIVELAYER', d) for d in ('code', 'indicators', 'flow'))


def team(home):
    return os.path.join(home, 'tree', 'team')


def env_block(home):
    T = team(home)
    return {'LIVELAYER_C22': os.path.join(T, 'BED', 'scripts', 'cusum', 'frozen_c22_7e2a11d33f0ed7f4'),
            'LIVELAYER_SCOUT_ALARMS': os.path.join(T, 'RESEARCH', 'tools', 'alarms'), 'LIVELAYER_LAB3': os.path.join(T, 'LAB3', 'code'),
            'LIVELAYER_FEED_CODE': os.path.join(T, 'FEED', 'code'), 'LIVELAYER_E_PX2': os.path.join(T, 'PRICES', 'code', 'e_px2')}


def service_env(world, home=None):
    """os.environ as the live service has it: no other LIVELAYER_* (units exports more), the plist's two data folders (V1.4: one,
    LIVELAYER_REAL_ROOT: its plist names no LIVELAYER_LAB_DAYS)"""
    for k in [k for k in os.environ if k.startswith('LIVELAYER_') or k in ('FEED_CODE', 'METRICS_V1', 'LAB3_PCT_ROOT', 'LAB3_PCTX_ROOT',
                                                                            'LAB3_ROOT', 'VOLAT_REPO_FOR')]:
        del os.environ[k]
    os.environ.update(LIVELAYER_LAB_DAYS=os.path.join(world, 'lab_days'), LIVELAYER_REAL_ROOT=os.path.join(world, 'out'),
                      OMP_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')
    if home is not None and v14(home):
        del os.environ['LIVELAYER_LAB_DAYS']


def make_world(world, home):
    os.makedirs(world)
    for k in ('feed', 'roster', 'a1_roster', 'lab_days', 'out', 'state', 'spill', 'pct_cache'):
        os.makedirs(os.path.join(world, k))
    with open(os.path.join(world, 'roster', 'ROSTER_20261019.csv'), 'w') as f:
        f.write('# planted feed roster\n' + ROSTER_FEED)
    for n, t in sorted(A1_ROSTERS.items()):
        with open(os.path.join(world, 'a1_roster', n), 'w') as f:
            f.write('# planted A1 roster\n' + t)
    plant_pct(home, os.path.join(world, 'lab_days'), 20261024)
    plant_seed(world)


def pct_rows(day):
    """one PCT24 table: A1.S01 and A1.S02 of X, Y, Z, window 14, three sides; cuts rising with the edge (planted, day-dependent)"""
    out = []
    f = 1.0 if day % 2 == 0 else 1.5
    for metric in ('A1.S01', 'A1.S02'):
        for owner in ('X', 'Y', 'Z'):
            for side in ('pooled', 'minus', 'plus'):
                r = dict(metric=metric, owner=owner, window=14, side=side, code='CUTS', empty='', group='A1')
                for i, e in enumerate(EDGES):
                    r['c_' + e] = float(f * 50.0 * (i + 1) ** 2)
                out.append(r)
    return out


PLANT_PCT = r'''
import sys, json
lab3, root, day, rows = sys.argv[1], sys.argv[2], int(sys.argv[3]), json.loads(sys.argv[4])
sys.path.insert(0, lab3)
import pyarrow as pa
from lab3 import tb
tb.write_table_part(root, day, {'PCT24': pa.Table.from_pylist(rows)}, [])
print('PCT24 planted', day)
'''


def plant_pct(home, lab_days, day):
    """the day's PCT part written by lab3.tb.write_table_part (the home's copy), in a child process: the scenario process never imports
    lab3 itself (the service's own imports decide what it loads)"""
    env = {k: v for k, v in os.environ.items() if k not in ('LL_LOADED_DIR', 'PYTHONPATH')}
    r = subprocess.run([sys.executable, '-B', '-c', PLANT_PCT, os.path.join(team(home), 'LAB3', 'code'), lab_days, str(day),
                        json.dumps(pct_rows(day))], capture_output=True, text=True, env=env)
    if r.returncode != 0:
        raise RuntimeError('PCT plant failed: %s' % (r.stdout + r.stderr)[-600:])


def settings(world, home, python):
    """the live settings (settings_shadow_v8.json's keys and values) with the world's folders and this home's code folders"""
    E = env_block(home)
    return dict(feed_root=os.path.join(world, 'feed'), roster_csv=os.path.join(world, 'roster', 'ROSTER_20261019.csv'),
                a1_roster_dir=os.path.join(world, 'a1_roster'), out_root=os.path.join(world, 'out'), state_dir=os.path.join(world, 'state'),
                spill_dir=os.path.join(world, 'spill'), poll_s=0.25, ckpt_s=60, max_gap_s=120, seal_at_s=300, status_s=60,
                w_default_us=2_000_000, batch_s=0.1, match_wait_s=10.0, seal_nice=10, ram_alarm_mb=2048, w_floor_us=2_000_000,
                w_cap_us=5_000_000, python=python,
                engine=dict(live=True, c22=E['LIVELAYER_C22'], c0_mode='tl', ind=True, flow=True, bands=True,
                            bands_cache=os.path.join(world, 'pct_cache')),
                env={k: E[k] for k in SERVICE_ENV_KEYS}, **({'bands_seed': seed_path(world)} if v14(home) else {}))


def load_kit(home):
    """the planted feed kit (exact copy in tree/), imported by its file; sys.path is put back as it was after (the kit puts its own
    folder, tree/team/LIVELAYER/code, first: left there, a later import by name of the service, e.g. the seal at 00:05, could take the
    tree copy: R2)"""
    saved = list(sys.path); before = set(sys.modules)
    try:
        sp = importlib.util.spec_from_file_location('test_livelayer_v1_feed_v5', os.path.join(home, KIT_REL))
        m = importlib.util.module_from_spec(sp); sys.modules['test_livelayer_v1_feed_v5'] = m; sp.loader.exec_module(m)
    finally:
        sys.path[:] = saved
    kd = os.path.dirname(os.path.abspath(os.path.join(home, KIT_REL))); cd = os.path.join(home, 'code')
    for n in sorted(set(sys.modules) - before):                    # V1.4.1: a tree/ module the kit imported by a name code/ also has (the
        f = getattr(sys.modules[n], '__file__', None) or ''        # feed, livelayer_v1_feed_v5) is not left in sys.modules: the service
        if f and os.path.dirname(os.path.abspath(f)) == kd and os.path.exists(os.path.join(cd, os.path.basename(f))):   # under test imports
            del sys.modules[n]                                     # code/'s copy, as it does in production (R1 A11 test F2 found it)
    return m


def feed_marks(K):
    """FEED's feed_v2_marks (the Router's GAP marks the planted feed writes), from the kit's FEED code folder; sys.path put back after"""
    saved = list(sys.path)
    try:
        if K.FEED_DIR not in sys.path:
            sys.path.insert(0, K.FEED_DIR)
        import feed_v2_marks as MK
    finally:
        sys.path[:] = saved
    return MK


def events(K):
    """the planted feed (receive order) and the GAP mark to write: (events, (symbol, first id, last id, receive ns of the next row))"""
    ev = K.planted(T0 + NS, T1, seed=SEED)
    xs = [k for k, (s, r) in enumerate(ev) if s == 'trade' and r['symbol'] == 'XUSDT']
    drop = set(xs[640:645]); ids = [ev[k][1]['t'] for k in sorted(drop)]; nxt = ev[xs[645]][1]['recv_wall_ns']
    ev = [x for k, x in enumerate(ev) if k not in drop]
    ys = [k for k, (s, r) in enumerate(ev) if s == 'trade' and r['symbol'] == 'YUSDT']
    for k in (ys[500], ys[501], ys[900]):                                      # the venue's NA rows: price 0, amount 0
        r = ev[k][1]
        ev[k] = ('trade', K.trade_row('YUSDT', r['t'], r['T'], r['recv_wall_ns'], '0', '0', r['m'], r['frame_seq']))
    i = 900000
    late = [(D0 - 300 * NS, 20 * NS, 5), (D0 + 400 * NS, 700 * NS, 6)]          # late rows: an id never used, an older exchange time
    late += [(D0 + 700 * NS + k * NS, (596 + k) * NS + 500 * MS, 7 + k) for k in range(8)]   # 596.5 .. 603.5 s back: across the keep's edge
    for recv, back, tid in late:
        i += 1
        ev.append(('trade', K.trade_row('XUSDT', tid, (recv - back) // MS, recv, '101.2500', '0.700', False, i)))
    tw = [r for s, r in ev if s == 'trade' and r['symbol'] == 'XUSDT' and r['recv_wall_ns'] > D0 + 500 * NS][0]
    i += 1                                                                     # a twin: the same trade received again 1 s later
    ev.append(('trade', K.trade_row('XUSDT', tw['t'], tw['T'], tw['recv_wall_ns'] + NS, BLX(K, tw, 'p'), BLX(K, tw, 'q'), tw['m'], i)))
    q0, q1 = D0, D0 + 965 * NS                                                 # the liq stream silent 16 min (A1 market silence, 960 s)
    ev = [x for x in ev if not (x[0] == 'forceOrder' and q0 < x[1]['recv_wall_ns'] <= q1)]
    i += 1
    ev.append(('forceOrder', K.liq_row('XUSDT', (D0 + 300 * MS) // MS, D0 + 400 * MS, 'SELL', '100.00', '1.000', i)))
    for sym, side, at, px in (('XUSDT', 'SELL', D0 - 360 * NS, '99.50'), ('ZZUSDT', 'BUY', D0 + 990 * NS, '1.02')):
        for n in range(30):
            i += 1; recv = at + n * 500 * MS
            ev.append(('forceOrder', K.liq_row(sym, (recv - 150 * MS) // MS, recv, side, px, '50.000', i)))
    ev.sort(key=lambda x: x[1]['recv_wall_ns'])
    return ev, ('XUSDT', ids[0], ids[-1], nxt)


def BLX(K, r, f):
    """the exchange's text of field f of a planted row (the kit's own dec/undec)"""
    return K.BL.undec(r[f + '_m'], r[f + '_e'])


def loaded_rows(home):
    """every module of this process whose file is inside the home: (name, path relative to the home, sha16), sorted; the modules loaded by
    path that are not in sys.modules (the alarms as 'livelayer_alarms', the PRICE rule as 'livelayer_px3s_v2_<sha16>') are found among the
    live objects (gc), so they are listed too"""
    import gc
    import types
    hr = os.path.realpath(home); seen = set(); out = []
    found = [(getattr(m, '__name__', '?'), getattr(m, '__file__', None)) for m in list(sys.modules.values())]
    for o in gc.get_objects():                       # a module object loaded by path may be gone; its functions' globals stay
        if isinstance(o, types.ModuleType):
            found.append((o.__name__, getattr(o, '__file__', None)))
        elif isinstance(o, types.FunctionType):
            found.append((o.__globals__.get('__name__', '?'), o.__globals__.get('__file__')))
    for name, f in found:
        if not f or not isinstance(f, str) or not os.path.isfile(f):
            continue
        p = os.path.realpath(os.path.abspath(f)); key = (name, p)
        if p.startswith(hr + os.sep) and key not in seen:
            seen.add(key); out.append((name, os.path.relpath(p, hr), sha16_file(p)))
    return sorted(out)


class _Stand(object):
    """stands in for any class or function named inside a pickle: nothing is imported, every call, state and item is accepted and kept"""
    def __new__(cls, *a, **k):
        o = object.__new__(cls); o.__dict__['_held'] = list(a) + list(k.values())
        return o

    def __init__(self, *a, **k):
        pass

    def __setstate__(self, st):
        self.__dict__['_held'].append(st)

    def __setitem__(self, k, v):
        self.__dict__['_held'].append(v)

    def append(self, v):
        self.__dict__['_held'].append(v)

    def extend(self, vs):
        self.__dict__['_held'].extend(vs)

    def add(self, v):
        self.__dict__['_held'].append(v)


def pickle_names(data):
    """the module.qualname of every class or function a pickle names, and of the pickles held inside it as bytes (the engine's
    checkpoint inside a slot), never imported; a pickle that cannot be read this way raises (never an empty answer)"""
    names = set()

    class U(pickle.Unpickler):
        def find_class(self, module, name):
            names.add('%s.%s' % (module, name))
            return type(name, (_Stand,), {})

    def walk(x, depth=0):
        if depth > 40:
            return
        if isinstance(x, (bytes, bytearray)) and x[:2] == b'\x80\x04':
            walk(U(__import__('io').BytesIO(bytes(x))).load(), depth + 1)
        elif isinstance(x, dict):
            for v in x.values():
                walk(v, depth + 1)
        elif isinstance(x, (list, tuple, set, frozenset)):
            for v in x:
                walk(v, depth + 1)
        elif isinstance(x, _Stand):
            walk(x.__dict__['_held'], depth + 1)
    walk(bytes(data))
    return sorted(names)
