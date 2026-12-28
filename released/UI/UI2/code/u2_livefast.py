#!/usr/bin/env python3
"""u2_livefast.py (UI, 22 Oct 2026).
THE FAST LANE OF THE LIVE TAB: the newest trade price and the newest liquidation of each coin, read straight from the recorder's record
(feed_v2, <feed_root>/live/hour=<H>/<stream>.r<k>.arrow) every few seconds. The live layer itself saves once a minute, so its metrics
cannot move faster without a change to it; the record is made durable about every second (its .fsync.tsv log), so the price can.
READ ONLY, THROUGH THE RECORD'S ONE READER: team/FEED/code/feed_v2_read.py (new_fsync_lines, read_declared_batches, live_parts): only the
batches an fsync line declares, never a torn tail, never a byte the writer has not made durable. Read ONE fsync line at a time, so at most
about a second of rows is held at once; only the last trade and the last liquidation per symbol are kept (a few hundred numbers).
RUNS AS ITS OWN SMALL PROCESS, never inside the UI2 server (pyarrow in a server request thread crashed a test server, 22 Oct 19:1xZ):
python3 -B u2_livefast.py --serve <dir> reads every LOOP_S, writes <dir>/fast.json (replaced whole) and ends by itself when nobody
asked for IDLE_S (the server touches <dir>/fast.asked on each ask and starts this process when it is not running).
NOTHING IS COMPUTED but the decimal of a stored mantissa and exponent (price = p_m x 10^p_e, as the record defines it) and a liquidation's
dollars = average price x filled quantity, both said on the page. PAPER F258."""
import os, sys, threading, time

FEED_CODE = os.environ.get('U2_FEED_CODE', '')          # the settings (UI2 TOOL V2: no machine path in code)
FEED_ROOT = os.environ.get('U2_FEED_ROOT', '')
STREAMS = ('trade', 'forceOrder')
MIN_GAP_S = 1.5
LOOP_S = 2.0
IDLE_S = 60.0
_LOCK = threading.Lock()
ST = {'parts': {}, 'last': {}, 'liq': {}, 'hour': None, 'at': 0.0, 'ms': None, 'rows': 0, 'err': None}


def _reader():
    if FEED_CODE not in sys.path:
        sys.path.append(FEED_CODE)
    import feed_v2_read as R
    return R


def _hours():
    d = os.path.join(FEED_ROOT, 'live')
    return sorted(n[5:] for n in (os.listdir(d) if os.path.isdir(d) else []) if n.startswith('hour='))


def _dec(m, e):
    return None if m is None or e is None else float('%de%d' % (m, e))      # the decimal as written (no binary noise)


def _take(stream, batch, wall):
    if stream == 'trade':
        sym = batch.column('symbol').to_pylist(); pm = batch.column('p_m').to_pylist(); pe = batch.column('p_e').to_pylist()
        T = batch.column('T').to_pylist(); rv = batch.column('recv_wall_ns').to_pylist(); qm = batch.column('q_m').to_pylist()
        for i in range(len(sym)):
            if not pm[i] or not qm[i]:
                continue                         # an amount-0 row (X 'NA', price 0): left out, as the live layer's PRICE rule drops it
            ST['last'][sym[i]] = (_dec(pm[i], pe[i]), T[i], rv[i], wall)
    else:
        c = batch.select(['symbol', 'S', 'ap_m', 'ap_e', 'z_m', 'z_e', 'T', 'recv_wall_ns']).to_pydict()
        for i in range(batch.num_rows):
            ap = _dec(c['ap_m'][i], c['ap_e'][i]); z = _dec(c['z_m'][i], c['z_e'][i])
            ST['liq'][c['symbol'][i]] = (c['S'][i], ap, z, (ap * z) if ap is not None and z is not None else None, c['T'][i],
                                         c['recv_wall_ns'][i], wall)
    ST['rows'] += batch.num_rows


def _follow(R, path, state, finished, stream, budget_end):
    """one fsync line at a time (about a second of rows): the reader's own two calls, as follow_declared uses them"""
    while time.time() < budget_end:
        lines = R.new_fsync_lines(path, state) if state.get('_pending') is None else state.pop('_pending')
        if not lines:
            break
        src = None
        try:
            for j, (wall, bt, rt, held) in enumerate(lines):
                if bt > state['batches']:
                    if src is None:
                        import pyarrow as pa
                        src = pa.OSFile(path, 'rb')
                    for b in range(bt - state['batches']):
                        bs, state['schema'], state['off'] = R.read_declared_batches(src, state['off'], 1, state['schema'])
                        _take(stream, bs[0], wall); del bs
                    state['batches'] = bt
                state['last_wall'] = wall
                if time.time() >= budget_end and j + 1 < len(lines):
                    state['_pending'] = lines[j + 1:]; return False
        finally:
            if src is not None:
                src.close()
    if finished and state.get('_pending') is None:
        state['done'] = True; state['schema'] = None
    return True


def poll(budget_s=2.0):
    """bring the kept last values up to the record's newest durable line; returns the payload part (never raises: an error is said)"""
    now = time.time()
    if now - ST['at'] < MIN_GAP_S or not _LOCK.acquire(blocking=False):
        return view(False)
    try:
        t0 = time.time(); ST['at'] = t0
        R = _reader()
        hs = _hours()
        if not hs:
            ST['err'] = 'no live hour in %s' % os.path.join(FEED_ROOT, 'live'); return view(True)
        if ST['hour'] is None:
            ST['hour'] = hs[-1]                                          # the first ask starts at the newest hour (its rows so far)
        for h in [x for x in hs if x >= ST['hour']]:
            for s in STREAMS:
                parts = R.live_parts(FEED_ROOT, h, s)
                for i, p in enumerate(parts):
                    st = ST['parts'].setdefault(p, R.new_state())
                    if st['done']:
                        continue
                    finished = i + 1 < len(parts) or h != hs[-1]
                    _follow(R, p, st, finished, s, t0 + budget_s)
            if h != hs[-1] and all(ST['parts'].get(p, {}).get('done') for s in STREAMS for p in R.live_parts(FEED_ROOT, h, s)):
                ST['hour'] = hs[hs.index(h) + 1]
                for p in [p for p in ST['parts'] if '/hour=%s/' % h in p]:
                    del ST['parts'][p]                                    # the follow state of a finished hour (offsets only)
        ST['err'] = None; ST['ms'] = int((time.time() - t0) * 1000)
    except Exception as ex:                                              # noqa: BLE001  (said on the page, never silent)
        ST['err'] = '%s: %s' % (type(ex).__name__, ex)
    finally:
        _LOCK.release()
    return view(True)


def view(ran):
    walls = [st.get('last_wall') or 0 for p, st in ST['parts'].items() if '/trade.' in p]
    return {'price': {s[:-4] if s.endswith('USDT') else s: v for s, v in ST['last'].items()},
            'liq': {s[:-4] if s.endswith('USDT') else s: v for s, v in ST['liq'].items()},
            'durable_wall_ns': max(walls) if walls else None, 'read_ms': ST['ms'], 'ran': ran, 'err': ST['err'],
            'rows_read': ST['rows'], 'hour': ST['hour'], 'read_from': os.path.join(FEED_ROOT, 'live', 'hour=%s' % ST['hour']),
            'price_cols': ['price (last trade)', 'trade time T (ms)', 'received (ns)', 'durable (ns)'],
            'liq_cols': ['side (SELL = longs forced, BUY = shorts forced)', 'average price', 'filled qty', 'usd = average price x filled qty',
                         'trade time T (ms)', 'received (ns)', 'durable (ns)']}


def serve(d):
    """the loop: read, write fast.json, until nobody asked for IDLE_S; one process per folder (a lock file)"""
    import fcntl, json
    os.makedirs(d, exist_ok=True)
    lk = open(os.path.join(d, 'fast.lock'), 'a')
    try:
        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return 0                                                         # one is running already
    import pyarrow as pa
    try:
        pa.set_memory_pool(pa.system_memory_pool())                     # as u2_lab3day (the mimalloc slip of 21 Oct)
    except Exception:                                                    # noqa: BLE001
        pass
    with open(os.path.join(d, 'fast.pid'), 'w') as f:
        f.write(str(os.getpid()))
    asked = os.path.join(d, 'fast.asked'); out = os.path.join(d, 'fast.json')
    while True:
        t0 = time.time()
        try:
            last_ask = os.path.getmtime(asked)
        except OSError:
            last_ask = 0
        if t0 - last_ask > IDLE_S:
            return 0
        v = poll(budget_s=LOOP_S); v['made_ns'] = time.time_ns(); v['pid'] = os.getpid()
        with open(out + '.tmp', 'w') as f:
            json.dump(v, f)
        os.replace(out + '.tmp', out)
        time.sleep(max(0.2, LOOP_S - (time.time() - t0)))


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--serve':
        sys.exit(serve(sys.argv[2]))
