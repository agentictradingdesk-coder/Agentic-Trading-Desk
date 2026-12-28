#!/usr/bin/env python3
"""u2_faces/livelayer.py -- THE LIVE TAB ON THE NEW LIVE LAYER (UI, 22 Oct 2026). ; 20:49: "read the right information from the live layer and update the information constantly and fast with no big ram usage or
anything resource waste"; 20:54: "all the new alarms should be also printed on the live tab in the UI of course. So live we can see when
there is a live alarm".
WHERE THE NUMBERS COME FROM: code/u2_livesnap.py, run as its own short process (nice 10) at most once per new checkpoint of the live shadow
(com.volat.livelayer_shadow, every 60 s), writes <cache_live>/latest.json and the per coin record files. This face only reads those files and
the live layer's own spill files: the server never unpickles the live layer's state, so its memory stays flat.
NAMES: METRICS_V1 through lab3.catalog (u2_lab3day.name_fields, the Day tab's names) when METRICS lists the code; else the live layer's own
generated catalogue (team/LIVELAYER/CATALOG_V1.tsv, CATALOG_SEAL_V1.tsv), said on every such name.
ROUTES: /livelayer/ (every coin x every metric, newest value, the fires, the layer's status; ?v=<snap id> answers 'same' when nothing is
new) and /livelayerseries/ (one metric of one coin over a day, or only the rows after ?since=<us>). READ-ONLY. PAPER F258."""
import calendar
import csv
import json
import os
import subprocess
import sys
import threading
import time

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # .../ui2_20260817/code
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SNAP = os.path.join(HERE, 'u2_livesnap.py')
PY = '/Library/Frameworks/Python.framework/Versions/3.11/bin/python3'
CACHE = os.environ.get('U2_LIVE_CACHE') or os.path.join(os.path.dirname(HERE), 'cache_live')
LL_DIR = os.environ.get('U2_LIVE_DIR', '')     # settings (28 Oct 2026)
CATS = (os.path.join(LL_DIR, 'CATALOG_V1.tsv'), os.path.join(LL_DIR, 'CATALOG_SEAL_V1.tsv'))
MIN_GAP_S = 15.0                      # the snapshot runs at most once per new checkpoint, and never twice within this
SLOW_S = 120.0                        # a snapshot still running after this is killed so a fresh one can start (LIVE4 29 Oct 10:17:45Z ask 1, V2.3)
ERR_LOG = os.path.join(CACHE, 'livesnap.err.log')   # the snapshot's stderr, appended (LIVE4 ask 2, V2.3; was DEVNULL)
KEEP_S = float(os.environ.get('U2_LIVE_KEEP_S', '0') or 0)   # the server's own refresh (LIVE4 30 Oct 14:24:09Z): fresh() every KEEP_S s, 0 = off
US = 1_000_000
SUB = ('THE LIVE TAB: the new live layer (the shadow on the live feed), every coin and every metric, newest value first, and every alarm as '
       'it fires. The live layer saves its numbers to disk once a minute; this page checks every 10 s and moves the moment a new save lands. '
       'Names: METRICS_V1 (the Day tab\'s names) where it lists the code, else the live layer\'s own catalogue, said beside the name. '
       'Read only: the live layer and the feed are never touched.')

# the groups of the table, in order; a metric no group names lands in 'Other', so a new metric shows the minute it appears
GROUPS = (
    ('price', 'Price, 3 s bins', ('PRICE.px', 'PRICE.hi', 'PRICE.lo', 'PRICE.n', 'PRICE.buy', 'PRICE.sell')),
    ('nautilus', 'Indicators (minute)', ('NAUTILUS.S01', 'NAUTILUS.S02', 'NAUTILUS.S09')),   # engine v14, 23 Oct 2026
    ('a1', 'Liquidations, 5 s steps (A1)', ('A1.S01', 'A1.S02')),
    ('c0', 'Alarm C0 (price swing)', ('C0', 'C0.S_dn', 'C0.R_up', 'C0.R_dn', 'C0.sigma', 'C0.feeds', 'C0.warm', 'C0.skipped_stale')),
    ('a01', 'Alarm A01 (liquidation burst starts)', ('A01.S.side+1', 'A01.S.side-1', 'A01.bar.side+1', 'A01.bar.side-1', 'A01.cover.side+1',
                                         'A01.cover.side-1', 'A01.refr_left')),
    ('a02', 'Alarm A02 (liquidation burst peaks)', ('A02.f15.side+1', 'A02.f15.side-1', 'A02.peak15.side+1', 'A02.peak15.side-1',
                                          'A02.grown.side+1', 'A02.grown.side-1', 'A02.quiet.side+1', 'A02.quiet.side-1',
                                          'A02.disagree.side+1', 'A02.disagree.side-1')),
    ('state', 'The layer\'s own state', ('STATE.size',)),
    ('market', 'The layer\'s timing (market)', ('LIVE.STEP.PRICE', 'LIVE.STEP.A1', 'LIVE.NROWS.PRICE', 'LIVE.NROWS.A1')),
)
PRICE_WORDS = {'px': ('close', 'price'), 'hi': ('high', 'price'), 'lo': ('low', 'price'), 'n': ('trades', 'count'),
               'buy': ('taker buy', ''), 'sell': ('taker sell', '')}
_LOCK = threading.Lock()
_FLOCK = threading.Lock()
_KIDS = []
_LAST = [0.0]
_RUN = []                             # (Popen, started) of the snapshot running now
_CAT = {}


def _nicer():
    """the child's own priority one notch lower (nice 10 more), never a reason not to start: when the server already runs at the
    lowest priority (nice 20, as after a restart from a reniced job, 29 Oct 2026), macOS os.nice raises EPERM, the child stays as it is"""
    try:
        os.nice(10)
    except OSError:
        pass


# ---------------------------------------------------------------- the snapshot, kept fresh
def _read_json(p):
    try:
        with open(p, 'rb') as f:
            return json.loads(f.read())
    except (OSError, ValueError):
        return None


def _checkpoint_mtime(snap):
    d = ((snap or {}).get('meta') or {}).get('state_dir') or os.environ.get('U2_LIVE_STATE', '')
    ms = []
    for n in ('shadow_ckpt_A.pkl', 'shadow_ckpt_B.pkl'):
        try:
            ms.append(os.path.getmtime(os.path.join(d, n)))
        except OSError:
            pass
    return max(ms) if ms else None


def fresh():
    """latest.json; when the live layer saved a newer checkpoint than the one it was made from, the snapshot is STARTED in the
    background (LAB1 MUST 08:45:27Z: /usr/sbin/taskpolicy -b and nice 10; one at a time, never twice within MIN_GAP_S) and the page
    answers at once with the last snapshot: the next ask (10 s later) has the new one. A run that ended badly is said once (stderr).
    V2.3 (LIVE4 29 Oct 10:17:45Z, the owner go): a run older than SLOW_S is KILLED, reaped and said (rc KILLED_SLOW, page and server log)
    so a fresh one can start in the same ask; the run's stderr is appended to ERR_LOG."""
    p = os.path.join(CACHE, 'latest.json')
    snap = _read_json(p)
    ran = None
    with _LOCK:
        kid = _RUN[0] if _RUN else None
        if kid is not None and kid[0].poll() is not None:              # the last run ended: reaped, its outcome said
            r = kid[0]; ran = {'rc': r.returncode, 's': round(time.time() - kid[1], 3)}
            if r.returncode != 0:
                sys.stderr.write('LIVESNAP rc %s\n' % r.returncode); sys.stderr.flush()
            _RUN[:] = []; kid = None
        if kid is not None and time.time() - kid[1] > SLOW_S:         # stuck: killed, reaped, said; a fresh one may start below
            age = round(time.time() - kid[1], 1)
            try:
                kid[0].kill()
            except OSError:
                pass
            try:
                kid[0].wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass
            sys.stderr.write('LIVESNAP killed after %s s (stuck)\n' % age); sys.stderr.flush()
            ran = {'rc': 'KILLED_SLOW', 's': age}; _RUN[:] = []; kid = None
        ck = _checkpoint_mtime(snap)
        had = ((snap or {}).get('meta') or {}).get('checkpoint_mtime')
        if kid is None and (snap is None or (ck and (had is None or ck > had))) and time.time() - _LAST[0] >= MIN_GAP_S:
            _LAST[0] = time.time()
            env = dict(os.environ, U2_LIVE_CACHE=CACHE)
            os.makedirs(CACHE, exist_ok=True)
            with open(ERR_LOG, 'ab') as err:                             # the child keeps its own copy of the handle
                _RUN[:] = [(subprocess.Popen(['/usr/sbin/taskpolicy', '-b', PY, '-B', SNAP], stdout=subprocess.DEVNULL,
                                             stderr=err, env=env, cwd=HERE, preexec_fn=_nicer), time.time())]
            ran = dict(ran or {}, started=True)
    return snap, ran



# ---------------------------------------------------------------- the server keeps the snapshot fresh itself (UI2 V2.2)
# LIVE4 30 Oct 2026 14:24:09Z: with no Live page open nothing asked /livelayer/, so latest.json went 18 min old and a runner keeper
# (killed by the watchdog after 4 h) had to ask every minute. Now the server's own thread calls fresh() every KEEP_S seconds (ui2.sh sets
# U2_LIVE_KEEP_S=60): the same one-at-a-time, MIN_GAP_S-guarded start as a page ask, so it adds no second snapshot beside one running.
_KEEPER = []
_KLOCK = threading.Lock()


def _keeper_loop(every, stop, rounds=None, ask=None):
    """fresh() now, then every `every` seconds until `stop` is set (or `rounds` asks, for the tests); a failed ask is said once on stderr
    and the loop goes on: a bad minute never ends the refresh."""
    ask = ask or fresh
    n = 0
    while True:
        try:
            ask()
        except Exception as e:                                        # noqa: BLE001 -- said, never silent, never fatal
            sys.stderr.write('LIVEKEEP %s: %s\n' % (type(e).__name__, e)); sys.stderr.flush()
        n += 1
        if rounds is not None and n >= rounds:
            return n
        if stop.wait(every):
            return n


def start_keeper(every=None):
    """starts the one keeper thread (daemon) when every > 0; a second call starts nothing. Returns True when it started one."""
    every = KEEP_S if every is None else float(every)
    with _KLOCK:
        if every <= 0 or _KEEPER:
            return False
        stop = threading.Event()
        t = threading.Thread(target=_keeper_loop, args=(every, stop), daemon=True, name='u2-live-keeper')
        _KEEPER.append((t, stop)); t.start()
        return True


start_keeper()

# ---------------------------------------------------------------- the names
def _live_catalog():
    key = tuple((p, os.path.getmtime(p)) for p in CATS if os.path.isfile(p))
    if _CAT.get('key') != key:
        rows = {}
        for p in CATS:
            if os.path.isfile(p):
                with open(p, newline='') as f:
                    for r in csv.DictReader(f, delimiter='\t'):
                        rows[r['code']] = dict(r, _file=p)
        _CAT.clear(); _CAT.update(key=key, rows=rows)
    return _CAT['rows']


def name_of(key, L3=None):
    """the words of one metric key: METRICS_V1 first (as the Day tab), else the live catalogue (said), else the code itself (said)"""
    nf = None
    if L3 is not None:
        try:
            nf = L3.name_fields(key)
        except Exception:                                              # noqa: BLE001  (the catalogue unread: the live words below)
            nf = None
    if nf:
        return {'key': key, 'name': nf['plain'], 'meaning': nf['nmean'], 'unit': nf['unit'], 'read_as': nf.get('note', ''),
                'source': 'METRICS_V1 %s' % key}
    cat = _live_catalog()
    if key.startswith('PRICE.'):
        role, unit = PRICE_WORDS.get(key.split('.', 1)[1], (key, ''))
        r = cat.get('PRICE') or {}
        return {'key': key, 'name': 'price %s (3 s bin)' % role, 'meaning': r.get('meaning', ''), 'unit': unit, 'read_as': '',
                'source': 'live catalogue PRICE (%s), not in METRICS_V1' % os.path.basename(r.get('_file', 'CATALOG_V1.tsv'))}
    r = cat.get(key)
    if r:
        return {'key': key, 'name': 'C0.S_up' if key == 'C0' else key.replace('.side+1', ' (longs forced)').replace('.side-1', ' (shorts forced)'), 'meaning': r.get('meaning', ''),
                'unit': r.get('unit', ''), 'read_as': '', 'source': 'live catalogue (%s), not in METRICS_V1' % os.path.basename(r['_file'])}
    return {'key': key, 'name': key, 'meaning': '', 'unit': '', 'read_as': '', 'source': 'in no catalogue: shown by its code'}


def names(keys):
    try:
        import u2_lab3day as L3
    except Exception:                                                  # noqa: BLE001
        L3 = None
    return {k: name_of(k, L3) for k in keys}


# ---------------------------------------------------------------- the page
def livelayer(params):
    snap, ran = fresh()
    out = {'title': 'Live layer', '_face_js': '/static/livelayer.js', '_sub': SUB, 'cache': CACHE, 'ran': ran}
    if snap is None:
        out['card'] = {'word': 'NO-SNAPSHOT', 'why': 'no %s yet: %s' % (os.path.join(CACHE, 'latest.json'),
                                                                    (ran or {}).get('err') or 'the snapshot has not run'), 'read_from': CACHE}
        return out
    out['snap_id'] = snap['snap_id']
    if params.get('v') == snap['snap_id']:
        out['same'] = True
        out['checked_utc'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
        return out
    lat = snap.get('latest') or {}
    keys = sorted({k for c in lat.values() for k in c})
    flow_keys = [k for k in keys if k.split('.')[0] in FLOW_PRODUCERS]          # engine v16: the money flow codes, as they appear
    known = [k for g in GROUPS for k in g[2]] + flow_keys
    groups = [{'id': g, 'label': lab, 'keys': [k for k in ks if k in keys]} for g, lab, ks in GROUPS]
    groups.insert(2, {'id': 'flow', 'label': 'Money flow (taker buying and selling, whales, blocks)', 'keys': flow_keys})
    other = [k for k in keys if k not in known]
    if other:
        groups.append({'id': 'other', 'label': 'Other (new metrics)', 'keys': other})
    out.update({'meta': snap.get('meta'), 'made_utc': snap.get('made_utc'), 'shadow': snap.get('shadow'), 'fires': snap.get('fires') or [],
                'alarms': {k: v for k, v in (snap.get('alarms') or {}).items() if k not in ('codes', 'coins')},
                'tx': {k: v for k, v in (snap.get('tx') or {}).items() if k != 'offsets'}, 'timing_s': snap.get('timing_s'),
                'reasons': snap.get('reasons'), 'groups': [g for g in groups if g['keys']], 'names': names(keys),
                'coins': sorted(c for c in lat if c != 'MARKET'), 'latest': lat, 'now_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                'read_from': os.path.join(CACHE, 'latest.json')})
    return out


# ---------------------------------------------------------------- one series
PX = np.dtype([('t', '<i8'), ('px', '<f8'), ('hi', '<f8'), ('lo', '<f8'), ('buy', '<f8'), ('sell', '<f8'), ('n', '<i4'), ('kn', '<i8'),
               ('st', 'u1')])
A1 = np.dtype([('t', '<i8'), ('s01', '<f8'), ('s02', '<f8'), ('kn', '<i8'), ('st', 'u1'), ('cst', 'u1'), ('why', '<i2')])
ML = np.dtype([('s', 'u1'), ('t', '<i8'), ('cl', '<i8'), ('kn', '<i8'), ('st', 'u1'), ('n', '<i4')])
IND = np.dtype([('t', '<i8'), ('kn', '<i8'), ('v0', '<f8'), ('v1', '<f8'), ('v2', '<f8'), ('why0', 'i1'), ('why1', 'i1'), ('why2', 'i1'),
                ('st0', 'u1'), ('st1', 'u1'), ('st2', 'u1')])   # = u2_livesnap.IND (engine v14's indicators)
IND_CODES = ('NAUTILUS.S01', 'NAUTILUS.S02', 'NAUTILUS.S09')
FLOW = np.dtype([('code', '<i2'), ('t', '<i8'), ('v', '<f8'), ('why', '<i4'), ('st', 'u1'), ('kn', '<i8'), ('p', 'i1'), ('bd', '<i4')])
A1B = np.dtype([('t', '<i8'), ('p1', 'i1'), ('p2', 'i1'), ('bd', '<i4')])   # = u2_livesnap.FLOW, A1B (engine v16 flow and A1 bands)
FLOW_PRODUCERS = ('B1', 'B2', 'B3')


# ---------------------------------------------------------------- ONE SAVE, ONE VIEW (UI2 V2.16, the tear fix; u2_livesnap section 0)
def save_rows(snap, path, dtype):
    """the records of one cache file AS OF THE SAVE latest.json describes: on an open day only the bytes the save names (rows the next
    run already appended stay unseen until its own save names them; a file the save does not name holds no row of it yet); a closed day,
    or a snapshot made before V2.16 (no 'files'), the whole file as before. None when the file is missing. Every Live reader reads here."""
    if not os.path.isfile(path):
        return None
    fs = (snap or {}).get('files')
    if not isinstance(fs, dict):
        return np.fromfile(path, dtype=dtype)
    rel = os.path.relpath(path, CACHE)
    if rel.split(os.sep, 1)[0] not in (fs.get('open_days') or []):
        return np.fromfile(path, dtype=dtype)
    n = (fs.get('bytes') or {}).get(rel)
    if n is None:
        return np.zeros(0, dtype=dtype)
    have = os.path.getsize(path)
    if have < int(n):
        _short(rel, int(n), have)
    return np.fromfile(path, dtype=dtype, count=int(n) // dtype.itemsize)


_SHORT = set()


def _short(rel, n, have):
    """a file shorter than the bytes its save names (cut or rewritten after the save): save_rows reads the rows it still holds, as before,
    and the server log says so once per file and size (UI2 V2.19; LIVE4's review of V2.16, 31 Oct 2026: 'a .bin shorter than its named
    size reads silently: flag it'). The answers do not change."""
    if (rel, n, have) not in _SHORT:
        _SHORT.add((rel, n, have))
        print('SHORT FILE %s: the save names %d bytes, the file holds %d (the rows not on disk are not shown)' % (rel, n, have),
              file=sys.stderr, flush=True)


def open_hours_file(snap):
    """the open-hour METRICS file of the save on screen: the slot latest.json names (V2.16), else the one file of before (alarms_open.npz)"""
    return os.path.join(CACHE, ((snap or {}).get('alarms') or {}).get('open_file') or 'alarms_open.npz')


def flow_rows(snap, coin, key, D):
    """one flow code of one coin on day D: the records (t, v, why, st, kn, p = band, bd = table day) of <D>/flow/<COIN>.bin; the code ids are
    the snapshot's flow.codes, the reasons its flow.names"""
    fl = (snap or {}).get('flow') or {}
    codes = fl.get('codes') or []
    p = os.path.join(CACHE, D, 'flow', '%s.bin' % coin)
    if key not in codes or not os.path.isfile(p):
        return None, p
    a = save_rows(snap, p, FLOW)
    return a[a['code'] == codes.index(key)], p


def _pts(t, v, kn, st, since):
    m = t > since
    return [[int(a), (None if b != b else float(b)), int(c), int(d)] for a, b, c, d in zip(t[m], v[m], kn[m], st[m])]


def _alarm_series(snap, coin, key, d0, d1, since):
    al = snap.get('alarms') or {}
    codes = al.get('codes') or []; coins = al.get('coins') or []
    if coin not in coins:
        return [], []
    side = 0; code = key; extra = None
    if '.side' in key:
        code, s = key.rsplit('.side', 1); side = int(s)
    elif key.startswith('C0.') and key != 'C0.skipped_stale':
        code, extra = 'C0', key[3:]
    if code not in codes:
        return [], []
    ci = coins.index(coin); ki = codes.index(code)
    files = [p for h, p in al.get('spilled') or [] if (h + 1) * 3600 * US > max(d0, since) and h * 3600 * US < d1]
    files.append(open_hours_file(snap))
    pts = []
    for p in files:
        try:
            z = np.load(p)
        except (OSError, ValueError):
            continue
        with z:
            m = (z['coin'] == ci) & (z['code'] == ki) & (z['side'] == side)
            if not m.any():
                continue
            t = z['as_of_us'][m]
            v = z['x_' + extra][m] if extra and ('x_' + extra) in z.files else z['v'][m]
            kn = z['known_at_us'][m]; st = z['stale'][m]
        sel = (t >= d0) & (t < d1)
        pts.extend(_pts(t[sel], v[sel], kn[sel], st[sel], since))
    pts.sort(key=lambda x: x[0])
    return pts, files


def liveseries(params):
    """one metric of one coin over a UTC day (default: the newest), every row as the layer stored it; ?since=<us> only the rows after"""
    snap = _read_json(os.path.join(CACHE, 'latest.json')) or {}
    coin = params.get('c', ''); key = params.get('m', '')
    days = sorted(d for d in (os.listdir(CACHE) if os.path.isdir(CACHE) else []) if d.isdigit() and len(d) == 8)
    D = params.get('d') if params.get('d') in days else (days[-1] if days else time.strftime('%Y%m%d', time.gmtime()))
    d0 = calendar.timegm(time.strptime(D, '%Y%m%d')) * US; d1 = d0 + 86_400 * US
    try:
        since = int(params.get('since') or 0)
    except ValueError:
        since = 0
    out = {'title': 'Live series', 'coin': coin, 'key': key, 'day': D, 'days': days, 'cols': ['as_of_us', 'value', 'known_at_us', 'stale'],
           'snap_id': snap.get('snap_id')}
    if not coin or not key or '/' in coin or '..' in coin:
        out['card'] = {'word': 'ABSENT', 'why': 'a coin (c) and a metric (m) are needed'}
        return out
    pts = []; rf = []
    if key.startswith('PRICE.'):
        p = os.path.join(CACHE, D, 'px', '%s.bin' % coin); rf = [p]
        if os.path.isfile(p):
            a = save_rows(snap, p, PX); f = key.split('.', 1)[1]
            pts = _pts(a['t'], a[f].astype('f8'), a['kn'], a['st'], since)
    elif key in ('A1.S01', 'A1.S02'):
        p = os.path.join(CACHE, D, 'a1', '%s.bin' % coin); rf = [p]
        if os.path.isfile(p):
            a = save_rows(snap, p, A1)
            pts = _pts(a['t'], a['s01' if key.endswith('1') else 's02'], a['kn'], a['st'], since)
    elif key.split('.')[0] in FLOW_PRODUCERS:
        a, p = flow_rows(snap, coin, key, D); rf = [p]
        if a is not None:
            pts = _pts(a['t'], a['v'], a['kn'], a['st'], since)
    elif key in IND_CODES:
        p = os.path.join(CACHE, D, 'ind', '%s.bin' % coin); rf = [p]
        if os.path.isfile(p):
            a = save_rows(snap, p, IND); j = IND_CODES.index(key)
            pts = _pts(a['t'], a['v%d' % j], a['kn'], a['st%d' % j], since)
    elif key.startswith('LIVE.'):
        p = os.path.join(CACHE, D, 'ml.bin'); rf = [p]
        if os.path.isfile(p):
            a = save_rows(snap, p, ML); a = a[a['s'] == (0 if key.endswith('PRICE') else 1)]
            v = (a['kn'] - a['cl']).astype('f8') if '.STEP.' in key else a['n'].astype('f8')
            pts = _pts(a['t'], v, a['kn'], a['st'], since)
    else:
        pts, rf = _alarm_series(snap, coin, key, d0, d1, since)
    out.update({'points': pts, 'read_from': rf, 'name': names([key])[key]})
    return out


def livefast(params):
    """the fast lane (u2_livefast): each live-layer coin's newest trade price and newest liquidation, from the recorder, every few s"""
    d = os.path.join(CACHE, 'fast')
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'fast.asked'), 'a'):
        os.utime(os.path.join(d, 'fast.asked'), None)                 # the reader ends by itself when nobody asks for 60 s
    v = _read_json(os.path.join(d, 'fast.json'))
    alive = v is not None and time.time_ns() - int(v.get('made_ns') or 0) < 10 * 10 ** 9
    if not alive and _FLOCK.acquire(blocking=False):
        try:
            _KIDS[:] = [k for k in _KIDS if k.poll() is None]               # ended readers reaped (no zombie left behind)
            if not _KIDS:
                with open(os.path.join(d, 'fast.err.log'), 'a') as err:
                    _KIDS.append(subprocess.Popen([PY, '-B', os.path.join(HERE, 'u2_livefast.py'), '--serve', d], cwd=HERE,
                                                  start_new_session=True, stdout=subprocess.DEVNULL, stderr=err,
                                                  preexec_fn=_nicer))
        finally:
            _FLOCK.release()
    if v is None:
        return {'title': 'Live fast lane', 'price': {}, 'liq': {}, 'durable_wall_ns': None, 'read_ms': None,
                'err': 'the recorder reader is starting', 'read_from': ''}
    snap = _read_json(os.path.join(CACHE, 'latest.json')) or {}
    coins = set(((snap.get('meta') or {}).get('coins')) or [])
    def name(c):                                         # the record's 1000PEPE is the layer's PEPE (the roster's symbol, same price units)
        return c[4:] if coins and c not in coins and c.startswith('1000') and c[4:] in coins else c
    keep = (lambda c: c in coins) if coins else (lambda c: True)
    v['price'] = {name(c): x for c, x in v['price'].items()}; v['liq'] = {name(c): x for c, x in v['liq'].items()}
    return {'title': 'Live fast lane', 'price': {c: [x[0], x[1]] for c, x in v['price'].items() if keep(c)},
            'liq': {c: [x[0], x[3], x[4]] for c, x in v['liq'].items() if keep(c)}, 'durable_wall_ns': v['durable_wall_ns'],
            'read_ms': v['read_ms'], 'err': v['err'] or (None if alive else 'the recorder reader stopped; restarting it'), 'read_from': v['read_from'],
            'words': 'straight from the recorder (feed_v2), not a live layer metric: price = the last trade with an amount, as recorded; '
                     'liquidation = the last forced order, its side (SELL = longs forced, BUY = shorts forced) and dollars = average price x '
                     'filled quantity'}


ROUTES = [('/livelayer/', livelayer), ('/livelayerseries/', liveseries), ('/livelayerfast/', livefast)]
