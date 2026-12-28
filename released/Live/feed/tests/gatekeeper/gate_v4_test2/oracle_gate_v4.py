"""TEST2 oracle_gate_v4 (23 Oct 2026): LAB1's LOAD GATE ruling (hb/LAB1 2026-10-23T13:20:39Z, gatekeeper V4, owner LIVE4, builder BUILD1)
as a small answer key for the tests and the body the MUTANTS run on (env GATE_MUTANT). Not a tool; never imported by the gate keeper.
PAUSE when the FEED is hurt (write lag p99 > 0.5 s, or receive lag rising) OR 1-min load > 20 with CPU idle < 30 pct (or no / stale health);
RUN again only when write lag < 0.3 s and load < 12 for 5 minutes. Batch jobs wait on the gate at start and between chunks (gate_wait).
TEST2's readings (OPINION, posted): lag = the max over the heavy streams trade, aggTrade, depth (as V3); 'receive lag rising' = the max
receive p99 strictly rising over the last 3 rows and the last above 0.5 s; health older than 300 s = PAUSE (as V3)."""
import calendar, os, time

STREAMS = ('trade', 'aggTrade', 'depth')
MUTANTS = ('load_only', 'lag_only', 'idle_ignored', 'no_hold', 'no_hysteresis', 'recv_ignored', 'stale_runs', 'wait_ignores_pause',
           'garbage_runs', 'timeout_never')


def M():
    return os.environ.get('GATE_MUTANT', '')


def _t(utc):
    return calendar.timegm(time.strptime(utc, '%Y-%m-%dT%H:%M:%SZ'))


def _p99(r, key):
    st = r.get('streams') or {}
    v = [((st.get(s) or {}).get(key) or {}).get('p99') for s in STREAMS]
    v = [x for x in v if x is not None]
    return max(v) if v else None


def decide_v4(rows, loads, current, now):
    m = M()
    if not rows:
        return 'PAUSE', 'no health rows'
    if now - _t(rows[-1]['utc']) > 300 and m != 'stale_runs':
        return 'PAUSE', 'health stale'
    w = _p99(rows[-1], 'write_lag_ms')
    if m != 'load_only' and (w is None or w > 500):
        return 'PAUSE', 'write lag p99 %s ms' % w
    rv = [_p99(r, 'lag_ms') for r in rows[-3:]]
    if m not in ('load_only', 'recv_ignored') and len(rv) == 3 and None not in rv and rv[0] < rv[1] < rv[2] and rv[2] > 500:
        return 'PAUSE', 'receive lag rising'
    ld = loads[-1] if loads else None
    if m != 'lag_only' and ld is not None and ld['load1'] > 20 and (ld['idle_pct'] < 30 or m == 'idle_ignored'):
        return 'PAUSE', 'load %.1f idle %.0f' % (ld['load1'], ld['idle_pct'])
    if current == 'RUN':
        return 'RUN', 'feed and load calm'
    if m == 'no_hold':
        return 'RUN', 'calm now'
    hi = 500 if m == 'no_hysteresis' else 300
    rw = [r for r in rows if now - _t(r['utc']) <= 300]
    lw = [x for x in loads if now - x['t'] <= 300]
    span_ok = rw and lw and now - _t(rw[0]['utc']) >= 240 and now - lw[0]['t'] >= 240 and len(rw) >= 5 and len(lw) >= 5
    if not span_ok:
        return 'PAUSE', 'waiting for 5 calm minutes'
    if any((_p99(r, 'write_lag_ms') or 1e9) >= hi for r in rw):
        return 'PAUSE', 'write lag not under %d ms for 5 min' % hi
    if m != 'lag_only' and any(x['load1'] >= 12 for x in lw):
        return 'PAUSE', 'load not under 12 for 5 min'
    return 'RUN', 'calm for 5 minutes'


def read_gate(path):
    try:
        with open(path) as f:
            s = f.readline().strip().upper()
    except OSError:
        return 'PAUSE'
    if s in ('RUN', 'PAUSE'):
        return s
    return 'RUN' if M() == 'garbage_runs' else 'PAUSE'


def gate_wait(gate_path, poll_s=30.0, max_wait_s=None, sleep=time.sleep):
    waited = 0.0
    while True:
        if M() == 'wait_ignores_pause' or read_gate(gate_path) == 'RUN':
            return waited
        if max_wait_s is not None and waited >= max_wait_s and M() != 'timeout_never':
            raise TimeoutError('gate %s PAUSE for %.0f s' % (gate_path, waited))
        sleep(poll_s); waited += poll_s
        if M() == 'timeout_never' and waited > 1e4:
            return waited
