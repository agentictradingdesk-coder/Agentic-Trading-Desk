#!/usr/bin/env python3
"""equality_gate_v1.py (Live/feed_refill V1.2, LIVE4 31 Oct 2026; ARCHITECTURE.md 12.4): the change gate. Two outputs of
equality_scenario_v1.py (the old edition's code and this home's) must hold the same files, byte for byte (the hour parts, the zip cache,
the holes, the refusals, the logs), except the reports' `code` field, which names the code that wrote them (D2): there each side must
name ITS OWN code (the sha16 of each runner file, the library's pin; V1.2 adds code_sha16 = its whole code/) and every other field of the
report is equal.
USE: python3 -B equality_gate_v1.py OLD_OUT NEW_OUT OLD_CODE NEW_CODE   (exit 0 = EQUAL; OLD_CODE = NEW_CODE: every byte equal)"""
import hashlib, json, os, sys

PIN = '15699ac599a971e2'


def sha16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def identity(code):
    h = hashlib.sha256()
    for n in sorted(x for x in os.listdir(code) if x.endswith('.py')):
        with open(os.path.join(code, n), 'rb') as f:
            h.update(n.encode('utf-8') + b'\0' + f.read() + b'\0')
    return h.hexdigest()[:16]


def files(root):
    return sorted(os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) for f in fs)


def want_code(code, agg):
    w = {'run_vision_refill_v1.py': sha16(os.path.join(code, 'run_vision_refill_v1.py')), 'feed_v16_refill.py': PIN}
    if agg:
        w['run_vision_aggrefill_v1.py'] = sha16(os.path.join(code, 'run_vision_aggrefill_v1.py'))
    if os.path.exists(os.path.join(code, 'fr_l0_base.py')):
        w['code_sha16'] = identity(code)
    return w


def main(a, b, old_code, new_code):
    fa, fb = files(a), files(b)
    same_code = os.path.realpath(old_code) == os.path.realpath(new_code)
    bad = ['only in old: %s' % f for f in sorted(set(fa) - set(fb))] + ['only in new: %s' % f for f in sorted(set(fb) - set(fa))]
    same = ident = 0
    for f in sorted(set(fa) & set(fb)):
        ra, rb = open(os.path.join(a, f), 'rb').read(), open(os.path.join(b, f), 'rb').read()
        if ra == rb:
            same += 1
            continue
        ok = False
        if f.endswith('.json') and not same_code:
            ja, jb = json.loads(ra), json.loads(rb)
            if isinstance(ja, dict) and 'code' in ja and 'code' in jb:
                agg = ja.get('stream') == 'aggTrade'
                ok = ja.pop('code') == want_code(old_code, agg) and jb.pop('code') == want_code(new_code, agg) and ja == jb
        if ok:
            ident += 1
        else:
            bad.append('DIFFERENT %s' % f)
    for x in bad[:20]:
        print(x)
    print('%s: %d files, %d byte-identical, %d equal but the code that wrote them (each side names its own), %d different' % (
        'EQUAL' if not bad else 'NOT EQUAL', len(fa), same, ident, len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:5]))
