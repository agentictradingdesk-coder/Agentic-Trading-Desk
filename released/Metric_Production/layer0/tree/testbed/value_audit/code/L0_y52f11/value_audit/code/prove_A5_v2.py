#!/usr/bin/env python3
"""prove_A5_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prove_A5_v1.py 5293ad325cb82541) with ONLY its import of A1
(in real(), T3) through code/edition_loader_v1.py 175ef84d1e97c41a (FOR ALL 21:41:50Z, FOR A1E 21:42:06Z, board gE): A1 = EL.load('A1'), never prod_A1_v1 by name. Every test, break and
print unchanged. EDITION 1 FOLLOWS.
prove_A5_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test) of A5 liq_vs_flow, after prove_A1_v2.py (its T1, with the producer
import, the variants and the readers changed):
  T1      every case of the newest registers/EDGES_A5_V<n>.tsv planted as real files (the newest plant_A5_v<n>.py, a new folder per case
          under --root, outside every connected folder; planted one after the other, a cache of the run's own) and run through the newest
          prod_A5_v<n>.py: a case read at m through day() (the row of minute m), a case read at a fire through at(); a changed file must stop
          it (REFUSED). Every target's value, flags, stated stamps (known_at in seconds from m, stale) and stated variants must equal the
          hand answers (which edges_check_v10.py has matched with oracle_A5_v1.py).
  --break B   the same T1 with one rule of the producer changed in memory (its source text, one marked line): every break must fail cases.
  --real D    T3, T4, T5 and the time of day() on a real day: prove_A5_v1.py --real 20260917 --workers 4 --out <file in $HOME/work_A5c>
Writes nothing in the registers; prints one line per difference and the count.
  python3 prove_A5_v1.py --root $HOME/judge_scratch/plants_A5_<run> [--workers 3] [--case E7] [--break received]"""
import argparse, glob, hashlib, importlib.util, os, re, sys, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); CODE = os.path.join(os.path.expanduser('~'), 'mnt', 'dev', 'TradingPlatform_repo', 'volat-agent', 'forensics', 'testbed', 'value_audit', 'code')
CODE = HERE if os.path.exists(os.path.join(HERE, 'prod_A1_v1.py')) else CODE
sys.path.insert(0, CODE)
import prod_reader_liquidations_v6 as RD
import prod_reader_trades_v1 as TR
REG = os.path.join(CODE, '..', 'registers')
VAR = {'V-FIRE': '.fire_second_off', 'V-COV': '.coverage'}
BREAKS = {                                                   # name: (the marked line's text, its broken text)
    'received': ("rec = f['arr'][i0:i1] <= P", "rec = f['arr'][i0:i1] >= -1"),
    'rounding': ("q = (2 * num + den) // (2 * den)", "q = num // den"),
    'units': ("o[0] += Fraction(int(un[cnt].sum()), f['scale'])", "o[0] += Fraction(int(un[cnt].sum()), self.load(self.D)['scale'])"),
    'repeat': ("cnt = sel & ~dup", "cnt = sel"),
    'median': ("med = q[n // 2] if n % 2 else (q[n // 2 - 1] + q[n // 2]) / 2", "med = q[n // 2]"),
    'O2': ("for rs in ('NO_FILE', 'BAD_INPUT'):\n        if any(tks[c][0] == rs for c in cnt):", "for rs in ():\n        if any(tks[c][0] == rs for c in cnt):"),
}


def newest(pat, base):
    fs = glob.glob(os.path.join(base, pat))
    return max(fs, key=lambda p: int(re.search(r'_[Vv](\d+)\.(py|tsv)$', p).group(1)))


def load(path, name, brk=None):
    src = open(path).read()
    if brk:
        old, new = BREAKS[brk]
        assert src.count(old) == 1, 'the break %s must change exactly one line (found %d)' % (brk, src.count(old))
        src = src.replace(old, new)
    mod = type(sys)(name); mod.__file__ = path; sys.modules[name] = mod
    exec(compile(src, path, 'exec'), mod.__dict__)
    return mod


A = PL = None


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
    return 'EMPTY:%s' % row[5] if row[2] is None else A.text(row[2])


def one(job):
    case, pl = job; cid = case['case']; F = []
    S = {s['setting']: s for s in A.SET}
    tg = list(S) if case['targets'].strip() == 'ALL' else [t.strip() for t in case['targets'].split(';') if t.strip()]
    ans, fl, st, va = pairs(case['answers']), pairs(case['flags']), sub(case['stamps']), sub(case['variants'])
    m, D = pl['m'], pl['D']; coin = case['coin'].strip() or (pl['roster'][0] if pl['roster'] else 'BTC')
    kw = dict(store=pl['store'], forensics=pl['forensics'], workers=1, expected=pl['expected'])
    try:
        if pl['fire'] is None:
            out, man = A.day(D, **kw)
            pick = lambda name, who: next((r for r in out.get(name, []) if r[0] == who and r[1] == m), None)
            count = lambda name, who: sum(1 for r in out.get(name, []) if r[0] == who)
        else:
            got, man = A.at(pl['fire'], coin=coin, **kw)
            pick = lambda name, who: got.get(name)
            count = lambda name, who: 1
    except (RD.ChecksumError, TR.ChecksumError):
        return cid, ['%s %s: the answer is %s, the producer REFUSED' % (cid, t, ans.get(t)) for t in tg if ans.get(t) != 'REFUSED']
    for t in tg:
        who = 'MARKET' if S[t]['scope'] == 'market' else coin; a = ans.get(t, '')
        if a == 'REFUSED':
            F.append('%s %s: the answer is REFUSED, the producer ran' % (cid, t)); continue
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
    f = a.edges or newest('EDGES_A5_V*.tsv', REG)
    cases = [c for c in PL.cases(f) if not a.case or c['case'] in a.case.split(',')]
    if a.brk:
        old = BREAKS[a.brk][0]
        cases = cases                                          # every case runs: a break must fail somewhere
    os.makedirs(a.root, exist_ok=False)
    plants = [PL.plant(c, a.root, cache=os.path.join(a.root, '_cache')) for c in cases]
    t1_ = time.time()
    with Pool(a.workers) as p:
        res = p.map(one, list(zip(cases, plants)), chunksize=1)
    bad = [x for cid, F in res for x in F]
    for x in bad:
        print(x)
    hit = sorted({x.split(' ')[0] for x in bad}, key=lambda c: (c[0], int(c[1:])))
    tag = ' with the break %s' % a.brk if a.brk else ''
    print('T1 A5%s: %d cases planted (%.1f s) and run through %s from %s: %s (%.1f s)' % (tag, len(cases), t1_ - t0, os.path.basename(A.__file__),
          os.path.basename(f), 'PASS' if not bad else 'FAIL (%d: %s)' % (len(bad), ' '.join(hit)), time.time() - t0))
    return 0 if not bad else 1


def main():
    global A, PL
    ap = argparse.ArgumentParser(); ap.add_argument('--root'); ap.add_argument('--workers', type=int, default=3); ap.add_argument('--case')
    ap.add_argument('--edges'); ap.add_argument('--prod'); ap.add_argument('--plant'); ap.add_argument('--break', dest='brk', choices=sorted(BREAKS))
    ap.add_argument('--real'); ap.add_argument('--out')
    a = ap.parse_args()
    prod = a.prod or newest('prod_A5_v*.py', CODE); plant = a.plant or newest('plant_A5_v*.py', CODE)
    A = load(prod, 'prod_A5', a.brk); PL = load(plant, 'plant_A5')
    print('prove_A5_v1.py@%s; %s@%s; %s@%s%s' % (hashlib.sha256(open(__file__, 'rb').read()).hexdigest()[:16], os.path.basename(prod),
          A1sha(prod), os.path.basename(plant), A1sha(plant), '; break %s: %r -> %r' % ((a.brk,) + BREAKS[a.brk]) if a.brk else ''))
    if a.real:
        return real(a)
    return t1(a)


def A1sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def digest(out):
    h = hashlib.sha256()
    for name in sorted(out):
        for r in out[name]:
            h.update(repr((name,) + tuple(r)).encode())
    return h.hexdigest()[:16]


def real(a):
    from fractions import Fraction as Fr
    import edition_loader_v1 as EL, prod_stamper_v2 as ST
    A1 = EL.load('A1')                                     # edition 2: A1 through the one loader
    D = a.real; t0 = time.time(); out, man = A.day(D, workers=a.workers); td = time.time() - t0
    print('DAY A5 %s: %d rows in %.1f s with %d workers (%s)' % (D, sum(len(v) for v in out.values()), td, a.workers,
          ', '.join('%s %d' % (k, len(v)) for k, v in sorted(out.items()))))
    t0 = time.time(); out2, man2 = A.day(D, workers=a.workers); h1, h2 = digest(out), digest(out2)
    print('T5 A5 %s: day() twice: %s and %s, manifests %s: %s (%.1f s)' % (D, h1, h2, 'equal' if man == man2 else 'DIFFER', 'SAME' if h1 == h2 and man == man2 else 'DIFFERENT', time.time() - t0))
    n = bad = 0
    for name, rows in out.items():
        for s, r in zip(A.stamp_rows(name, rows, man, D), rows):
            n += 1; bad += (not s['producer'] or not s['source'] or s['as_of'] is None or s['known_at'] is None or s['max_staleness'] != 60
                            or (r[2] is None) != (r[5] is not None) or s['known_at'] > s['as_of'] or (r[5] is not None and r[2] == 0))
    ref = 0
    for args in ((Decimal1(), 'NO_LIQ', 0), (Decimal1(), None, 10 ** 6)):
        try:
            ST.stamp('x', args[0], A.PRODUCER, [('s', 'h')], 0 if args[2] == 0 else 0, args[2], None, 60, False, args[1]); 
        except ValueError:
            ref += 1
    print('T4 A5 %s: %d values stamped with the 8 stamps: %d faults (empty with a value, empty as 0, known_at after as_of, a stamp missing); the stamper refused %d of 2 planted faults (a value beside a reason, known_at after as_of)' % (D, n, bad, ref))
    e = A.day_start(D) + 12 * 3600 * 1000000 + 30 * 1000000; t0 = time.time(); g, gm = A.at(e, coin='BTC', workers=1)
    st = A.stamp_rows('S01', [g['S01']], gm, D, entry_us=e)[0]
    print('T4 A5 at %s BTC: %d rows in %.1f s; S01 %s as_of %s age_at_entry %s; S01.fire_second_off %s; equal to day() at 12:00: %s' % (
        e, len(g), time.time() - t0, A.text(g['S01'][2]) if g['S01'][2] is not None else g['S01'][5], st['as_of'], st['age_at_entry'],
        A.text(g['S01.fire_second_off'][2]) if g['S01.fire_second_off'][2] is not None else g['S01.fire_second_off'][5],
        all(g[k] == next(r for r in out[k] if r[0] in ('BTC', 'MARKET') and r[1] == g[k][1] and (r[0] == g[k][0])) for k in ('S01', 'S03', 'S05', 'S07', 'S08'))))
    return t3(a, D, out, Fr, A1)


def Decimal1():
    from decimal import Decimal
    return Decimal(1)


def t3(a, D, out, Fr, A1):
    """T3: every value of day(D) against levels_A5_v2.py's compute() (series_v2: A1 through levels_liq_v8, the taker through the reader)"""
    import math
    import levels_A5_v2 as LV
    t0 = time.time(); ctx = {}; S = {s['setting']: s for s in A.SET}; LS = {s['setting']: s for s in LV.settings()}
    a1, _ = A1.day(D, workers=a.workers)
    d0 = A.day_start(D); ks = {d0 + k * A.MIN: k for k in range(1440)}
    I = {n: {} for n in ('S08', 'S09', 'S12', 'S13')}
    for n in I:
        for r in a1[n]:
            I[n][(r[0], ks[r[1]])] = r
    T = {'sell': LV.taker(ctx, D, 'sell', 60), 'buy': LV.taker(ctx, D, 'buy', 60)}
    tot = {}; ex = {}
    for sid in sorted(S):
        s = S[sid]; kind, V, RE, fl = LV.compute(D, LS[sid], ctx)
        mine = {(r[0], ks[r[1]]): r for r in out[sid]}
        side = s['side']; tk = T[{'long': 'sell', 'short': 'buy'}.get(side, 'sell')]
        a1n = {'long': 'S08', 'short': 'S09'}.get(side); a1m = {'long': 'S12', 'short': 'S13'}.get(side)
        for (who, k), r in sorted(mine.items()):
            vl, rl = (V[who][k], RE[who][k]) if kind == 'coin' else (V[k], RE[k])
            v5 = None if r[2] is None else A.text(r[2])
            if s['measure'] == 'forced share' and rl == '' and not (isinstance(vl, float) and math.isnan(vl)):
                vl = Fr(vl) / 100
            lv = None if rl != '' else A.text(A.sig6(Fr(vl)))
            if r[2] is None and rl != '' and r[5] == rl:
                cat = 'equal'
            elif r[2] is not None and lv is not None and lv == v5:
                cat = 'equal'
            elif r[5] == 'NO_LONG_LIQ' and rl == 'NO_LIQ':
                cat = 'O4: NO_LONG_LIQ where the levels code writes NO_LIQ'
            else:
                cat = explain(s, who, k, r, rl, vl, I, tk, a1n, a1m, A1, Fr, ctx, LV, D)
            tot[(sid, cat)] = tot.get((sid, cat), 0) + 1
            if cat != 'equal' and len(ex.setdefault((sid, cat), [])) < 2:
                ex[(sid, cat)].append('%s %s %02d:%02d A5 %s levels %s %s' % (sid, who, k // 60, k % 60, v5 or r[5], 'EMPTY:' + rl if rl else ('%.12g' % vl), explain.last))
    for (sid, cat), n in sorted(tot.items()):
        print('T3 A5 %s %s: %s %d' % (D, sid, cat, n))
    for x in ex.values():
        for y in x:
            print('   e.g. ' + y)
    un = sum(n for (sid, cat), n in tot.items() if cat.startswith('UNEXPLAINED'))
    print('T3 A5 %s: %d values compared, %d equal, %d explained, %d unexplained: %s (%.1f s)' % (D, sum(tot.values()), sum(n for (s_, c), n in tot.items() if c == 'equal'),
          sum(n for (s_, c), n in tot.items() if c not in ('equal',) and not c.startswith('UNEXPLAINED')), un, 'PASS' if un == 0 else 'FAIL', time.time() - t0))
    return 0 if un == 0 else 1


def explain(s, who, k, r, rl, vl, I, tk, a1n, a1m, A1, Fr, ctx, LV, D):
    """a difference: recompute A5's value from A1's own whole dollars (prod_A1_v1 rows) and the levels code's taker dollars"""
    me, sc, ag = s['measure'], s['scope'], s['aggregate']
    coins = sorted({c for (c, kk) in I['S08'] if kk == k})
    def val(x):
        return A.text(A.sig6(x))
    got, how = None, ''
    if me == 'forced share':
        def coin_q(c):
            a = I[a1n][(c, k)]
            if a[5] is not None or not tk[c][k] > 0:
                return None, a
            return Fr(a[2]) / Fr(tk[c][k]), a
        if sc == 'coin':
            q, a = coin_q(who); raw = LV.a1(ctx, D, s['side'], 60)[0][who][k]
            got = 'EMPTY:' + (a[5] or 'NO_TAKER') if q is None else val(q)
            how = 'A1 %s / taker %.10g (levels: %.10g / the same)' % (a[2], tk[who][k], raw)
        elif ag == 'sums':
            m = I[a1m][('MARKET', k)]; vis = [c for c in coins if I[a1n][(c, k)][5] is None]; den = sum(Fr(tk[c][k]) for c in vis)
            got = val(Fr(m[2]) / den) if m[5] is None and den > 0 else 'EMPTY'
            how = 'A1 market %s / taker of %d coins %.10g (levels market %.10g)' % (m[2], len(vis), float(den), LV.a1_market(ctx, D, s['side'], 60)[0][k])
        else:
            qs = sorted(q for q, a in (coin_q(c) for c in coins) if q is not None); n = len(qs)
            got = val(qs[n // 2] if n % 2 else (qs[n // 2 - 1] + qs[n // 2]) / 2) if n else 'EMPTY'
            how = 'median of %d shares from A1 whole dollars' % n
    else:
        L, S_ = (I['S08'][(who, k)], I['S09'][(who, k)]) if sc == 'coin' else (I['S12'][('MARKET', k)], I['S13'][('MARKET', k)])
        if L[5] is None:
            lv, sv = L[2], S_[2]
            if me == 'short over long':
                got = val(Fr(sv, lv)) if lv else 'EMPTY:NO_LONG_LIQ'
            else:
                got = val(Fr(sv, lv + sv)) if lv + sv else 'EMPTY:NO_LIQ'
            how = 'A1 long %s short %s' % (lv, sv)
    explain.last = how
    mine = A.text(r[2]) if r[2] is not None else 'EMPTY:' + r[5]
    if got is not None and (got == mine or (got.startswith('EMPTY') and r[2] is None)):
        return 'A1 whole dollars: the levels code divides the unrounded dollars; from A1 values it gives A5 value'
    return 'UNEXPLAINED'


explain.last = ''

if __name__ == '__main__':
    sys.exit(main())
