#!/usr/bin/env python3
"""prove_TRUTH_TRAIL_v3.py (HCK2 for the JUDGE, 6 Oct 2026, board gH; PAPER F258). EDITION 3, IMPORT ONLY (FOR ALL 21:41:50Z, THE
IMPORT FIX SPLIT) = prove_TRUTH_TRAIL_v2.py (557fc2ec776d1c31) line for line with these changes only: TRUTH_PATH and TRUTH_TRAIL are the
editions in force, loaded through code/edition_loader_v1.py (EL.load), never by file name (TRUTH_TRAIL: prod_TRUTH_TRAIL_v3.py, one file
with edition 1's value lines, so V1 is the producer itself and the breaks change that one file); TRUTH_PATH's names its in-force edition
does not carry (CUSUM, US, flags_of, reader, roster) are read from its edition-1 core TP.E1 (TPC); the TRUTH_PATH prover is
prove_TRUTH_PATH_v5.py (edition 2 through the loader). Edition 2's docstring follows.

prove_TRUTH_TRAIL_v2.py (TRT, the JUDGE lane, 6 Oct 2026, board t2). PAPER F258. STEP 3 (test) of TRUTH_TRAIL edition 2
(prod_TRUTH_TRAIL_v2.py), the form of prove_TRUTH_TRAIL_v1.py (81cf38864467ca4b); its card registers/CARD_TRUTH_TRAIL_V3.md part 5:
  T1  every case of the newest registers/EDGES_TRUTH_TRAIL_V<n>.tsv planted (plant_TR_v1.py, a new folder per case under --root, every plant
      made in one process before the pool starts), the fires made by fire_rows(), run through prod_TRUTH_TRAIL_v2 (day(), or at() for
      read+<s>); every target: value, flags, stated variant (V-QUOTES = .quotes_off) and stated stamps, exact (a read at m: the built row of
      l0b(), known_at = its known_at_us less e; read+: at()'s row); a rows=<n> case: P1 to P4 of the fire id form on the built rows; and THE
      BUILT FORM of every read at m: every row of l0b() at as_of_us = known_at_us = grid(e + W) (this file's own grid, e of the row's fire,
      W of its setting) and every target's stamps at that time (card rule 13).
        python3 prove_TRUTH_TRAIL_v2.py --root <new folder> [--workers 2] [--case E35]
  BREAKS  one rule changed in memory (its source, one line, recompiled), run in this process on the cases it touches (no pool): TB0 the
      control (no change: 0 failures); TB1 to TB8 of v1 in v1's source, the broken v1 put under v2; TB9 to TB13 in v2's source (rule 13).
        --breaks --root <the T1 root>
  T3  a real day D: the engine's CUSUM EXHAUSTION fires of D (the owner's ruling 1), every one of the pack once, their count the day's own
      (no fixed number: RULED_FIRES' row is printed beside, never a stop), fade and ride, all 3,248 settings and the quotes beside, against
      oracle_TRUTH_TRAIL_v2.plans_rows() (v1's) on oracle_TRUTH_PATH_v2.reading_rows() of the readers' rows (written apart from the
      producer); T4 every row stamped at its built time; H1 to H4 (H1 also: the fires' fids = the fids of D's TRUTH_PATH, both ways; H2 on
      the built rows: as_of = known_at = grid(e + W)); T5 (--t5) day() twice: the digests of day() and of the built rows; --write: the day
      by l0b_write_v2 into <root>/<D>/ (a test root, never volat_l0b) and ALIGNMENT: the written file read back, 0 rows off their mark;
      --move-from <file>: edition 1's file of D row for row, only as_of and known_at moved, each to its mark; the result
      <root>/T3_RESULT_TRUTH_TRAIL_<D>.tsv (the count, the fids, the digests, the TRUTH_PATH file, every verdict): the driver v2 reads it.
        --t3 --day D --root <new test root> [--workers 2] [--t5] [--write] [--tp-root <l0b root of D's TRUTH_PATH>] [--move-from <file>]"""
import argparse, datetime, glob, gzip, hashlib, os, re, sys, time, types
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_TR_v1 as PL
import edition_loader_v1 as EL
TP = EL.load('TRUTH_PATH')                                                    # the in-force edition (registers/PRODUCER_EDITIONS.tsv)
TPC = getattr(TP, 'E1', TP)                                                   # its edition-1 core, inside its own chain
G = EL.load('TRUTH_TRAIL')                                                    # the in-force edition of TRUTH_TRAIL
import prove_TRUTH_PATH_v5 as PV
ST = G.ST; V1 = getattr(G, 'V1', G)                                         # edition 3 is one file: its value lines are edition 1's
REG = os.path.join(HERE, '..', 'registers')
VAR = {'V-QUOTES': '.quotes_off'}
US = 1_000_000; MIN = 60 * US; MARK5 = 5 * US
L0B = '${DATA_DRIVE}/volat_l0b' if os.path.isdir('${DATA_DRIVE}') else os.path.expanduser('~/mnt/WDBLACK/volat_l0b')
WIN = {s['setting']: int(s['window_min']) for s in G.SET}


def mark(t):
    """this file's own grid (card rule 13): the first multiple of 5,000,000 microseconds at or after t"""
    q, r = divmod(int(t), MARK5)
    return q * MARK5 if r == 0 else (q + 1) * MARK5


def win(name):
    return WIN[name.split('.')[0]]


def shown(row):
    if row[2] is None:
        return 'EMPTY:%s' % row[5]
    v = row[2]
    return PV.dec(v) if isinstance(v, Decimal) else str(v)


def secs_word(us):
    return PV.dec(Decimal(int(us)) / Decimal(US))


def same_number(a, b):
    try:
        return Decimal(a) == Decimal(b)
    except Exception:
        return False


def structure(cid, t, n, out, fires, M):
    """the fire id form on a rows=<n> target, on the built rows: P1 to P4 (card rule 18)"""
    F = []; rows = M.l0b(out, fires)[t]; fids = [x['fid'] for x in fires['rows']]
    if len(rows) != n:
        F.append('%s %s: rows=%d, the producer gives %d' % (cid, t, n, len(rows)))
    tags = [r[6].split(',')[-1] for r in rows]
    if tags != ['fid=' + f for f in fids] or any(r[6].count('fid=') != 1 for r in rows):
        F.append('%s %s: P1/P3 the fids %s, the planted %s' % (cid, t, tags, fids))
    if len({r[:6] + (','.join(r[6].split(',')[:-1]),) for r in rows}) != 1:
        F.append('%s %s: P2 the rows differ beyond the fid' % (cid, t))
    if len({(t, r[0], r[1], r[6].split(',')[-1]) for r in rows}) != len(rows):
        F.append('%s %s: P4 a key repeats' % (cid, t))
    return F


def built_form(cid, tg, ans, built, fires, fire, out, man, D, M):
    """card rule 13 on the built rows of one case: every row at as_of = known_at = grid(e + W); every target's stamps at that time"""
    F = []; n = bad = 0; e_of = {r['fid']: r['e'] for r in fires['rows']}; fids = [r['fid'] for r in fires['rows']]
    for name, rows in built.items():
        W = win(name)
        for fid, r in zip(fids, rows):
            g = mark(e_of[fid] + W * MIN); n += 1
            if r[1] != g or r[3] != g:
                bad += 1
                if bad <= 5:
                    F.append('%s %s %s: built at as_of %s known_at %s, the mark %s' % (cid, name, fid, r[1], r[3], g))
    if bad > 5:
        F.append('%s: %d built rows off their mark in all' % (cid, bad))
    for t in tg:
        if ans.get(t, '').startswith('rows='):
            continue
        row = next((r for r in out.get(t, []) if r[0] == fire['fid']), None)
        if row is None:
            continue
        s = M.stamp_rows(t, [row], man, D, {fire['fid']: fire['e_us']})[0]; g = ST.iso_us(mark(fire['e_us'] + win(t) * MIN))
        if s['as_of'] != g or s['known_at'] != g:
            F.append('%s %s: stamped as_of %s known_at %s, the mark %s' % (cid, t, s['as_of'], s['known_at'], g))
    return F, n


def run_case(job, M=None):
    """one planted case through the producer M (v2 unless a break): (case id, [failures], built rows checked)"""
    case, pl = job; M = M or G; cid = case['case']; F = []; nb = 0
    S = [s['setting'] for s in M.SET]
    tg = S if case['targets'].strip() == 'ALL' else [t.strip() for t in case['targets'].split(';') if t.strip()]
    ans, fl, st, va = PV.pairs(case['answers']), PV.pairs(case['flags']), PV.sub(case['stamps']), PV.sub(case['variants'])
    at = (case['at'] or 'm').strip(); fire = pl['fires'][case['coin'].strip() or pl['first']]
    kw = dict(store=pl['store'], forensics=pl['forensics'], packs=pl['packs'], expected=pl['expected'])
    built = None
    try:
        fires = TP.fire_rows(pl['list'], pl['D'], forensics=pl['forensics'], packs=os.path.join(pl['packs'], 'fire_list_v1'), expected=pl['expected'])
        if at.startswith('read+'):
            F0 = next(r for r in fires['rows'] if r['fid'] == fire['fid'])
            got, man = M.at(F0['e'] + int((Decimal(at[5:]) * US).to_integral_value()), F0, fires, **kw)
            pick = lambda name: got.get(name)
            when = pick
        else:
            out, man = M.day(pl['D'], fires, **kw)
            pick = lambda name: next((r for r in out.get(name, []) if r[0] == fire['fid']), None)
            built = M.l0b(out, fires); fids = [r['fid'] for r in fires['rows']]
            i0 = fids.index(fire['fid']) if fire['fid'] in fids else None
            when = lambda name: built[name][i0] if (i0 is not None and name in built) else None
    except PV.REFUSE:
        return cid, ['%s %s: the answer is %s, the producer REFUSED' % (cid, t, ans.get(t)) for t in tg if ans.get(t) != 'REFUSED'], 0
    for t in tg:
        a = ans.get(t, '')
        if a.startswith('rows='):
            F += structure(cid, t, int(a[5:]), out, fires, M); continue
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
                if k == 'known_at':
                    wr = when(t); h = secs_word(wr[3] - fire['e_us']) if wr else 'NO ROW'
                    ok = h == v or same_number(h, v)
                else:
                    h = str(bool(row[4])).lower(); ok = h == v.lower()
                if not ok:
                    F.append('%s %s: %s is %s, the producer gives %s' % (cid, t, k, v, h))
        for (sid, k), v in va.items():
            if sid == t:
                vr = pick(t + VAR[k])
                if vr is None or shown(vr) != v:
                    F.append('%s %s: the variant %s is %s, the producer gives %s' % (cid, t, k, v, shown(vr) if vr else 'NO ROW'))
    if built is not None:
        f2, nb = built_form(cid, tg, ans, built, fires, fire, out, man, pl['D'], M); F += f2
    return cid, F, nb


def newest_edges():
    return max(glob.glob(os.path.join(REG, 'EDGES_TRUTH_TRAIL_V*.tsv')), key=lambda p: int(re.search(r'_V(\d+)\.tsv$', p).group(1)))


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
    bad = [x for cid, F, nb in res for x in F]; nb = sum(nb for cid, F, nb in res)
    for x in bad[:300]:
        print(x)
    print('T1 TRUTH_TRAIL: %d cases planted (%.1f s) and run through prod_TRUTH_TRAIL_v2 (%s) from %s (%s); the built form checked on %d rows: %s (%.1f s)' % (
        len(cases), t1_ - t0, ST.sha16(G.__file__), os.path.basename(f), ST.sha16(f), nb, 'PASS' if not bad else 'FAIL (%d)' % len(bad), time.time() - t0))
    return not bad


BREAKS1 = [   # v1's breaks (prove_TRUTH_TRAIL_v1.py), in v1's source: (name, the rule, [(the text as written, the broken text)], the cases)
    ('TB1', 'r4 the arm strictly above +A', [("_ceil((Fraction(L) + fee_) * q0 / 100), side='left'))", "_ceil((Fraction(L) + fee_) * q0 / 100), side='right'))")], ['E1', 'E15', 'E27']),
    ('TB2', 'r6 the fall measured from the entry, not from the high', [('dd = M - d', 'dd = -d')], ['E1', 'E7', 'E9']),
    ('TB3', 'r8 the trail fills at its level, never below it', [("tr[A, T, S] = (val(int(f[j])), int(K[int(f[j])]) - e, 'TRAIL')",
                                                                   "tr[A, T, S] = (Fraction(int(M[int(f[j])]) * 100, q0) - fee_ - Fraction(T), int(K[int(f[j])]) - e, 'TRAIL')")], ['E9', 'E11', 'E13']),
    ('TB4', 'r5 and r6 the stop kept after the arm', [('if s < n and s <= a:', 'if s < n:')], ['E11', 'E13']),
    ('TB5', 'r7 the window last state left out', [('B.K[i0 + 1:b]].astype(np.int64); Q = np.r_[B.QS[i0], B.QS[i0 + 1:b]]', 'B.K[i0 + 1:b - 1]].astype(np.int64); Q = np.r_[B.QS[i0], B.QS[i0 + 1:b - 1]]')], ['E15', 'E17', 'E19']),
    ('TB6', 'r11 a pair stop fills at the state value', [('(-Fraction(Y) if s < n else out_v)', '(val(s) if s < n else out_v)')], ['E10']),
    ('TB7', 'r13 known at the fire', [("(fid, end, written(s, tr, pr), end, False, None, fl)", "(fid, end, written(s, tr, pr), e, False, None, fl)")], ['N2']),
    ('TB8', 'r14 the path flags dropped', [('fl = TPC.flags_of(B, e, W, coin, off)', "fl = ''")], ['E24', 'E25']),
]
BREAKS2 = [   # edition 2's rule 13, in v2's source
    ('TB9', 'r13 the grid rounds down', [('return -((-int(t)) // MARK) * MARK', 'return (int(t) // MARK) * MARK')], ['E35', 'E36', 'E37', 'E38']),
    ('TB10', 'r13 known_at left at e + W', [('grid(r[3])', 'r[3]')], ['E35', 'E37', 'E41']),
    ('TB11', 'r13 the stamps at e + W', [('grid(P), grid(ka)', 'P, ka')], ['E35', 'E36']),
    ('TB12', 'r13 a 1 s grid', [('MARK = 5 * US', 'MARK = 1 * US')], ['E35', 'E38']),
    ('TB13', 'r13 the move left out', [('FF.by_fire(on_grid(out),', 'FF.by_fire(out,')], ['E35', 'E40']),
]


def module_from(src, path, name):
    M = types.ModuleType(name); M.__file__ = path
    exec(compile(src, path, 'exec'), M.__dict__)
    return M


def changed(path, changes):
    src = open(path).read()
    for old, new in changes:
        if src.count(old) != 1:
            raise SystemExit('BREAK: %r is written %d times in %s' % (old, src.count(old), os.path.basename(path)))
        src = src.replace(old, new)
    return src


def broken(changes, where):
    """v2 with one rule changed: in v1's source (the broken v1 put under a fresh v2) or in v2's own"""
    if where == 'v1' and V1 is not G:                                          # edition 3: one file, a v1 rule is changed in it (below)
        M1 = module_from(changed(V1.__file__, changes), V1.__file__, 'prod_TRUTH_TRAIL_v1_break')
        M = module_from(open(G.__file__).read(), G.__file__, 'prod_TRUTH_TRAIL_v2_break'); M.V1 = M1
        return M
    return module_from(changed(G.__file__, changes), G.__file__, 'prod_TRUTH_TRAIL_v2_break')


def breaks(a):
    cs = {c['case']: c for c in PL.cases(newest_edges())}; ok = True
    every = sorted({cid for L in (BREAKS1, BREAKS2) for b in L for cid in b[3]}, key=lambda x: (x[0], int(re.sub(r'\D', '', x))))
    n0 = sum(len(run_case((cs[cid], PV.replant(a.root, cs[cid])), broken([], 'v2'))[1]) for cid in every)
    print('BREAK TB0 (the control: v2 recompiled, no change): %d failures on %s: %s' % (n0, ','.join(every), 'CLEAN' if not n0 else 'NOT CLEAN'), flush=True)
    ok &= n0 == 0
    for where, L in (('v1', BREAKS1), ('v2', BREAKS2)):
        for name, rule, changes, touched in L:
            M = broken(changes, where); n = sum(len(run_case((cs[cid], PV.replant(a.root, cs[cid])), M)[1]) for cid in touched)
            print('BREAK %s (%s; %s source): %d failures on %s: %s' % (name, rule, where, n, ','.join(touched), 'CAUGHT' if n else 'NOT CAUGHT'), flush=True)
            ok &= n > 0
    print('BREAKS TRUTH_TRAIL v2: %s' % ('EVERY BREAK CAUGHT, THE CONTROL CLEAN' if ok else 'A BREAK NOT CAUGHT OR THE CONTROL NOT CLEAN'))
    return ok


# ---------------- T3, T4, T5, ALIGNMENT on a real day (the runner); the driver v2 imports these ----------------
SHARED = '${DATA_DRIVE}/judge_scratch/packs_l0b'


def packs_for(root):
    """the readers' packs: DB2_PACKS_ROOT's when the builder sets it, the shared packs, the value_audit packs (17 Sep), then this run's own
    folder (a pack missing in all is built there, never on the Mac's disk)"""
    import paths_v1 as PT
    pk = {k: [os.path.join(SHARED, d), os.path.join(PT.VA, 'packs', d), os.path.join(root, 'packs_' + k)] for k, d in (('BT', 'book_ticker_v2'), ('QU', 'quotes_v2'))}
    pr = os.environ.get('DB2_PACKS_ROOT')
    if pr:
        pk = {k: [os.path.join(pr, v[0].rstrip('/').split('/')[-1])] + v for k, v in pk.items()}
    return pk


def exh_fires(D, flp):
    """the engine's CUSUM EXHAUSTION fires of D (the owner's ruling 1): every one of the pack, each fid once; the count is the day's own"""
    import paths_v1 as PT
    import prod_reader_fire_list_v1 as FL
    fires = TP.fire_rows('engine', D, packs=flp)
    pk = FL.FireListReader(for_root=PT.FOR, packs=flp).pack('engine', D); tt, md = pk['meta']['trigger_types'], pk['meta']['modes']
    exh = {str(pk['fid'][i]) for i in range(len(pk['t'])) if not pk['bad'][i] and not pk['dup'][i] and tt[pk['trigger_type'][i]] in TPC.CUSUM and md[pk['mode'][i]] == 'EXHAUSTION'}
    fx = dict(fires, rows=[F for F in fires['rows'] if F['fid'] in exh]); fids = [F['fid'] for F in fx['rows']]
    if len(fids) != len(exh) or len(set(fids)) != len(fids):
        raise SystemExit('STOP: %d EXHAUSTION fire rows (%d fids), %d in the pack' % (len(fids), len(set(fids)), len(exh)))
    return fx


def fids_sha16(fx):
    return hashlib.sha256('\n'.join(F['fid'] for F in fx['rows']).encode()).hexdigest()[:16]


def ruled_row(D):
    """the newest RULED_FIRES register's row of D, printed beside (never a stop): 'count status file' or '-'"""
    fs = glob.glob(os.path.join(REG, 'RULED_FIRES_V*.tsv'))
    if not fs:
        return '-'
    f = max(fs, key=lambda p: int(re.search(r'_V(\d+)\.tsv$', p).group(1)))
    for line in open(f):
        c = line.rstrip('\n').split('\t')
        if c[0] == D:
            return '%s %s %s' % (c[1], c[2], os.path.basename(f))
    return '- (no row in %s)' % os.path.basename(f)


def t3_coin(job):
    """the recompute of one coin's fires, both streams, against TRUTH_TRAIL's rows: ([differences], values compared) (v1's, unchanged)"""
    import numpy as np
    import oracle_TRUTH_PATH_v2 as OP
    import oracle_TRUTH_TRAIL_v2 as OT
    coin, sym, off, fs, prod, pk = job; diffs = []; n = 0
    allD = sorted({D for F in fs for D in PV.days_read(F['e'], 240)})
    for kind, mod, suffix in TP.STREAMS:
        arrs = {}
        for D in allD:
            rd = TPC.reader(mod, coin, sym, D, None, pk[kind], None); p = rd.pack(D)
            arrs[D] = (p['t'], p['arr'], (p['bid_px'] + p['ask_px']).astype(np.int64), ~p['bad'], p['meta']['status'] != 'NO_FILE',
                       int(p['meta']['pp']) if len(p['t']) else None)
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
                    ss = G.BY[W, ent]; X = OT.plans_rows(R, W, ss); fl = ','.join(sorted(R['flags']))
                    for s in ss:
                        row = prod[F['fid']][s['setting'] + suffix]; n += 1
                        want = ('EMPTY:' + R['reason']) if X is None else X[s['setting']]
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


PATHN = {(60, 'fade'): 'S02', (240, 'fade'): 'S03', (60, 'ride'): 'S04', (240, 'ride'): 'S05'}   # TRUTH_PATH's settings (its card part 1)
ARMS = sorted({k[0] for k in G.GRID}, key=Decimal); STOPS = sorted({k[2] for k in G.GRID}, key=Decimal)


def tp_read(path):
    """TRUTH_PATH's built rows of a day: ({(fid, name): {'reason', 'M': {k: value}, 'H': [(j, moment, value)], 'L': [...]}}, {every fid});
    a point's moment is its AT:<us> flag when it has one (editions 4 and 5), else its as_of"""
    tp = {}; fids = set()
    with gzip.open(path, 'rt') as f:
        for line in f:
            if line.startswith('#') or line.startswith('name\t'):
                continue
            nm, coin, asof, val, ka, st, rs, fl = line.rstrip('\n').split('\t')
            fid = fl.rsplit('fid=', 1)[1]; fids.add(fid)
            if nm.split('.')[0] not in ('S02', 'S03', 'S04', 'S05'):
                continue
            tg = dict(x.split(':', 1) for x in fl.split(',') if ':' in x and not x.startswith('fid='))
            d = tp.setdefault((fid, nm), dict(reason=None, M={}, H=[], L=[]))
            if rs:
                d['reason'] = rs; continue
            k, j = tg['STEP'][0], tg['STEP'][1:]; mo = int(tg.get('AT', asof))
            if k == 'M':
                d['M'][int(j)] = Decimal(val)
            elif k in 'HL' and j.isdigit():
                d[k].append((int(j), mo, Decimal(val)))
    return tp, fids


def t4(out, man, D, fx):
    """T4: every row of day() stamped by stamp_rows() at its built time: (values, empties, faults, [refused names])"""
    e_of = {F['fid']: F['e'] for F in fx['rows']}; iso = {}; nv = ne = bad = 0; ref = []
    for nme in sorted(out):
        W = win(nme)
        try:
            ss = G.stamp_rows(nme, out[nme], man, D, e_of)
        except ValueError as x:
            ref.append('%s: %s' % (nme, x)); continue
        for r, s in zip(out[nme], ss):
            g = mark(e_of[r[0]] + W * MIN); gi = iso[g] if g in iso else iso.setdefault(g, ST.iso_us(g))
            miss = [k for k in ('producer', 'source', 'as_of', 'known_at', 'age_at_entry', 'max_staleness', 'stale') if s.get(k) is None]
            if miss or (s['value'] is None) != (s['empty_reason'] is not None) or s['as_of'] != gi or s['known_at'] != gi:
                bad += 1
            nv += s['value'] is not None; ne += s['value'] is None
    return nv, ne, bad, ref


def align_rows(b, fx):
    """card rule 13 on the built rows in memory (l0b's form, the fires' order): (rows, rows off their mark)"""
    es = [F['e'] for F in fx['rows']]; n = bad = 0
    for nm, rows in b.items():
        W = win(nm)
        if len(rows) != len(es):
            bad += abs(len(rows) - len(es))
        for e, r in zip(es, rows):
            g = mark(e + W * MIN); n += 1
            bad += r[1] != g or r[3] != g
    return n, bad


def file_rows(path):
    with gzip.open(path, 'rt') as f:
        for line in f:
            if line.startswith('#') or line.startswith('name\t'):
                continue
            yield line.rstrip('\n').split('\t')


def alignment(path, fx):
    """ALIGNMENT: the written file read back: every row's as_of_us and known_at_us on the 5 s grid and at the mark of its fire and setting:
    (rows, names, off the grid, off their mark, [first faults])"""
    e_of = {F['fid']: F['e'] for F in fx['rows']}; n = off = wrong = 0; names = set(); bad = []
    for c in file_rows(path):
        nm, a, k, fid = c[0], int(c[2]), int(c[4]), c[7].rsplit('fid=', 1)[1]; n += 1; names.add(nm)
        off += bool(a % MARK5 or k % MARK5)
        g = mark(e_of[fid] + win(nm) * MIN) if fid in e_of else None
        if g is None or a != g or k != g:
            wrong += 1
            if len(bad) < 20:
                bad.append('%s %s %s: as_of %s known_at %s, the mark %s' % (nm, c[1], fid, a, k, g))
    return n, len(names), off, wrong, bad


def move(old, new):
    """MOVE: edition 1's file of D against edition 2's, row for row by (name, fid): coin, value, stale, reason and flags equal, as_of and
    known_at each at its mark: (rows, differences, rows only in the new, rows only in the old, keys twice in the old, [first faults])"""
    A = {}; dup = 0
    for c in file_rows(old):
        k = (c[0], c[7].rsplit('fid=', 1)[1]); dup += k in A; A[k] = c
    n = diff = extra = 0; bad = []
    for c in file_rows(new):
        k = (c[0], c[7].rsplit('fid=', 1)[1]); o = A.pop(k, None); n += 1
        if o is None:
            extra += 1; continue
        if o[1] != c[1] or [o[3]] + o[5:] != [c[3]] + c[5:] or int(c[2]) != mark(int(o[2])) or int(c[4]) != mark(int(o[4])):
            diff += 1
            if len(bad) < 20:
                bad.append('%s %s: edition 1 %s, edition 2 %s' % (k[0], k[1], o[1:], c[1:]))
    return n, diff, extra, len(A), dup, bad


def read_result(path):
    """a T3 result file -> {key: value}"""
    R = {}
    for line in open(path):
        if line.startswith('#') or line.startswith('key\t') or not line.strip():
            continue
        k, _, v = line.rstrip('\n').partition('\t'); R[k] = v
    return R


def health(D, fx, out, tp, tp_fids):
    """the card's H1 to H4 (part 2) on one day's BUILT rows (on_grid(day()): the rows l0b() writes, keyed by fid): ([failures], {count: n});
    H1 with the fires' fids against TRUTH_PATH's of the day, both ways; H2 at grid(e + W); H3 against TRUTH_PATH's built rows tp"""
    F = []; C = {}; e_of = {X['fid']: X['e'] for X in fx['rows']}; fids = [X['fid'] for X in fx['rows']]; S = {s['setting']: s for s in G.SET}
    names = [s['setting'] for s in G.SET] + [s['setting'] + '.quotes_off' for s in G.SET]
    if sorted(out) != sorted(names):
        F.append('H1 the names: %d, not %d' % (len(out), len(names)))
    mine = set(fids)
    if mine != tp_fids:
        F.append('H1 the fires: %d not in TRUTH_PATH %s, %d of TRUTH_PATH not here %s' % (len(mine - tp_fids), sorted(mine - tp_fids)[:5], len(tp_fids - mine), sorted(tp_fids - mine)[:5]))
    for nm, rows in out.items():
        if [r[0] for r in rows] != fids:
            F.append('H1 %s: not one row per fire' % nm)
        W = int(S[nm.split('.')[0]]['window_min'])
        for r in rows:
            C['rows'] = C.get('rows', 0) + 1
            if (r[2] is None) == (r[5] is None) or (r[2] is not None and str(r[2]) == ''):
                F.append('H1 %s %s: value %r reason %r' % (nm, r[0], r[2], r[5]))
            g = mark(e_of[r[0]] + W * TP.MIN)
            if not r[1] == r[3] == g:
                F.append('H2 %s %s: as_of %s known_at %s, the mark %s' % (nm, r[0], r[1], r[3], g))
    if C.get('rows') != len(fids) * len(names):
        F.append('H1 rows %s, not %d' % (C.get('rows'), len(fids) * len(names)))
    i_of = {f: i for i, f in enumerate(fids)}; near = Decimal('0.0000005')
    for fid in fids:
        e = e_of[fid]; i = i_of[fid]
        for (W, ent), pn in PATHN.items():
            for sfx in ('', '.quotes_off'):
                d = tp.get((fid, pn + sfx)); ss = G.BY[W, ent]; get = lambda s: out[s['setting'] + sfx][i]
                if d is None:
                    F.append('H3 %s %s%s: no TRUTH_PATH rows' % (fid, pn, sfx)); continue
                if d['reason'] or any(get(s)[2] is None for s in ss):
                    if any(get(s)[5] != d['reason'] for s in ss):
                        F.append('H3a %s %s%s: TRUTH_PATH %s, TRUTH_TRAIL %s' % (fid, pn, sfx, d['reason'], sorted({get(s)[5] for s in ss}, key=str)))
                    continue
                plan = {}
                for s in ss:
                    if s['arm']:
                        plan.setdefault((s['arm'], s['trail'], s['stop']), {})[s['what']] = get(s)[2]
                    else:
                        x, y, v = Decimal(s['take']), Decimal(s['stop']), get(s)[2]
                        if not (v == x or v == -y or -y < v < x):
                            F.append('H4e %s %s%s: %s' % (fid, s['setting'], sfx, v))
                Hs, Ls = sorted(d['H']), sorted(d['L'])
                armA = {A: next((h for h in Hs if h[2] >= Decimal(A)), None) for A in ARMS}
                stpS = {x: next((l for l in Ls if l[2] <= -Decimal(x)), None) for x in STOPS}
                nearA = {A: any(abs(h[2] - Decimal(A)) < near for h in Hs) for A in ARMS}
                nearS = {x: any(abs(l[2] + Decimal(x)) < near for l in Ls) for x in STOPS}
                for (A, T, Sx), p in plan.items():
                    s_ = Decimal(Sx); C['plans'] = C.get('plans', 0) + 1; arm = armA[A]; stp = stpS[Sx]
                    if nearA[A] or nearS[Sx]:
                        C['near'] = C.get('near', 0) + 1; continue
                    want = 'STOP' if stp and (arm is None or stp[1] < arm[1]) else ('OUT' if arm is None else None)
                    if (want == 'STOP') != (p['exit'] == 'STOP') or (want == 'OUT') != (p['exit'] == 'OUT'):
                        F.append('H3c %s %s%s a%s t%s s%s: exit %s, from TRUTH_PATH %s' % (fid, pn, sfx, A, T, Sx, p['exit'], want)); continue
                    if want == 'STOP' and (p['net'] != stp[2] or p['secs'] != Decimal(stp[1] - e) / Decimal(TPC.US)):
                        F.append('H3c %s %s%s a%s s%s: STOP %s at %s, the low %s at %s' % (fid, pn, sfx, A, Sx, p['net'], p['secs'], stp[2], stp[1] - e))
                    if p['exit'] in ('OUT', 'OUT_ARMED') and (p['net'] != d['M'].get(W) or p['secs'] != W * 60):
                        F.append('H3b %s %s%s a%s t%s s%s: %s %s, the close %s' % (fid, pn, sfx, A, T, Sx, p['exit'], p['net'], d['M'].get(W)))
                    if p['exit'] in ('TRAIL', 'STOP') and p['secs'] > W * 60:
                        F.append('H4c %s %s%s a%s t%s s%s: secs %s' % (fid, pn, sfx, A, T, Sx, p['secs']))
                    if p['exit'] == 'STOP' and p['net'] > -s_:
                        F.append('H4d %s %s%s a%s s%s: STOP net %s' % (fid, pn, sfx, A, Sx, p['net']))
                    C[p['exit']] = C.get(p['exit'], 0) + 1
                for (A, T, Sx), p in plan.items():
                    q = plan[A, G.GRID[0][1], Sx]
                    if (p['exit'] == 'STOP') != (q['exit'] == 'STOP') or (p['exit'] == 'STOP' and (p['net'], p['secs']) != (q['net'], q['secs'])):
                        F.append('H4a %s %s%s a%s s%s: the stop differs across the trails' % (fid, pn, sfx, A, Sx))
                if W == 60:
                    s240s = G.BY[240, ent]
                    for j, s in enumerate(ss):
                        if not s['arm']:
                            continue
                        r60 = get(s); r240 = out[s240s[j]['setting'] + sfx][i]; x60 = out[ss[j - j % 3 + 2]['setting'] + sfx][i][2]
                        if r240[2] is not None and x60 in ('TRAIL', 'STOP') and r60[2] != r240[2]:
                            F.append('H4b %s %s%s: W60 %s, W240 %s' % (fid, s['setting'], sfx, r60[2], r240[2]))
    return F, C


def t3(a):
    import resource
    D = a.day; t0 = time.time(); root = os.path.abspath(a.root)
    if 'volat_l0b' in root.split(os.sep):
        raise SystemExit('STOP: a test root, never volat_l0b: %s' % root)
    os.makedirs(root, exist_ok=False)
    pk = packs_for(root); fx = exh_fires(D, os.path.join(root, 'packs_fire_list')); fids = [F['fid'] for F in fx['rows']]; fsha = fids_sha16(fx)
    tpf = os.path.join(a.tp_root or L0B, D, 'TRUTH_PATH.tsv.gz'); tp_sha = ST.sha16(tpf); tp, tp_fids = tp_read(tpf)
    print('FIRES TRUTH_TRAIL %s: %d EXHAUSTION fires of the pack (fids %s); RULED_FIRES beside: %s; TRUTH_PATH %s (%s, %s) holds %d fids' % (
        D, len(fids), fsha, ruled_row(D), tpf, os.path.realpath(tpf), tp_sha, len(tp_fids)), flush=True)
    out, man = G.day(D, fx, packs=pk, workers=a.workers); t1_ = time.time(); msha = hashlib.sha256(man.encode()).hexdigest()[:16]
    print('DAY TRUTH_TRAIL %s: %d fires, %d rows, %d names in %.1f s (%d workers); manifest %s' % (D, len(fids), sum(len(v) for v in out.values()), len(out), t1_ - t0, a.workers, msha), flush=True)
    ro = TPC.roster(D); sy = ro[2] if ro else {}; by = {}
    for i, F in enumerate(fx['rows']):
        by.setdefault(F['coin'], []).append((i, F))
    jobs = [(c, sy.get(c, c + 'USDT'), c not in sy, [F for i, F in xs], {F['fid']: {n: out[n][i] for n in out} for i, F in xs}, pk) for c, xs in sorted(by.items())]
    from multiprocessing import Pool
    with Pool(a.workers) as p:
        res = p.map(t3_coin, jobs, chunksize=1)
    del jobs
    diffs = [x for d, n in res for x in d]; n3 = sum(n for d, n in res); t2 = time.time()
    for x in diffs[:400]:
        print(x)
    print('T3 TRUTH_TRAIL %s: %d values compared, %d differences (%.1f s)' % (D, n3, len(diffs), t2 - t1_), flush=True)
    nv, ne, bad4, ref = t4(out, man, D, fx)
    for x in ref[:50]:
        print('T4 REFUSED %s' % x)
    print('T4 TRUTH_TRAIL %s: %d values and %d empties stamped at their built time, %d faults, %d names refused: %s' % (D, nv, ne, bad4, len(ref), 'PASS' if not bad4 and not ref else 'FAIL'), flush=True)
    built = G.on_grid(out); hf, hc = health(D, fx, built, tp, tp_fids)
    for x in hf[:200]:
        print(x)
    print('HEALTH TRUTH_TRAIL %s: H1 to H4 %s (TRUTH_PATH %s); %s' % (D, 'PASS' if not hf else 'FAIL (%d)' % len(hf), tp_sha, sorted(hc.items())), flush=True)
    dd, gd = digest(out), digest(built); del built
    print('DIGESTS TRUTH_TRAIL %s: day() %s, the built rows %s' % (D, dd, gd), flush=True)
    t5 = 'NOT_RUN'
    if a.t5:
        t5a = time.time(); out2, man2 = G.day(D, fx, packs=pk, workers=a.workers); dd2, gd2 = digest(out2), digest(G.on_grid(out2)); del out2
        t5 = 'PASS' if (dd, gd, man) == (dd2, gd2, man2) else 'FAIL'
        print('T5 TRUTH_TRAIL %s: day() %s and %s, built %s and %s, manifests %s: %s (the second day() %.1f s)' % (D, dd, dd2, gd, gd2, 'equal' if man == man2 else 'DIFFER', t5, time.time() - t5a), flush=True)
    al = mv = 'NOT_RUN'; info = {}
    if a.write:
        import l0b_write_v2 as W2
        W2.configure(job=os.environ.get('TRT_JOB', ''), driver=os.path.abspath(__file__), command='prove_TRUTH_TRAIL_v2.py --t3 --write', settings=G.SETTINGS)
        info = W2.write_day_file(D, 'TRUTH_TRAIL', G.__file__, G.l0b(out, fx), seconds=round(t1_ - t0, 1), t5_hash=gd, t5_recorded=None, root=root)
        print('WRITTEN TRUTH_TRAIL %s: %s' % (D, info), flush=True)
        n, nn, off, wrong, bad = alignment(info['file'], fx)
        for x in bad:
            print('ALIGNMENT %s' % x)
        okal = not off and not wrong and n == len(fids) * nn and nn == 2 * len(G.SET)
        al = '%s: %d rows, %d names, %d off the grid, %d off their mark' % ('PASS' if okal else 'FAIL', n, nn, off, wrong)
        print('ALIGNMENT TRUTH_TRAIL %s (the written file read back): %s' % (D, al), flush=True)
        if a.move_from:
            n, diff, extra, miss, dup, bad = move(a.move_from, info['file'])
            for x in bad:
                print('MOVE %s' % x)
            mv = '%s: %d rows, %d differences, %d only in edition 2, %d only in edition 1, %d keys twice (edition 1 %s %s)' % (
                'PASS' if not (diff or extra or miss or dup) else 'FAIL', n, diff, extra, miss, dup, a.move_from, ST.sha16(a.move_from))
            print('MOVE TRUTH_TRAIL %s: %s' % (D, mv), flush=True)
    ok = not diffs and not bad4 and not ref and not hf and t5 == 'PASS' and not al.startswith('FAIL') and not mv.startswith('FAIL')
    k = 2 ** 20 if sys.platform == 'darwin' else 2 ** 10
    print('PEAK TRUTH_TRAIL %s: this process %d MB, largest worker %d MB' % (D, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // k, resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // k), flush=True)
    sh = lambda p: '%s@%s' % (os.path.basename(p), ST.sha16(p))
    import oracle_TRUTH_TRAIL_v2 as OT
    R = [('day', D), ('fires', len(fids)), ('fids_sha16', fsha), ('ruled_fires_beside', ruled_row(D)), ('truth_path_file', tpf),
         ('truth_path_real', os.path.realpath(tpf)), ('truth_path_sha16', tp_sha), ('truth_path_fids', len(tp_fids)), ('day_digest', dd),
         ('grid_digest', gd), ('manifest_sha16', msha), ('producer', sh(G.__file__)), ('producer_v1', sh(V1.__file__)), ('prover', sh(__file__)),
         ('reading', sh(OT.__file__)), ('settings', sh(G.SETTINGS)), ('packs', repr(pk)),
         ('t3', '%s: %d values, %d differences' % ('PASS' if not diffs else 'FAIL', n3, len(diffs))),
         ('t4', '%s: %d values, %d empties, %d faults, %d names refused' % ('PASS' if not bad4 and not ref else 'FAIL', nv, ne, bad4, len(ref))),
         ('health', 'PASS' if not hf else 'FAIL (%d)' % len(hf)), ('t5', t5), ('alignment', al), ('move', mv),
         ('written', '%s %s text %s' % (info.get('file', '-'), info.get('file_sha16', '-'), info.get('text_sha16', '-'))),
         ('verdict', 'PASS' if ok else 'FAIL'), ('job', os.environ.get('TRT_JOB', '')),
         ('written_utc', datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))]
    rp = os.path.join(root, 'T3_RESULT_TRUTH_TRAIL_%s.tsv' % D)
    with open(rp, 'x') as f:
        f.write('# T3_RESULT of TRUTH_TRAIL edition 2 (prove_TRUTH_TRAIL_v2.py --t3), PAPER F258: the driver v2 takes the count, the fids and the digests from here\nkey\tvalue\n')
        f.write(''.join('%s\t%s\n' % (k_, str(v).replace('\t', ' ').replace('\n', ' ')) for k_, v in R))
    print('RESULT TRUTH_TRAIL %s: %s %s' % (D, rp, ST.sha16(rp)), flush=True)
    print('T3 T4 HEALTH T5 ALIGNMENT TRUTH_TRAIL %s: %s (%.1f s)' % (D, 'PASS' if ok else 'FAIL', time.time() - t0))
    return ok


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root'); ap.add_argument('--workers', type=int, default=2); ap.add_argument('--case')
    ap.add_argument('--breaks', action='store_true'); ap.add_argument('--t3', action='store_true'); ap.add_argument('--t5', action='store_true')
    ap.add_argument('--write', action='store_true'); ap.add_argument('--day', default='20260917'); ap.add_argument('--tp-root')
    ap.add_argument('--move-from')
    a = ap.parse_args()
    if a.t3:
        sys.exit(0 if t3(a) else 1)
    if a.breaks:
        sys.exit(0 if breaks(a) else 1)
    sys.exit(0 if t1(a) else 1)


if __name__ == '__main__':
    main()
