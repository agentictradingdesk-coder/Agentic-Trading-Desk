#!/usr/bin/env python3
"""prove_SIDE_v2.py (NAU, the JUDGE lane, 6 Oct 2026). PAPER F258. EDITION 2 = prove_SIDE_v1.py (f5b20a4f639bf83e) for prod_SIDE_v2 and
oracle_SIDE_v3 (registers/CARD_SIDE_V5.md: S03 kind, S04 twins, THE FIRE ID FORM), in the form of prove_Y3_v4.py (7337f917fab3afa5).
T1 (--root): every case of the newest registers/EDGES_SIDE_V<n>.tsv planted as real files by plant_Y_v4.py (a new folder per case under
--root, every case planted first, one after the other) and read through at(fire, coin): value, flags, stated stamps (known_at in seconds
from m, stale) and stated variants (V-REPLAY '.replay_off', V-ALLMODES '.all_modes_off') must equal the hand answers; a changed file must
stop at() and day() (REFUSED). On every case day(D) too (rules 9, 13): each setting holds one row per engine EXHAUSTION fire of D of the
plant, keyed by its fid in the planter's form <COIN>_<int t>[_w30|_w40]; every row of every name carries exactly one flag word fid=<its key>,
an empty row too; and each row equals at(its t, fid=<its key>) (as_of, value, known_at, stale, reason, flags without the fid), whose rows
carry no fid.
BREAKS (--breaks NAME,NAME or ALL, with --root, after T1, on the same plants, in this process): one rule of the producer changed in its
source text in memory (every line the rule is written in) and the cases run through that copy; each break must fail.
T3, T4, T5, T6 (--t3 D [--packs <folder>]): every setting and variant at every fire of a real day D against oracle_SIDE_v3.real() on the
raw files (value, reason, flags without the fid, as_of, known_at, stale, the fids and their order); the fid form of every row; S01, S02
and their variants against prod_SIDE_v1.day() (every field, the fid flag aside); the fids against prod_Y3_v4.day()'s fire rows (S01); the
scale (T6); every row through stamp_rows() (T4); day() a second time, the same hash (T5).
  python3 prove_SIDE_v2.py --root <plants> [--workers 2] [--case E7] [--breaks ALL]
  python3 prove_SIDE_v2.py --t3 20260917 [--packs <folder>]"""
import argparse, glob, hashlib, os, re, sys, time, types
from decimal import Decimal
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
REG = os.path.join(HERE, '..', 'registers')
import plant_Y_v4 as PL
import prod_SIDE_v2 as S
import prod_reader_fire_list_v1 as RD
SSHA = hashlib.sha256(open(S.__file__, 'rb').read()).hexdigest()[:16]
VAR = {'V-REPLAY': '.replay_off', 'V-ALLMODES': '.all_modes_off'}
ALLNAMES = sorted(s + x for s in S.NAMES for x in ('', '.replay_off', '.all_modes_off'))
BREAKS = {
    'SIDEFLIP': [("return ('SHORT' if f['up'] else 'LONG'), None", "return ('LONG' if f['up'] else 'SHORT'), None")],
    'MODE': [("if tt not in CUSUM or not (all_modes or md == 'EXHAUSTION'):", "if tt not in CUSUM or not (all_modes or md in ('EXHAUSTION', 'IGNITION')):")],
    'DUP': [("self.dupf.add(fid); continue", "self.dupf.add(fid)")],
    'TWOSIDES': [("if len({f['up'] for f in good}) > 1:", "if False:")],
    'KINDSWAP': [("KIND = {'CUSUM': 'CUSUM', 'CUSUM_W30': 'W_THIRTY', 'CUSUM_W40': 'W_FORTY'}", "KIND = {'CUSUM': 'CUSUM', 'CUSUM_W30': 'W_FORTY', 'CUSUM_W40': 'W_THIRTY'}"),
                 ("return 'W_THIRTY' if fid.endswith('_w30') else ('W_FORTY' if fid.endswith('_w40') else 'CUSUM')",
                  "return 'W_FORTY' if fid.endswith('_w30') else ('W_THIRTY' if fid.endswith('_w40') else 'CUSUM')")],
    'SUFFIX': [("kd = KIND[tt] if fid_kind(fid) == KIND[tt] else None", "kd = KIND[tt]")],
    'TWINCOIN': [("tw[(c, t)] = tw.get((c, t), 0) + 1", "tw[t] = tw.get(t, 0) + 1"), ("f['twins'] = tw[(f['coin'], f['t'])]", "f['twins'] = tw[f['t']]")],
    'TWINSECOND': [("tw[(c, t)] = tw.get((c, t), 0) + 1", "tw[(c, t // US)] = tw.get((c, t // US), 0) + 1"),
                   ("f['twins'] = tw[(f['coin'], f['t'])]", "f['twins'] = tw[(f['coin'], f['t'] // US)]")],
    'JOINORDER': [("fs = sorted(fs, key=lambda f: f['fid'])", "fs = list(fs)")],
    'JOINFLAG': [("fl = 'DUPLICATE_ROW' if any(f['fid'] in F.dupf for f in fs) else ''", "fl = 'DUPLICATE_ROW' if fs[0]['fid'] in F.dupf else ''")],
    'FIDDROP': [("fl = sorted(set([x for x in r[6].split(',') if x] + ['fid=' + str(r[0])]))", "fl = sorted(set([x for x in r[6].split(',') if x]))")],
    'FIDEMPTY': [("fl = sorted(set([x for x in r[6].split(',') if x] + ['fid=' + str(r[0])]))",
                  "fl = sorted(set([x for x in r[6].split(',') if x] + ([] if r[2] is None else ['fid=' + str(r[0])])))")]}


def broken(name):
    """a copy of prod_SIDE_v2 with the break NAME in its source (each old line must be there)"""
    src = open(S.__file__).read()
    for old, new in BREAKS[name]:
        if src.count(old) < 1:
            raise SystemExit('BREAK %s: the line %r is not in the producer' % (name, old))
        src = src.replace(old, new)
    mod = types.ModuleType('prod_SIDEv2_broken_' + name); mod.__file__ = S.__file__
    exec(compile(src, S.__file__, 'exec'), mod.__dict__)
    return mod


def pairs(cell):
    return {k.strip(): v.strip() for k, _, v in (x.partition('=') for x in cell.split(';') if x.strip())}


def sub(cell):
    out = {}
    for x in cell.split(';'):
        if ':' not in x:
            continue
        sid, _, rest = x.strip().partition(':')
        for kv in rest.split(','):
            k, _, v = kv.partition('=')
            out[(sid.strip(), k.strip())] = v.strip()
    return out


def shown(r):
    return 'EMPTY:' + r[5] if r[5] else str(r[2])


def digest(out, man):
    h = hashlib.sha256(man.encode())
    for name in sorted(out):
        h.update(repr((name, out[name])).encode())
    return h.hexdigest()[:16]


def plant_fids(case, pl):
    """the fids of the plant's engine EXHAUSTION fires of D, in the planter's form (plant_Y_v4._eng_line), one per fire (a repeat is one)"""
    Q = PL.parse(case['plant'])
    if Q['lists'].get(('E', 'D'), '') in ('none', 'empty'):
        return []
    a = Decimal(RD.d0_us(pl['D'])) / Decimal(RD.US); out = set()
    for f in Q['fires']:
        t = Decimal(pl['m']) / Decimal(RD.US) + f['t']
        if f['L'] == 'E' and f['mode'] == 'EXH' and a <= t < a + 86400:
            out.add('%s_%d%s' % (f['coin'], int(t), '' if f['stream'] == 'base' else '_' + f['stream']))
    return sorted(out)


def day_check(cid, case, pl, P, kw):
    """rules 9 and 13 on day(): the fires of the plant keyed by fid, one fid word per row, each row equal to at(its t, fid=<its key>)"""
    F = []
    try:
        out, man = P.day(pl['D'], **kw)
    except Exception as x:
        return ['%s DAY: day() crashed: %s: %s' % (cid, type(x).__name__, x)]
    if sorted(out) != ALLNAMES:
        F.append('%s DAY: the names are %s' % (cid, sorted(out)))
    want = plant_fids(case, pl)
    for s in S.NAMES:
        keys = sorted(str(r[0]) for r in out.get(s, []))
        if keys != want:
            F.append('%s FID %s: the rows are keyed %s, the plant has the fires %s' % (cid, s, keys, want))
    seen = {}
    for n in sorted(out):
        for r in out[n]:
            f = [x for x in (r[6] or '').split(',') if x.startswith('fid=')]
            if f != ['fid=' + str(r[0])]:
                F.append('%s FID %s: the row of %s carries %s' % (cid, n, r[0], f or 'no fid'))
            if (r[0], r[1]) not in seen:
                seen[(r[0], r[1])] = P.at(r[1], '?', fid=r[0], **kw)[0]
            g = seen[(r[0], r[1])][n]
            mine = (r[1], r[2], r[3], bool(r[4]), r[5], sorted(x for x in (r[6] or '').split(',') if x and not x.startswith('fid=')))
            theirs = (g[1], g[2], g[3], bool(g[4]), g[5], sorted(x for x in (g[6] or '').split(',') if x))
            if mine != theirs:
                F.append('%s DAY %s %s: day() gives %s, at(fid) gives %s' % (cid, n, r[0], mine, theirs))
    return F


def one(job, P=None):
    """one case through the producer P (prod_SIDE_v2, or a broken copy): its differences from the hand answers"""
    P = P or S; case, pl = job; cid = case['case']; F = []
    tg = list(S.NAMES) if case['targets'].strip() == 'ALL' else [t.strip() for t in case['targets'].split(';') if t.strip()]
    ans, fl, st, va = pairs(case['answers']), pairs(case['flags']), sub(case['stamps']), sub(case['variants'])
    coin = (case['coin'].strip() or 'ETH').split(':')[0]; m = pl['m']
    kw = dict(forensics=pl['forensics'], packs=pl['packs'], expected=pl['expected'])
    try:
        got, man = P.at(pl['fire'], coin, **kw)
    except RD.ChecksumError:
        F = ['%s %s: the answer is %s, the producer REFUSED' % (cid, t, ans.get(t)) for t in tg if ans.get(t) != 'REFUSED']
        try:
            P.day(pl['D'], **kw); F.append('%s DAY: at() refused, day() did not' % cid)
        except RD.ChecksumError:
            pass
        return cid, F
    except Exception as x:
        return cid, ['%s: the producer crashed: %s: %s' % (cid, type(x).__name__, x)]
    for t in tg:
        r = got.get(t); g = shown(r) if r else 'NO ROW'
        if g != ans.get(t):
            F.append('%s %s: the answer is %s, the producer gives %s' % (cid, t, ans.get(t), g))
        want = sorted(x for x in fl.get(t, '').split(',') if x); have = sorted(x for x in (r[6] if r else '').split(',') if x)
        if want != have:
            F.append('%s %s: the flags are %s, the producer gives %s' % (cid, t, want, have))
        for (sid, k), v in st.items():
            if sid == t and r:
                h = ('%g' % ((r[3] - m) / 1e6)) if k == 'known_at' else str(bool(r[4])).lower()
                if h != v.lower() and not (k == 'known_at' and float(h) == float(v)):
                    F.append('%s %s: %s is %s, the producer gives %s' % (cid, t, k, v, h))
        for (sid, k), v in va.items():
            if sid == t:
                vr = got.get(t + VAR[k])
                if vr is None or shown(vr) != v:
                    F.append('%s %s: the variant %s is %s, the producer gives %s' % (cid, t, k, v, shown(vr) if vr else 'NO ROW'))
    return cid, F + day_check(cid, case, pl, P, kw)


def t1(a):
    t0 = time.time()
    f = max(glob.glob(os.path.join(REG, 'EDGES_SIDE_V*.tsv')), key=lambda p: int(re.search(r'_V(\d+)\.tsv$', p).group(1)))
    cases = [c for c in PL.cases(f) if not a.case or c['case'] in a.case.split(',')]
    os.makedirs(a.root, exist_ok=False)
    plants = [PL.plant(c, a.root, cache=os.path.join(a.root, '_cache')) for c in cases]
    t1_ = time.time(); jobs = list(zip(cases, plants))
    if a.workers > 1:
        with Pool(a.workers) as p:
            res = p.map(one, jobs, chunksize=1)
    else:
        res = [one(j) for j in jobs]
    bad = [x for cid, F in res for x in F]
    for x in bad:
        print(x)
    print('T1 SIDE: %d cases planted (%.1f s) and run through prod_SIDE_v2 %s from %s (at() at the fire; day() and the fid form on every case): %s (%.1f s)' % (
        len(cases), t1_ - t0, SSHA, os.path.basename(f), 'PASS' if not bad else 'FAIL (%d)' % len(bad), time.time() - t0), flush=True)
    nc = 0; names = sorted(BREAKS) if a.breaks == 'ALL' else [x for x in (a.breaks or '').split(',') if x]
    for name in names:
        tb = time.time(); mod = broken(name); res = [one(j, mod) for j in jobs]; F = [x for cid, FF in res for x in FF]
        for x in F[:4]:
            print('  ' + x)
        print('BREAK %s: %s (%d failures in %d cases; %.1f s)' % (name, 'CAUGHT' if F else 'NOT CAUGHT', len(F), len({cid for cid, FF in res if FF}), time.time() - tb), flush=True)
        nc += bool(F)
    if names:
        print('BREAKS SIDE: %d of %d caught' % (nc, len(names)))
    return bad, len(names) - nc


def t3(a):
    """T3, T4, T5, T6 on the real day a.t3"""
    import oracle_SIDE_v3 as O
    import paths_v1 as PT
    import prod_stamper_v2 as ST
    D = a.t3; kw = dict(packs=a.packs) if a.packs else {}
    t0 = time.time(); out, man = S.day(D, **kw); td1 = time.time() - t0
    print('day(%s) of prod_SIDE_v2 %s: %d names, %d rows, %.2f s; sources:\n%s' % (D, SSHA, len(out), sum(len(v) for v in out.values()), td1, man), end='', flush=True)
    R, files = O.real(D, PT.FOR); nf = {L: len(R[L][1]) for L in R}
    print('the reading of the raw files apart: engine %s, replay %s; fires: engine EXHAUSTION %d, replay %d, engine every mode %d' % (
        files['engine'], files['replay'], nf['value'], nf['replay_off'], nf['all_modes_off']))
    per, n, diff, fidbad = {}, 0, [], []
    for k, s in enumerate(S.NAMES):
        for L in ('value', 'replay_off', 'all_modes_off'):
            name = s if L == 'value' else '%s.%s' % (s, L); rows = out[name]; want = O.real_rows(R, L, k)
            if [str(r[0]) for r in rows] != list(want):
                per[name] = per.get(name, 0) + 1; diff.append('%s: %d rows, the reading %d fires (or another order)' % (name, len(rows), len(want)))
            for r in rows:
                n += 1
                if [x for x in r[6].split(',') if x.startswith('fid=')] != ['fid=' + str(r[0])]:
                    fidbad.append('%s %s: flags %r' % (name, r[0], r[6]))
                w = want.get(str(r[0]))
                mine = (shown(r), sorted(x for x in r[6].split(',') if x and not x.startswith('fid=')), r[1], r[3], bool(r[4]))
                if mine != ((w[0], sorted(w[1]), w[2], w[2], False) if w else None):
                    per[name] = per.get(name, 0) + 1
                    if per[name] <= 5:
                        diff.append('%s %s: producer %s, reading %s' % (name, r[0], mine, w))
    for x in diff + fidbad[:10]:
        print(x)
    print('T3 SIDE %s: %d values (4 settings x (%d engine EXHAUSTION fires + %d replay fires + %d engine fires of every mode)) of prod_SIDE_v2 %s against oracle_SIDE_v3.real(): %s' % (
        D, n, nf['value'], nf['replay_off'], nf['all_modes_off'], SSHA, 'ALL EQUAL' if not per else 'DIFFER %s' % per))
    print('FID SIDE %s: %d rows, each with one flag fid=<its key>, the keys the raw files\' fids in their order: %s' % (D, n, 'PASS' if not fidbad and not per else 'FAIL (%d)' % len(fidbad)))
    import prod_SIDE_v1 as V1
    o1, m1 = V1.day(D, **kw); d1 = [nm for nm in sorted(o1) if [tuple(r) for r in o1[nm]] != [tuple(r[:6]) + (','.join(x for x in r[6].split(',') if x and not x.startswith('fid=')),) for r in out[nm]]]
    print('V1 SIDE %s: S01, S02 and their 4 variants of prod_SIDE_v2 (the fid word aside) against prod_SIDE_v1.day(): %d names, %d rows: %s; the manifests %s' % (
        D, len(o1), sum(len(v) for v in o1.values()), 'SAME' if not d1 else 'DIFFER %s' % d1, 'SAME' if m1 == man else 'DIFFER'))
    import prod_Y3_v4 as Y3
    oy, my = Y3.day(D, **kw); yk = sorted(str(r[0]) for r in oy['S01']); sk = sorted(str(r[0]) for r in out['S01'])
    print('Y3 SIDE %s: the fids of SIDE (%d) against prod_Y3_v4 S01\'s fire rows (%d): %s' % (D, len(sk), len(yk), 'SAME' if sk == yk else 'DIFFER: %d only in SIDE, %d only in Y3' % (len(set(sk) - set(yk)), len(set(yk) - set(sk)))))
    cnt = lambda name: dict(sorted({v: sum(1 for r in out[name] if shown(r) == v) for v in {shown(r) for r in out[name]}}.items()))
    print('T6 SIDE %s: fires %d; S03 %s; S01 %s; S04 %s; rows per name %s' % (D, len(out['S01']), cnt('S03'), cnt('S01'), cnt('S04'), {nm: len(out[nm]) for nm in sorted(out)}))
    t0 = time.time(); ns = nb = ne = age = 0
    for name, rows in out.items():
        for x in S.stamp_rows(name, rows, man, D):
            ns += 1; ne += x['value'] is None; age += x['age_at_entry'] not in (None, 0, 0.0)
            nb += not (x['producer'] and x['source'] and x['as_of'] and x['known_at'] and x['max_staleness'] == 0 and x['stale'] is False
                       and (x['value'] is None) == (x['empty_reason'] is not None) and x['known_at'] <= x['as_of'] and 'fid=' in x['flags'])
    ref = 0
    for b in (dict(value=1, empty_reason='NO_FILE', known=0), dict(value=1, empty_reason=None, known=2)):
        try:
            ST.stamp('x', b['value'], S.PRODUCER, [], 1, b['known'], None, 0, False, b['empty_reason'])
        except ValueError:
            ref += 1
    print('T4 SIDE %s: %d values stamped, %d faults, %d empty with a reason and no value, %d ages at entry not 0; the stamper refused %d of 2 planted faults (%.1f s): %s' % (
        D, ns, nb, ne, age, ref, time.time() - t0, 'PASS' if not nb and not age and ref == 2 else 'FAIL'))
    h1 = digest(out, man); t0 = time.time(); out2, man2 = S.day(D, **kw); td2 = time.time() - t0; h2 = digest(out2, man2)
    print('T5 SIDE %s: day() twice: %s and %s (%.2f s and %.2f s): %s' % (D, h1, h2, td1, td2, 'SAME' if h1 == h2 else 'DIFFERENT'))
    return bool(per or fidbad or d1 or sk != yk or nb or age or ref != 2 or h1 != h2)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root'); ap.add_argument('--workers', type=int, default=2); ap.add_argument('--case')
    ap.add_argument('--breaks'); ap.add_argument('--t3'); ap.add_argument('--packs')
    a = ap.parse_args()
    if a.t3:
        sys.exit(1 if t3(a) else 0)
    if not a.root:
        ap.error('--root or --t3')
    bad, missed = t1(a)
    sys.exit(1 if bad or missed else 0)


if __name__ == '__main__':
    main()
