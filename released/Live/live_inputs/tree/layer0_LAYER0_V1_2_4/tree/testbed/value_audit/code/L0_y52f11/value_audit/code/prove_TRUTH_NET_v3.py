#!/usr/bin/env python3
"""prove_TRUTH_NET_v3.py (HCK2 for the JUDGE, 6 Oct 2026, board gH; PAPER F258). IMPORT ONLY (FOR ALL 21:41:50Z, THE IMPORT FIX
SPLIT) = prove_TRUTH_NET_v2.py (ad2571966ca50fd1) line for line with these changes only: TRUTH_PATH and TRUTH_NET are the editions in force, loaded through
code/edition_loader_v1.py (EL.load), never by file name (TRUTH_NET v3 holds edition 1's value lines and edition 2's fid form in one file:
the same day(), SET and stamp_rows() but the producer stamp); TRUTH_PATH's names its in-force edition does not carry (reader, roster)
are read from its edition-1 core TP.E1 (TPC); the TRUTH_PATH prover is prove_TRUTH_PATH_v5.py (edition 2 through the loader). digest()
unchanged (the drivers' T5). The docstring of prove_TRUTH_NET_v2.py follows.

prove_TRUTH_NET_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. Edition 2 = edition 1 (8401f9a7fcf8b5a8) whose T3 stopped at its
count of values (a number and a reason word sorted together, job 5065): the count now writes every value as text. Nothing else changed.
STEP 3 (test) of TRUTH_NET, the form of prove_TRUTH_GRADE_v1.py:
  T1  every case of the newest registers/EDGES_TRUTH_NET_V<n>.tsv planted (plant_TR_v1.py, a new folder per case under --root), the fires
      made by TRUTH_PATH's fire_rows(), TRUTH_PATH run on the plant and its rows handed to TRUTH_NET (day(), or at() for read+<s>); every
      target: value, flags, stated stamps, stated variant (V-QUOTES = .quotes_off).
        python3 prove_TRUTH_NET_v1.py --root <new folder> [--workers 4] [--case E7]
  BREAKS  one rule changed in memory (the producer's source, one line changed), on the cases it touches: each must fail.  --breaks --root <T1>
  T3  20260917: every fire of the list (--list positions or engine), fade and ride, every setting and the quotes beside, against
      oracle_TRUTH_NET_v1.nets_rows() on oracle_TRUTH_PATH_v2.reading_rows() of the readers' rows (written apart from both producers).
  T4  every value through stamp_rows.  T5 (--t5) day() twice, the same hash.   --t3 --list positions --workers 8 [--t5]"""
import argparse, glob, hashlib, os, re, sys, time, types
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_TR_v1 as PL
import edition_loader_v1 as EL
TP = EL.load('TRUTH_PATH')                                                    # the in-force edition (registers/PRODUCER_EDITIONS.tsv)
TPC = getattr(TP, 'E1', TP)                                                   # its edition-1 core, inside its own chain
G = EL.load('TRUTH_NET')                                                   # the in-force edition of TRUTH_NET
import prove_TRUTH_PATH_v5 as PV
REG = os.path.join(HERE, '..', 'registers')
VAR = {'V-QUOTES': '.quotes_off'}


def code(line):
    return re.sub(r'[^A-Z]+', '_', line.upper()).strip('_')


def shown(row):
    if row[2] is None:
        return 'EMPTY:%s' % row[5]
    v = row[2]
    if isinstance(v, Decimal):
        return PV.dec(v)
    return v


def run_case(job, M=None):
    case, pl = job; M = M or G; cid = case['case']; F = []
    S = [s['setting'] for s in M.SET]
    tg = S if case['targets'].strip() == 'ALL' else [t.strip() for t in case['targets'].split(';') if t.strip()]
    ans, fl, st, va = PV.pairs(case['answers']), PV.pairs(case['flags']), PV.sub(case['stamps']), PV.sub(case['variants'])
    at = (case['at'] or 'm').strip(); fire = pl['fires'][case['coin'].strip() or pl['first']]
    kw = dict(store=pl['store'], forensics=pl['forensics'], packs=pl['packs'], expected=pl['expected'])
    try:
        fires = TP.fire_rows(pl['list'], pl['D'], forensics=pl['forensics'], packs=os.path.join(pl['packs'], 'fire_list_v1'), expected=pl['expected'])
        if at.startswith('read+'):
            F0 = next(r for r in fires['rows'] if r['fid'] == fire['fid'])
            got, man = M.at(F0['e'] + int((Decimal(at[5:]) * 1_000_000).to_integral_value()), F0, fires, **kw)
            pick = lambda name: got.get(name)
        else:
            out, man = M.day(pl['D'], fires, **kw)
            pick = lambda name: next((r for r in out.get(name, []) if r[0] == fire['fid']), None)
    except PV.REFUSE:
        return cid, ['%s %s: the answer is %s, the producer REFUSED' % (cid, t, ans.get(t)) for t in tg if ans.get(t) != 'REFUSED']
    for t in tg:
        a = ans.get(t, ''); row = pick(t); g = shown(row) if row else 'NO ROW'
        if g != a:
            F.append('%s %s: the answer is %s, the producer gives %s' % (cid, t, a, g))
        if row:
            want = sorted(x for x in fl.get(t, '').split(',') if x); have = sorted(x for x in row[6].split(',') if x)
            if want != have:
                F.append('%s %s: the flags are %s, the producer gives %s' % (cid, t, want, have))
            for (sid, k), v in st.items():
                if sid == t:
                    h = ('%g' % ((row[3] - fire['e_us']) / 1e6)) if k == 'known_at' else str(bool(row[4])).lower()
                    if h != v.lower() and not (k == 'known_at' and float(h) == float(v)):
                        F.append('%s %s: %s is %s, the producer gives %s' % (cid, t, k, v, h))
        for (sid, k), v in va.items():
            if sid == t:
                vr = pick(t + VAR[k])
                if vr is None or shown(vr) != v:
                    F.append('%s %s: the variant %s is %s, the producer gives %s' % (cid, t, k, v, shown(vr) if vr else 'NO ROW'))
    return cid, F


def newest_edges():
    return max(glob.glob(os.path.join(REG, 'EDGES_TRUTH_NET_V*.tsv')), key=lambda p: int(re.search(r'_V(\d+)\.tsv$', p).group(1)))


def t1(a):
    t0 = time.time(); f = newest_edges()
    cases = [c for c in PL.cases(f) if not a.case or c['case'] == a.case]
    os.makedirs(a.root, exist_ok=False)
    plants = [PL.plant(c, a.root, cache=os.path.join(a.root, '_cache')) for c in cases]; t1_ = time.time()
    if a.workers > 1:
        from multiprocessing import Pool
        with Pool(a.workers) as p:
            res = p.map(run_case, list(zip(cases, plants)), chunksize=1)
    else:
        res = [run_case(j) for j in zip(cases, plants)]
    bad = [x for cid, F in res for x in F]
    for x in bad:
        print(x)
    print('T1 TRUTH_NET: %d cases planted (%.1f s) and run through prod_TRUTH_NET_v1 from %s: %s (%.1f s)' % (
        len(cases), t1_ - t0, os.path.basename(f), 'PASS' if not bad else 'FAIL (%d)' % len(bad), time.time() - t0))
    return not bad


BREAKS = [   # (name, the rule, [(the line as written, the broken line)], the cases it touches)
    ('NB1', 'r4 the take counts only when no stop comes', [('    if take is not None and (stop is None or take < stop):', '    if take is not None and stop is None:')], ['E1', 'N8']),
    ('NB2', 'r3 a stop needs a value below -Y', [('if P.v(q) <= -Y), None)', 'if P.v(q) < -Y), None)')], ['E5']),
    ('NB3', 'r5 a stop costs the first value past it (OPEN-N1 B)', [('        return -Y ', '        return P.v(next(q for t, q in zip(P.lo_t, P.lo_q) if P.v(q) <= -Y)) ')], ['E13']),
]


def broken(changes):
    src = open(G.__file__).read()
    for old, new in changes:
        if src.count(old) != 1:
            raise SystemExit('BREAK: %r is written %d times' % (old, src.count(old)))
        src = src.replace(old, new)
    M = types.ModuleType('prod_TRUTH_NET_break'); M.__file__ = G.__file__
    exec(compile(src, G.__file__, 'exec'), M.__dict__)
    return M


def breaks(a):
    cs = {c['case']: c for c in PL.cases(newest_edges())}; ok = True
    for name, rule, changes, touched in BREAKS:
        M = broken(changes); n = sum(len(run_case((cs[cid], PV.replant(a.root, cs[cid])), M)[1]) for cid in touched)
        print('BREAK %s (%s): %d failures on %s: %s' % (name, rule, n, ','.join(touched), 'CAUGHT' if n else 'NOT CAUGHT')); ok &= n > 0
    return ok


def t3_coin(job):
    """the recompute of one coin's fires, both streams, against TRUTH_NET's rows: ([differences], values compared)"""
    import numpy as np
    import oracle_TRUTH_PATH_v2 as OP
    import oracle_TRUTH_NET_v1 as ON
    coin, sym, off, fs, prod = job; diffs = []; n = 0
    allD = sorted({D for F in fs for D in PV.days_read(F['e'], 240)})
    for kind, mod, suffix in TP.STREAMS:
        arrs = {}
        for D in allD:
            rd = TPC.reader(mod, coin, sym, D, None, PV.PACKS[kind], None); pk = rd.pack(D)
            arrs[D] = (pk['t'], pk['arr'], (pk['bid_px'] + pk['ask_px']).astype(np.int64), ~pk['bad'], pk['meta']['status'] != 'NO_FILE',
                       int(pk['meta']['pp']) if len(pk['t']) else None)
            rd.forget(D)
        cat = {}
        for F in fs:
            for W in (60, 240):
                ds = tuple(PV.days_read(F['e'], W)); pps = {arrs[D][5] for D in ds if arrs[D][5] is not None}; pmax = max(pps) if pps else 0
                if ds not in cat:
                    t = np.concatenate([arrs[D][0] for D in ds]); a = np.concatenate([arrs[D][1] for D in ds])
                    q = np.concatenate([arrs[D][2] * 10 ** (pmax - (arrs[D][5] if arrs[D][5] is not None else pmax)) for D in ds])
                    g = np.concatenate([arrs[D][3] for D in ds]).astype(bool)
                    cat[ds] = (t, a, q, g, bool(len(t) < 2 or np.all(t[1:] >= t[:-1])), np.flatnonzero(t < 0))
                t, a, q, g, mono, neg = cat[ds]
                if mono:
                    i = int(np.searchsorted(t, F['e'] - 3_600_000_000, side='left')); j = int(np.searchsorted(t, F['e'] + (W + 1) * 60_000_000, side='right'))
                    ix = np.r_[neg, np.arange(i, j)] if len(neg) else np.arange(i, j); t, a, q, g = t[ix], a[ix], q[ix], g[ix]
                for ent, sign in (('fade', F['side']), ('ride', -F['side'])):
                    R = OP.reading_rows(t, a, q, g, {D: arrs[D][4] for D in ds}, F['e'], W, sign, coin, off)
                    ss = [s for s in G.SET if s['entry'] == ent and s['window_min'] == str(W)]
                    X = ON.nets_rows(R, [(s['take'], s['stop']) for s in ss]); fl = ','.join(sorted(R['flags']))
                    for s in ss:
                        row = prod[F['fid']][s['setting'] + suffix]; n += 1
                        want = ('EMPTY:' + R['reason']) if X is None else X[s['take'], s['stop']]
                        got = shown(row)
                        if want != got:
                            diffs.append('%s %s%s: the recompute %s, the producer %s' % (F['fid'], s['setting'], suffix, want, got))
                        wf = '' if want.startswith('EMPTY:') else fl
                        if wf != row[6]:
                            diffs.append('%s %s%s: flags %r against %r' % (F['fid'], s['setting'], suffix, wf, row[6]))
    return diffs, n


def digest(out):
    h = hashlib.sha256()
    for n in sorted(out):
        for r in out[n]:
            h.update(('%s|%s|%s|%r|%s|%s|%s|%s|' % (n, r[0], r[1], r[2], r[3], r[4], r[5], r[6])).encode())
    return h.hexdigest()[:16]


def t3(a):
    D = a.day; fires = TP.fire_rows(a.list, D); t0 = time.time()
    pout, pman = TP.day(D, fires, packs=PV.PACKS, workers=a.workers); t1_ = time.time()
    out, man = G.day(D, fires, inputs={'TRUTH_PATH': {D: (pout, pman)}}); t2 = time.time()
    print('DAY TRUTH_NET %s %s: %d fires, %d rows, %d names in %.1f s (on TRUTH_PATH rows made in %.1f s, %d workers)' % (
        D, a.list, len(fires['rows']), sum(len(v) for v in out.values()), len(out), t2 - t1_, t1_ - t0, a.workers))
    ro = TPC.roster(D); sy = ro[2] if ro else {}; by = {}
    for i, F in enumerate(fires['rows']):
        by.setdefault(F['coin'], []).append((i, F))
    jobs = [(c, sy.get(c, c + 'USDT'), c not in sy, [F for i, F in xs], {F['fid']: {n: out[n][i] for n in out} for i, F in xs}) for c, xs in sorted(by.items())]
    from multiprocessing import Pool
    with Pool(a.workers) as p:
        res = p.map(t3_coin, jobs, chunksize=1)
    diffs = [x for d, n in res for x in d]; n = sum(n for d, n in res)
    for x in diffs[:400]:
        print(x)
    counts = {}
    for nme in ('S01', 'S02', 'S41', 'S42'):
        for r in out[nme]:
            k = (nme, str(r[2]) if r[2] is not None else 'EMPTY:' + r[5]); counts[k] = counts.get(k, 0) + 1
    print('COUNTS', sorted(counts.items()))
    print('T3 TRUTH_NET %s %s: %d values compared, %d differences (%.1f s)' % (D, a.list, n, len(diffs), time.time() - t2))
    entries = {F['fid']: F['e'] for F in fires['rows']}; bad4 = nv = ne = 0
    for nme, rows in out.items():
        for s in G.stamp_rows(nme, rows, man, D, entries):
            miss = [k for k in ('producer', 'source', 'as_of', 'known_at', 'age_at_entry', 'max_staleness', 'stale') if s.get(k) is None]
            if miss or (s['value'] is None) != (s['empty_reason'] is not None):
                bad4 += 1
            nv += s['value'] is not None; ne += s['value'] is None
    print('T4 TRUTH_NET %s %s: %d values and %d empties stamped, %d faults: %s' % (D, a.list, nv, ne, bad4, 'PASS' if not bad4 else 'FAIL'))
    if a.t5:
        h1 = digest(out); t5a = time.time(); out2, man2 = G.day(D, fires, inputs={'TRUTH_PATH': {D: (pout, pman)}}); h2 = digest(out2)
        print('T5 TRUTH_NET %s %s: %s and %s, manifests %s: %s (the second day() %.1f s)' % (D, a.list, h1, h2, 'equal' if man == man2 else 'DIFFER', 'PASS' if h1 == h2 and man == man2 else 'FAIL', time.time() - t5a))
    return not diffs and not bad4


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root'); ap.add_argument('--workers', type=int, default=4); ap.add_argument('--case')
    ap.add_argument('--breaks', action='store_true'); ap.add_argument('--t3', action='store_true'); ap.add_argument('--t5', action='store_true')
    ap.add_argument('--list', default='positions'); ap.add_argument('--day', default='20260917')
    a = ap.parse_args()
    if a.t3:
        sys.exit(0 if t3(a) else 1)
    if a.breaks:
        sys.exit(0 if breaks(a) else 1)
    sys.exit(0 if t1(a) else 1)


if __name__ == '__main__':
    main()
