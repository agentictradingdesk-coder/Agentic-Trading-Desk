#!/usr/bin/env python3
"""prove_TRUTH_PATH_v5.py (HCK2 for the JUDGE, 6 Oct 2026, board gH; PAPER F258). EDITION 5, IMPORT ONLY (FOR ALL 21:41:50Z, THE
IMPORT FIX SPLIT) = prove_TRUTH_PATH_v2.py (31132d24770a1ba4) line for line with ONE change: TRUTH_PATH is the edition in force, loaded
through code/edition_loader_v1.py (EL.load('TRUTH_PATH')), never prod_TRUTH_PATH_v1.py by name; the names the in-force edition does not
carry itself (day_of, reader, roster, shift) are read from its edition-1 core T.E1 (TC), inside TRUTH_PATH's own chain. (Editions 3 and 4
are TP3's provers of TRUTH_PATH v3 and v4; this edition continues edition 2, the prover the TRUTH_GRADE, TRUTH_NET and TRUTH_TRAIL drivers
read: PACKS, digest, days_read, dec, pairs, replant, sub, REFUSE.) Edition 2's docstring follows.

prove_TRUTH_PATH_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. Edition 2 = edition 1 (8eb9f4419d3ebe1c) whose T3 left 36 values of SOL
not compared (17 and 18 Sep are packed at two price scales, 2 and 3 decimals): the recompute now reads the days as one at the larger
scale (the mid sums times 10^(the difference): the ratios, so every value, unchanged). Nothing else changed.
STEP 3 (test) of TRUTH_PATH, the form of prove_A1_v2.py:
  T1  every case of the newest registers/EDGES_TRUTH_PATH_V<n>.tsv planted as real files (plant_TR_v1.py, a new folder per case under
      --root, planted one after the other, the cache under --root/_cache), the fires made by fire_rows() through the fire list reader, run
      through day() (a path read out as the case's at column says) or at() (read+<s>); a changed file must stop it (REFUSED). Every target
      setting: the value, the flags, the stated stamps (known_at in seconds after e, stale) and the stated variant (V-QUOTES = .quotes_off).
        python3 prove_TRUTH_PATH_v1.py --root <new folder> [--workers 4] [--case E7]
  BREAKS  one rule of the producer changed in memory (its source with one line changed, every line of the rule), run on the cases it
      touches over the planted folders of a T1 run: each must fail.   --breaks --root <the T1 folder>
  T3  20260917 (or --day): every fire of the list (--list positions or engine), fade and ride: S01, the value at every minute of S02 to
      S05, their highest and lowest and when, S06, the quotes beside, against oracle_TRUTH_PATH_v1.reading_rows() on the readers' rows
      (written apart from the producer); every difference printed with its fire.   --t3 --list positions --workers 8
  T4  every value of the day through stamp_rows (the 8 stamps; empty never 0; known_at never after as_of).   with --t3
  T5  day() run twice: the same hash.   with --t3 --t5
Writes nothing in the registers; prints one line per difference and the counts."""
import argparse, glob, hashlib, os, re, sys, time, types
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_TR_v1 as PL
import edition_loader_v1 as EL
T = EL.load('TRUTH_PATH')                                                    # the in-force edition (registers/PRODUCER_EDITIONS.tsv)
TC = getattr(T, 'E1', T)                                                   # its edition-1 core, inside its own chain
import prod_reader_fire_list_v1 as FL
import prod_reader_book_ticker_v2 as BT
import prod_reader_quotes_v2 as QU
import paths_v1 as PT
REG = os.path.join(HERE, '..', 'registers')
VAR = {'V-QUOTES': '.quotes_off'}
REFUSE = (FL.ChecksumError, BT.ChecksumError, QU.ChecksumError)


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


def dec(d):
    t = format(d.normalize(), 'f')
    return '0' if t in ('-0', '0') else t


def shown(row, at):
    if row[2] is None:
        return 'EMPTY:%s' % row[5]
    v = row[2]
    if isinstance(v, Decimal):
        return dec(v)
    if isinstance(v, int):
        return str(v)
    return v.readout('m' if at.startswith('read+') or at == 'm' else at)


def run_case(job, M=None):
    """one case through the producer (M: a broken copy of it, for the breaks): (case id, [differences])"""
    case, pl = job; M = M or T; cid = case['case']; F = []
    S = [s['setting'] for s in M.SET]
    tg = S if case['targets'].strip() == 'ALL' else [t.strip() for t in case['targets'].split(';') if t.strip()]
    ans, fl, st, va = pairs(case['answers']), pairs(case['flags']), sub(case['stamps']), sub(case['variants'])
    at = (case['at'] or 'm').strip(); fid_id = case['coin'].strip() or pl['first']; fire = pl['fires'][fid_id]
    kw = dict(store=pl['store'], forensics=pl['forensics'], packs=pl['packs'], expected=pl['expected'])
    try:
        fires = M.fire_rows(pl['list'], pl['D'], forensics=pl['forensics'], packs=os.path.join(pl['packs'], 'fire_list_v1'), expected=pl['expected'])
        if at.startswith('read+'):
            F0 = next(r for r in fires['rows'] if r['fid'] == fire['fid'])
            got, man = M.at(F0['e'] + int((Decimal(at[5:]) * 1_000_000).to_integral_value()), F0, fires, **kw)
            pick = lambda name: got.get(name); count = lambda name: 1
        else:
            out, man = M.day(pl['D'], fires, **kw)
            pick = lambda name: next((r for r in out.get(name, []) if r[0] == fire['fid']), None)
            count = lambda name: len(out.get(name, []))
    except REFUSE:
        return cid, ['%s %s: the answer is %s, the producer REFUSED' % (cid, t, ans.get(t)) for t in tg if ans.get(t) != 'REFUSED']
    for t in tg:
        a = ans.get(t, '')
        if a.startswith('rows='):
            if str(count(t)) != a[5:]:
                F.append('%s %s: %s, the producer wrote %d rows' % (cid, t, a, count(t)))
            continue
        row = pick(t); g = shown(row, at) if row else 'NO ROW'
        if g != a:
            F.append('%s %s: the answer is %s, the producer gives %s' % (cid, t, a, g))
        if row:
            want = sorted(x for x in fl.get(t, '').split(',') if x); have = sorted(x for x in row[6].split(',') if x)
            if want != have:
                F.append('%s %s: the flags are %s, the producer gives %s' % (cid, t, want, have))
            for (sid, k), v in st.items():
                if sid != t:
                    continue
                h = ('%g' % ((row[3] - fire['e_us']) / 1e6)) if k == 'known_at' else str(bool(row[4])).lower()
                if h != v.lower() and not (k == 'known_at' and float(h) == float(v)):
                    F.append('%s %s: %s is %s, the producer gives %s' % (cid, t, k, v, h))
        for (sid, k), v in va.items():
            if sid == t:
                vr = pick(t + VAR[k])
                if vr is None or shown(vr, at) != v:
                    F.append('%s %s: the variant %s is %s, the producer gives %s' % (cid, t, k, v, shown(vr, at) if vr else 'NO ROW'))
    return cid, F


def newest_edges():
    return max(glob.glob(os.path.join(REG, 'EDGES_TRUTH_PATH_V*.tsv')), key=lambda p: int(re.search(r'_V(\d+)\.tsv$', p).group(1)))


def t1(a):
    t0 = time.time(); f = newest_edges()
    cases = [c for c in PL.cases(f) if not a.case or c['case'] == a.case]
    os.makedirs(a.root, exist_ok=False)
    plants = [PL.plant(c, a.root, cache=os.path.join(a.root, '_cache')) for c in cases]
    t1_ = time.time()
    if a.workers > 1:
        from multiprocessing import Pool
        with Pool(a.workers) as p:
            res = p.map(run_case, list(zip(cases, plants)), chunksize=1)
    else:
        res = [run_case(j) for j in zip(cases, plants)]
    bad = [x for cid, F in res for x in F]
    for x in bad:
        print(x)
    print('T1 TRUTH_PATH: %d cases planted (%.1f s) and run through prod_TRUTH_PATH_v1 from %s: %s (%.1f s)' % (
        len(cases), t1_ - t0, os.path.basename(f), 'PASS' if not bad else 'FAIL (%d)' % len(bad), time.time() - t0))
    return not bad


BREAKS = [   # (name, the rule, [(the line as written, the broken line)], the cases it touches)
    ('B1', 'r5 received by: a row stands from its stamp alone', [('self.kg = np.maximum(tg, ag)', 'self.kg = tg.copy()')],
     ['E5', 'E7', 'E8', 'E26', 'E27', 'E28', 'E29']),
    ('B2', 'r11 the rounding: 4 decimals for 6', [("q, r = divmod(abs(x.numerator) * 1_000_000, x.denominator)", "q, r = divmod(abs(x.numerator) * 10_000, x.denominator); q *= 100; r *= 100")],
     ['E25']),
    ('B3', 'r7 and r9 the silence: at 30 s, not over it', [('if e - kj > GAP:', 'if e - kj >= GAP:'), ('int(np.max(np.diff(seg))) > GAP) or end - int(seg[-1]) > GAP:', 'int(np.max(np.diff(seg))) >= GAP) or end - int(seg[-1]) >= GAP:')],
     ['E8', 'E12']),
]


def broken(changes):
    """the producer with the lines changed, as a module in memory (never written)"""
    src = open(T.__file__).read()
    for old, new in changes:
        if src.count(old) != 1:
            raise SystemExit('BREAK: %r is written %d times' % (old, src.count(old)))
        src = src.replace(old, new)
    M = types.ModuleType('prod_TRUTH_PATH_break'); M.__file__ = T.__file__
    exec(compile(src, T.__file__, 'exec'), M.__dict__)
    return M


def breaks(a):
    f = newest_edges(); cs = {c['case']: c for c in PL.cases(f)}; ok = True
    for name, rule, changes, touched in BREAKS:
        M = broken(changes); n = 0
        for cid in touched:
            pl = replant(a.root, cs[cid])
            n += len(run_case((cs[cid], pl), M)[1])
        print('BREAK %s (%s): %d failures on %s: %s' % (name, rule, n, ','.join(touched), 'CAUGHT' if n else 'NOT CAUGHT'))
        ok &= n > 0
    return ok


def replant(root, case):
    """the plant of a case already planted under root (T1): its dict again, read from the same files (plant() refuses an old folder)"""
    tmp = os.path.join(root, '_replant'); os.makedirs(tmp, exist_ok=True)
    k = 0
    while os.path.exists(os.path.join(tmp, '%s_%d' % (case['case'], k))):
        k += 1
    pl = PL.plant(dict(case, case='%s_%d' % (case['case'], k)), tmp, cache=os.path.join(root, '_cache'))
    return pl


# ---------------- T3, T4, T5 on a real day (the runner) ----------------
SSD = '${DATA_DRIVE}/judge_scratch/work_TR/packs' if os.path.isdir('${DATA_DRIVE}') else os.path.expanduser('~/mnt/WDBLACK/judge_scratch/work_TR/packs')
PACKS = {'BT': [os.path.join(PT.PACKS, BT.PACK_DIR), os.path.join(SSD, BT.PACK_DIR)], 'QU': [os.path.join(PT.PACKS, QU.PACK_DIR), os.path.join(SSD, QU.PACK_DIR)]}


def days_read(e, W):
    """card rule 4, for the recompute: the fire's day, D-1 within 30 s after 00:00, D+1 when e + W is at or after 24:00"""
    D = TC.day_of(e); a = BT.d0_us(D); out = [D]
    if e - a <= 30_000_000:
        out.insert(0, TC.shift(D, -1))
    if W and e + W * 60_000_000 >= a + 86_400_000_000:
        out.append(TC.shift(D, 1))
    return out


def t3_coin(job):
    """the recompute of one coin's fires, both streams, against the producer's rows: ([differences], values compared)"""
    import numpy as np
    import oracle_TRUTH_PATH_v1 as O
    coin, sym, off, fs, prod = job; diffs = []; n = 0
    allD = sorted({D for F in fs for D in days_read(F['e'], 240)})
    for kind, mod, suffix in T.STREAMS:
        arrs = {}
        for D in allD:
            rd = TC.reader(mod, coin, sym, D, None, PACKS[kind], None); pk = rd.pack(D)
            arrs[D] = (pk['t'], pk['arr'], (pk['bid_px'] + pk['ask_px']).astype(np.int64), ~pk['bad'], pk['meta']['status'] != 'NO_FILE',
                       int(pk['meta']['pp']) if len(pk['t']) else None)
            rd.forget(D)
        cat = {}
        for F in fs:
            for sid, W, sign in (('S01', 0, F['side']), ('S02', 60, F['side']), ('S03', 240, F['side']), ('S04', 60, -F['side']), ('S05', 240, -F['side'])):
                ds = tuple(days_read(F['e'], W)); pps = {arrs[D][5] for D in ds if arrs[D][5] is not None}
                row = prod[F['fid']][sid + suffix]; n += 1
                pmax = max(pps) if pps else 0                                # edition 2: the days read as one at one price scale
                if ds not in cat:
                    t = np.concatenate([arrs[D][0] for D in ds]); a = np.concatenate([arrs[D][1] for D in ds])
                    q = np.concatenate([arrs[D][2] * 10 ** (pmax - (arrs[D][5] if arrs[D][5] is not None else pmax)) for D in ds]); g = np.concatenate([arrs[D][3] for D in ds]).astype(bool)
                    cat[ds] = (t, a, q, g, bool(len(t) < 2 or np.all(t[1:] >= t[:-1])), np.flatnonzero(t < 0))
                t, a, q, g, mono, neg = cat[ds]
                if mono:                                                     # a slice of the rows (the test's speed, not a rule)
                    i = int(np.searchsorted(t, F['e'] - 3_600_000_000, side='left')); j = int(np.searchsorted(t, F['e'] + (W + 1) * 60_000_000, side='right'))
                    ix = np.r_[neg, np.arange(i, j)] if len(neg) else np.arange(i, j)
                    t, a, q, g = t[ix], a[ix], q[ix], g[ix]
                R = O.reading_rows(t, a, q, g, {D: arrs[D][4] for D in ds}, F['e'], W, sign, coin, off)
                want = ('EMPTY:' + R['reason']) if R['reason'] else None
                got = ('EMPTY:' + row[5]) if row[2] is None else None
                if want or got:
                    if want != got:
                        diffs.append('%s %s%s: the recompute %s, the producer %s' % (F['fid'], sid, suffix, want, got or 'a value'))
                    continue
                fl = ','.join(sorted(R['flags']))
                if fl != row[6]:
                    diffs.append('%s %s%s: flags %r against %r' % (F['fid'], sid, suffix, fl, row[6]))
                if sid == 'S01':
                    v = Decimal(R['q0']) / Decimal(2 * 10 ** pmax)
                    if v != row[2]:
                        diffs.append('%s S01%s: %s against %s' % (F['fid'], suffix, v, row[2]))
                    continue
                X = O.readouts_rows(R, W); P = row[2]
                for k in range(W + 1):
                    if X['mins'][k] != P.readout('p+%d' % (60 * k)):
                        diffs.append('%s %s%s minute %d: %s against %s' % (F['fid'], sid, suffix, k, X['mins'][k], P.readout('p+%d' % (60 * k)))); break
                for k in ('max', 'tmax', 'min', 'tmin'):
                    if X[k] != P.readout(k):
                        diffs.append('%s %s%s %s: %s against %s' % (F['fid'], sid, suffix, k, X[k], P.readout(k)))
    return diffs, n


def digest(out):
    """the day's rows as one hash (T5): every name, every row, a path by its exact integers"""
    h = hashlib.sha256()
    for n in sorted(out):
        for r in out[n]:
            v = r[2]; b = v.blob() if hasattr(v, 'blob') else repr(v).encode()
            h.update(('%s|%s|%s|%s|%s|%s|%s|' % (n, r[0], r[1], r[3], r[4], r[5], r[6])).encode()); h.update(b)
    return h.hexdigest()[:16]


def t3(a):
    D = a.day; t0 = time.time()
    fires = T.fire_rows(a.list, D)
    t1_ = time.time()
    out, man = T.day(D, fires, packs=PACKS, workers=a.workers)
    t2 = time.time(); nrows = sum(len(v) for v in out.values())
    print('DAY TRUTH_PATH %s %s: %d fires, %d rows, %d names in %.1f s (fire_rows %.1f s), %d workers' % (D, a.list, len(fires['rows']), nrows, len(out), t2 - t1_, t1_ - t0, a.workers))
    ro = TC.roster(D); sy = ro[2] if ro else {}
    by = {}
    for i, F in enumerate(fires['rows']):
        by.setdefault(F['coin'], []).append((i, F))
    jobs = []
    for c, xs in sorted(by.items()):
        prod = {F['fid']: {n: out[n][i] for n in out} for i, F in xs}
        jobs.append((c, sy.get(c, c + 'USDT'), c not in sy, [F for i, F in xs], prod))
    from multiprocessing import Pool
    with Pool(a.workers) as p:
        res = p.map(t3_coin, jobs, chunksize=1)
    diffs = [x for d, n in res for x in d]; n = sum(n for d, n in res)
    s6 = 0
    for i, F in enumerate(fires['rows']):
        r = out['S06'][i]; n += 1
        want = (1, F['res']) if F['kind'] == 'positions' else (None, F['e'])
        if (r[2], r[3]) != want or (r[2] is None and r[5] != 'NO_CARD'):
            diffs.append('%s S06: %s against %s' % (F['fid'], (r[2], r[3], r[5]), want)); s6 += 1
    for x in diffs[:400]:
        print(x)
    reasons = {}
    for nme in out:
        for r in out[nme]:
            reasons[(nme, r[5])] = reasons.get((nme, r[5]), 0) + 1
    print('REASONS', sorted((k, v) for k, v in reasons.items() if k[1]))
    print('T3 TRUTH_PATH %s %s: %d values compared, %d differences (%.1f s)' % (D, a.list, n, len(diffs), time.time() - t2))
    entries = {F['fid']: F['e'] for F in fires['rows']}; bad4 = 0; nv = ne = 0
    for nme, rows in out.items():
        for s in T.stamp_rows(nme, rows, man, D, entries):                  # the stamper refuses a value beside a reason, known_at after as_of
            miss = [k for k in ('producer', 'source', 'as_of', 'known_at', 'age_at_entry', 'max_staleness', 'stale') if s.get(k) is None]
            if miss or (s['value'] is None) != (s['empty_reason'] is not None) or (s['value'] is not None and s['value'] == 0 and nme.split('.')[0] != 'S06'):
                bad4 += 1
            nv += s['value'] is not None; ne += s['value'] is None
    print('T4 TRUTH_PATH %s %s: %d values and %d empties stamped, %d faults: %s' % (D, a.list, nv, ne, bad4, 'PASS' if not bad4 else 'FAIL'))
    if a.t5:
        h1 = digest(out); t5a = time.time(); out2, man2 = T.day(D, T.fire_rows(a.list, D), packs=PACKS, workers=a.workers)
        h2 = digest(out2)
        print('T5 TRUTH_PATH %s %s: %s and %s, manifests %s: %s (the second day() %.1f s)' % (D, a.list, h1, h2, 'equal' if man == man2 else 'DIFFER', 'PASS' if h1 == h2 and man == man2 else 'FAIL', time.time() - t5a))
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
