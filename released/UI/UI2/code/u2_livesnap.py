#!/usr/bin/env python3
"""u2_livesnap.py (UI, 22 Oct 2026).

THE LIVE LAYER'S NUMBERS FOR THE LIVE TAB, READ ONLY. The live layer (com.volat.livelayer_shadow, engine v11) writes its day files only at
the seal (D+1 00:05Z). During the day its values are on disk in two places it already writes, and only there:
  (1) <state>/tx/tx_<start ns>.bin, the TRANSPORT: every ckpt_s (60 s) one frame (8-byte length + pickle) of the rows added since: PRICE
      bins (px), A1 steps (a1), the market step rows (ml). Append only.
  (2) <state>/shadow_ckpt_A.pkl / _B.pkl, the CHECKPOINT, written whole every 60 s by os.replace: the alarm module's METRICS rows of the
      open hour (C0, A01, A02, STATE in engine.mstore), the day's fires (engine._fired), the watermarks and counts. Closed METRICS hours are
      in <spill>/METRICS_ALARMS_<hour>.npz (ids into mstore.codes / mstore.coins).
This script runs as ITS OWN SHORT PROCESS (the UI2 server starts it, at most once per new checkpoint, nice 10), so the unpickle (about
0.2 s and 250 MB on 22 Oct 18:5xZ) never stays in the server's memory. It never writes anywhere but its cache folder:
  <cache>/state.json                 offsets read in each tx file, the reasons list, the latest value of every (coin, metric)
  <cache>/<D>/px/<COIN>.bin          PRICE bins of day D (by the bin's end), fixed records (PX below), appended
  <cache>/<D>/a1/<COIN>.bin          A1 steps of day D, fixed records (A1 below), appended
  <cache>/<D>/ml.bin                 the market step rows (LIVE.STEP / LIVE.NROWS), fixed records (ML below), appended
  <cache>/alarms_open_a.npz, _b.npz   the open METRICS hour(s) of the checkpoint, replaced whole each run, in the slot latest.json does
                                     NOT name (UI2 V2.16, the tear fix; was one alarms_open.npz, written 3.5 s before latest.json)
  <cache>/latest.json                what the Live tab shows: every coin x every metric, its newest value, plus the layer's own words
A tx frame is read only when whole (its length and all its bytes on disk); the catch-up is bounded (TX_BUDGET_S a run) and goes on at the
next run from the saved offset. NOTHING IS COMPUTED: values as stored, each with its as_of, known_at and stale. PAPER F258.
USE: python3 -B u2_livesnap.py [--settings <settings_shadow.json>] [--cache <dir>]"""
import fcntl, glob, json, os, pickle, sys, time

import numpy as np

SETTINGS = os.environ.get('U2_LIVE_SETTINGS', '')     # the settings (UI2 TOOL V2: no machine path in code)
LL_CODE = os.environ.get('U2_LIVE_CODE', '')
CLASSPATH = [p for p in os.environ.get('U2_LIVE_CLASSPATH', '').split(':') if p]   # UI2 TOOL V2: the class folders inside the home
CACHE = os.environ.get('U2_LIVE_CACHE') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cache_live')
TX_BUDGET_S = 3.0
US = 1_000_000
DAY_US = 86_400 * US
PX = np.dtype([('t', '<i8'), ('px', '<f8'), ('hi', '<f8'), ('lo', '<f8'), ('buy', '<f8'), ('sell', '<f8'), ('n', '<i4'), ('kn', '<i8'),
               ('st', 'u1')])
A1 = np.dtype([('t', '<i8'), ('s01', '<f8'), ('s02', '<f8'), ('kn', '<i8'), ('st', 'u1'), ('cst', 'u1'), ('why', '<i2')])
ML = np.dtype([('s', 'u1'), ('t', '<i8'), ('cl', '<i8'), ('kn', '<i8'), ('st', 'u1'), ('n', '<i4')])
# engine v14 (23 Oct 2026): THE INDICATORS, NAUTILUS.S01 (SMA 20), S02 (EMA 20), S09 (VWAP from 00:00) of every coin at every minute end,
# kept per day in the checkpoint (engine.ind_store: P minute, kn, v0..v2, why0..2, st0..2, pk, fl); appended here per coin and day
IND = np.dtype([('t', '<i8'), ('kn', '<i8'), ('v0', '<f8'), ('v1', '<f8'), ('v2', '<f8'), ('why0', 'i1'), ('why1', 'i1'), ('why2', 'i1'),
                ('st0', 'u1'), ('st1', 'u1'), ('st2', 'u1')])
IND_CODES = ('NAUTILUS.S01', 'NAUTILUS.S02', 'NAUTILUS.S09')
# engine v16 (shadow v18, 23 Oct 2026; BUILD1's INTERFACE_BANDS_FOR_UI_V1.md 572e4d98): THE FLOW CODES (B1, B2, B3) of every coin, kept per day
# in engine.flow_store[day][code][coin] (t, v, why -> engine.flow_names, st, kn, pk, fl, p = band, bd = table day), and THE A1 BANDS in
# engine.a1_band[day][coin] (k, p1, p2, bd). Appended here per (day, coin); the band shown as the engine wrote it (never computed here).
FLOW = np.dtype([('code', '<i2'), ('t', '<i8'), ('v', '<f8'), ('why', '<i4'), ('st', 'u1'), ('kn', '<i8'), ('p', 'i1'), ('bd', '<i4')])
A1B = np.dtype([('t', '<i8'), ('p1', 'i1'), ('p2', 'i1'), ('bd', '<i4')])
IND_REASONS = ['', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT', 'WARMUP', 'NO_VOLUME', 'LIVE_WARMUP', 'NO_FILE']   # engine v14's own list
PX_KEYS = (('PRICE.px', 'px'), ('PRICE.hi', 'hi'), ('PRICE.lo', 'lo'), ('PRICE.n', 'n'), ('PRICE.buy', 'buy'), ('PRICE.sell', 'sell'))
NAN = float('nan')


def day_of(t_us):
    return time.strftime('%Y%m%d', time.gmtime(t_us // US))


def metric_key(code, side):
    """the seal's code of a METRICS row (CATALOG_SEAL_V1): 'A01.S' side +1 -> 'A01.S.side+1'; side 0 -> the code itself"""
    return code if not side else '%s.side%+d' % (code, side)


def jnum(v):
    """a value for JSON: NaN and None -> None"""
    if v is None:
        return None
    v = float(v)
    return None if v != v else v


def write_atomic(path, data):
    tmp = path + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(data)
    os.replace(tmp, path)


def settings():
    s = json.load(open(SETTINGS))
    env = {} if CLASSPATH else (s.get('env') or {})       # the home's copies when set, never the live layer's dev folders
    for p in CLASSPATH + [LL_CODE, os.path.join(os.path.dirname(LL_CODE), 'indicators'), os.path.join(os.path.dirname(LL_CODE), 'flow'), env.get('LIVELAYER_C22'), env.get('LIVELAYER_SCOUT_ALARMS'), env.get('LIVELAYER_LAB3')]:
        if p and p not in sys.path:
            sys.path.append(p)                       # the classes the checkpoint names (out_v2, a1_v3, alarms_v4, cusum, a01, a02)
    return s


# ---------------------------------------------------------------- (0) ONE SAVE, ONE VIEW (UI2 V2.16, the tear fix)
# J20265026 / J20265031: this script writes its data files first and latest.json last (3.6-6.6 s later each minute), so a page asked in
# between showed rows of the new save under the old save's heading. Now: the open hours go to the slot the shown save does not name, and
# latest.json names its slot and the size of every record file of the open days; the readers (u2_faces/livelayer.save_rows,
# open_hours_file) read only those bytes. Nothing is computed, nothing is dropped: the rows appear with the save that names them.
SLOTS = ('alarms_open_a.npz', 'alarms_open_b.npz')


def next_open_file(cache):
    """the slot to write: the one the save on screen (latest.json) does not name; slot a when it names none (a cache made before V2.16)"""
    try:
        with open(os.path.join(cache, 'latest.json'), 'rb') as f:
            shown = (json.loads(f.read()).get('alarms') or {}).get('open_file')
    except (OSError, ValueError, AttributeError):
        shown = None
    return SLOTS[1] if shown == SLOTS[0] else SLOTS[0]


def save_files(cache, times_s):
    """{'open_days': [D, ...], 'bytes': {path relative to the cache: size}}: every record file (*.bin) of the open days (the UTC days of
    times_s and the day before each), as it stands when the run's appends are done, just before latest.json is written"""
    days = sorted({time.strftime('%Y%m%d', time.gmtime(t - k * 86_400)) for t in times_s if t for k in (0, 1)})
    out = {}
    for D in days:
        for dp, dn, fn in os.walk(os.path.join(cache, D)):
            dn.sort()
            for f in sorted(fn):
                if f.endswith('.bin'):
                    q = os.path.join(dp, f)
                    out[os.path.relpath(q, cache)] = os.path.getsize(q)
    return {'open_days': days, 'bytes': out}


def newest_checkpoint(state_dir):
    ps = [p for p in glob.glob(os.path.join(state_dir, 'shadow_ckpt_*.pkl')) if not p.endswith('.tmp')]
    return max(ps, key=os.path.getmtime) if ps else None


# ---------------------------------------------------------------- (1) the transport
class Appender(object):
    """the fixed records of one run, grouped by file, written once at the end of the run (one open per file)"""

    def __init__(self):
        self.buf = {}

    def add(self, path, dt, rec):
        self.buf.setdefault((path, dt), []).append(rec)

    def flush(self):
        for (path, dt), recs in self.buf.items():
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'ab') as f:
                f.write(np.array(recs, dtype=dt).tobytes())
        self.buf = {}


def read_tx(st, tx_dir, latest, t_end):
    """every whole frame after the saved offset of each tx file, until t_end; returns frames read"""
    offs = st.setdefault('tx', {}); reasons = st.setdefault('reasons', [None]); n = 0
    app = Appender()
    for p in sorted(glob.glob(os.path.join(tx_dir, 'tx_*.bin'))):
        name = os.path.basename(p); off = offs.get(name, 0); size = os.path.getsize(p)
        if off >= size:
            continue
        with open(p, 'rb') as f:
            f.seek(off)
            while off + 8 <= size and time.time() < t_end:
                k = int.from_bytes(f.read(8), 'little')
                if off + 8 + k > size:
                    break                                               # a frame still being written: the next run reads it
                fr = pickle.loads(f.read(k)); off += 8 + k; n += 1
                for c, j, te, full, kn, stl in fr.get('px', ()):
                    if full is None:
                        rec = (te, NAN, NAN, NAN, NAN, NAN, 0, kn, 1 if stl else 0)
                    else:
                        _, tl, px, nn, buy, sell, hi, lo = full
                        rec = (te, px, hi, lo, buy, sell, nn, kn, 1 if stl else 0)
                    app.add(os.path.join(CACHE, day_of(te - 1), 'px', '%s.bin' % c), PX, rec)   # a bin (te-3 s, te] is day (D, D+1]
                    L = latest.setdefault(c, {})
                    for key, f2 in PX_KEYS:
                        v = rec[PX.names.index(f2)]
                        if full is not None or key == 'PRICE.n':
                            L[key] = [te, jnum(v), kn, 1 if stl else 0, None if full is not None else 'EMPTY_BIN']
                for c, kk, tk, s01, s02, kn, stl, why, cst in fr.get('a1', ()):
                    if why not in reasons:
                        reasons.append(why)
                    rec = (tk, NAN if s01 is None else s01, NAN if s02 is None else s02, kn, 1 if stl else 0, 1 if cst else 0,
                           reasons.index(why))
                    app.add(os.path.join(CACHE, day_of(tk), 'a1', '%s.bin' % c), A1, rec)
                    L = latest.setdefault(c, {})
                    L['A1.S01'] = [tk, jnum(s01), kn, 1 if stl else 0, why]
                    L['A1.S02'] = [tk, jnum(s02), kn, 1 if stl else 0, why]
                for s, kk, a, cl, kn, stl, nn in fr.get('ml', ()):
                    app.add(os.path.join(CACHE, day_of(a), 'ml.bin'), ML, (0 if s == 'trade' else 1, a, cl, kn, 1 if stl else 0, nn))
                    L = latest.setdefault('MARKET', {}); tag = 'PRICE' if s == 'trade' else 'A1'
                    L['LIVE.STEP.' + tag] = [a, float(kn - cl), kn, 1 if stl else 0, None]
                    L['LIVE.NROWS.' + tag] = [a, float(nn), kn, 1 if stl else 0, None]
        offs[name] = off
        if time.time() >= t_end:
            break
    app.flush()                                  # the records first, then the offsets (state.json is written after): a crash re-reads
    return n


# ---------------------------------------------------------------- (2) the checkpoint's METRICS and fires
def hour_arrays(x):
    """one MetricStore hour (in memory: array columns; spilled: the npz) as numpy arrays"""
    out = {}
    for f in ('code', 'coin', 'side', 'v', 'as_of_us', 'known_at_us', 'stale'):
        a = x[f]
        out[f] = a if isinstance(a, np.ndarray) else np.frombuffer(a, dtype=a.typecode) if len(a) else np.zeros(0)
    ex = x.get('_extra') if isinstance(x, dict) else None
    out['_extra'] = {k: (np.frombuffer(c, 'd') if not isinstance(c, np.ndarray) else c) for k, c in (ex or {}).items()}
    return out


def latest_of(h, codes, coins, latest):
    """the newest row of each (coin, code, side) of one hour into latest; C0's extra columns as C0.<field> (S_up is C0 itself)"""
    n = len(h['code'])
    if not n:
        return
    key = (h['coin'].astype(np.int64) * 4096 + h['code'].astype(np.int64)) * 4 + (h['side'].astype(np.int64) + 1)
    order = np.argsort(h['as_of_us'], kind='stable')
    k2 = key[order]
    _, first_rev = np.unique(k2[::-1], return_index=True)
    for i in order[len(k2) - 1 - first_rev]:
        c = coins[int(h['coin'][i])]; code = codes[int(h['code'][i])]; side = int(h['side'][i])
        L = latest.setdefault(c, {}); t = int(h['as_of_us'][i]); kn = int(h['known_at_us'][i]); stl = int(h['stale'][i])
        mk = metric_key(code, side)
        old = L.get(mk)
        if old is None or old[0] <= t:
            L[mk] = [t, jnum(h['v'][i]), kn, stl, None]
        if code == 'C0':
            for xk, col in h['_extra'].items():
                if xk == 'S_up':
                    continue
                v = col[i]
                if v == v:
                    L['C0.' + xk] = [t, float(v), kn, stl, None]


def read_alarms(st, eng, latest):
    """the open hours of the checkpoint (to alarms_open.npz) and every spilled hour not seen yet (into latest only)"""
    ms = eng['mstore']; codes = list(ms.codes); coins = list(ms.coins)
    run = str(eng.get('start'))
    seen = st.get('spill_seen') if st.get('run') == run else []
    st['run'] = run
    for h, p in sorted(ms.spilled):
        if p in seen or not os.path.isfile(p):
            continue
        z = np.load(p)
        x = {f: z[f] for f in ('code', 'coin', 'side', 'v', 'as_of_us', 'known_at_us', 'stale')}
        x['_extra'] = {k[2:]: z[k] for k in z.files if k.startswith('x_')}
        latest_of(hour_arrays(x), codes, coins, latest); seen.append(p)
    st['spill_seen'] = seen
    arrs = {}; hours = sorted(ms.hours)
    hs = [hour_arrays(ms.hours[h]) for h in hours]
    for h in hs:
        latest_of(h, codes, coins, latest)
    for f in ('code', 'coin', 'side', 'v', 'as_of_us', 'known_at_us', 'stale'):
        arrs[f] = np.concatenate([h[f] for h in hs]) if hs else np.zeros(0)
    xk = sorted({k for h in hs for k in h['_extra']})
    for k in xk:
        arrs['x_' + k] = np.concatenate([h['_extra'].get(k, np.full(len(h['code']), NAN)) for h in hs])
    buf = __import__('io').BytesIO(); np.savez(buf, **arrs)
    slot = next_open_file(CACHE)                                         # V2.16: never the file the page on screen reads
    write_atomic(os.path.join(CACHE, slot), buf.getvalue())
    return {'codes': codes, 'coins': coins, 'hours_open': hours, 'spilled': [[h, p] for h, p in sorted(ms.spilled)],
            'rows_open': int(len(arrs['code'])), 'open_file': slot}


_ON_DISK = {}


def on_disk(path, dt, keyf):
    """THE ROWS ALREADY WRITTEN (TEST1 MUST 16:25:48Z, W05: a live-layer restart hands the whole day again): the keys of the records in
    path, read once per run and file, so a row is appended at most once whatever the engine hands back"""
    got = _ON_DISK.get(path)
    if got is None:
        got = set()
        if os.path.isfile(path):
            a = np.fromfile(path, dtype=dt)
            got = set(keyf(a))
        _ON_DISK[path] = got
    return got


def read_ind(st, eng, latest):
    """the indicator rows of the checkpoint not appended yet, per (day, coin), into <cache>/<D>/ind/<COIN>.bin; the newest into latest"""
    store = eng.get('ind_store') or {}
    run = str(eng.get('start'))
    done = st.get('ind_done') if st.get('ind_run') == run else {}
    st['ind_run'] = run
    app = Appender(); n = 0
    for d, seg in sorted(store.items()):
        D = day_of(int(d))
        for c, x in seg.items():
            k = '%s|%s' % (D, c); n0 = done.get(k, 0); m = len(x['P'])
            if m < n0:
                n0 = 0                                                    # the store was rebuilt (a restore): from its start again
            path = os.path.join(CACHE, D, 'ind', '%s.bin' % c)
            have = on_disk(path, IND, lambda a: a['t'].tolist()) if n0 == 0 else set()
            for i in range(n0, m):
                t = int(x['P'][i]) * 60 * US
                if t in have:
                    continue
                have.add(t)
                rec = (t, int(x['kn'][i]), x['v0'][i], x['v1'][i], x['v2'][i], x['why0'][i], x['why1'][i], x['why2'][i],
                       x['st0'][i], x['st1'][i], x['st2'][i])
                app.add(path, IND, rec); n += 1
                L = latest.setdefault(c, {})
                for j, code in enumerate(IND_CODES):
                    w = int(rec[5 + j])
                    L[code] = [t, jnum(rec[2 + j]), rec[1], int(rec[8 + j]), IND_REASONS[w] if 0 <= w < len(IND_REASONS) and w else None]
            done[k] = m
    app.flush()
    st['ind_done'] = done
    return n


def read_flow(st, eng, latest):
    """the flow rows and the A1 bands of the checkpoint not appended yet; the code and reason lists kept in state (append-only ids)"""
    run = str(eng.get('start'))
    if st.get('flow_run') != run:
        st['flow_run'] = run; st['flow_done'] = {}; st['a1b_done'] = {}
    codes = st.setdefault('flow_codes', []); fnames = list(eng.get('flow_names') or [''])
    st['flow_names'] = fnames
    done = st['flow_done']; app = Appender(); n = 0
    for d, seg in sorted((eng.get('flow_store') or {}).items()):
        D = day_of(int(d))
        for code, per in sorted(seg.items()):
            if code not in codes:
                codes.append(code)
            ci = codes.index(code)
            for c, x in per.items():
                k = '%s|%s|%s' % (D, code, c); n0 = done.get(k, 0); m = len(x['t'])
                if m < n0:
                    n0 = 0
                path = os.path.join(CACHE, D, 'flow', '%s.bin' % c)
                have = on_disk(path, FLOW, lambda a: list(zip(a['code'].tolist(), a['t'].tolist()))) if n0 == 0 else set()
                for i in range(n0, m):
                    if (ci, int(x['t'][i])) in have:
                        continue
                    have.add((ci, int(x['t'][i])))
                    rec = (ci, int(x['t'][i]), x['v'][i], int(x['why'][i]), int(x['st'][i]), int(x['kn'][i]), int(x['p'][i]), int(x['bd'][i]))
                    app.add(path, FLOW, rec); n += 1
                if m > n0:
                    i = m - 1; w = int(x['why'][i])
                    latest.setdefault(c, {})[code] = [int(x['t'][i]), jnum(x['v'][i]), int(x['kn'][i]), int(x['st'][i]),
                                                      (fnames[w] if 0 <= w < len(fnames) else 'REASON_%d' % w) or None, int(x['p'][i])]
                done[k] = m
    adone = st['a1b_done']
    for d, seg in sorted((eng.get('a1_band') or {}).items()):
        D = day_of(int(d))
        for c, x in seg.items():
            k = '%s|%s' % (D, c); n0 = adone.get(k, 0); m = len(x['k'])
            if m < n0:
                n0 = 0
            path = os.path.join(CACHE, D, 'a1band', '%s.bin' % c)
            have = on_disk(path, A1B, lambda a: a['t'].tolist()) if n0 == 0 else set()
            for i in range(n0, m):
                t = int(x['k'][i]) * 5 * US
                if t in have:
                    continue
                have.add(t)
                app.add(path, A1B, (t, int(x['p1'][i]), int(x['p2'][i]), int(x['bd'][i]))); n += 1
            if m > n0:
                L = latest.setdefault(c, {})
                for key, f in (('A1.S01', 'p1'), ('A1.S02', 'p2')):
                    if key in L and len(L[key]) == 5 and L[key][0] == int(x['k'][m - 1]) * 5 * US:
                        L[key] = L[key] + [int(x[f][m - 1])]
            adone[k] = m
    app.flush()
    return n


def fire_rows(eng):
    out = []
    for f in eng.get('_fired') or []:
        out.append({k: (jnum(v) if isinstance(v, float) else v) for k, v in f.items() if isinstance(v, (int, float, str, type(None)))})
    return out


def status_lines(state_dir):
    """the shadow's last STATUS line and any ALARM line after it (its own stdout log, the last 8 KB)"""
    p = os.path.join(os.path.dirname(state_dir.rstrip('/')), 'logs', 'shadow.out.log')
    try:
        with open(p, 'rb') as f:
            f.seek(0, 2); n = f.tell(); f.seek(max(0, n - 8192)); tail = f.read().decode('utf-8', 'replace').splitlines()
    except OSError as e:
        return {'read_from': p, 'word': 'NO-FILE', 'why': str(e)}
    st = [l for l in tail if l.startswith('STATUS ')]
    al = [l for l in tail if l.startswith('ALARM ') or 'SEAL' in l or 'SHADOW START' in l]
    return {'read_from': p, 'status': st[-1] if st else '', 'other': al[-5:], 'mtime': os.path.getmtime(p)}


def main(argv):
    global SETTINGS, CACHE
    if '--settings' in argv:
        SETTINGS = argv[argv.index('--settings') + 1]
    if '--cache' in argv:
        CACHE = argv[argv.index('--cache') + 1]
    t0 = time.time()
    os.makedirs(CACHE, exist_ok=True)
    lk = open(os.path.join(CACHE, '.lock'), 'a')
    try:
        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print('BUSY another run holds the lock'); return 0
    s = settings()
    sp = os.path.join(CACHE, 'state.json')
    st = json.load(open(sp)) if os.path.isfile(sp) else {}
    latest = st.pop('latest', {})
    ck = newest_checkpoint(s['state_dir'])
    meta = {'settings': SETTINGS, 'state_dir': s['state_dir'], 'feed_root': s.get('feed_root'), 'checkpoint': ck}
    alarms = {'word': 'NO-CHECKPOINT', 'why': 'no shadow_ckpt_*.pkl in %s' % s['state_dir']}; fires = []
    if ck:
        meta['checkpoint_mtime'] = os.path.getmtime(ck)
        with open(ck, 'rb') as f:
            outer = pickle.load(f)
        eng = pickle.loads(outer['engine']); del outer['engine']
        meta.update({'version': outer.get('version'), 'wall_ns': outer.get('wall_ns'), 'engine_now_us': outer.get('engine_now_us'),
                     'sealed': outer.get('sealed'), 'engine_start_us': eng.get('start'), 'coins': list(eng.get('coins') or []),
                     'wm': eng.get('wm'), 'w': eng.get('w'), 'counts': eng.get('counts'),
                     'fires_holed': [list(x) for x in eng.get('fires_holed') or []], 'late_rows': len(eng.get('_late') or [])})
        alarms = read_alarms(st, eng, latest); fires = fire_rows(eng)
        meta['ind_rows'] = read_ind(st, eng, latest); meta['ind_refused'] = eng.get('ind_refused')
        meta['flow_rows'] = read_flow(st, eng, latest)
        del eng
    t1 = time.time()
    nfr = read_tx(st, os.path.join(s['state_dir'], 'tx'), latest, t1 + TX_BUDGET_S)
    tx_left = sum(max(0, os.path.getsize(p) - st['tx'].get(os.path.basename(p), 0))
                  for p in glob.glob(os.path.join(s['state_dir'], 'tx', 'tx_*.bin')))
    t2 = time.time()
    files = save_files(CACHE, [t2, (meta.get('engine_now_us') or 0) / US])   # V2.16: the sizes this save shows, after every append
    snap = {'snap_id': '%d' % int(t2 * 1000), 'made_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t2)), 'meta': meta, 'files': files,
            'flow': {'codes': st.get('flow_codes') or [], 'names': st.get('flow_names') or ['']},
            'alarms': alarms, 'fires': fires, 'shadow': status_lines(s['state_dir']), 'latest': latest, 'reasons': st.get('reasons'),
            'tx': {'frames_read': nfr, 'bytes_left': tx_left, 'offsets': st.get('tx')},
            'timing_s': {'checkpoint': round(t1 - t0, 3), 'transport': round(t2 - t1, 3)}}
    write_atomic(os.path.join(CACHE, 'latest.json'), json.dumps(snap).encode())
    st['latest'] = latest
    write_atomic(sp, json.dumps(st).encode())
    print('DONE frames %d left %d bytes; checkpoint %.3f s, transport %.3f s' % (nfr, tx_left, t1 - t0, t2 - t1))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
