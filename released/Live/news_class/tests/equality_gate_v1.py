#!/usr/bin/env python3
"""equality_gate_v1.py (Live/news_class V1.2, LIVE4 31 Oct 2026; ARCHITECTURE.md 12.4): the change gate. Two outputs of
equality_scenario_v1.py (the old edition's code and this home's code) must hold the same files, byte for byte, except the one field the
change makes differ by design (D2): the code's identity, written as MANIFEST.json code_sha16, the service's now.json tool_sha and the gold
receipt's first line. There each side must name ITS OWN code: the old edition the sha16 of the file it named (news_class.py,
news_class_run_v1.py, gold_draw_v1.py), this home the sha16 of its whole code/ (nc_l0_base.code_sha16); every other byte is equal.
USE: python3 -B equality_gate_v1.py OLD_OUT NEW_OUT OLD_CODE NEW_CODE   (exit 0 = EQUAL; OLD_CODE = NEW_CODE: every byte equal)"""
import hashlib
import json
import os
import sys


def sha16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def code_identity(code):
    h = hashlib.sha256()
    for n in sorted(x for x in os.listdir(code) if x.endswith('.py')):
        with open(os.path.join(code, n), 'rb') as f:
            h.update(n.encode('utf-8') + b'\0' + f.read() + b'\0')
    return h.hexdigest()[:16]


def files(root):
    out = []
    for d, _, fs in os.walk(root):
        out += [os.path.relpath(os.path.join(d, f), root) for f in fs]
    return sorted(out)


def main(a, b, old_code, new_code):
    if os.path.realpath(old_code) == os.path.realpath(new_code):      # the same code twice (units: determinism): every byte equal
        fa, fb = files(a), files(b)
        diff = sorted(set(fa) ^ set(fb)) + [f for f in sorted(set(fa) & set(fb)) if open(os.path.join(a, f), 'rb').read() != open(os.path.join(b, f), 'rb').read()]
        for x in diff[:20]:
            print('DIFFERENT %s' % x)
        print('%s: %d files byte-identical of %d (the same code twice)' % ('EQUAL' if not diff else 'NOT EQUAL', len(fa) - len(diff), len(fa)))
        return 1 if diff else 0
    new_id = code_identity(new_code)
    if os.path.exists(os.path.join(old_code, 'nc_l0_base.py')):        # V1.2 or later: one code identity
        want_old = dict.fromkeys(('MANIFEST.json', 'now.json', 'GOLD_RECEIPT_V1.txt'), code_identity(old_code))
    else:                                                               # V1.0 to V1.1: each writing file named itself
        want_old = {'MANIFEST.json': sha16(os.path.join(old_code, 'news_class.py')), 'now.json': sha16(os.path.join(old_code, 'news_class_run_v1.py')),
                    'GOLD_RECEIPT_V1.txt': sha16(os.path.join(old_code, 'gold_draw_v1.py'))}
    fa, fb = files(a), files(b)
    bad = ['only in old: %s' % f for f in sorted(set(fa) - set(fb))] + ['only in new: %s' % f for f in sorted(set(fb) - set(fa))]
    same = ident = 0
    for f in sorted(set(fa) & set(fb)):
        ra, rb = open(os.path.join(a, f), 'rb').read(), open(os.path.join(b, f), 'rb').read()
        if ra == rb:
            same += 1
            continue
        base = os.path.basename(f)
        if base == 'MANIFEST.json' or (base == 'now.json' and f.startswith('run' + os.sep)):
            key = 'code_sha16' if base == 'MANIFEST.json' else 'tool_sha'
            ja, jb = json.loads(ra), json.loads(rb)
            ok = ja.pop(key) == want_old[base] and jb.pop(key) == new_id and ja == jb
        elif base == 'GOLD_RECEIPT_V1.txt':
            la, lb = ra.decode().split('\n'), rb.decode().split('\n')
            ok = (la[0].replace('gold_draw_v1.py %s;' % want_old[base], 'gold_draw_v1.py CODE;') ==
                  lb[0].replace('gold_draw_v1.py %s;' % new_id, 'gold_draw_v1.py CODE;') and la[1:] == lb[1:])
        else:
            ok = False
        if ok:
            ident += 1
        else:
            bad.append('DIFFERENT %s' % f)
    for x in bad[:20]:
        print(x)
    print('%s: %d files, %d byte-identical, %d equal but the code identity (old names its file, new %s), %d different' % (
        'EQUAL' if not bad else 'NOT EQUAL', len(fa), same, ident, new_id, len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:5]))
