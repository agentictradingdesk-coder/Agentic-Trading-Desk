#!/usr/bin/env python3
"""equality_gate_v1.py (Live/feed V1.4, LIVE4 V71 31 Oct 2026; ARCHITECTURE.md 12.4): the HEALTH service's change gate. Two outputs of
equality_scenario_v1.py (the old edition's code and this home's) must hold the same files, byte for byte: the rules, the readers, every
planted cycle, HEALTH_NOW.json, the alert files, the RECV_P99 files, the entries and the real days. ONE field may differ, by design (D2):
the code identity health writes into each RECV_P99_<H>.ok ('code_sha16<TAB>...'). It is not set aside blindly: each side's identity.json
must be what that side's code gives (a V1.3 folder, the entry beside RELEASE_V1_7_1_1.tsv: that file's sha16; a code/ of V1.4 or later,
with hc_l0_base.py: code_sha16 of the folder, the same rule as hc_l0_base.code_sha16, computed here on its own) and every .ok must name
it; then that one line is compared as CODE. The same gate serves 'units' (this home's code/ run twice) and 'equal' (old edition vs this).
USE: python3 -B equality_gate_v1.py OLD_OUT NEW_OUT OLD_CODE NEW_CODE   (exit 0 = EQUAL)"""
import hashlib
import json
import os
import sys


def files(root):
    return sorted(os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) for f in fs)


def sha16_file(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def code_sha16(code_dir):
    h = hashlib.sha256()
    for n in sorted(x for x in os.listdir(code_dir) if x.endswith('.py')):
        with open(os.path.join(code_dir, n), 'rb') as f:
            h.update(n.encode('utf-8') + b'\0' + f.read() + b'\0')
    return h.hexdigest()[:16]


def body(root, f, ident, bad, side):
    with open(os.path.join(root, f), 'rb') as fh:
        b = fh.read()
    if os.path.basename(f).startswith('RECV_P99_') and f.endswith('.ok'):
        lines = b.split(b'\n'); out = []
        for line in lines:
            if line.startswith(b'code_sha16\t'):
                if line != b'code_sha16\t' + ident.encode():
                    bad.append('%s %s names %r, not its identity %s' % (side, f, line, ident))
                line = b'code_sha16\tCODE'
            out.append(line)
        b = b'\n'.join(out)
    return b


def digest(root, names, ident):
    h = hashlib.sha256(); bad = []
    for f in names:
        h.update(f.encode() + b'\0' + body(root, f, ident, bad, '') + b'\0')
    return h.hexdigest()[:16]


def main(a, b, old_code, new_code):
    bad = []
    want = {side: code_sha16(c) if os.path.isfile(os.path.join(c, 'hc_l0_base.py')) else sha16_file(os.path.join(c, 'RELEASE_V1_7_1_1.tsv'))
            for side, c in (('old', old_code), ('new', new_code))}
    got = {}
    for side, root in (('old', a), ('new', b)):
        with open(os.path.join(root, 'identity.json')) as f:
            got[side] = json.load(f)['code_sha16']
        if got[side] != want[side]:
            bad.append('%s identity %s, its code gives %s' % (side, got[side], want[side]))
    fa = [f for f in files(a) if f != 'identity.json']; fb = [f for f in files(b) if f != 'identity.json']
    bad += ['only in old: %s' % f for f in sorted(set(fa) - set(fb))] + ['only in new: %s' % f for f in sorted(set(fb) - set(fa))]
    same = ident_only = oks = 0
    for f in sorted(set(fa) & set(fb)):
        with open(os.path.join(a, f), 'rb') as x, open(os.path.join(b, f), 'rb') as y:
            raw_same = x.read() == y.read()
        if f.endswith('.ok') and os.path.basename(f).startswith('RECV_P99_'):
            oks += 1
        if raw_same:
            same += 1
        elif body(a, f, got['old'], bad, 'old') == body(b, f, got['new'], bad, 'new'):
            ident_only += 1
        else:
            bad.append('DIFFERENT %s' % f)
    for x in bad[:20]:
        print(x)
    common = sorted(set(fa) & set(fb))
    print('%s: %d files, %d byte-identical, %d equal but the code identity (RECV_P99 .ok: %d), %d different | identity old %s new %s | '
          'old %s new %s' % ('EQUAL' if not bad else 'NOT EQUAL', len(fa), same, ident_only, oks, len(bad), got['old'], got['new'],
                             digest(a, common, got['old']), digest(b, common, got['new'])))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:5]))
