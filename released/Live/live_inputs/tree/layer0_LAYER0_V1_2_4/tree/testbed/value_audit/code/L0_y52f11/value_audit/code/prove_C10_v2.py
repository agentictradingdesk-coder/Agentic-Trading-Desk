#!/usr/bin/env python3
"""prove_C10_v2.py (LYD for the JUDGE, 6 Oct 2026, board gL: IMPORT-ONLY EDITION 2 of the prover = prove_C10_v1.py 84ec4fe59d5bd1e1 with ONLY its imports changed: prod_C10_v3 (the import-only core) for prod_C10_v1, C13 = EL.load('C13') for prod_C13_v1; nothing else). Edition 1: prove_C10_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of C10 price_legs: a copy of prove_C9_v1.py (467fd348776f1219)
for the producer prod_C10_v1.py, built on prod_C13_v1.py, the planter plant_Q1_v2.py (the items px and band): the cases of the newest
registers/EDGES_C10_V<n>.tsv planted in a new folder per case under --root (on the SSD scratch, each case's packs its own) and read
through C13 (D-1 and D) and then C10 (day() at m, at() at a fire); the variants V-FIRE and V-COV; a market setting read from the MARKET
rows. BREAK (--break <name>, --reuse): one rule line of prod_C10_v1.py replaced in its source text and the module run again from it,
in the parent and in every worker; it must FAIL. T3 (--t3 D, a runner job): C13's rows of D (day()) and of the 1,440 minute ends of
D - 1 (C13's own Coin.trades_at on D - 1, its book not read; one coin per worker) given to C10's day() as its inputs, the day() timed;
T5 (day() twice on the same inputs, the same hash); T4 (every row stamped); T3 (every setting of every roster coin and the market at the
1,440 minute ends against oracle_C10_v1: C13's trades reading of every roster coin from packs of its own, then C10's rules).
  python3 prove_C10_v1.py --root $HOME/mnt/WDBLACK/judge_scratch/plants_C10_r1 [--workers 4] [--cases N5,E301] [--reuse --break eight_to_nine]
  python3 prove_C10_v1.py --t3 20260917 --workers 8 --packs <packs> --reading-packs <the reading's own packs>"""
import argparse, csv, glob, hashlib, io, json, os, re, sys, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_Q1_v2 as PL
import prod_C10_v3 as A
import edition_loader_v1 as EL; C13 = EL.load('C13')  # edition 2: C13 through the loader (code/edition_loader_v1.py)
from decimal import Decimal
REG = os.path.join(HERE, '..', 'registers')
VAR = {'V-FIRE': '.fire_second_off', 'V-COV': '.coverage'}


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
    return 'EMPTY:%s' % row[5] if row[2] is None else (format(row[2].normalize(), 'f') if isinstance(row[2], Decimal) else str(row[2]))


def one(job):
    case, pl = job; cid = case['case']; F = []
    S = [s['setting'] for s in A.SET]
    tg = S if case['targets'].strip() == 'ALL' else [t.strip() for t in case['targets'].split(';') if t.strip()]
    ans, fl, st, va = pairs(case['answers']), pairs(case['flags']), sub(case['stamps']), sub(case['variants'])
    m, D = pl['m'], pl['D']; coin = case['coin'].strip() or (pl['roster'][0] if pl['roster'] else 'BTC')
    kw = dict(store=pl['store'], packs=os.path.join(os.path.dirname(pl['store']), 'packs'), forensics=pl['forensics'], workers=1, expected=pl['expected'])
    try:
        if pl['fire'] is None:
            out, man = A.day(D, **kw)
            pick = lambda name, who: next((r for r in out.get(name, []) if r[0] == who and r[1] == m), None)
            count = lambda name, who: sum(1 for r in out.get(name, []) if r[0] == who)
        else:
            got, man = A.at(pl['fire'], coin=coin, **kw)
            pick = lambda name, who: got.get(name)
            count = lambda name, who: 1
    except A.REFUSED:
        return cid, ['%s %s: the answer is %s, the producer REFUSED' % (cid, t, ans.get(t)) for t in tg if ans.get(t) != 'REFUSED']
    for t in tg:
        who = 'MARKET' if t in A.MKT_SETS else coin; a = ans.get(t, '')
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


BREAKS = {'reversal_strict': ('rule 4: a swing strictly beyond the threshold', 'if (self.dir > 0 and lo <= self.E * k) or (self.dir < 0 and hi >= self.E * k):', 'if (self.dir > 0 and lo < self.E * k) or (self.dir < 0 and hi > self.E * k):'),
          'extend_first': ('rule 4 (OPEN O3 B): the extreme extended with the minute before the reversal test', '        k = 1 - self.X * dial / 100 if self.dir > 0 else 1 + self.X * dial / 100\n',
                           '        if (self.dir > 0 and hi > self.E) or (self.dir < 0 and lo < self.E):\n            self.E, self.tE, self.after = (hi if self.dir > 0 else lo), t, [(t, hi, lo)]\n        k = 1 - self.X * dial / 100 if self.dir > 0 else 1 + self.X * dial / 100\n'),
          'dial_not_carried': ('rule 2: an empty dial not carried', '        if dial[i][0] is not None:\n            known = dial[i][0]', '        if True:\n            known = dial[i][0]'),
          'recover_last_run': ('rule 9: a leg that ends keeps its last run', 'self.done.append((100 * abs(self.E - self.S) / self.S, self.rec))', 'self.done.append((100 * abs(self.E - self.S) / self.S, max(self.rec or 0, self.run) or None))'),
          'eight_to_nine': ('rule 13: the last 9 swings', 'DIAL_W = 120; LAST_SWINGS = 8', 'DIAL_W = 120; LAST_SWINGS = 9')}


def apply_break(name):
    """one rule line of the producer replaced in its source and the module run again from that text (in the parent and every worker)"""
    if not name:
        return
    if name not in BREAKS:
        raise SystemExit('no such break %s' % name)
    src = open(A.__file__).read(); old, new = BREAKS[name][1], BREAKS[name][2]
    if src.count(old) != 1:
        raise SystemExit('the break %s does not find its rule line once' % name)
    exec(compile(src.replace(old, new), A.__file__, 'exec'), A.__dict__)


def t1(a):
    t0 = time.time()
    f = max(glob.glob(os.path.join(REG, 'EDGES_C10_V*.tsv')), key=lambda p: int(re.search(r'_V(\d+)\.tsv$', p).group(1)))
    cases = [c for c in PL.cases(f) if not a.cases or c['case'] in a.cases.split(',')]
    if a.reuse:
        got = {p['case']: p for p in json.load(open(os.path.join(a.root, '_plants.json')))}
        cases = [c for c in cases if c['case'] in got]; plants = [got[c['case']] for c in cases]
    else:
        os.makedirs(a.root, exist_ok=False)
        plants = [PL.plant(c, a.root, cache=os.path.join(a.root, '_cache')) for c in cases]
        with open(os.path.join(a.root, '_plants.json'), 'x') as fh:
            json.dump(plants, fh)
    t1_ = time.time(); apply_break(a.brk)
    with Pool(a.workers, initializer=apply_break, initargs=(a.brk,)) as p:
        res = p.map(one, list(zip(cases, plants)), chunksize=1)
    bad = [x for cid, F in res for x in F]; nc = len({cid for cid, F in res if F})
    for x in bad[:40]:
        print(x)
    if a.brk:
        print('BREAK %s (%s): %s (%d differences in %d cases of %d; %.1f s)' % (a.brk, BREAKS[a.brk], 'FAIL, caught' if bad else 'PASS, NOT CAUGHT', len(bad), nc, len(cases), time.time() - t0))
        return 0 if bad else 1
    print('T1 C10: %d cases planted (%.1f s) and run through prod_C13_v1 and prod_C10_v1 from %s: %s (%.1f s)' % (len(cases), t1_ - t0, os.path.basename(f), 'PASS' if not bad else 'FAIL (%d)' % len(bad), time.time() - t0))
    return 1 if bad else 0


def digest(out, man):
    h = hashlib.sha256(man.encode())
    for n in sorted(out):
        h.update(n.encode())
        for r in out[n]:
            h.update(repr(r).encode())
    return h.hexdigest()[:16]


def t4(out, man, D):
    """every row stamped; empty never 0; known_at never after as_of; the stamper's two refusals"""
    import prod_stamper_v2 as ST
    n = bad = 0
    for name, rows in out.items():
        for s, r in zip(A.stamp_rows(name, rows, man, D), rows):
            n += 1
            miss = [k for k in ST.STAMPS if k not in s] + [k for k in ('producer', 'source', 'as_of', 'known_at') if not s.get(k)]
            if miss or (r[2] is None) != (r[5] is not None) or r[3] > r[1] or (r[2] is None and s['value'] is not None):
                bad += 1
    ref = 0
    for kw in (dict(value=1, empty_reason='NO_FILE', known_at_us=0), dict(value=1, empty_reason=None, known_at_us=2)):
        try:
            ST.stamp('x', kw['value'], A.PRODUCER, [], 1, kw['known_at_us'], None, 60, False, kw['empty_reason'])
        except ValueError:
            ref += 1
    print('T4 C10 %s: %d rows stamped, %d faults; the stamper refused %d of 2 planted faults: %s' % (D, n, bad, ref, 'PASS' if not bad and ref == 2 else 'FAIL'))
    return bad == 0 and ref == 2


def c13_prev(job):
    """C13's trades rows (S01 to S04) of a coin at the 1,440 minute ends of D - 1, through C13's own Coin on D - 1 (no book read)"""
    coin, sym, D, packs = job
    d0 = C13.day_start_us(D); c = C13.Coin(coin, sym, C13.shift(D, -1), None, packs, None); rows = {s: [] for s in C13.TRADE_SETS}
    for k in range(1440, 0, -1):
        e = d0 - k * C13.MIN; r = c.trades_at(e)
        for sid in C13.TRADE_SETS:
            rows[sid].append(C13.trade_row(coin, e, r, sid))
    src = dict(c.rt.sources); src.update(c.rl.sources)
    return coin, rows, src


def oracle_job(job):
    import oracle_C10_v1 as O
    t0 = time.time(); c, R = O.coin_reading(job)
    return c, R, time.time() - t0


def norm(v):
    return None if v is None else (format(v.normalize(), 'f') if isinstance(v, Decimal) else str(v))


def t3(a):
    """T3 on a real day (a runner job): C10's day() on C13's rows timed, T5, T4, then the reading on every roster coin"""
    import oracle_C10_v1 as O
    D = a.t3; coins = C13.roster(D)[2]; t0 = time.time()
    c13, man = C13.day(D, workers=a.workers); tc = time.time() - t0; t1_ = time.time()
    with Pool(a.workers) as p:
        prev = p.map(c13_prev, [(c, s, D, os.path.join(a.packs, 'producer_D-1')) for c, s in coins], chunksize=1)
    pv, files = {}, {}
    for c, rows, src in prev:
        files.update(src)
        for k, r in rows.items():
            pv.setdefault(k, []).extend(r)
    man += ''.join('%s@%s\n' % (os.path.basename(p), h) for p, h in sorted(files.items()))
    inputs = {'C13': {C13.shift(D, -1): pv, D: c13}, 'manifest': man}; tp = time.time() - t1_
    t2_ = time.time(); out, man10 = A.day(D, workers=a.workers, inputs=inputs); td = time.time() - t2_
    print('DAY C10 %s: %d rows, %d names, %d coins, in %.1f s on C13 rows (C13 day() %.1f s; D-1 rows %.1f s)' % (D, sum(len(v) for v in out.values()), len(out), len(coins), td, tc, tp), flush=True)
    h1 = digest(out, man10); out2, m2 = A.day(D, workers=a.workers, inputs=inputs); h2 = digest(out2, m2); del out2
    print('T5 C10 %s: day() twice on the same inputs: %s and %s: %s' % (D, h1, h2, 'SAME, PASS' if h1 == h2 else 'DIFFERENT, FAIL'), flush=True)
    ok4 = t4(out, man10, D)
    with Pool(a.workers) as p:
        got = p.map(oracle_job, [(c, s, D, a.reading_packs) for c, s in coins], chunksize=1)
        print('the reading: %d coins, %.1f s the slowest' % (len(got), max(ts for c, R, ts in got)), flush=True)
        t3_ = time.time(); ov = O.day_values({c: R for c, R, ts in got}, D, p)
    print('the reading of C10: %.1f s' % (time.time() - t3_), flush=True); nd = 0
    for name in sorted(ov):
        if name.endswith('.coverage'):
            pr = {(r[0], r[1]): str(r[2]) for r in out[name]}; orc = {(r[0], r[1]): str(r[2]) for r in ov[name]}
        else:
            pr = {(r[0], r[1]): (norm(r[2]), r[3], bool(r[4]), r[5], r[6]) for r in out[name]}
            orc = {(r[0], r[1]): (r[2], r[3], bool(r[4]), r[5], r[6]) for r in ov[name]}
        diff = [(k, pr.get(k), orc.get(k)) for k in sorted(set(pr) | set(orc)) if pr.get(k) != orc.get(k)]; nd += len(diff)
        emp = {}
        for k, v in pr.items():
            if not name.endswith('.coverage') and v[3]:
                emp[v[3]] = emp.get(v[3], 0) + 1
        print('T3 C10 %s %s: %d values, %d equal, %d differ; empty %s' % (D, name, len(pr), len(pr) - len(diff), len(diff), emp or 'none'), flush=True)
        for d in diff[:3]:
            print('   DIFF', d)
    print('T3 C10 %s: %s (%d differences, %d coins and the market)' % (D, 'PASS' if nd == 0 else 'FAIL', nd, len(coins)))
    return 0 if (nd == 0 and h1 == h2 and ok4) else 1


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root'); ap.add_argument('--workers', type=int, default=4); ap.add_argument('--cases')
    ap.add_argument('--break', dest='brk'); ap.add_argument('--reuse', action='store_true'); ap.add_argument('--t3'); ap.add_argument('--packs')
    ap.add_argument('--reading-packs')
    a = ap.parse_args()
    sys.exit(t3(a) if a.t3 else t1(a))


if __name__ == '__main__':
    main()
