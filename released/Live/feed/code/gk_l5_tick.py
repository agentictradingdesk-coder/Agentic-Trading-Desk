"""gk_l5_tick.py (Live/feed V1.3, LIVE4 31 Oct 2026; layer L5, the gatekeeper): one tick of the gate. V3's tick (the backfill gate from
the recorder's health) and V4's tick (the load gate over it, the flags RESEARCH_ALWAYS_RUN and IGNORE_RECV_LAG), each V1.2's text; V3's
decision is one function both ticks call (v3_decision), so V4 no longer patches V3's read_gate and write_gate for a call. tail_rows,
feed2_rows and feed_rows are V1.2's readers: read_last (L2) and the views (L3).
V1.7: the recorder health file's name is gk_l0_base.GATE_HEALTH (the stream registry's gated recorder: 'health_%s.jsonl', as before).
V1.9 (LIVE4_FEEDNEWS 6 Nov 2026): the service's entry ticks with health_dir None: no read of the old recorder's journal (v3_decision).
V1.10.1 (LIVE4 27 Nov 2026: the recorder gate keeps measuring and reporting the recorder's lag but never holds
a research, build or test job; only the RAM guards hold jobs): with RESEARCH_ALWAYS_RUN, tick_v4 writes the real reading to
RECORDER_HEALTH.txt as OK / WARN (the same V3/V4 rules and reason as before; its 5 calm minutes follow it) and RECORDER_STATE.txt always
reads RUN, its comment line naming the recorder's health."""
import os
import time

from gk_l0_base import (CALM_ROWS, CALM_TICKS, FREE_FLAG, GATE_HEALTH, IGNORE_FLAG, IGNORE_MAX_S, LAG_IGNORE, MACHINE, RECORDER_HEALTH,
                        RECORDER_STATE, STALE_S)
from gk_l1_settings import FEED2_HEALTH
from gk_l2_inputs import machine_sample, read_gate, read_last
from gk_l3_rules import decide, decide_v4, feed2_view, old_view
from gk_l4_store import add_machine, write_gate


def tail_rows(path, n, max_bytes=2_000_000, ignore=LAG_IGNORE):
    """the last n parseable JSON rows of a jsonl file -> [{'utc', 'lag', 'stall'}] oldest first (a torn last line is skipped)."""
    return [old_view(r, ignore) for r in read_last(path, n, max_bytes)]


def feed2_rows(path, n, max_bytes=8_000_000):
    """the last n rows of the new feed's health file -> [{'utc', 'lag', 'stall'}] oldest first (the drop growth needs the row before)."""
    return feed2_view(read_last(path, n + 1, max_bytes), n)


def feed_rows(path, n, max_bytes=8_000_000):
    """the last n raw health rows of a feed_v2 file, oldest first (a torn last line skipped)"""
    return read_last(path, n, max_bytes)


def v3_decision(health_dir, now, current, stale_s=STALE_S, feed2_dir=FEED2_HEALTH):
    """V3's rule at `now` for a gate that reads `current` -> (state, reason); reads the health, writes nothing (V3 tick's middle;
    V4 asks it as if the gate read RUN, which V1.2 did by patching V3's read_gate and write_gate for one call).
    V1.9: health_dir None = no old recorder's journal (the service since V1.9): the live recorder's file is the only health read, and
    when it is missing or stale the PAUSE names it (health_<D>.jsonl). A folder (V3's entry and the planted scenarios) keeps V3's fallback.
    V1.9 R1 (review A1): with no journal ONE read of the live file decides: the PAUSE is returned at once when the first test fails, so a
    file FEED-A creates or writes between two reads can never send the tick into V3's journal branch."""
    day = time.strftime('%Y-%m-%d', time.gmtime(now))
    p2 = os.path.join(feed2_dir, GATE_HEALTH % day) if feed2_dir else None
    p = os.path.join(health_dir, 'feed_%s.jsonl' % day) if health_dir else ''
    if p2 and os.path.exists(p2) and now - os.path.getmtime(p2) <= stale_s:   # V3: the new feed first
        rows = feed2_rows(p2, CALM_ROWS)
        if len(rows) < CALM_ROWS:
            y = os.path.join(feed2_dir, GATE_HEALTH % time.strftime('%Y-%m-%d', time.gmtime(now - 86400)))
            if os.path.exists(y): rows = (feed2_rows(y, CALM_ROWS - len(rows)) + rows)[-CALM_ROWS:]
        state, reason = decide(rows, current); reason = 'feed_v2: ' + reason
    elif not health_dir:                                                    # V1.9: no journal: the one read above decided
        state, reason = 'PAUSE', 'recorder health stale or missing (%s)' % (os.path.basename(p2) if p2 else GATE_HEALTH % day)
    elif not os.path.exists(p) or now - os.path.getmtime(p) > stale_s:
        state, reason = 'PAUSE', 'recorder health stale or missing (%s)' % os.path.basename(p)
    else:
        rows = tail_rows(p, CALM_ROWS)
        if len(rows) < CALM_ROWS:                                           # just after midnight: yesterday's tail completes the hour
            y = os.path.join(health_dir, 'feed_%s.jsonl' % time.strftime('%Y-%m-%d', time.gmtime(now - 86400)))
            if os.path.exists(y): rows = (tail_rows(y, CALM_ROWS - len(rows)) + rows)[-CALM_ROWS:]
        state, reason = decide(rows, current)
    return state, reason


def read_health(path):
    """RECORDER_HEALTH.txt's first line as the gate's words: OK -> RUN, WARN (or missing, unreadable) -> PAUSE"""
    try:
        with open(path) as f: first = f.readline().strip().upper()
    except OSError: return 'PAUSE'
    return 'RUN' if first == 'OK' else 'PAUSE'


def tick_v3(health_dir, gate, now=None, stale_s=STALE_S, feed2_dir=FEED2_HEALTH):
    """V3's tick: read the gate, decide, write the gate only on a change -> (state, reason, the state before)"""
    now = time.time() if now is None else now
    current = read_gate(gate)
    state, reason = v3_decision(health_dir, now, current, stale_s, feed2_dir)
    if state != current: write_gate(gate, state, reason, now)
    return state, reason, current


def tick_v4(health_dir, gate, now=None, feed2_dir=FEED2_HEALTH, sample=None):
    now = time.time() if now is None else now
    stops = os.path.dirname(gate)
    machine = add_machine(os.path.join(stops, MACHINE), sample if sample is not None else machine_sample(now))
    current = read_gate(gate)
    free = os.path.exists(os.path.join(stops, FREE_FLAG))
    rec = read_health(os.path.join(stops, RECORDER_HEALTH)) if free else current   # with the flag, the 5 calm minutes follow the recorder's own state
    s3, r3 = v3_decision(health_dir, now, 'RUN', STALE_S, feed2_dir)      # V3's hard triggers as if the gate read RUN (V1.2 _v3_decision)
    day = time.strftime('%Y-%m-%d', time.gmtime(now))
    p2 = os.path.join(feed2_dir, GATE_HEALTH % day) if feed2_dir else None
    raw = feed_rows(p2, 2 * CALM_TICKS) if p2 and os.path.exists(p2) and now - os.path.getmtime(p2) <= STALE_S else []
    fp = os.path.join(stops, IGNORE_FLAG)                                  # LAB1 19:34Z MUST 2: the flag expires by itself after 12 h
    ignore = os.path.exists(fp) and now - os.path.getmtime(fp) <= IGNORE_MAX_S
    if ignore and s3 == 'PAUSE' and ('lag_red' in r3 or 'stall' in r3) and not (raw and raw[-1].get('disk_stopped')):
        s3 = 'RUN'                                                         # receive lag and drop stalls set aside (LAB1 19:40Z: MUST 1 withdrawn; owner yes 19:58Z)
    state, reason = (s3, r3) if s3 == 'PAUSE' else decide_v4(raw, machine, rec, now, ignore_recv=ignore)
    if ignore: reason = '[recv lag ignored: %s] %s' % (IGNORE_FLAG, reason)
    if free:                                                               # the owner 20:09Z 23 Oct ('the recorder cannot pause the research'), yes 06:34Z 24 Oct
        rh = os.path.join(stops, RECORDER_HEALTH)                          # V1.10.1: the real reading goes to RECORDER_HEALTH.txt as OK / WARN
        word = 'OK' if state == 'RUN' else 'WARN'
        if rec != state or not os.path.exists(rh):
            write_gate(rh, word, 'V4 ' + reason, now)
        rs = os.path.join(stops, RECORDER_STATE)                           # and RECORDER_STATE.txt always reads RUN (owner 27 Nov 16:26Z: jobs are never
        if read_gate(rs) != 'RUN' or not os.path.exists(rs):               # held by the recorder; only the RAM guards hold them)
            write_gate(rs, 'RUN', 'V4 jobs never held by the recorder (its health: %s)' % RECORDER_HEALTH, now)
        reason = '[%s: research never paused; recorder %s] %s' % (FREE_FLAG, word, reason); state = 'RUN'
    if state != current:
        write_gate(gate, state, 'V4 ' + reason, now)
    return state, reason, current
