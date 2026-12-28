#!/usr/bin/env python3
"""prove_Y3_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prove_Y3_v3.py (89f8a55616ecaac7) for prod_Y3_v4 and
oracle_Y3_v4 (CARD_Y3_V8: S22 to S26, V-PRESENT, the fire id): the variant V-PRESENT ('.present_off'); THE FIRE ID CHECK on every case read
at m (rule 24: each fire setting of day() and its V-PRESENT rows hold one row per engine EXHAUSTION fire of D of the plant, keyed by its fid
in the planter's form <COIN>_<int t>[_w30|_w40], each row with exactly one flag word fid=<its key>, an empty row too); five breaks more:
SAMECOIN (rule 20), CROWDOTHER (rule 21), PRESENT (rules 3, 20 to 22), FIDEMPTY and FIDDROP (rule 24); T3 compares the 16 fire settings
and the 5 V-PRESENT rows at every fire (flags without the fid) and checks the fids against the raw file (FID line). Edition 3 follows.
prove_Y3_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prove_Y3_v2.py (895c2c9dda48663b) for prod_Y3_v3 and
oracle_Y3_v3 (S22, S23 dropped by the owner's ruling 5 of 5 Oct 2026): its T1, BREAK and T3 lines name the module that runs with its sha16;
T3 counts 11 fire settings. Edition 2's docstring follows.
prove_Y3_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = prove_Y3_v1.py on the owner's fire-list ruling (5 Oct 2026, 04:40 UTC):
the producer prod_Y3_v2, the planter plant_Y_v4 (engine bad rows), the reading oracle_Y3_v2 (T3 on the engine's raw layer2_fires files only);
no V-ENGINE; two breaks more: MODE (rule 1: the IGNITION rows counted as fires) and REPLAY (rule 17: the replay read as the value).
EDITION 1's docstring follows.
prove_Y3_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 3 (test) OF Y3 other_fires; a copy of prove_A1_v2.py (the producer
import, the variant names and the Y3 reads changed) with the breaks and the real day added.
T1 (--root): every case of the newest registers/EDGES_Y3_V<n>.tsv planted as real files (plant_Y_v1.py: the replay index and FIRES files, the
engine's layer2_fires, the roster; a new folder per case under --root, outside every connected folder; every case planted first, one after
the other) and run through prod_Y3_v1.py: at m, a minute setting is the MARKET row of minute end m from day() and a fire setting is at(m) for
the case's coin and side; at a fire, every setting is at(fire). A changed file must stop it (REFUSED). For every setting the case is about,
the producer's value, flags, stated stamps (known_at in seconds from m, stale) and stated variants (V-ENGINE '.engine_off', V-FIRE
'.fire_second_off') must equal the hand answers (which edges_check_v14.py has matched with oracle_Y3_v1.py).
BREAKS (--break NAME, with --root): one rule of the producer changed in its source text, in memory (every line the rule is written in), and
the cases run through that copy; each break must fail: EDGE (rule 3: (e - W, e] instead of [e - W, e)), GAP (rule 13: G + 1 s), HALF (rule
11: the share rounded down), DUP (rule 15: a repeated row counted each time), TYPES (rule 1: the engine's COIL and WHALE rows counted).
T3, T4, T5 (--t3 D): every setting at every fire of a real day D and at its 1,440 minute ends, the engine beside, against the independent
reading (oracle_Y3_v1.real() on the raw files, answer_abs()): value, known_at, stale and flags; every difference printed; then every value
through stamp_rows() (T4) and day() run a second time, the same hash (T5); the time of each day() run.
  python3 prove_Y3_v1.py --root <plants> [--workers 4] [--case E7] [--break EDGE]
  python3 prove_Y3_v1.py --t3 20260917 [--packs <folder>]"""
import argparse, csv, glob, hashlib, io, os, re, sys, time, types
from decimal import Decimal
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_Y_v4 as PL
import prod_Y3_v4 as Y
YSHA = hashlib.sha256(open(Y.__file__, 'rb').read()).hexdigest()[:16]
import prod_reader_fire_list_v1 as RD
REG = os.path.join(HERE, '..', 'registers')
VAR = {'V-FIRE': '.fire_second_off', 'V-PRESENT': '.present_off'}
PRESENT_CARD = ('S22', 'S23', 'S24', 'S25', 'S26')       # CARD_Y3_V8 rule 23
BREAKS = {'EDGE': [('range(bisect.bisect_left(self.ft, a), bisect.bisect_right(self.ft, b) if incl else bisect.bisect_left(self.ft, b))',
                    'range(bisect.bisect_right(self.ft, a), bisect.bisect_right(self.ft, b))')],
          'GAP': [('self.G = RD.NORMAL_GAP_S[kind] * US', 'self.G = (RD.NORMAL_GAP_S[kind] + 1) * US')],
          'HALF': [('.quantize(SHARE, rounding=ROUND_HALF_UP)', ".quantize(SHARE, rounding='ROUND_DOWN')")],
          'DUP': [("if b or pk['dup'][i]:", 'if b:')],
          'TYPES': [("tts[pk['trigger_type'][i]] not in CUSUM", "tts[pk['trigger_type'][i]] not in CUSUM + ('COIL', 'WHALE')")],
          'MODE': [("if modes[pk['mode'][i]] != 'EXHAUSTION':", "if modes[pk['mode'][i]] not in ('EXHAUSTION', 'IGNITION'):")],
          'REPLAY': [("return rd, {'E': FireList(rd, 'engine', D)}", "return rd, {'E': FireList(rd, 'replay', D)}")],
          'SAMECOIN': [("idx = [i for i in idx if L.fc[i] == coin]; v = len(idx)                                # M:r20_refire_the_fire_coin_any_side",
                        "v = len(idx)")],
          'CROWDOTHER': [("v = len({L.fc[i] for i in idx})                                                        # M:r21_crowd_distinct_coins_own_too",
                          "v = len({L.fc[i] for i in idx if L.fc[i] != coin})")],
          'PRESENT': [("idx = L.window(a, e, present)", "idx = L.window(a, e, True)")],
          'FIDEMPTY': [("fl = sorted(set([x for x in r[6].split(',') if x] + ['fid=' + str(fid)]))",
                        "fl = sorted(set([x for x in r[6].split(',') if x] + ([] if r[2] is None else ['fid=' + str(fid)])))")],
          'FIDDROP': [("fl = sorted(set([x for x in r[6].split(',') if x] + ['fid=' + str(fid)]))",
                       "fl = sorted(set([x for x in r[6].split(',') if x]))")]}


def broken(name):
    """a copy of prod_Y3_v1 with the break NAME in its source (each old line must be there)"""
    src = open(Y.__file__).read()
    for old, new in BREAKS[name]:
        if src.count(old) < 1:
            raise SystemExit('BREAK %s: the line %r is not in the producer' % (name, old))
        src = src.replace(old, new)
    mod = types.ModuleType('prod_Y3v4_broken_' + name); mod.__file__ = Y.__file__
    exec(compile(src, Y.__file__, 'exec'), mod.__dict__)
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


def plant_fids(case, pl):
    """the fids of the plant's engine EXHAUSTION fires of D, in the planter's form (plant_Y_v4._eng_line), one per fire (a dup is one fire)"""
    Q = PL.parse(case['plant'])
    if Q['lists'].get(('E', 'D'), '') in ('none', 'empty'):
        return []
    a = Decimal(RD.d0_us(pl['D'])) / Decimal(RD.US); out = set()
    for f in Q['fires']:
        t = Decimal(pl['m']) / Decimal(RD.US) + f['t']
        if f['L'] == 'E' and f['mode'] == 'EXH' and a <= t < a + 86400:
            out.add('%s_%d%s' % (f['coin'], int(t), '' if f['stream'] == 'base' else '_' + f['stream']))
    return sorted(out)


def fid_check(cid, case, pl, out, P):
    """rule 24 on the rows of day(): one row per fire of D, keyed by its fid, each with exactly one flag word fid=<its key>"""
    want = plant_fids(case, pl); F = []
    for n in [s['setting'] for s in P.FIRE_SET] + [x + '.present_off' for x in PRESENT_CARD]:
        rows = out.get(n, []); keys = sorted(str(r[0]) for r in rows)
        if keys != want:
            F.append('%s FID %s: the rows are keyed %s, the plant has the fires %s' % (cid, n, keys, want))
        for r in rows:
            f = [x for x in (r[6] or '').split(',') if x.startswith('fid=')]
            if f != ['fid=' + str(r[0])]:
                F.append('%s FID %s: the row of %s carries %s' % (cid, n, r[0], f or 'no fid'))
    return F


def one(job, P=None):
    """one case through the producer P (prod_Y3_v1, or a broken copy): its differences from the hand answers"""
    P = P or Y; case, pl = job; cid = case['case']; F = []
    S = [s['setting'] for s in P.SET]; MINS = {s['setting'] for s in P.MIN_SET}
    tg = S if case['targets'].strip() == 'ALL' else [t.strip() for t in case['targets'].split(';') if t.strip()]
    ans, fl, st, va = pairs(case['answers']), pairs(case['flags']), sub(case['stamps']), sub(case['variants'])
    m, D = pl['m'], pl['D']; coin, _, side = (case['coin'].strip() or 'ETH:up').partition(':'); side = side or 'up'
    kw = dict(forensics=pl['forensics'], packs=pl['packs'], expected=pl['expected'])
    try:
        if pl['fire'] is None:
            out, man = P.day(D, **kw); got, man2 = P.at(m, coin, side, **kw)
            pick = lambda name: (next((r for r in out.get(name, []) if r[1] == m), None) if name.split('.')[0] in MINS else got.get(name))
            count = lambda name: len(out.get(name, []))
            F += fid_check(cid, case, pl, out, P)                                   # rule 24 on every case read at m
        else:
            got, man = P.at(pl['fire'], coin, side, **kw)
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
    f = max(glob.glob(os.path.join(REG, 'EDGES_Y3_V*.tsv')), key=lambda p: int(re.search(r'_V(\d+)\.tsv$', p).group(1)))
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
    tag = 'BREAK %s' % a.brk if a.brk else 'T1 Y3'
    print('%s: %d cases planted (%.1f s) and run through prod_Y3_v4 %s from %s: %s (%.1f s)' % (tag, len(cases), t1_ - t0,
          YSHA + (' (broken: %s)' % a.brk if a.brk else ''), os.path.basename(f), 'PASS' if not bad else 'FAIL (%d)' % len(bad), time.time() - t0))
    return bad


def digest(out, man):
    h = hashlib.sha256(man.encode())
    for name in sorted(out):
        h.update(repr((name, out[name])).encode())
    return h.hexdigest()[:16]


def t3(a):
    """T3, T4, T5 on the real day a.t3"""
    import oracle_Y3_v4 as O
    import paths_v1 as PT
    import prod_stamper_v2 as ST
    D = a.t3; kw = dict(packs=a.packs) if a.packs else {}; d0 = RD.d0_us(D)
    t0 = time.time(); out, man = Y.day(D, **kw); td1 = time.time() - t0
    print('day(%s): %d names, %d rows, %.2f s; sources:\n%s' % (D, len(out), sum(len(v) for v in out.values()), td1, man), end='')
    rd = RD.FireListReader(**kw); pk = rd.pack('engine', D); nm = rd.names('engine', D)
    who = {str(pk['fid'][i]): (str(nm[i]), 'up' if pk['dir'][i] > 0 else 'down') for i in range(len(pk['fid']))}
    t0 = time.time(); P, M = O.real(D, PT.FOR); S = {s['setting']: s for s in Y.SET}
    nf = sum(1 for f in M['E']['fires'] if 0 <= f['t'] < 86400)
    diff, n, per = [], 0, {}; ofids = sorted(f['fid'] for f in M['E']['fires'] if 0 <= f['t'] < 86400); nfid = 0; fidbad = []
    for s in Y.SET:
        sid = s['setting']
        for name, L, pres in ((sid, 'E', False),) + (((sid + '.present_off', 'E', True),) if sid in PRESENT_CARD else ()):
            rows = out[name]
            if s['scope'] == 'fire' and len(rows) != nf:
                diff.append('%s: %d rows, the reading has %d fires of %s' % (name, len(rows), nf, D))
            if s['scope'] == 'fire':
                if sorted(str(r[0]) for r in rows) != ofids:
                    fidbad.append('%s: the rows are not keyed by the raw file\'s fids' % name)
                for r in rows:
                    nfid += 1
                    if [x for x in r[6].split(',') if x.startswith('fid=')] != ['fid=' + str(r[0])]:
                        fidbad.append('%s %s: flags %r' % (name, r[0], r[6]))
            for k, r in enumerate(rows):
                if s['scope'] == 'fire':
                    coin, side = who[r[0]]; e = Decimal(r[1] - d0) / Decimal(RD.US)
                else:
                    coin, side = None, 'up'; e = Decimal(k * 60)
                ov, oka, ost, ofl = O.answer_abs(P, M, s, e, coin, side, L, present=pres); n += 1
                mine = (shown(r), Decimal(r[3] - d0) / Decimal(RD.US), bool(r[4]), tuple(sorted(x for x in r[6].split(',') if x and not x.startswith('fid='))))
                if mine != (ov, Decimal(oka), bool(ost), tuple(ofl)):
                    per[name] = per.get(name, 0) + 1
                    if per[name] <= 5:
                        diff.append('%s %s e=%s: producer %s, reading %s' % (name, r[0], e, mine, (ov, oka, ost, ofl)))
    for x in diff:
        print(x)
    for x in fidbad[:10]:
        print(x)
    print('T3 Y3 %s: %d values (%d engine CUSUM EXHAUSTION fires x (16 fire settings + 5 V-PRESENT) and 1,440 minute ends x 10) against oracle_Y3_v4 on prod_Y3_v4 %s (%.1f s): %s' % (
        D, n, nf, YSHA, time.time() - t0, 'ALL EQUAL' if not per else 'DIFFER %s' % per))
    print('FID Y3 %s: %d fire rows, %d fids in the raw file of D; every fire row keyed by its fid with one flag fid=<its key>, the keys of every fire setting the raw fids: %s' % (
        D, nfid, len(ofids), 'PASS' if not fidbad else 'FAIL (%d)' % len(fidbad)))
    t0 = time.time(); ns, ne, age = 0, 0, 0
    for name, rows in out.items():
        st = Y.stamp_rows(name, rows, man, D); ns += len(st)
        for x in st:
            assert x['producer'] and x['source'] and x['as_of'] and x['known_at'] and x['max_staleness'] == 739, x
            assert (x['value'] is None) == (x['empty_reason'] is not None) and x['known_at'] <= x['as_of'], x
            ne += x['value'] is None; age += x['age_at_entry'] not in (None, 0, 0.0)
    ref = 0
    for bad in (dict(value=1, empty_reason='NO_FILE', known=0), dict(value=1, empty_reason=None, known=2)):
        try:
            ST.stamp('x', bad['value'], Y.PRODUCER, [], 1, bad['known'], None, 900, False, bad['empty_reason'])
        except ValueError:
            ref += 1
    print('T4 Y3 %s: %d values stamped, %d empty with a reason and no value, %d ages at entry not 0; the stamper refused %d of 2 planted faults (%.1f s): %s' % (
        D, ns, ne, age, ref, time.time() - t0, 'PASS' if age == 0 and ref == 2 else 'FAIL'))
    h1 = digest(out, man); t0 = time.time(); out2, man2 = Y.day(D, **kw); td2 = time.time() - t0; h2 = digest(out2, man2)
    print('T5 Y3 %s: day() twice: %s and %s (%.2f s and %.2f s): %s' % (D, h1, h2, td1, td2, 'SAME' if h1 == h2 else 'DIFFERENT'))
    return per or h1 != h2 or age or ref != 2 or fidbad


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
