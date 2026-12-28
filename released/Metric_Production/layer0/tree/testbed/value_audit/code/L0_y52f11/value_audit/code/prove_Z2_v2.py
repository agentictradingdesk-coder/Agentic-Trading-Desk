#!/usr/bin/env python3
"""prove_Z2_v2.py (edition 2: Z2S for the JUDGE, 5 Oct 2026, board item 1m; edition 1 prove_Z2_v1.py b0255cabf39e3178 by the JUDGE lane F).
EDITION 2: the producer prod_Z2_v2 and the reading oracle_Z2_v2 (CARD_Z2_V3 rule 13, the stamp of S05); the stamp key known_at_lag30 (the
known_at of the setting's V-LAG30 row) checked in T1; three more breaks of rule 13: STAMP (S05's known_at back to the minute end u, the
fault of edition 1), KA (S01 to S04 known at the minute end, both lines), KA30 (every V-LAG30 row known at its batch + 15 min, all three
lines); T3 also checks every known_at and stale against rule 13 itself and, with --l0b D=file,..., every row against edition 1's built l0b
file (rendered by l0b_write_v1._row), and prints its peak memory. Edition 1 follows.
PAPER F258. STEP 3 (test) OF Z2 news_flow; a copy of prove_Z1_v1.py (the producer import,
the variant names, the breaks and the real days changed).
T1 (--root): every case of the newest registers/EDGES_Z2_V<n>.tsv planted as real files (plant_Y_v1.py: the GDELT day files of D-2 to D
and the pull's manifest; a new folder per case under --root, outside every connected folder; every case planted first, one after the other)
and run through prod_Z2_v1.py: at m, every setting is the row of minute end m from day() and V-LAG30 ('.lag30_off') the same day's row; at a
fire, every setting is at(fire). A changed file must stop it (REFUSED). For every setting the case is about, the producer's value, flags,
stated stamps (known_at in seconds from m, stale) and stated variants must equal the hand answers (which edges_check_v14.py matched with
oracle_Z2_v1.py).
BREAKS (--break NAME, with --root): one rule of the producer changed in its source text, in memory, and the cases run through that copy;
each break must fail: LAG (rule 3: readable from s + 16 min), BASE (rule 7: the baseline holds s_u and not the 96th stamp before it), POP
(rule 7: the sample deviation), HALF (rule 6: the tone rounded down), DUP (rule 1: a repeated row counted each time).
T3, T4, T5 (--t3 D[,D2]): every setting and V-LAG30 at the 1,440 minute ends of each real day, and at() at 24 moments of the day, against the
independent reading (oracle_Z2_v2.real() on the raw GDELT files, answer_abs()): value, flags, known_at, stale; every difference printed;
then every row through stamp_rows() (T4) and day() a second time, the same hash (T5); the time of each day() run.
  python3 prove_Z2_v2.py --root <plants> [--workers 4] [--case E7] [--break LAG]
  python3 prove_Z2_v2.py --t3 20260720,20260721,20260917,20260819 [--packs <folder>] [--l0b 20260720=<edition 1 Z2.tsv.gz>,...]"""
import argparse, glob, hashlib, os, re, sys, time, types
from decimal import Decimal
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_Y_v1 as PL
import prod_Z2_v2 as Z
import prod_reader_news_v1 as RD
REG = os.path.join(HERE, '..', 'registers')
VAR = {'V-LAG30': '.lag30_off'}
BREAKS = {'LAG': [("LAG = {'value': 15 * MIN", "LAG = {'value': 16 * MIN")],
          'BASE': [('for k in range(1, BASE_N + 1)]', 'for k in range(0, BASE_N)]')],
          'POP': [('Decimal(den).sqrt()', 'Decimal(den * BASE_N / (BASE_N - 1)).sqrt()')],
          'HALF': [('.quantize(P6, rounding=ROUND_HALF_UP)', ".quantize(P6, rounding='ROUND_DOWN')")],
          'DUP': [('if not bad[i] and not dup[i]]', 'if not bad[i]]')],
          'STAMP': [("return (r or 'OK'), su + lag, False", "return (r or 'OK'), u, False")],
          'KA': [("return z, su + lag, False", "return z, u, False"), ("return v, su + lag, False", "return v, u, False")],
          'KA30': [("return (r or 'OK'), su + lag, False", "return (r or 'OK'), su + LAG['value'], False"),
                   ("return z, su + lag, False", "return z, su + LAG['value'], False"), ("return v, su + lag, False", "return v, su + LAG['value'], False")]}


def broken(name):
    """a copy of prod_Z2_v1 with the break NAME in its source (each old line must be there)"""
    src = open(Z.__file__).read()
    for old, new in BREAKS[name]:
        if src.count(old) < 1:
            raise SystemExit('BREAK %s: the line %r is not in the producer' % (name, old))
        src = src.replace(old, new)
    mod = types.ModuleType('prod_Z2_broken_' + name); mod.__file__ = Z.__file__
    exec(compile(src, Z.__file__, 'exec'), mod.__dict__)
    return mod


def pairs(cell):
    out = {}
    for x in [y.strip() for y in (cell or '').split(';') if y.strip()]:
        k, _, v = x.partition('='); out[k.strip()] = v.strip()
    return out


def sub(cell):
    out = {}
    for x in [y.strip() for y in (cell or '').split(';') if y.strip()]:
        sid, _, rest = x.partition(':')
        for kv in (rest.split(',') if not rest.startswith('V-') else [rest]):
            k, _, v = kv.partition('='); out[(sid.strip(), k.strip())] = v.strip()
    return out


def shown(row):
    return 'EMPTY:%s' % row[5] if row[2] is None else str(row[2])


def one(job, P=None):
    """one case through the producer P (prod_Z2_v1, or a broken copy): its differences from the hand answers"""
    P = P or Z; case, pl = job; cid = case['case']; F = []
    S = [s['setting'] for s in P.SET]
    tg = S if case['targets'].strip() == 'ALL' else [t.strip() for t in case['targets'].split(';') if t.strip()]
    ans, fl, st, va = pairs(case['answers']), pairs(case['flags']), sub(case['stamps']), sub(case['variants'])
    m, D = pl['m'], pl['D']
    kw = dict(forensics=pl['forensics'], packs=pl['packs'], expected=pl['expected'])
    try:
        if pl['fire'] is None:
            out, man = P.day(D, **kw)
            pick = lambda name: next((r for r in out.get(name, []) if r[1] == m), None)
            count = lambda name: len(out.get(name, []))
        else:
            got, man = P.at(pl['fire'], None, None, **kw)
            pick = lambda name: got.get(name)
            count = lambda name: 1
    except RD.ChecksumError:
        return cid, ['%s %s: the answer is %s, the producer REFUSED' % (cid, t, ans.get(t)) for t in tg if ans.get(t) != 'REFUSED']
    except Exception as x:
        return cid, ['%s: the producer crashed: %s: %s' % (cid, type(x).__name__, x)]
    for t in tg:
        a = ans.get(t, '')
        if a.startswith('rows='):
            n = count(t)
            if str(n) != a[5:]:
                F.append('%s %s: %s, the producer wrote %d rows' % (cid, t, a, n))
            continue
        row = pick(t); g = shown(row) if row else 'NO ROW'
        if g != a:
            F.append('%s %s: the answer is %s, the producer gives %s' % (cid, t, a, g))
        if row:
            want = sorted(x for x in fl.get(t, '').split(',') if x); have = sorted(x for x in row[6].split(',') if x)
            if want != have:
                F.append('%s %s: the flags are %s, the producer gives %s' % (cid, t, want, have))
            for (sid, k), v in st.items():
                if sid != t:
                    continue
                rr = pick(t + VAR['V-LAG30']) if k == 'known_at_lag30' else row                 # edition 2: the V-LAG30 row's known_at
                if rr is None:
                    F.append('%s %s: %s is %s, the producer has NO ROW' % (cid, t, k, v)); continue
                h = ('%g' % ((rr[3] - m) / 1e6)) if k.startswith('known_at') else str(bool(rr[4])).lower()
                if h != v.lower() and not (k.startswith('known_at') and float(h) == float(v)):
                    F.append('%s %s: %s is %s, the producer gives %s' % (cid, t, k, v, h))
        for (sid, k), v in va.items():
            if sid == t:
                vr = pick(t + VAR[k])
                if vr is None or shown(vr) != v:
                    F.append('%s %s: the variant %s is %s, the producer gives %s' % (cid, t, k, v, shown(vr) if vr else 'NO ROW'))
    return cid, F


def t1(a):
    t0 = time.time()
    f = max(glob.glob(os.path.join(REG, 'EDGES_Z2_V*.tsv')), key=lambda p: int(re.search(r'_V(\d+)\.tsv$', p).group(1)))
    cases = [c for c in PL.cases(f) if not a.case or c['case'] in a.case.split(',')]
    os.makedirs(a.root, exist_ok=False)
    plants = [PL.plant(c, a.root, cache=os.path.join(a.root, '_cache')) for c in cases]
    t1_ = time.time()
    if a.brk:
        mod = broken(a.brk); res = [one(j, mod) for j in zip(cases, plants)]
    elif a.workers > 1:
        with Pool(a.workers) as p:
            res = p.map(one, list(zip(cases, plants)), chunksize=1)
    else:
        res = [one(j) for j in zip(cases, plants)]
    bad = [x for cid, F in res for x in F]
    for x in bad:
        print(x)
    tag = 'BREAK %s' % a.brk if a.brk else 'T1 Z2'
    print('%s: %d cases planted (%.1f s) and run through prod_Z2_v2%s from %s: %s (%.1f s)' % (tag, len(cases), t1_ - t0,
          ' (broken: %s)' % a.brk if a.brk else '', os.path.basename(f), 'PASS' if not bad else 'FAIL (%d)' % len(bad), time.time() - t0))
    return bad


def digest(out, man):
    h = hashlib.sha256(man.encode())
    for name in sorted(out):
        h.update(repr((name, out[name])).encode())
    return h.hexdigest()[:16]


def t3(a):
    """T3, T4, T5 on each real day of a.t3 (comma separated)"""
    import oracle_Z2_v2 as O
    import paths_v1 as PT
    import prod_stamper_v2 as ST
    fail = False
    for D in a.t3.split(','):
        kw = dict(packs=a.packs) if a.packs else {}; d0 = RD.d0_us(D)
        t0 = time.time(); out, man = Z.day(D, **kw); td1 = time.time() - t0
        print('day(%s): %d names, %d rows, %.2f s; sources:\n%s' % (D, len(out), sum(len(v) for v in out.values()), td1, man), end='')
        t0 = time.time(); S, files = O.real(D, PT.FOR); diff, n, per = [], 0, {}
        def cmp(name, r, o):
            nonlocal n
            n += 1; ov, ofl, oka, ost = o
            mine = (shown(r), tuple(sorted(x for x in r[6].split(',') if x)), Decimal(r[3] - d0) / Decimal(10**6), bool(r[4]))
            if mine != (ov, ofl, Decimal(oka), bool(ost)):
                per[name] = per.get(name, 0) + 1
                if per[name] <= 5:
                    diff.append('%s as_of %s: producer %s, reading %s' % (name, (r[1] - d0) // 10**6, mine, o))
        for s in Z.SET:
            sid = s['setting']
            for name, l30 in ((sid, False), (sid + '.lag30_off', True)):
                rows = out[name]
                if len(rows) != 1440:
                    diff.append('%s: %d rows' % (name, len(rows)))
                for k, r in enumerate(rows):
                    cmp(name, r, O.answer_abs(S, files, s, k * 60, l30))
        na = 0; ats = []; bad_vs = []
        for j in range(24):
            e = d0 + (j * 3593 + 41) * 10**6 + (j % 5) * 250000
            got, _ = Z.at(e, None, None, **kw); na += 1; mr = e - e % (60 * 10**6); ats.append(got)
            for s in Z.SET:
                sid = s['setting']
                for name, l30 in ((sid, False), (sid + '.lag30_off', True)):
                    cmp('at ' + name, got[name], O.answer_abs(S, files, s, Decimal(mr - d0) / Decimal(10**6), l30))
        r13, nr = {}, 0                                                                     # edition 2: rule 13 itself, every row of day() and at()
        def rule13(name, r):
            nonlocal nr
            nr += 1; a_, v_, ka, st_, rs = r[1], r[2], r[3], bool(r[4]), r[5]
            ok = (ka == a_ - a_ % (900 * 10**6)) if v_ is not None else (ka == a_)
            ok = ok and (st_ == (v_ is None and rs == 'STAMP_MISSING'))
            if not ok:
                r13[name] = r13.get(name, 0) + 1
                if r13[name] <= 5:
                    diff.append('RULE13 %s as_of %s: known_at %s stale %s value %s reason %s' % (name, (a_ - d0) // 10**6, ka, st_, v_, rs))
        for name, rows in out.items():
            for r in rows:
                rule13(name, r)
        for g in ats:
            for name, r in g.items():
                rule13('at ' + name, r)
        print('RULE13 Z2 %s: %d rows of day() and at(): known_at the last quarter hour at or before as_of on every value, as_of on every empty, stale only on a STAMP_MISSING empty: %s' % (
            D, nr, 'ALL HOLD' if not r13 else 'WRONG %s' % r13))
        vs = dict(x.split('=', 1) for x in a.l0b.split(',')) if a.l0b else {}
        if D in vs:                                                                          # edition 2: every row against edition 1's built file
            import gzip
            from l0b_write_v1 import _row
            M = {t[:3]: t for t in (_row(name, r) for name in out for r in out[name])}
            with gzip.open(vs[D], 'rt') as f:
                ban = f.readline().strip(); H = f.readline().rstrip('\n').split('\t'); Ol = {}
                for ln in f:
                    t = tuple(ln.rstrip('\n').split('\t')); Ol[t[:3]] = t
            dif = {}
            for k in set(M) | set(Ol):
                x, y = M.get(k), Ol.get(k)
                if x is None or y is None:
                    kk = (k[0], 'ROW ONLY IN ' + ('EDITION 1' if x is None else 'EDITION 2')); dif[kk] = dif.get(kk, 0) + 1; continue
                for i in range(3, 8):
                    if x[i] != y[i]:
                        dif[(k[0], H[i])] = dif.get((k[0], H[i]), 0) + 1
            bad_vs += [k for k in dif if k not in (('S05', 'known_at_us'), ('S05.lag30_off', 'known_at_us'))]
            print('VS EDITION 1 Z2 %s: %d rows here, %d in %s (%s); the fields that differ, by name: %s; %s' % (D, len(M), len(Ol), vs[D], ban[:110],
                  dict(sorted(dif.items())) or 'NONE', 'only S05 known_at' if not bad_vs else 'OTHER FIELDS DIFFER %s' % bad_vs))
        for x in diff:
            print(x)
        ne = {}
        for name, rows in out.items():
            for r in rows:
                if r[2] is None:
                    ne[r[5]] = ne.get(r[5], 0) + 1
        print('T3 Z2 %s: %d values (5 settings x 2 at the 1,440 minute ends, and %d at() reads x 5 x 2) against oracle_Z2_v2 on the raw GDELT files (%.1f s): %s; empty by reason %s' % (
            D, n, na, time.time() - t0, 'ALL EQUAL' if not per and not diff else 'DIFFER %s' % per, ne))
        t0 = time.time(); ns, nem, bad = 0, 0, 0
        for name, rows in out.items():
            for x in Z.stamp_rows(name, rows, man, D):
                ns += 1; nem += x['value'] is None
                bad += not (x['producer'] and x['source'] and x['as_of'] and x['known_at'] <= x['as_of'] and x['max_staleness'] == 900
                            and (x['value'] is None) == (x['empty_reason'] is not None) and (not x['stale'] or x['empty_reason'] == 'STAMP_MISSING'))
        ref = 0
        for b in (dict(value=1, empty_reason='NO_FILE', known=0), dict(value=1, empty_reason=None, known=2)):
            try:
                ST.stamp('x', b['value'], Z.PRODUCER, [], 1, b['known'], None, 900, False, b['empty_reason'])
            except ValueError:
                ref += 1
        print('T4 Z2 %s: %d values stamped, %d empty with a reason and no value, %d stamps wrong; the stamper refused %d of 2 planted faults (%.1f s): %s' % (
            D, ns, nem, bad, ref, time.time() - t0, 'PASS' if bad == 0 and ref == 2 else 'FAIL'))
        h1 = digest(out, man); t0 = time.time(); out2, man2 = Z.day(D, **kw); td2 = time.time() - t0; h2 = digest(out2, man2)
        print('T5 Z2 %s: day() twice: %s and %s (%.2f s and %.2f s): %s' % (D, h1, h2, td1, td2, 'SAME' if h1 == h2 else 'DIFFERENT'))
        import resource
        print('PEAK Z2 %s: %.0f MB so far (this process)' % (D, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (2**20 if sys.platform == 'darwin' else 2**10)))
        fail = fail or bool(per or diff or h1 != h2 or bad or ref != 2 or bad_vs)
    return fail


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root'); ap.add_argument('--workers', type=int, default=4); ap.add_argument('--case')
    ap.add_argument('--break', dest='brk', choices=sorted(BREAKS)); ap.add_argument('--t3'); ap.add_argument('--packs'); ap.add_argument('--l0b')
    a = ap.parse_args()
    if a.t3:
        sys.exit(1 if t3(a) else 0)
    if not a.root:
        ap.error('--root or --t3')
    bad = t1(a)
    if a.brk:
        print('BREAK %s: %s' % (a.brk, 'CAUGHT (%d failures)' % len(bad) if bad else 'NOT CAUGHT'))
    sys.exit(1 if bool(bad) != bool(a.brk) else 0)


if __name__ == '__main__':
    main()
