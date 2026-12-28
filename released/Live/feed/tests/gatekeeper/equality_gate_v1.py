#!/usr/bin/env python3
"""equality_gate_v1.py (Live/feed V1.3, LIVE4 31 Oct 2026; ARCHITECTURE.md 12.4): the gatekeeper's change gate. Two outputs of
equality_scenario_v1.py (the old edition's code and this home's) must hold the same files, byte for byte: every answer of the rules and
readers, every tick, the gate folders as they end (BACKFILL_GATE.txt, gate_log.tsv, RECORDER_STATE.txt, gate_machine_v4.tsv, the flags)
and the real-day decisions. The gatekeeper writes no field naming its code, so nothing is set aside.
V1.10.1 (LIVE4 27 Nov 2026; owner 16:26Z): --declared-v1_10_1 names the one declared change: with RESEARCH_ALWAYS_RUN the recorder's real
reading moves from RECORDER_STATE.txt (RUN/PAUSE) to RECORDER_HEALTH.txt (OK/WARN) and RECORDER_STATE.txt always reads RUN. The new
output is mapped back (RECORDER_HEALTH.txt -> RECORDER_STATE.txt with OK -> RUN, WARN -> PAUSE; 'recorder OK/WARN' -> 'recorder RUN/PAUSE'
in reasons; the gate log's RECORDER_STATE 'jobs never held' lines dropped) and every new RECORDER_STATE.txt must read RUN; then byte for byte.
USE: python3 -B equality_gate_v1.py OLD_OUT NEW_OUT [--declared-v1_10_1]   (exit 0 = EQUAL)"""
import hashlib
import os
import sys


def files(root):
    return sorted(os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) for f in fs)


def digest(root):
    h = hashlib.sha256()
    for f in files(root):
        with open(os.path.join(root, f), 'rb') as fh:
            h.update(f.encode() + b'\0' + fh.read() + b'\0')
    return h.hexdigest()[:16]


HELD = b'V4 jobs never held by the recorder'


def map_v1_10_1(root, rel, data):
    """the new output's bytes mapped back to V1.10's meaning (the declared change only); None = the file is only the new RUN gate"""
    base = os.path.basename(rel)
    data = data.replace(b'recorder OK]', b'recorder RUN]').replace(b'recorder WARN]', b'recorder PAUSE]')
    if base == 'RECORDER_STATE.txt':
        if not data.startswith(b'RUN\n') or HELD not in data: raise SystemExit('DECLARED CHANGE BROKEN: %s does not read RUN (jobs never held)' % rel)
        return None
    if base == 'RECORDER_HEALTH.txt':
        first, _, rest = data.partition(b'\n')
        return {b'OK': b'RUN', b'WARN': b'PAUSE'}[first] + b'\n' + rest.replace(b' OK: V4 ', b' RUN: V4 ').replace(b' WARN: V4 ', b' PAUSE: V4 ')
    if base == 'gate_log.tsv':
        out = []
        for ln in data.split(b'\n'):
            if HELD in ln: continue
            x = ln.split(b'\t')
            if len(x) > 1 and x[1] in (b'OK', b'WARN'): x[1] = b'RUN' if x[1] == b'OK' else b'PAUSE'
            out.append(b'\t'.join(x))
        return b'\n'.join(out)
    return data


def main(a, b, declared=False):
    if declared: return main_declared(a, b)
    fa, fb = files(a), files(b)
    bad = ['only in old: %s' % f for f in sorted(set(fa) - set(fb))] + ['only in new: %s' % f for f in sorted(set(fb) - set(fa))]
    same = 0
    for f in sorted(set(fa) & set(fb)):
        with open(os.path.join(a, f), 'rb') as x, open(os.path.join(b, f), 'rb') as y:
            if x.read() == y.read():
                same += 1
            else:
                bad.append('DIFFERENT %s' % f)
    for x in bad[:20]:
        print(x)
    print('%s: %d files, %d byte-identical, %d different | old %s new %s' % ('EQUAL' if not bad else 'NOT EQUAL', len(fa), same, len(bad),
                                                                         digest(a), digest(b)))
    return 1 if bad else 0


def main_declared(a, b):
    fa = files(a); nb = {}
    for f in files(b):
        with open(os.path.join(b, f), 'rb') as fh: d = map_v1_10_1(b, f, fh.read())
        if d is None: continue
        g = os.path.join(os.path.dirname(f), 'RECORDER_STATE.txt') if os.path.basename(f) == 'RECORDER_HEALTH.txt' else f
        nb[g] = d
    bad = ['only in old: %s' % f for f in sorted(set(fa) - set(nb))] + ['only in new: %s' % f for f in sorted(set(nb) - set(fa))]
    same = 0
    for f in sorted(set(fa) & set(nb)):
        with open(os.path.join(a, f), 'rb') as x: o = x.read()
        if o == nb[f]: same += 1
        else: bad.append('DIFFERENT %s' % f)
    for x in bad[:20]: print(x)
    print('%s (declared change V1.10.1 mapped back): %d files, %d byte-identical, %d different' % ('EQUAL' if not bad else 'NOT EQUAL', len(fa), same, len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2], '--declared-v1_10_1' in sys.argv[3:]))
