#!/usr/bin/env python3
"""same_parts_v1.py (LAYERS 30 Oct 2026; research-tool-design H10 exact rebuild): the parts of one day rebuilt by a tool against the same
parts of a reference day, file by file. Read only.
  python3 -B same_parts_v1.py <rebuilt day folder> <reference day folder> <part patterns, comma: PCT,BAND.*> <BASELINE.tsv out> | --selftest
Every part of the reference matching a pattern (aside and tmp parts left out) must be in the rebuilt day. Every file of the part: a data
file is SAME when its sha16 is equal; index.json is SAME when every key but built_utc and code_sha16 is equal (those two are written as
INFO rows: the build time, and a fingerprint of the code map, which names patched copies). One exception inside the key 'inputs'
({'<day>/<PART>': sha16 of that part's index.json}): an entry of the same day whose part was rebuilt here too follows that part's new
index.json, so it is SAME when the reference entry is the sha16 of the reference index, the rebuilt entry the sha16 of the rebuilt index,
and those two indexes are SAME by these same rules (an INFO row names each such entry). BASELINE.tsv: part, file, sha16_reference,
sha16_rebuilt, status (SAME, DIFFERS, MISSING, EXTRA, INFO). Exit 0 when nothing DIFFERS, MISSING or EXTRA; 3 otherwise; 2 refused."""
import fnmatch, hashlib, json, os, sys

VOLATILE = ('built_utc', 'code_sha16')


def s16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def j16(v):
    return hashlib.sha256(json.dumps(v, sort_keys=True).encode()).hexdigest()[:16]


def files(d):
    return sorted(os.path.relpath(os.path.join(dp, f), d) for dp, ds, fs in os.walk(d) for f in fs if f != '.DS_Store')


class Idx:
    """index.json of one part in both day folders: same() is True when all keys but VOLATILE are equal, with the inputs rule above."""
    def __init__(self, new, ref):
        self.new, self.ref, self.memo = new, ref, {}
        b = os.path.basename(os.path.normpath(ref))
        self.day = b[4:] if b.startswith('day=') else None

    def load(self, root, part):
        p = os.path.join(root, part, 'index.json')
        return json.load(open(p)) if os.path.isfile(p) else None

    def check(self, part):
        """(same, rows of differing keys, INFO rows of followed inputs)."""
        ja, jb = self.load(self.ref, part), self.load(self.new, part)
        if ja is None or jb is None:
            return False, [], []
        ka = {k: v for k, v in ja.items() if k not in VOLATILE}; kb = {k: v for k, v in jb.items() if k not in VOLATILE}
        bad, info = [], []
        for k in sorted(set(ka) | set(kb)):
            va, vb = ka.get(k), kb.get(k)
            if va == vb:
                continue
            if k == 'inputs' and isinstance(va, dict) and isinstance(vb, dict) and set(va) == set(vb):
                left = []
                for e in sorted(va):
                    if va[e] == vb[e]:
                        continue
                    d, _, p2 = e.partition('/')
                    if self.day and d == self.day and p2 and p2 != part and self.follows(p2, va[e], vb[e]):
                        info.append(('index.json:inputs:%s (rebuilt here, index SAME)' % e, va[e], vb[e]))
                    else:
                        left.append(e)
                if not left:
                    continue
                bad.append(('index.json:inputs:' + ','.join(left[:5]) + (' and %d more' % (len(left) - 5) if len(left) > 5 else ''), '', ''))
                continue
            bad.append(('index.json:' + k, '', ''))
        return not bad, bad, info

    def follows(self, part, ha, hb):
        pa, pb = os.path.join(self.ref, part, 'index.json'), os.path.join(self.new, part, 'index.json')
        if not (os.path.isfile(pa) and os.path.isfile(pb)) or s16(pa) != ha or s16(pb) != hb:
            return False
        return self.same(part)

    def same(self, part):
        if part not in self.memo:
            self.memo[part] = False  # a cycle never counts as SAME
            self.memo[part] = self.check(part)[0]
        return self.memo[part]


def compare(new, ref, pats, out):
    parts = sorted(p for p in os.listdir(ref) if any(fnmatch.fnmatchcase(p, x) for x in pats) and '.aside' not in p and '.tmp' not in p and not p.startswith('.'))
    ix = Idx(new, ref)
    rows = []
    for part in parts:
        a, b = os.path.join(ref, part), os.path.join(new, part)
        if not os.path.isdir(b):
            rows.append((part, '*', '', '', 'MISSING')); continue
        fa, fb = files(a), files(b)
        for f in sorted(set(fa) | set(fb)):
            pa, pb = os.path.join(a, f), os.path.join(b, f)
            if f not in fb:
                rows.append((part, f, s16(pa), '', 'MISSING')); continue
            if f not in fa:
                rows.append((part, f, '', s16(pb), 'EXTRA')); continue
            if f == 'index.json':
                same, bad, info = ix.check(part)
                rows.append((part, f, s16(pa), s16(pb), 'SAME' if same else 'DIFFERS'))
                rows.extend((part,) + r + ('DIFFERS',) for r in bad)
                rows.extend((part,) + r + ('INFO',) for r in info)
                ja, jb = json.load(open(pa)), json.load(open(pb))
                rows.append((part, f + ':built_utc', str(ja.get('built_utc', '')), str(jb.get('built_utc', '')), 'INFO'))
                ca, cb = ja.get('code_sha16'), jb.get('code_sha16')
                rows.append((part, f + ':code_sha16 (%s)' % ('equal' if ca == cb else 'differs'), j16(ca), j16(cb), 'INFO'))
            else:
                ha, hb = s16(pa), s16(pb)
                rows.append((part, f, ha, hb, 'SAME' if ha == hb else 'DIFFERS'))
    with open(out, 'x') as fh:
        fh.write('part\tfile\tsha16_reference\tsha16_rebuilt\tstatus\n')
        for r in rows:
            fh.write('\t'.join(r) + '\n')
    bad = [r for r in rows if r[4] in ('DIFFERS', 'MISSING', 'EXTRA')]
    n = sum(1 for r in rows if r[4] == 'SAME')
    nfol = sum(1 for r in rows if r[4] == 'INFO' and ':inputs:' in r[1])
    ncd = sum(1 for r in rows if r[4] == 'INFO' and r[1].startswith('index.json:code_sha16 (differs)'))
    print('%s: %d parts, %d files SAME, %d DIFFERS, %d MISSING, %d EXTRA; %d input entries follow a part rebuilt here; code map differs in %d parts (%s)' % (
          'SAME' if not bad else 'NOT SAME', len(parts), n, sum(r[4] == 'DIFFERS' for r in rows), sum(r[4] == 'MISSING' for r in rows),
          sum(r[4] == 'EXTRA' for r in rows), nfol, ncd, out))
    return 0 if not bad and parts else 3


def selftest():
    import tempfile
    t = tempfile.mkdtemp(prefix='same_')
    D = '20261028'
    def w(p, s):
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
    def ixw(root, part, readings, bu, ins=None):
        w(os.path.join(t, root, 'day=' + D, part, 'index.json'), json.dumps({'readings': readings, 'built_utc': bu, 'code_sha16': {'m': root}, 'inputs': ins or {}}))
    def band(root, ins_sha=None):
        pct = os.path.join(t, root, 'day=' + D, 'PCT', 'index.json')
        ixw(root, 'BAND.X1.B', {'b': 1}, root, {D + '/PCT': ins_sha or s16(pct), '20261027/BASE.C4': 'aaaa'})
    for root, bu in (('ref', '2026-10-30T12:00:00Z'), ('new', '2026-10-30T14:00:00Z')):
        w(os.path.join(t, root, 'day=' + D, 'PCT', 'a.bin'), 'x'); ixw(root, 'PCT', {'r': 1}, bu, {'20261027/BASE.C4': 'aaaa'})
        w(os.path.join(t, root, 'day=' + D, 'BAND.X1.B', 'p.bin'), 'p'); band(root)
        w(os.path.join(t, root, 'day=' + D, 'BASE.C4', 'z.bin'), root)
    w(os.path.join(t, 'ref', 'day=' + D, 'PCT.aside_r2', 'a.bin'), 'old')
    N, R = os.path.join(t, 'new', 'day=' + D), os.path.join(t, 'ref', 'day=' + D)
    def run(n):
        return compare(N, R, ['PCT', 'BAND.*'], os.path.join(t, 'b%d.tsv' % n))
    res = [('S1 equal parts: SAME (build time, code map are INFO; the BAND input D/PCT follows the rebuilt PCT); other and aside parts not compared', run(1) == 0)]
    w(os.path.join(N, 'BAND.X1.B', 'p.bin'), 'q')
    res.append(('S2 one data file changed: DIFFERS, exit 3', run(2) == 3))
    w(os.path.join(N, 'BAND.X1.B', 'p.bin'), 'p')
    ixw('new', 'PCT', {'r': 2}, 'x', {'20261027/BASE.C4': 'aaaa'}); band('new')
    res.append(('S3 PCT index readings changed: PCT DIFFERS and the BAND input D/PCT no longer follows', run(3) == 3 and
                sum(1 for l in open(os.path.join(t, 'b3.tsv')) if l.rstrip().endswith('DIFFERS')) >= 3))
    ixw('new', 'PCT', {'r': 1}, 'y', {'20261027/BASE.C4': 'aaaa'}); band('new')
    res.append(('S4 PCT rebuilt again (new build time): SAME', run(4) == 0))
    band('new', ins_sha='0123456789abcdef')
    res.append(('S5 BAND input D/PCT not the sha16 of the rebuilt PCT index: DIFFERS', run(5) == 3))
    band('new'); w(os.path.join(N, 'BAND.X1.B', 'index.json'), open(os.path.join(N, 'BAND.X1.B', 'index.json')).read().replace('aaaa', 'bbbb'))
    res.append(('S6 an input of another day differs: DIFFERS', run(6) == 3))
    band('new'); w(os.path.join(R, 'BAND.X1.C', 'p.bin'), 'p')
    res.append(('S7 a reference part not rebuilt: MISSING, exit 3', run(7) == 3))
    for n, k in res:
        print(('OK   ' if k else 'FAIL ') + n)
    bad = [n for n, k in res if not k]
    print('%d of %d OK' % (len(res) - len(bad), len(res)))
    return 0 if not bad else 3


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--selftest']:
        sys.exit(selftest())
    if len(a) != 4:
        print(__doc__.split('\n\n')[0]); sys.exit(2)
    new, ref, pats, out = a
    if not os.path.isdir(new) or not os.path.isdir(ref) or os.path.exists(out):
        print('REFUSED: %s or %s not a folder, or %s exists' % (new, ref, out)); sys.exit(2)
    sys.exit(compare(new, ref, [p for p in pats.split(',') if p], out))
