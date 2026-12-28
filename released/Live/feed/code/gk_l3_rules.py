"""gk_l3_rules.py (Live/feed V1.3, LIVE4 31 Oct 2026; layer L3, the gatekeeper): the gate's rules as pure functions of rows, samples
and the clock given. V3's find, gate_lag, decide and V4's _p99, write_max, recv_max, _t, decide_v4 moved verbatim (V4's HEAVY is
LAG_STREAMS; _t imports calendar the usual way; decide_v4's two typed lines, the same tests); old_view and feed2_view are the
row-reading halves of V3's tail_rows and feed2_rows."""
import calendar
import time

from gk_l0_base import (CALM_ROWS, CALM_S, CALM_TICKS, IDLE_PAUSE_PCT, LAG_BAR_MS, LAG_IGNORE, LAG_MAX, LAG_STREAMS, LOAD_PAUSE, LOAD_RUN,
                        RISE_FLOOR_MS, RISE_ROWS, STALE_S, STALL_DROPS, STALL_ROWS, WINDOW, WRITE_PAUSE_MS, WRITE_RUN_MS)


def find(o, k):
    if isinstance(o, dict):
        if k in o: return o[k]
        for v in o.values():
            x = find(v, k)
            if x is not None: return x
    return None


def gate_lag(r, ignore=LAG_IGNORE):
    """lag_red as the gate counts it: lag_red, and lag_why (when given) names at least one stream outside ignore."""
    if not find(r, 'lag_red'): return False
    why = find(r, 'lag_why')
    if not why: return True
    return any(str(w).split(' ')[0] not in ignore for w in why)


def old_view(r, ignore=LAG_IGNORE):
    """one row of the old recorder's health as the gate counts it (V3 tail_rows, per row)"""
    return {'utc': r.get('utc'), 'lag': gate_lag(r, ignore), 'stall': bool(find(r, 'stall_red'))}


def feed2_view(raw, n):
    """the new feed's health rows (oldest first, one more than n: the drop growth needs the row before) -> the last n as
    [{'utc', 'lag', 'stall'}] (V3 feed2_rows, after its read)"""
    out = []
    for i, r in enumerate(raw):
        st = r.get('streams') or {}
        lag = any((((st.get(s) or {}).get('lag_ms') or {}).get('p99') or 0) > LAG_BAR_MS for s in LAG_STREAMS)
        drops = sum((c or {}).get('drops', 0) for c in (r.get('conns') or {}).values())
        prev = sum((c or {}).get('drops', 0) for c in (raw[i - 1].get('conns') or {}).values()) if i else drops
        dead = any(s in st and not (st[s].get('frames_s') or 0) for s in LAG_STREAMS)
        out.append({'utc': r.get('utc'), 'lag': lag, 'stall': drops - prev >= STALL_DROPS or dead or bool(r.get('disk_stopped'))})
    return out[-n:]


def decide(rows, current, window=WINDOW, lag_max=LAG_MAX, stall_rows=STALL_ROWS, calm_rows=CALM_ROWS):
    """rows oldest first; current 'RUN' or 'PAUSE' -> (state, reason)."""
    if not rows: return 'PAUSE', 'no health rows'
    last = rows[-stall_rows:]
    if any(r['stall'] for r in last): return 'PAUSE', 'stall_red in the last %d rows' % stall_rows
    w = rows[-window:]; lag = sum(r['lag'] for r in w)
    if lag > lag_max: return 'PAUSE', 'lag_red %d of the last %d rows' % (lag, len(w))
    if current == 'RUN': return 'RUN', 'calm: lag_red %d of %d, no stall' % (lag, len(w))
    calm = rows[-calm_rows:]                                                # from PAUSE: one calm hour first
    if len(calm) < calm_rows: return 'PAUSE', 'waiting for %d calm rows (%d so far)' % (calm_rows, len(calm))
    if any(r['stall'] for r in calm): return 'PAUSE', 'a stall inside the last %d rows' % calm_rows
    for i in range(window, len(calm) + 1):
        if sum(r['lag'] for r in calm[i - window:i]) > lag_max: return 'PAUSE', 'a lag window above %d inside the last %d rows' % (lag_max, calm_rows)
    return 'RUN', 'calm for %d rows' % calm_rows


def _p99(row, s, field):
    return (((row.get('streams') or {}).get(s) or {}).get(field) or {}).get('p99')


def write_max(row):
    v = [_p99(row, s, 'write_lag_ms') for s in LAG_STREAMS]
    v = [x for x in v if x is not None]
    return max(v) if v else None


def recv_max(row):
    v = [_p99(row, s, 'lag_ms') for s in LAG_STREAMS]
    v = [x for x in v if x is not None]
    return max(v) if v else None


def _t(utc):
    return calendar.timegm(time.strptime(utc, '%Y-%m-%dT%H:%M:%SZ'))


def decide_v4(rows, loads, current, now, ignore_recv=False):
    """rows = feed_v2 health rows oldest first; loads = [{t, load1, idle_pct}] oldest first; current RUN|PAUSE; now epoch s -> (state, why)"""
    if not rows:
        return 'PAUSE', 'no health rows'
    if now - _t(rows[-1]['utc']) > STALE_S:
        return 'PAUSE', 'health stale (last row %s)' % rows[-1]['utc']
    w = write_max(rows[-1])
    if w is None or w > WRITE_PAUSE_MS:
        return 'PAUSE', 'write lag p99 %s ms > %.0f (heavy streams)' % ('unknown' if w is None else '%.0f' % w, WRITE_PAUSE_MS)
    rv = [recv_max(r) for r in rows[-RISE_ROWS:]]
    up = [x for x in rv if x is not None]                                  # V1.3: rv itself once None is not in rv (typed for pyright)
    if not ignore_recv and len(rv) == RISE_ROWS and None not in rv and all(b > a for a, b in zip(up, up[1:])) and up[-1] > RISE_FLOOR_MS:
        return 'PAUSE', 'receive lag p99 rising %s ms' % ['%.0f' % x for x in rv]
    m = loads[-1] if loads else None
    if m is not None and m['load1'] > LOAD_PAUSE and m.get('idle_pct') is not None and m['idle_pct'] < IDLE_PAUSE_PCT:
        return 'PAUSE', 'load %.1f > %.0f with CPU idle %.0f pct < %.0f' % (m['load1'], LOAD_PAUSE, m['idle_pct'], IDLE_PAUSE_PCT)
    if current == 'RUN':
        return 'RUN', 'calm: write lag p99 %.0f ms, load %s' % (w, '-' if m is None else '%.1f' % m['load1'])
    rw = [r for r in rows if now - _t(r['utc']) <= CALM_S]; lw = [x for x in loads if now - x['t'] <= CALM_S]
    if not (len(rw) >= CALM_TICKS and len(lw) >= CALM_TICKS and now - _t(rw[0]['utc']) >= CALM_S - 60 and now - lw[0]['t'] >= CALM_S - 60):
        return 'PAUSE', 'waiting for %d calm minutes' % CALM_TICKS
    if any(x is None or x >= WRITE_RUN_MS for x in map(write_max, rw)):   # V1.3: write_max once a row (pure; typed for pyright)
        return 'PAUSE', 'write lag p99 not under %.0f ms for %d minutes' % (WRITE_RUN_MS, CALM_TICKS)
    if any(x['load1'] >= LOAD_RUN for x in lw):
        return 'PAUSE', 'load not under %.0f for %d minutes' % (LOAD_RUN, CALM_TICKS)
    return 'RUN', 'calm for %d minutes: write lag p99 under %.0f ms, load under %.0f' % (CALM_TICKS, WRITE_RUN_MS, LOAD_RUN)
