#!/usr/bin/env python3
"""prove_Z1_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 3 (test) OF Z1 macro_calendar; a copy of prove_A1_v2.py (the producer
import, the variant names and the market reads changed) with the breaks and the real day added, as prove_Y3_v1.py.
T1 (--root): every case of the newest registers/EDGES_Z1_V<n>.tsv planted as real files (plant_Y_v1.py: the calendar MACROCAL_V2.csv
with its funding grid; a new folder per case under --root, outside every connected folder; every case planted first, one after the other)
and run through prod_Z1_v1.py: at m, every setting is the row of minute end m from day() and its variants V-NOOTHER ('.noother_off') and
V-OWNDAY ('.ownday_off') the same day's rows; at a fire, every setting is at(fire), with V-FIRE ('.fire_second_off') and V-PREV
('.prev_minute_off'). A changed file must stop it (REFUSED). For every setting the case is about, the producer's value, flags, stated stamps
(known_at in seconds from m, stale) and stated variants must equal the hand answers (which edges_check_v14.py matched with oracle_Z1_v2.py).
BREAKS (--break NAME, with --root): one rule of the producer changed in its source text, in memory, and the cases run through that copy;
each break must fail: ROUND (rule 3: the clock to the next print rounded down), EDGE (rule 6: PRE_FIVE half open), TIE (rule 6: a tie goes
to the last print), COVER (rule 11: only u's own day read for coverage), REFUSED (rule 1: a REFUSED row is a print).
T3, T4, T5 (--t3 D): every setting and its two day variants at the 1,440 minute ends of a real day, and at() at 97 moments of the day (every
setting with V-FIRE and V-PREV), against the independent reading (oracle_Z1_v2.real() on the raw calendar, answer_abs()): value, flags,
known_at = as_of, stale false; every difference printed; then every row through stamp_rows() (T4) and day() a second time, the same hash
(T5); the time of each day() run.
  python3 prove_Z1_v1.py --root <plants> [--workers 4] [--case E7] [--break ROUND]
  python3 prove_Z1_v1.py --t3 20260917 [--packs <folder>]"""
import argparse, glob, hashlib, os, re, sys, time, types
from decimal import Decimal
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_Y_v1 as PL
import prod_Z1_v1 as Z
import prod_reader_news_v1 as RD
REG = os.path.join(HERE, '..', 'registers')
VAR = {'V-FIRE': '.fire_second_off', 'V-PREV': '.prev_minute_off', 'V-NOOTHER': '.noother_off', 'V-OWNDAY': '.ownday_off'}
BREAKS = {'ROUND': [('-(-(tn - u) // MIN)', '((tn - u) // MIN)')],
          'EDGE': [("'PRE_FIVE' if tn - u <= 5 * MIN", "'PRE_FIVE' if tn - u < 5 * MIN")],
          'TIE': [('(not cl or tn - u <= u - tl)', '(not cl or tn - u < u - tl)')],
          'COVER': [('days = {u // DAYUS} if ownday else', 'days = {u // DAYUS} if True else')],
          'REFUSED': [("if kind.startswith('FUNDING_') or conf == 'REFUSED':", "if kind.startswith('FUNDING_'):")]}


def broken(name):
    """a copy of prod_Z1_v1 with the break NAME in its source (each old line must be there)"""
    src = open(Z.__file__).read()
    for old, new in BREAKS[name]:
        if src.count(old) < 1:
            raise SystemExit('BREAK %s: the line %r is not in the producer' % (name, old))
        src = src.replace(old, new)
    mod = types.ModuleType('prod_Z1_broken_' + name); mod.__file__ = Z.__file__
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
    """one case through the producer P (prod_Z1_v1, or a broken copy): its differences from the hand answers"""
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
                h = ('%g' % ((row[3] - m) / 1e6)) if k == 'known_at' else str(bool(row[4])).lower()
                if h != v.lower() and not (k == 'known_at' and float(h) == float(v)):
                    F.append('%s %s: %s is %s, the producer gives %s' % (cid, t, k, v, h))
        for (sid, k), v in va.items():
            if sid == t:
                vr = pick(t + VAR[k])
                if vr is None or shown(vr) != v:
                    F.append('%s %s: the variant %s is %s, the producer gives %s' % (cid, t, k, v, shown(vr) if vr else 'NO ROW'))
    return cid, F


def t1(a):
    t0 = time.time()
    f = max(glob.glob(os.path.join(REG, 'EDGES_Z1_V*.tsv')), key=lambda p: int(re.search(r'_V(\d+)\.tsv$', p).group(1)))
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
    tag = 'BREAK %s' % a.brk if a.brk else 'T1 Z1'
    print('%s: %d cases planted (%.1f s) and run through prod_Z1_v1%s from %s: %s (%.1f s)' % (tag, len(cases), t1_ - t0,
          ' (broken: %s)' % a.brk if a.brk else '', os.path.basename(f), 'PASS' if not bad else 'FAIL (%d)' % len(bad), time.time() - t0))
    return bad


def digest(out, man):
    h = hashlib.sha256(man.encode())
    for name in sorted(out):
        h.update(repr((name, out[name])).encode())
    return h.hexdigest()[:16]


def t3(a):
    """T3, T4, T5 on the real day a.t3"""
    import oracle_Z1_v2 as O
    import paths_v1 as PT
    import prod_stamper_v2 as ST
    D = a.t3; kw = dict(packs=a.packs) if a.packs else {}; d0 = RD.d0_us(D)
    t0 = time.time(); out, man = Z.day(D, **kw); td1 = time.time() - t0
    print('day(%s): %d names, %d rows, %.2f s; sources:\n%s' % (D, len(out), sum(len(v) for v in out.values()), td1, man), end='')
    t0 = time.time(); has, M = O.real(D, PT.FOR); diff, n, per = [], 0, {}
    def cmp(name, r, ov, ofl):
        nonlocal n
        n += 1; mine = (shown(r), tuple(sorted(x for x in r[6].split(',') if x)), r[3] == r[1], bool(r[4]))
        if mine != (ov, tuple(ofl), True, False):
            per[name] = per.get(name, 0) + 1
            if per[name] <= 5:
                diff.append('%s as_of %s: producer %s, reading %s' % (name, (r[1] - d0) // 10**6, mine, (ov, ofl)))
    for s in Z.SET:
        sid = s['setting']
        for name, kv in ((sid, {}), (sid + '.noother_off', dict(noother=True)), (sid + '.ownday_off', dict(ownday=True))):
            rows = out[name]
            if len(rows) != 1440:
                diff.append('%s: %d rows' % (name, len(rows)))
            for k, r in enumerate(rows):
                ov, ofl = O.answer_abs(has, M, s, k * 60, **kv); cmp(name, r, ov, ofl)
    na = 0
    for j in range(97):
        e = d0 + (j * 893 + 17) * 10**6 + (j % 7) * 125000
        got, _ = Z.at(e, None, None, **kw); na += 1
        mr = e - e % (60 * 10**6)
        for s in Z.SET:
            sid = s['setting']
            for name, u in ((sid, mr), (sid + '.fire_second_off', e), (sid + '.prev_minute_off', mr - 60 * 10**6)):
                ov, ofl = O.answer_abs(has, M, s, Decimal(u - d0) / Decimal(10**6)); cmp('at ' + name, got[name], ov, ofl)
    for x in diff:
        print(x)
    print('T3 Z1 %s: %d values (13 settings x 3 at the 1,440 minute ends, and %d at() reads x 13 settings x 3) against oracle_Z1_v2 on the raw calendar (%.1f s): %s' % (
        D, n, na, time.time() - t0, 'ALL EQUAL' if not per and not diff else 'DIFFER %s' % per))
    t0 = time.time(); ns, ne, bad = 0, 0, 0
    for name, rows in out.items():
        for x in Z.stamp_rows(name, rows, man, D):
            ns += 1; ne += x['value'] is None
            bad += not (x['producer'] and x['source'] and x['as_of'] and x['known_at'] == x['as_of'] and x['max_staleness'] == 0 and not x['stale']
                        and (x['value'] is None) == (x['empty_reason'] is not None))
    ref = 0
    for b in (dict(value=1, empty_reason='NO_FILE', known=0), dict(value=1, empty_reason=None, known=2)):
        try:
            ST.stamp('x', b['value'], Z.PRODUCER, [], 1, b['known'], None, 0, False, b['empty_reason'])
        except ValueError:
            ref += 1
    print('T4 Z1 %s: %d values stamped, %d empty with a reason and no value, %d stamps wrong; the stamper refused %d of 2 planted faults (%.1f s): %s' % (
        D, ns, ne, bad, ref, time.time() - t0, 'PASS' if bad == 0 and ref == 2 else 'FAIL'))
    h1 = digest(out, man); t0 = time.time(); out2, man2 = Z.day(D, **kw); td2 = time.time() - t0; h2 = digest(out2, man2)
    print('T5 Z1 %s: day() twice: %s and %s (%.2f s and %.2f s): %s' % (D, h1, h2, td1, td2, 'SAME' if h1 == h2 else 'DIFFERENT'))
    return per or diff or h1 != h2 or bad or ref != 2


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root'); ap.add_argument('--workers', type=int, default=4); ap.add_argument('--case')
    ap.add_argument('--break', dest='brk', choices=sorted(BREAKS)); ap.add_argument('--t3'); ap.add_argument('--packs')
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
