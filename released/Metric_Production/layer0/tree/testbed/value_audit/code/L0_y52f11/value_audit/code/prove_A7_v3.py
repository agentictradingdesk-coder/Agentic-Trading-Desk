#!/usr/bin/env python3
"""prove_A7_v3.py (A1E for the JUDGE, 6 Oct 2026, board gE: import-only). PAPER F258. EDITION 3 = edition 2 (prove_A7_v2.py 28121f368c7c022c)
with ONLY its producer imports through code/edition_loader_v1.py 175ef84d1e97c41a: A = EL.load('A7'), and in real() A4P = EL.load('A4'),
E2P = EL.load('E2'); never prod_A7_v2, prod_A4_v2 or prod_E2_v1 by name. The day driver's digest() is this file's, unchanged. EDITION 2 FOLLOWS.
prove_A7_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. = prove_A7_v1.py (1e015c107d72abda) with ONLY the names
changed: prod_A7_v1 -> prod_A7_v2 and prod_A4_v1 -> prod_A4_v2 (A7 edition 2: A4 edition 2, A1 through prod_A1_v2). EDITION BEFORE:
prove_A7_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of A7 oi_since_wave, made from prove_A6_v3.py (plant every
case first, one after the other, a pack folder per case, then only the producer in parallel) with plant_E_v4.py, prod_A7_v2.py, its
variant (coverage) and its breaks; a break is applied in the parent AND in every pool worker (the pool's initializer), so it holds under
the Mac's spawn start too.
  T1      python3 prove_A7_v1.py --root <new folder> [--workers 3] [--case E60,E61]: every case of the newest registers/EDGES_A7_V<n>.tsv
          planted as real files (plant_E_v4.py) and run through prod_A7_v2.py: read at m through day() (the row of minute m), at a fire
          through at(); a changed file must stop it (REFUSED). For every target setting, the producer's value, flags, stated stamps
          (known_at in seconds from m, stale) and stated variants must equal the hand answers (matched with oracle_A7_v1.py by
          edges_check_v14.py). Prints one line per difference and "T1 A7: ... PASS".
  BREAK   the same with --break <name>: one rule of the producer changed in memory before the run; the break must FAIL.
  REAL    python3 prove_A7_v1.py --real 20260917 --coins BTC,PEPE,HYPE --packs <folder> [--workers 8]: A4's day() of D and E2's day() of
          D-1 and D computed once (timed); day() on them, timed; day() again computing its inputs itself (timed): T5 (the two the same
          hash); T4 (every row of every setting stamped; empty never 0; known_at never after as_of); T3 (every value of the coins and the
          market at the 1,440 minute ends against oracle_A7_v2.real_day(), the independent reading on the same A4 and E2 rows with the
          mark read from the raw files apart from the reader, every roster coin recomputed for the market).
Writes nothing in the registers."""
import argparse, glob, hashlib, inspect, os, re, sys, time
from decimal import Decimal
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_E_v4 as PL
import edition_loader_v1 as EL
A = EL.load('A7')                                                  # edition 3: A7 through the one loader (its newest passed edition)
REG = os.path.join(HERE, '..', 'registers')
VAR = {'V-COV': '.coverage'}
MARKET_SET = {s['setting'] for s in A.SET if s['scope'] == 'market'}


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


def canon(x):
    if isinstance(x, Decimal):
        s = format(x.normalize(), 'f')
        return '0' if s in ('-0', '0') else s
    return str(x)


def shown(row):
    return 'EMPTY:%s' % row[5] if row[2] is None else canon(row[2])


BREAKS = {'start_at_w0': 'rule 2: the start at the close of the wave s first minute, not the minute before it',
          'share_over_m': 'rule 5: the share over the open interest at m, not at the start',
          'half_even': 'rule 5: the share rounded half to even',
          'mark_any_age': 'rule 6: the mark read at any age (no 61 s level)',
          'median_lower': 'rule 7: the median of an even count the lower middle one',
          'zero_base_both': 'rule 4: a start of 0 empties the dollars too'}


def _patch(fn, old, new):
    src = inspect.getsource(fn)
    if src.count(old) != 1:
        raise SystemExit('the break does not find its line: %r' % old)
    exec(compile(src.replace(old, new), A.__file__, 'exec'), A.__dict__)


def apply_break(name):
    if not name:
        return
    if name == 'start_at_w0':
        _patch(A.coin_read, 'ts = P - (a + 1) * MIN', 'ts = P - a * MIN')
    elif name == 'share_over_m':
        _patch(A.coin_read, "out['share'] = (o1 - o0) / o0", "out['share'] = (o1 - o0) / o1")
    elif name == 'half_even':
        def r6(q):
            from decimal import ROUND_HALF_EVEN
            return (Decimal(q.numerator) / Decimal(q.denominator)).quantize(Decimal('0.000001'), rounding=ROUND_HALF_EVEN)
        A.r6 = r6
    elif name == 'mark_any_age':
        A.LEVEL_US = 10 ** 15
    elif name == 'median_lower':
        _patch(A.market_row, 'xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2', 'xs[n // 2] if n % 2 else xs[n // 2 - 1]')
    elif name == 'zero_base_both':
        _patch(A.coin_read, "if mk['reason'] is not None:", "if o0 == 0:\n        out['usd_reason'] = 'ZERO_BASE'\n    elif mk['reason'] is not None:")
    else:
        raise SystemExit('no such break %s' % name)


def one(job):
    case, pl, packs = job; cid = case['case']; F = []
    S = [s['setting'] for s in A.SET]
    tg = S if case['targets'].strip() == 'ALL' else [t.strip() for t in case['targets'].split(';') if t.strip()]
    ans, fl, st, va = pairs(case['answers']), pairs(case['flags']), sub(case['stamps']), sub(case['variants'])
    m, D = pl['m'], pl['D']; coin = case['coin'].strip() or (pl['roster'][0] if pl['roster'] else 'BTC')
    kw = dict(store=pl['store'], hl_store=pl['store_hl'], packs=packs, forensics=pl['forensics'], workers=1, expected=pl['expected'])
    try:
        if pl['fire'] is None:
            out, man = A.day(D, **kw)
            pick = lambda name, who: next((r for r in out.get(name, []) if r[0] == who and r[1] == m), None)
            count = lambda name, who: sum(1 for r in out.get(name, []) if r[0] == who)
        else:
            got, man = A.at(pl['fire'], coin=coin, **kw)
            pick = lambda name, who: got.get(name)
            count = lambda name, who: 1
    except A.CHECKSUM:
        return cid, ['%s %s: the answer is %s, the producer REFUSED' % (cid, t, ans.get(t)) for t in tg if ans.get(t) != 'REFUSED']
    except Exception as e:
        return cid, ['%s: the producer crashed: %s: %s' % (cid, type(e).__name__, e)]
    for t in tg:
        who = 'MARKET' if t in MARKET_SET else coin; a = ans.get(t, '')
        if a.startswith('rows='):
            n = count(t, who)
            if str(n) != a[5:]:
                F.append('%s %s: %s, the producer wrote %d rows' % (cid, t, a, n))
            continue
        row = pick(t, who)
        g = shown(row) if row else ('EMPTY:NO_ROSTER' if not pl['roster'] else 'NO ROW')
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
                vr = pick(t + VAR[k], who)
                if vr is None or shown(vr) != v:
                    F.append('%s %s: the variant %s is %s, the producer gives %s' % (cid, t, k, v, shown(vr) if vr else 'NO ROW'))
    return cid, F


def t1(a):
    t0 = time.time()
    f = max(glob.glob(os.path.join(REG, 'EDGES_A7_V*.tsv')), key=lambda p: int(re.search(r'_V(\d+)\.tsv$', p).group(1)))
    cases = [c for c in PL.cases(f) if not a.case or c['case'] in a.case.split(',')]
    os.makedirs(a.root, exist_ok=False)
    plants = [PL.plant(c, a.root, cache=os.path.join(a.root, '_cache')) for c in cases]
    packs = os.path.join(a.root, '_packs'); t1_ = time.time()
    apply_break(a.brk)
    jobs = [(c, p, os.path.join(packs, c['case'])) for c, p in zip(cases, plants)]           # a pack folder per case
    res = [one(jobs[0])] if jobs else []
    if len(jobs) > 1:
        with Pool(a.workers, initializer=apply_break, initargs=(a.brk,)) as p:              # the break in every worker too
            res += p.map(one, jobs[1:], chunksize=1)
    bad = [x for cid, F in res for x in F]; nc = len({cid for cid, F in res if F})
    for x in bad:
        print(x)
    if a.brk:
        print('BREAK %s (%s): %s (%d differences in %d cases of %d; %.1f s)' % (a.brk, BREAKS[a.brk], 'FAIL, caught' if bad else 'PASS, NOT CAUGHT', len(bad), nc, len(cases), time.time() - t0))
    else:
        print('T1 A7: %d cases planted (%.1f s) and run through prod_A7_v2 from %s: %s (%.1f s)' % (len(cases), t1_ - t0, os.path.basename(f), 'PASS' if not bad else 'FAIL (%d)' % len(bad), time.time() - t0))
    return 0 if (bool(bad) == bool(a.brk)) else 1


def digest(out, man):
    h = hashlib.sha256(man.encode())
    for name in sorted(out):
        for r in out[name]:
            h.update(repr((name, r[0], r[1], canon(r[2]) if r[2] is not None else None, r[3], r[4], r[5], r[6])).encode())
    return h.hexdigest()[:16]


def real(a):
    import oracle_A7_v2 as O
    A4P = EL.load('A4')                                            # edition 3: through the one loader
    E2P = EL.load('E2')                                            # edition 3: through the one loader
    D = a.real; coins = a.coins.split(','); Dp = A.shift(D, -1); t0 = time.time()
    a4 = A4P.day(D, packs=os.path.join(a.packs, A.A1_PACKS), workers=a.workers); ta4 = time.time() - t0
    t1_ = time.time(); e2 = {d: E2P.day(d, packs=a.packs, workers=a.workers) for d in (Dp, D)}; te2 = time.time() - t1_
    print('INPUTS A7 %s: A4 day() %.1f s; E2 day() of %s and %s %.1f s (%d workers)' % (D, ta4, Dp, D, te2, a.workers))
    t2 = time.time(); out, man = A.day(D, packs=a.packs, workers=a.workers, a4=a4, e2=e2); td = time.time() - t2
    print('DAY A7 %s on the inputs: %d rows, %d names, in %.1f s with %d workers' % (D, sum(len(v) for v in out.values()), len(out), td, a.workers))
    t5 = time.time(); out2, man2 = A.day(D, packs=a.packs, workers=a.workers); tf = time.time() - t5
    h1, h2 = digest(out, man), digest(out2, man2)
    print('DAY A7 %s computing its inputs: %d rows in %.1f s with %d workers' % (D, sum(len(v) for v in out2.values()), tf, a.workers))
    print('T5 A7 %s: day() twice (on the inputs, then computing them): %s and %s: %s' % (D, h1, h2, 'PASS' if h1 == h2 else 'FAIL'))
    del out2
    n, faults = 0, []
    for name, rs in sorted(out.items()):
        try:
            st = A.stamp_rows(name, rs, man, D)
        except ValueError as e:
            faults.append('%s: the stamper refused: %s' % (name, e)); continue
        for r, s in zip(rs, st):
            n += 1
            if (r[2] is None) != (r[5] is not None) or (r[2] is None and s['value'] is not None) or r[3] > r[1] or \
                    any(s[k] is None for k in ('producer', 'source', 'as_of', 'known_at', 'max_staleness', 'stale')):
                faults.append('%s %s %s: %r' % (name, r[0], r[1], s))
    for x in faults[:20]:
        print(x)
    print('T4 A7 %s: %d rows stamped through stamp_rows, %d faults: %s' % (D, n, len(faults), 'PASS' if not faults else 'FAIL'))
    t3 = time.time(); ref = O.real_day(D, coins, a4=a4, e2=e2, workers=a.workers); diffs = {}
    for sid, per in ref.items():
        for who, vals in per.items():
            mine = {r[1]: r for r in out.get(sid, []) if r[0] == who}
            for P, (v, rs, ka) in vals.items():
                r = mine.get(P); g = (shown(r), r[5], r[3] if r[2] is not None else None) if r else ('NO ROW', None, None)
                if g != (v, rs, ka):
                    diffs.setdefault((sid, who), []).append((P, g, (v, rs, ka)))
    tot = sum(len(per[w]) for per in ref.values() for w in per)
    from collections import Counter
    for sid in sorted(ref):
        for who in sorted(ref[sid]):
            print('T3 COUNT %s %s: %s' % (sid, who, dict(Counter(v[1] or 'value' for v in ref[sid][who].values()))))
    for (sid, who), L in sorted(diffs.items()):
        print('T3 DIFF %s %s: %d minutes, the first: %s' % (sid, who, len(L), L[:3]))
    print('T3 A7 %s: %d values of %s and the market against oracle_A7_v2.real_day: %d differ (%.1f s): %s' % (D, tot, ','.join(coins), sum(len(L) for L in diffs.values()), time.time() - t3, 'EQUAL' if not diffs else 'DIFFERENCES TO EXPLAIN'))
    return 0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root'); ap.add_argument('--workers', type=int, default=4); ap.add_argument('--case')
    ap.add_argument('--break', dest='brk'); ap.add_argument('--real'); ap.add_argument('--coins', default='BTC,PEPE,HYPE'); ap.add_argument('--packs')
    a = ap.parse_args()
    sys.exit(real(a) if a.real else t1(a))


if __name__ == '__main__':
    main()
