#!/usr/bin/env python3
"""prove_E1_v2.py (E1F, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = prove_E1_v1.py (ff42c1ad8891b09c) for prod_E1_v2.py
(S09, S10, S09.in_force_at_settle_off: CARD_E1_V2 rules 19 to 22), with every break applied in every worker (a Pool initializer: the
Mac starts workers by spawn) and the new rules' breaks made by replacing one line of prod_E1_v2.py's source, recompiled in each process;
--real is new (see real(): --v1file, --ext). Edition 1's docstring follows. STEP 3 (test) of E1 funding, made from prove_E2_v1.py (affdfdde01a1a49d: plant
every case first, one after the other, then only the producer in parallel; plant_E_v2.py, prod_E1_v1.py, the variant names and breaks of E1).
  T1      python3 prove_E1_v1.py --root <new folder> [--workers 4] [--case E7]: every case of the newest registers/EDGES_E1_V<n>.tsv planted as
          real files (plant_E_v2.py) and run through prod_E1_v1.py: read at m through day() (the row of minute m), at a fire through at();
          a changed file must stop it (REFUSED). For every target setting, the producer's value, flags, stated stamps (known_at in seconds
          from m, stale) and stated variants must equal the hand answers (which edges_check_v14.py has matched with oracle_E1_v2.py).
          Prints one line per difference and "T1 E1: ... PASS".
  BREAK   the same with --break <name>: one rule of the producer changed in memory before the run; the break must FAIL.
  REAL    python3 prove_E1_v1.py --real 20260917 --coins BTC,PEPE,HYPE --packs <folder> [--workers 4]: T3 (every value of the coins
          and the market at the 1,440 minute ends against oracle_E1_v3.real_day(), the independent reading on the day's raw rows, parsed
          apart from the readers), T4 (every row of every setting stamped; empty never 0; known_at never after as_of), T5 (day() run twice,
          the same hash) and the time of one day() run.
Writes nothing in the registers."""
import argparse, glob, hashlib, os, re, sys, time
from decimal import Decimal
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_E_v2 as PL
import prod_E1_v2 as A
V1 = A.V1
REG = os.path.join(HERE, '..', 'registers')
VAR = {'V-IN_FORCE': '.in_force_at_settle_off', 'V-FIRE': '.fire_second_off', 'V-ANY_AGE': '.any_age_off', 'V-COV': '.coverage', 'V-OWN': '.own_interval_off', 'V-PARTIAL': '.partial_base_off'}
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


BREAKS = {'level62': 'rule 5: the Binance level 62 s, not 61.0 s', 'stale_ge': 'rule 5: an age of exactly the level is over it',
          'robust_off': 'rule 13: the z in MAD units (no 1.4826)', 'upper_median': 'rule 11: the weighted median where the running weight passes half',
          'interval_8h': 'rule 8: every coin on 8 h (the interval not read)', 'run23': 'rule 14: at most 23 hours',
          'lookahead5': 'rule 1: the value of the row received by 5 s after the moment',
          'old_rule': 'rule 20: the rate in force at the settle (edition 1 premise), not the first rate after it',
          'rate_at_e': 'rule 20: the rate in force at e, not the first rate after the settle',
          'late61': 'rule 20: the limit 61 s, not 60.0 s', 'late_ge': 'rule 20: a row exactly 60.0 s after the settle is over the limit',
          'no_limit': 'rule 20: no limit after the settle', 'no_settle_check': 'rule 19: a step received at or before T0 taken as a settle',
          'step_back_ok': 'rule 19: a step back taken as a settle', 'no_day_before': 'rule 19: the step not searched in the file of the day before',
          'variant_at_e': 'rule 21: the variant read at e, not at the settle'}
SRC_BREAKS = {   # edition 2's rules: one line of prod_E1_v2.py replaced, the module recompiled in this process
    'old_rule': ("    q = Fraction(int(fv[k]), VB.rd.scale(sd, 'fr'))", "    y = VB.stale(VB.read('fr', [T0])[0], T0); q = y['q'] if not y['reason'] else Fraction(int(fv[k]), VB.rd.scale(sd, 'fr'))"),
    'rate_at_e': ("    lim = min(tau, T0 + LATE_US)", "    k = int(np.searchsorted(fa, tau, 'right')) - 1; lim = tau"),
    'late61': ("LATE_US = 60 * US", "LATE_US = 61 * US"),
    'late_ge': ("    if k >= len(fa) or int(fa[k]) > lim:", "    if k >= len(fa) or int(fa[k]) >= lim:"),
    'no_limit': ("LATE_US = 60 * US", "LATE_US = 10 ** 15"),
    'no_settle_check': ("    if a0 <= T0:\n", "    if False:\n"),
    'step_back_ok': ("    if T1 - T0 <= 0:\n", "    if False:\n"),
    'no_day_before': ("    elif fd == V1.day_of_us(tau):", "    elif False:"),
    'variant_at_e': ("            force[s['T0']] = VB.stale(VB.read('fr', [s['T0']])[0], s['T0'])", "            force[s['T0']] = VB.stale(VB.read('fr', [P])[0], P)")}


def apply_break(name):
    """the break in this process (the parent, and each worker through the Pool initializer)"""
    if not name:
        return
    if name in SRC_BREAKS:
        old, new = SRC_BREAKS[name]; src = open(A.__file__).read()
        if src.count(old) != 1:
            raise SystemExit('break %s: its line is in prod_E1_v2.py %d times' % (name, src.count(old)))
        exec(compile(src.replace(old, new), A.__file__, 'exec'), A.__dict__)
    elif name == 'level62':
        V1.LEVEL_US['B'] = 62 * V1.US
    elif name == 'stale_ge':
        V1.Venue.stale = lambda self, r, tau: dict(r, reason='STALE_VALUE') if r['reason'] is None and tau - r['a'] >= self.level else r
        V1.hstale = lambda r, tau: dict(r, reason='STALE_VALUE') if r['reason'] is None and tau - r['a'] >= V1.LEVEL_US['H'] else r
    elif name == 'robust_off':
        V1.ROBUST = V1.Fraction(1)
    elif name == 'upper_median':
        orig = V1.market_at
        def mk(which, tau, reads):
            r = orig(which, tau, reads)
            if which != 'S05' or r['reason']:
                return r
            vals = []
            for c, rd in reads:
                rr = [V1.hstale(rd[f], tau) for f in ('fr', 'oi', 'index')]
                if not any(x['reason'] for x in rr):
                    vals.append((rr[0]['q'] - V1.DEFAULT, rr[1]['q'] * rr[2]['q']))
            vals.sort(); W = sum(w for d, w in vals); run = 0
            for d, w in vals:
                run += w
                if 2 * run > W:
                    return dict(r, q=d)
            return r
        V1.market_at = mk
    elif name == 'interval_8h':
        V1.Venue.interval = lambda self, r, tau: (r['reason'], None) if r['reason'] else (None, V1.Fraction(8))
    elif name == 'run23':
        V1.RUN_H = 23
    elif name == 'lookahead5':
        orig = V1.Venue.read
        V1.Venue.read = lambda self, f, taus: orig(self, f, np.asarray(taus, dtype=np.int64) + 5 * V1.US)
    else:
        raise SystemExit('no such break %s' % name)


def t1(a):
    t0 = time.time()
    f = max(glob.glob(os.path.join(REG, 'EDGES_E1_V*.tsv')), key=lambda p: int(re.search(r'_V(\d+)\.tsv$', p).group(1)))
    cases = [c for c in PL.cases(f) if not a.case or c['case'] in a.case.split(',')]
    os.makedirs(a.root, exist_ok=False)
    plants = [PL.plant(c, a.root, cache=os.path.join(a.root, '_cache')) for c in cases]
    packs = os.path.join(a.root, '_packs'); t1_ = time.time()
    if a.brk:
        apply_break(a.brk)
    jobs = [(c, p, packs) for c, p in zip(cases, plants)]
    res = [one(jobs[0])] if jobs else []                     # the background packs built once, before the workers share them
    with Pool(a.workers, initializer=apply_break if a.brk else None, initargs=(a.brk,) if a.brk else ()) as p:
        res += p.map(one, jobs[1:], chunksize=1)
    bad = [x for cid, F in res for x in F]; nc = len({cid for cid, F in res if F})
    for x in bad:
        print(x)
    if a.brk:
        print('BREAK %s (%s): %s (%d differences in %d cases of %d; %.1f s)' % (a.brk, BREAKS[a.brk], 'FAIL, caught' if bad else 'PASS, NOT CAUGHT', len(bad), nc, len(cases), time.time() - t0))
    else:
        print('T1 E1: %d cases planted (%.1f s) and run through prod_E1_v2 from %s: %s (%.1f s)' % (len(cases), t1_ - t0, os.path.basename(f), 'PASS' if not bad else 'FAIL (%d)' % len(bad), time.time() - t0))
    return 0 if (bool(bad) == bool(a.brk)) else 1


def digest(out, man):
    h = hashlib.sha256(man.encode())
    for name in sorted(out):
        for r in out[name]:
            h.update(repr((name, r[0], r[1], canon(r[2]) if r[2] is not None else None, r[3], r[4], r[5], r[6])).encode())
    return h.hexdigest()[:16]


def real(a):
    """T5, T4 and T3 of a real day D (a runner job): day() twice (T5); every row stamped (T4); the 13 names of edition 1 against its
    built file (--v1file); S09, S10 and S09.in_force_at_settle_off of every roster coin against oracle_E1_v4.real_settle (the raw files);
    S09 and S10 against Binance's fundingRate history (--ext) at every settle it holds in D"""
    import gzip
    from decimal import Decimal as Dm
    import oracle_E1_v4 as O
    from l0b_write_v1 import _row
    D = a.real; t0 = time.time()
    out, man = A.day(D, packs=a.packs, workers=a.workers); td = time.time() - t0
    print('DAY E1 %s: %d rows, %d names, in %.1f s with %d workers' % (D, sum(len(v) for v in out.values()), len(out), td, a.workers), flush=True)
    t5 = time.time(); out2, man2 = A.day(D, packs=a.packs, workers=a.workers); h1, h2 = digest(out, man), digest(out2, man2)
    print('T5 E1 %s: day() twice: %s and %s: %s (%.1f s)' % (D, h1, h2, 'PASS' if h1 == h2 else 'FAIL', time.time() - t5), flush=True)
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
    print('T4 E1 %s: %d rows stamped through stamp_rows, %d faults: %s' % (D, n, len(faults), 'PASS' if not faults else 'FAIL'), flush=True)
    if a.v1file:
        mine = set('\t'.join(_row(name, r)) for name, rs in out.items() if name not in A.NEW for r in rs)
        with gzip.open(a.v1file, 'rt') as f:
            theirs = set(l.rstrip('\n') for i, l in enumerate(f) if i >= 2)
        print('T3 E1 %s OLD: the 13 names of edition 1: %d rows here, %d in its built file %s: %d only here, %d only there: %s' % (
            D, len(mine), len(theirs), a.v1file, len(mine - theirs), len(theirs - mine), 'EQUAL' if mine == theirs else 'DIFFERENT'), flush=True)
        for x in sorted(mine ^ theirs)[:10]:
            print('  OLD DIFF', x)
    ro = V1.roster(D); syms = [s for c, s in ro[2]]; coin_of = {s: c for c, s in ro[2]}
    t3 = time.time(); ref, fst = O.real_settle(D, syms, a.workers); diffs = {}; tot = 0
    for name in A.NEW:
        for s in syms:
            mine = {r[1]: r for r in out.get(name, []) if r[0] == coin_of[s]}
            for P, want in ref[name][s].items():
                tot += 1; r = mine.get(P); g = (shown(r), r[5], r[3] if r[2] is not None else None) if r else ('NO ROW', None, None)
                if g != want:
                    diffs.setdefault((name, s), []).append((P, g, want))
    for (name, s), L in sorted(diffs.items()):
        print('T3 DIFF %s %s: %d minutes, the first: %s' % (name, s, len(L), L[:3]))
    print('T3 E1 %s NEW: %d values of S09, S10 and S09.in_force_at_settle_off on %d coins against oracle_E1_v4.real_settle: %d differ (%.1f s): %s' % (
        D, tot, len(syms), sum(len(L) for L in diffs.values()), time.time() - t3, 'EQUAL' if not diffs else 'DIFFERENCES TO EXPLAIN'), flush=True)
    if a.ext:
        H = O.history(a.ext, syms); d0 = A.RB.d0_us(D); c = dict(eq=0, diff=0, out=0, empty=0, settles=0, named=0, first_eq=0, old_diff=0)
        bad = []
        for s in syms:
            h = H.get(s, {}); k9 = {r[1]: r for r in out['S09'] if r[0] == coin_of[s]}; k10 = {r[1]: r for r in out['S10'] if r[0] == coin_of[s]}
            kv = {r[1]: r for r in out['S09.in_force_at_settle_off'] if r[0] == coin_of[s]}; first = {}
            for P in sorted(k10):
                r9, r10 = k9[P], k10[P]
                if r10[2] is None:
                    c['empty'] += 1; continue
                T = int(r10[2]); first.setdefault(T, P)
                if T not in h:
                    c['out'] += 1; continue
                if Dm(h[T]) == r9[2]:
                    c['eq'] += 1
                else:
                    c['diff'] += 1; bad.append((s, P, T, str(r9[2]), h[T]))
            for T in sorted(t for t in h if d0 <= t < d0 + A.RB.DAY):
                c['settles'] += 1
                if T in first:
                    c['named'] += 1; P = first[T]; c['first_eq'] += Dm(h[T]) == k9[P][2]
                    v = kv[P][2]; c['old_diff'] += v is None or Dm(h[T]) != v
                else:
                    bad.append((s, 'NOT NAMED', T, '', h[T]))
        for x in bad[:20]:
            print('T3 HISTORY DIFF', x)
        print('T3 E1 %s HISTORY: Binance fundingRate history on %d coins: %d settles in D, %d named by S10, S09 equal at the first minute naming each: %d; minute ends: %d equal, %d different, %d naming a settle the files hold not, %d empty; edition 1 premise (the variant) differs at %d of %d settles: %s' % (
            D, sum(1 for s in syms if H.get(s)), c['settles'], c['named'], c['first_eq'], c['eq'], c['diff'], c['out'], c['empty'],
            c['old_diff'], c['named'], 'EQUAL' if not bad and c['settles'] == c['named'] == c['first_eq'] else 'DIFFERENCES TO EXPLAIN'), flush=True)
    return 0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root'); ap.add_argument('--workers', type=int, default=4); ap.add_argument('--case')
    ap.add_argument('--break', dest='brk'); ap.add_argument('--real'); ap.add_argument('--coins', default='BTC,PEPE,HYPE'); ap.add_argument('--packs'); ap.add_argument('--v1file'); ap.add_argument('--ext')
    a = ap.parse_args()
    sys.exit(real(a) if a.real else t1(a))


if __name__ == '__main__':
    main()
