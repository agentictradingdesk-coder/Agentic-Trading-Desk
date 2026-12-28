"""gk_l4_store.py (Live/feed V1.3, LIVE4 31 Oct 2026; layer L4, the gatekeeper): what the gatekeeper writes, each file whole: the gate
(a new file, then os.replace; every change logged in gate_log.tsv beside it) and the machine samples (the last 60). V3's write_gate and
V4's add_machine, moved verbatim."""
import os
import time

from gk_l2_inputs import read_machine


def write_gate(gate, state, reason, now):
    stamp = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now))
    tmp = '%s.new_%d' % (gate, os.getpid())
    with open(tmp, 'x') as f:
        f.write('%s\n# first line RUN or PAUSE. Written by feed_gatekeeper.py from the recorder health (INTERFACE_FEED_V2 row 16). %s %s: %s\n'
                % (state, stamp, state, reason))
    os.replace(tmp, gate)
    log = os.path.join(os.path.dirname(gate), 'gate_log.tsv'); new = not os.path.exists(log)
    with open(log, 'a') as f:
        if new: f.write('utc\tstate\treason\n')
        f.write('%s\t%s\t%s\n' % (stamp, state, reason))


def add_machine(path, s, keep=60):
    """append this tick's sample; the file keeps the last `keep` samples (rewritten whole: tmp + replace)"""
    rows = read_machine(path, keep - 1) + [s]
    tmp = path + '.tmp.%d' % os.getpid()
    with open(tmp, 'w') as f:
        f.write('t\tload1\tidle_pct\n' + ''.join('%d\t%.2f\t%s\n' % (r['t'], r['load1'], '' if r['idle_pct'] is None else '%.1f' % r['idle_pct']) for r in rows))
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)
    return rows
