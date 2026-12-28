#!/usr/bin/env python3
"""test_compare_parts_v1.py (LAYERS fork A, 30 Oct 2026): planted units of bin/compare_parts_v1.py, seconds, no lab data.
C1 equal parts (index.json differing only in built_utc): SAME, exit 0, one BASELINE row a file
C2 one data byte changed: DIFFERS, exit 3; an index key changed (readings): DIFFERS:readings; a file in one folder only: ONLY_NEW / ONLY_REF
C3 an existing BASELINE file: REFUSED, exit 2, untouched; a missing part folder: REFUSED, exit 2, nothing written
C4 files in a part's subfolders (LAB/WORDS/) compared by their relative path
C5 an inputs entry naming a part rebuilt SAME here is left out (LABTOP names LAB); any other input difference still counts
  python3 -B tests/test_compare_parts_v1.py <scratch dir (new or empty)>      exit 0 = every check passed"""
import io, contextlib, json, os, sys

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path[:0] = [os.path.join(os.path.dirname(HERE), 'bin'), HERE]      # a tool home (tests/ beside bin/) or the source folder
import compare_parts_v1 as C

W = os.path.realpath(sys.argv[1]); os.makedirs(W, exist_ok=True)
res = []


def put(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)


def run(a):
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        rc = C.main(a)
    return rc, o.getvalue()


def rows(p):
    return [l.rstrip('\n').split('\t') for l in open(p)][1:]


ref, new = os.path.join(W, 'ref'), os.path.join(W, 'new')
for d, t in ((ref, '2026-10-28T00:00:00Z'), (new, '2026-10-30T13:00:00Z')):
    put(os.path.join(d, 'P', 'P.X.v.lz4'), 'abc'); put(os.path.join(d, 'P', 'index.json'), json.dumps({'built_utc': t, 'readings': {'X': 1}}))
rc, out = run([ref, new, 'P', os.path.join(W, 'b1.tsv')])
r1 = rows(os.path.join(W, 'b1.tsv')) if rc == 0 else []
res.append(('C1 equal but for built_utc: SAME, exit 0, one row a file', rc == 0 and len(r1) == 2 and all(r[4] == 'SAME' for r in r1)))
put(os.path.join(new, 'P', 'P.X.v.lz4'), 'abd'); put(os.path.join(new, 'P', 'index.json'), json.dumps({'built_utc': 'x', 'readings': {'X': 2}}))
put(os.path.join(new, 'P', 'P.Y.v.lz4'), 'y'); put(os.path.join(ref, 'P', 'P.Z.v.lz4'), 'z')
rc2, _ = run([ref, new, 'P', os.path.join(W, 'b2.tsv')])
v = {r[1]: r[4] for r in rows(os.path.join(W, 'b2.tsv'))} if os.path.exists(os.path.join(W, 'b2.tsv')) else {}
res.append(('C2 a changed byte, a changed index key, a file on one side only: each named, exit 3', rc2 == 3 and v.get('P.X.v.lz4') == 'DIFFERS'
            and v.get('index.json') == 'DIFFERS:readings' and v.get('P.Y.v.lz4') == 'ONLY_NEW' and v.get('P.Z.v.lz4') == 'ONLY_REF'))
before = open(os.path.join(W, 'b2.tsv')).read()
rc3, out3 = run([ref, new, 'P', os.path.join(W, 'b2.tsv')])
rc4, out4 = run([ref, new, 'Q', os.path.join(W, 'b4.tsv')])
res.append(('C3 an existing BASELINE refused (exit 2, untouched); a missing part refused (exit 2, nothing written)', rc3 == 2 and 'OUT_EXISTS' in out3
            and open(os.path.join(W, 'b2.tsv')).read() == before and rc4 == 2 and 'PART_MISSING' in out4 and not os.path.exists(os.path.join(W, 'b4.tsv'))))
ref2, new2 = os.path.join(W, 'ref2'), os.path.join(W, 'new2')
for d in (ref2, new2):
    put(os.path.join(d, 'P', 'index.json'), json.dumps({'built_utc': d, 'readings': {}})); put(os.path.join(d, 'P', 'WORDS', 'X.txt'), 'w1')
rc5, _ = run([ref2, new2, 'P', os.path.join(W, 'b5.tsv')])
put(os.path.join(new2, 'P', 'WORDS', 'X.txt'), 'w2')
rc6, _ = run([ref2, new2, 'P', os.path.join(W, 'b6.tsv')])
v6 = {r[1]: r[4] for r in rows(os.path.join(W, 'b6.tsv'))} if os.path.exists(os.path.join(W, 'b6.tsv')) else {}
res.append(('C4 a part\'s subfolder files (LAB/WORDS/) are compared too: equal SAME (exit 0), one changed DIFFERS by its relative path (exit 3)',
            rc5 == 0 and rc6 == 3 and v6.get(os.path.join('WORDS', 'X.txt')) == 'DIFFERS'))
# C5: B's index names A as an input; A rebuilt equal (index differs by built_utc only) -> B SAME:inputs.A=rebuilt; A's content changed -> B's
# inputs entry counts again (DIFFERS:inputs) and A DIFFERS
r3, n3 = os.path.join(W, 'ref3'), os.path.join(W, 'new3')
for d, ta in ((r3, 'a1'), (n3, 'a2')):
    put(os.path.join(d, 'A', 'A.v'), 'same'); put(os.path.join(d, 'A', 'index.json'), json.dumps({'built_utc': ta, 'readings': {'A': 1}}))
    put(os.path.join(d, 'B', 'B.v'), 'b'); put(os.path.join(d, 'B', 'index.json'), json.dumps({'built_utc': ta, 'inputs': {'A': ta, 'BASE.X': 'x1'}}))
rc7, _ = run([r3, n3, 'A,B', os.path.join(W, 'b7.tsv')]); v7 = {(r[0], r[1]): r[4] for r in rows(os.path.join(W, 'b7.tsv'))} if rc7 != 2 else {}
put(os.path.join(n3, 'A', 'A.v'), 'changed')
rc8, _ = run([r3, n3, 'A,B', os.path.join(W, 'b8.tsv')]); v8 = {(r[0], r[1]): r[4] for r in rows(os.path.join(W, 'b8.tsv'))} if rc8 != 2 else {}
put(os.path.join(n3, 'A', 'A.v'), 'same'); put(os.path.join(n3, 'B', 'index.json'), json.dumps({'built_utc': 'a2', 'inputs': {'A': 'a2', 'BASE.X': 'x2'}}))
rc9, _ = run([r3, n3, 'A,B', os.path.join(W, 'b9.tsv')]); v9 = {(r[0], r[1]): r[4] for r in rows(os.path.join(W, 'b9.tsv'))} if rc9 != 2 else {}
res.append(('C5 an input that is a part rebuilt SAME here is left out (named in the verdict); a changed rebuilt part or another input still differs',
            rc7 == 0 and v7.get(('B', 'index.json')) == 'SAME:inputs.A=rebuilt' and rc8 == 3 and v8.get(('B', 'index.json')) == 'DIFFERS:inputs'
            and rc9 == 3 and v9.get(('B', 'index.json')) == 'DIFFERS:inputs'))
for n, k in res:
    print(('OK   ' if k else 'FAIL ') + n)
bad = [n for n, k in res if not k]
print('%d of %d OK' % (len(res) - len(bad), len(res)))
sys.exit(0 if not bad else 1)
