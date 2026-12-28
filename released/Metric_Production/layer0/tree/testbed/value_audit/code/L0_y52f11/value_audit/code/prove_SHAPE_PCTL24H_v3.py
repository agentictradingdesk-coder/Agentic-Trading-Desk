#!/usr/bin/env python3
"""prove_SHAPE_PCTL24H_v3.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258.
EDITION 3 = edition 2 (prove_SHAPE_PCTL24H_v2.py cee9da023e80a073) with ONLY: the input layer edition 3 (prod_SHAPE_INPUT_v3: A1 through the loader, A1 read
at the minute ends); real_rows() through edition_loader_v1 (A = EL.load('A1')) keeping the minute-end rows; the reading loaded by the
file its card names (a constant name in the load itself), code/oracle_SHAPE_PCTL24H_v2.py 7810fa84fd1b024c, in place of the newest by glob (DB2's import guard names every load). The build
chain (work_A1E/sh2_common_v4.py) uses its fr_row(), FRX, PRODM and digest(), unchanged. Its T1 harness (load(), BREAKS) is edition 2's,
unchanged. EDITION 2 FOLLOWS.
prove_SHAPE_PCTL24H_v2.py (A1E for the JUDGE, 6 Oct 2026, board 2f). PAPER F258. = prove_SHAPE_PCTL24H_v1.py (5fff72e3de7aa625) with ONLY
A1's edition changed in the input rows of its cases and of T3: the input layer prod_SHAPE_INPUT_v2 (a1_rows, a1_fire through
prod_A1_v2.py c9f813ba60f4ac20, CARD_A1_V4.md rule 16) and real_rows through prod_A1_v2. The producer it runs, loaded with
prod_SHAPE_INPUT_v1 as the producer imports it, the breaks, the cases' file (the newest EDGES_SHAPE_PCTL24H_V<n>.tsv) and the rest
unchanged. EDITION BEFORE:
prove_SHAPE_PCTL24H_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. Edition 1 = prove_SHAPE_BURST_v1.py (6c03913cc936bb4f) for PCTL24H: the producer import, the reading, its own breaks; everything else word for word. prove_SHAPE_BURST_v1.py: Edition 1 = prove_SHAPE_SLOPE_v1.py (128a6a2b3cce8e16) for BURST: the producer import, the variant V-NEWEST, the read at a fire handed the input's own read at e (A1 at()), the count settings, its own breaks, T3 per value and count with the at(e) reads checked against the reading, and one plant cache shared by the runs (the scratch disk is shared and near full). STEP 3 (test) of SHAPE_PCTL24H, a copy of prove_A1_v2.py (planting
first, one case after the other, the producer in parallel) for a shape producer: T1, every edge case of the newest
registers/EDGES_SHAPE_PCTL24H_V<n>.tsv through prod_SHAPE_PCTL24H_v1.py. A case with A1 underneath is planted as raw liquidation files
(plant_A1_v1.py, a new folder per case under --root, outside every connected folder; the shape items in:, mins:, prev: read here, mins:
expanded into A1 rows) and its input rows come from A1's day() of D and D-1 (at() at a fire) through prod_SHAPE_INPUT_v1; a series case
builds the input rows straight from its values. A case read at m takes the row of minute m from the day call, a case at a fire the call at
a moment; a changed file must stop it (REFUSED). For every setting the case is about, the producer's value, flags, stated stamps (known_at
in seconds from m, stale) and stated variants must equal the hand answers (which edges_check_shape_v1.py matched with the independent
reading oracle_SHAPE_PCTL24H_v1.py). --break <id> changes one rule of the producer in memory first (the run must then FAIL).
--real <D> runs T3 (every row of the 8 test inputs against the reading on the same rows), T4 (stamps), T5 (same bytes) and times day().
  python3 prove_SHAPE_PCTL24H_v1.py --root $HOME/judge_scratch/plants_SH_PCTL24H_<run> [--workers 3] [--case E7] [--break B1]
  python3 prove_SHAPE_PCTL24H_v1.py --real 20260917 [--workers 3]"""
import argparse, csv, glob, hashlib, importlib.util, io, os, re, sys, time, types
from decimal import Decimal
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_A1_v1 as PL
import prod_reader_liquidations_v6 as RD
import prod_SHAPE_INPUT_v3 as I                                       # edition 3: the input layer edition 3
KIND = 'PCTL24H'; PROD = 'prod_SHAPE_PCTL24H_v1'
REG = os.path.join(HERE, '..', 'registers')
VAR = {'V-NEWEST': '.with_newest_off'}
VARS_T3 = '.with_newest_off'                                      # the variant T3 compares beside each value
CACHE = os.path.expanduser('~/judge_scratch/plants_SH_cache')    # one cache of background trades files for every run
TESTS = ['ef_liq_long_5s', 'ef_liq_short_5s', 'ef_liq_long_30s', 'ef_liq_short_30s', 'ef_liq_long_60s', 'ef_liq_short_60s',
         'ef_dl_liq_min_usd', 'ef_dl_liq_min_short_usd']
MARKET_IN = ('ef_dl_liq_min_usd', 'ef_dl_liq_min_short_usd')
BREAKS = {'B1': ('a base value equal to F counted as below (rule 7)', PROD, [('b = bisect.bisect_left(base, f)', 'b = bisect.bisect_right(base, f)')]),
          'B2': ('the base holds the fire value own minute end (rule 4)', PROD, [('S, KA, i, base, True)', 'S, KA, i, sorted(base + [S.val[i]]), True)'), ('for t in range(BASE_FROM, hi) if S.ok[t])', 'for t in range(BASE_FROM, hi + (1 if on_minute else 0)) if S.ok[t])')]),
          'B3': ('the base starts at 00:00 of D-1 (rule 4)', PROD, [('BASE_FROM = N ', 'BASE_FROM = 0 ')]),
          'B4': ('rounding half to even (rule 8)', 'prod_SHAPE_INPUT_v1', [('rounding=ROUND_HALF_UP)', "rounding='ROUND_HALF_EVEN')")]),
          'B5': ('known_at of the fire value alone (rule 10)', PROD, [('k = fka if ka is None else max(fka, ka)', 'k = fka')])}


def load(brk=None):
    """the producer module, with one rule changed in memory when brk is given (every line of the rule changed)"""
    mods = {}
    for name in ('prod_SHAPE_INPUT_v1', PROD):
        src = open(os.path.join(HERE, name + '.py')).read()
        if brk and BREAKS[brk][1] == name:
            for old, new in BREAKS[brk][2]:
                assert src.count(old) >= 1, (brk, old)
                src = src.replace(old, new)
        m = types.ModuleType(name); m.__file__ = os.path.join(HERE, name + '.py'); sys.modules[name] = m
        exec(compile(src, m.__file__, 'exec'), m.__dict__); mods[name] = m
    return mods[PROD]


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


def split(plant):
    """the shape items of a plant (read here, apart from the reading): A1's plant, the input, the series, the fire value, D-1 given"""
    a1, inp, series, fire, prev = [], 'ef_dl_liq_min_usd', None, None, True
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        if f[0] == 'in':
            inp = f[1]
        elif f[0] == 'mins':
            vs = f[3].split(',')
            for i, v in enumerate(vs):
                k = len(vs) - 1 - i
                if Decimal(v) != 0:
                    a1.append('liq:x%s%s%d:%s:T:%d:%s:1:%s' % (f[1], f[2], k, f[1], -60 * k - 2, f[2], v))
        elif f[0] == 'series':
            series = f[1].split(',')
        elif f[0] == 'fire':
            fire = f[1]
        elif f[0] == 'prev':
            prev = False
        else:
            a1.append(it)
    return '; '.join(a1), inp, series, fire, prev


def series_rows(series, who, d0, m, fire, fire_at, minute_end_input):
    """the input rows of a series case: the series at m - (n-1) min, ..., m (no other row), and the read at the fire"""
    rows = {}
    for i, x in enumerate(series):
        P = m - (len(series) - 1 - i) * I.MIN
        if x.startswith('E-'):
            rows[P] = (who, P, None, P, x[2:] in ('TRADES_HOLE', 'THIN_FEED'), x[2:], '')
        else:
            rows[P] = (who, P, Decimal(x), P, False, None, '')
    D = [r for P, r in sorted(rows.items()) if P >= d0]; Dp = [r for P, r in sorted(rows.items()) if P < d0]
    fr = None
    if fire_at is not None:
        if minute_end_input or fire_at == m:
            fr = rows.get(m)
        elif fire is not None:
            fr = (who, fire_at, None, fire_at, fire[2:] in ('TRADES_HOLE', 'THIN_FEED'), fire[2:], '') if fire.startswith('E-') else (who, fire_at, Decimal(fire), fire_at, False, None, '')
    return D, Dp, fr


def one(job):
    case, pl = job; cid = case['case']; F = []; SH = PRODM
    tg = [s['setting'] for s in SH.SET] if case['targets'].strip() == 'ALL' else [t.strip() for t in case['targets'].split(';') if t.strip()]
    ans, fl, st, va = pairs(case['answers']), pairs(case['flags']), sub(case['stamps']), sub(case['variants'])
    a1p, inp, series, fire, prev = split(case['plant']); m, D = pl['m'], pl['D']
    who = 'MARKET' if inp in MARKET_IN else (case['coin'].strip() or (pl['roster'][0] if pl['roster'] else 'BTC'))
    try:
        if series is not None:
            rows, rows_prev, fr = series_rows(series, who, pl['d0'], m, fire, pl['fire'], inp in MARKET_IN); man = 'SERIES\n'
            rows_prev = rows_prev if prev else None
        else:
            kw = dict(store=pl['store'], forensics=pl['forensics'], workers=1, expected=pl['expected'])
            rows, rows_prev, man = I.a1_rows(inp, D, prev and (PREV_ALWAYS or (m - pl['d0']) // I.MIN <= 60), **kw)   # D-1 only where a window can reach it
            fr = I.a1_fire(inp, pl['fire'], who, **kw)[0] if (pl['fire'] is not None and NEED_FIRE) else None
        if pl['fire'] is None:
            out, _ = SH.day(D, inp, rows, rows_prev, man)
            pick = lambda name: next((r for r in out.get(name, []) if r[0] == who and r[1] == m), None)
            count = lambda name: sum(1 for r in out.get(name, []) if r[0] == who)
        else:
            got, _ = (SH.at(pl['fire'], who, inp, rows, rows_prev, man) if not NEED_FIRE else SH.at(pl['fire'], who, inp, rows, rows_prev, fr, man))
            pick = lambda name: got.get(name)
            count = lambda name: 1
    except RD.ChecksumError:
        return cid, ['%s %s: the answer is %s, the producer REFUSED' % (cid, t, ans.get(t)) for t in tg if ans.get(t) != 'REFUSED']
    except Exception as x:                                       # a break that makes the producer raise fails the case
        return cid, ['%s: the producer raised %s: %s' % (cid, type(x).__name__, x)]
    for t in tg:
        a = ans.get(t, '')
        if a.startswith('rows='):
            if str(count(t)) != a[5:]:
                F.append('%s %s: %s, the producer wrote %d rows' % (cid, t, a, count(t)))
            continue
        row = pick(t); g = shown(row) if row else 'NO ROW'
        if g != a:
            F.append('%s %s: the answer is %s, the producer gives %s' % (cid, t, a, g))
        if row:
            want = sorted(x for x in fl.get(t, '').split(',') if x); have = sorted(x for x in row[6].split(',') if x)
            if want != have:
                F.append('%s %s: the flags are %s, the producer gives %s' % (cid, t, want, have))
            for (sid, k), v in st.items():
                if sid == t:
                    h = ('%g' % ((row[3] - m) / 1e6)) if k == 'known_at' else str(bool(row[4])).lower()
                    if h != v.lower() and not (k == 'known_at' and float(h) == float(v)):
                        F.append('%s %s: %s is %s, the producer gives %s' % (cid, t, k, v, h))
        for (sid, k), v in va.items():
            if sid == t:
                vr = pick(t + VAR[k])
                if vr is None or shown(vr) != v:
                    F.append('%s %s: the variant %s is %s, the producer gives %s' % (cid, t, k, v, shown(vr) if vr else 'NO ROW'))
    return cid, F


def placed(case, root):
    """plant one case: A1's files for an A1 case; for a series case only its day, m and fire"""
    a1p, inp, series, fire, prev = split(case['plant'])
    if series is None:
        return PL.plant(dict(case, plant=a1p), root, cache=CACHE)
    P = PL.parse(a1p); D = PL.DAY; d0 = PL.d0_of(D); hh, mm = P['m'].split(':'); m = d0 + (int(hh) * 60 + int(mm)) * I.MIN
    at = (case.get('at') or 'm').strip(); fa = m + int(Decimal(at[5:]) * I.US) if at.startswith('fire+') else None
    return dict(case=case['case'], D=D, d0=d0, m=m, fire=fa, roster=[], expected={})


NEED_FIRE = True
PREV_ALWAYS = False
PRODM = None


def oracle():
    om = os.path.join(HERE, 'oracle_SHAPE_PCTL24H_v2.py')                                   # edition 3: the reading its card names (sha16 7810fa84fd1b024c), by name
    spec = importlib.util.spec_from_file_location('oracle_shape', os.path.join(HERE, 'oracle_SHAPE_PCTL24H_v2.py')); O = importlib.util.module_from_spec(spec); spec.loader.exec_module(O)
    return O, om


def digest(out):
    return hashlib.sha256(repr(sorted(out.items())).encode()).hexdigest()[:16]


T3DIR = os.path.expanduser('~/judge_scratch/plants_SH_T3')          # A1's rows of the real day, shared by the five kinds
T3OUT = T3DIR                                                    # where the per-input lines go (--t3out)


def real_rows(D, workers):
    """A1's day rows of D and D-1 for the 8 test inputs, once, into the T3 folder (shared by the five shape kinds)"""
    import pickle, edition_loader_v1 as EL
    A = EL.load('A1')                                                  # edition 3: A1 through the one loader
    os.makedirs(T3DIR, exist_ok=True); p = os.path.join(T3DIR, 'rows_%s.pkl' % D)
    t0 = time.time(); out, man = A.day(D, workers=workers); outp, manp = A.day(I.shift(D, -1), workers=workers)
    keep = {inp: (I.minute_rows(out[I.a1_setting(inp)[0]]), I.minute_rows(outp[I.a1_setting(inp)[0]])) for inp in TESTS}   # edition 3: the minute ends
    with open(p, 'xb') as f:
        pickle.dump(dict(rows=keep, man=man, manp=manp), f)
    print('A1 day rows of %s and %s for the 8 test inputs: %.1f s, %s' % (D, I.shift(D, -1), time.time() - t0, p))


def t3_chunk(job):
    """for some coins: the reading's own loop on the real rows (oracle real_day) and the stamps of their rows (T4): the rows that
    differ, how many were checked, how many stamped and how many stamps were bad"""
    inp, D, rows, rows_prev, out, who_list, mt = job; O, om = oracle(); ix = O.index(rows, rows_prev); diffs = []; n = 0; d0 = I.d0_of(D)
    for who in who_list:
        want = O.real_day(ix, who, d0, PRODM.SET)
        for s in PRODM.SET:
            sid = s['setting']; mine_rows = [r for r in out[sid] if r[0] == who]
            vv = [r for r in out.get(sid + VARS_T3, []) if r[0] == who] if VARS_T3 else []
            if len(mine_rows) != len(want[sid]):
                diffs.append('%s %s %s: the producer has %d rows, the reading %d' % (inp, sid, who, len(mine_rows), len(want[sid])))
            for k, (r, got) in enumerate(zip(mine_rows, want[sid])):
                n += 1
                mine = (shown(r), sorted(x for x in r[6].split(',') if x), r[3], bool(r[4]), shown(vv[k]) if vv else None)
                if mine != tuple(got):
                    diffs.append('%s %s %s %s: producer %s, reading %s' % (inp, sid, who, r[1], mine, got))
    stamped = bad4 = 0
    for name, rs in out.items():
        for x in PRODM.stamp_rows('ES.%s__%s:%s' % (inp, KIND, name), rs, mt, D):
            stamped += 1
            bad4 += (x['value'] is None) != (x['empty_reason'] is not None) or x['known_at'] > x['as_of']
    return n, diffs, stamped, bad4


def real(D, inp, workers):
    """T3, T4, T5, the at() reads and the time of day() for one test input; the line also goes to the T3 output folder"""
    import pickle
    t0 = time.time(); R = pickle.load(open(os.path.join(T3DIR, 'rows_%s.pkl' % D), 'rb')); SH = PRODM
    rows, rows_prev = R['rows'][inp]; mt = I.manifest(inp, R['man'], R['manp'])
    ta = time.time(); out, _ = SH.day(D, inp, rows, rows_prev, mt); tday = time.time() - ta; n = sum(len(v) for v in out.values())
    ws = I.whos(rows); chunks = [ws[k::workers] for k in range(workers)]; FRX['rows'] = (rows, rows_prev)
    jobs = [(inp, D, [r for r in rows if r[0] in cs], [r for r in rows_prev if r[0] in cs], {k: [r for r in v if r[0] in cs] for k, v in out.items()}, c, mt)
            for c, cs in ((c, set(c)) for c in chunks if c)]
    with Pool(workers) as p:
        pending = p.map_async(t3_chunk, jobs, chunksize=1)
        out2, _ = SH.day(D, inp, rows, rows_prev, mt)                                       # T5, while the workers read
        res = pending.get()
    h1, h2 = digest(out), digest(out2)
    checked = sum(r[0] for r in res); diffs = [d for r in res for d in r[1]]; stamped = sum(r[2] for r in res); bad4 = sum(r[3] for r in res)
    eq = tot = 0
    for hms in ('03:17:42', '09:00:00', '12:34:56.5', '18:01:01', '23:59:59'):
        h, mi, se = hms.split(':'); e = I.d0_of(D) + (int(h) * 3600 + int(mi) * 60) * I.US + int(Decimal(se) * I.US); m0 = e - (e - I.d0_of(D)) % I.MIN
        for who in ws[:1]:                                                                  # one coin per moment: each A1 at() reads every coin's files
            fr = I.a1_fire(inp, e, who)[0]
            got = SH.at(e, who, inp, rows, rows_prev, fr, mt)[0]
            for s in SH.SET:
                tot += 1; eq += got[s['setting']] == fr_row(out, s['setting'], who, m0, e, fr)
    line = '%s %s %s: rows %d; day() %.1f s; T5 %s %s %s; T3 %d rows checked, %d differ; T4 %d stamped, %d bad; at(e) %d of %d as expected (%.1f s)' % (
        KIND, D, inp, n, tday, h1, h2, 'SAME' if h1 == h2 else 'DIFFER', checked, len(diffs), stamped, bad4, eq, tot, time.time() - t0)
    print(line)
    for d in diffs[:8]:
        print('   ', d)
    os.makedirs(T3OUT, exist_ok=True)
    with open(os.path.join(T3OUT, '%s_%s_%s.txt' % (KIND, D, inp)), 'x') as f:
        f.write(line + '\n' + ''.join('    %s\n' % d for d in diffs))


def real_sum(D):
    import prod_stamper_v2 as ST
    L = [open(os.path.join(T3OUT, '%s_%s_%s.txt' % (KIND, D, inp))).readline().strip() for inp in TESTS]
    for l in L:
        print(l)
    for args in ((5, 'FEW_POINTS', 0), (5, None, 1)):
        try:
            ST.stamp('X:BTC', args[0], [ST.__file__], [('S', 'x')], 10 ** 12, 10 ** 12 + args[2], None, 60, False, args[1], [])
            print('T4 stamper: NOT refused', args)
        except ValueError as e:
            print('T4 stamper refuses %s: %s' % ('a value beside a reason' if args[1] else 'a known_at after as_of', e))
    g = lambda pat: [int(re.search(pat, l).group(1)) for l in L]
    print('T3 %s %s: %d rows of the 8 test inputs checked against the reading, %d differ: %s; T4 %d stamped, %d bad; T5 %s; day() %.1f s for %d rows' % (
        KIND, D, sum(g(r'T3 (\d+) rows')), sum(g(r'checked, (\d+) differ')), 'PASS' if sum(g(r'checked, (\d+) differ')) == 0 else 'FAIL',
        sum(g(r'T4 (\d+) stamped')), sum(g(r'stamped, (\d+) bad')), 'PASS' if all('SAME' in l for l in L) else 'FAIL',
        sum(float(re.search(r'day\(\) ([\d.]+) s', l).group(1)) for l in L), sum(g(r'rows (\d+);'))))


def fr_row(out, sid, who, m0, e, fr):
    """the reading's row for a read at e on real rows: the fire value is the input's own read at e (fr), the base the day rows"""
    if 'O' not in FRX:
        FRX['O'] = oracle()[0]
    O = FRX['O']; D = I.day_of(e); d0 = I.d0_of(D)
    if id(out) not in FRX:
        FRX[id(out)] = O.index(*FRX['rows'])
    ix = FRX[id(out)]
    s = next(x for x in PRODM.SET if x['setting'] == sid); tau = fr[1]
    r = O.answer_on(O.OS.row_point(fr), (tau - m0) / I.US, lambda t: ix.get((who, m0 + int(t) * I.US)), int(s['window_min']), s['kind'], (d0 - m0) / I.US)
    ka = tau if r['value'].startswith('EMPTY') else r['known_at']
    return (who, tau, None if r['value'].startswith('EMPTY') else (int(r['value']) if s['kind'] == 'count' else Decimal(r['value'])), ka, bool(r['stale']), r['value'][6:] if r['value'].startswith('EMPTY') else None, ','.join(r['flags']))


FRX = {}


def main():
    global PRODM, T3OUT
    ap = argparse.ArgumentParser(); ap.add_argument('--root'); ap.add_argument('--workers', type=int, default=3); ap.add_argument('--case')
    ap.add_argument('--break', dest='brk'); ap.add_argument('--real'); ap.add_argument('--input'); ap.add_argument('--real-rows', dest='rr'); ap.add_argument('--real-sum', dest='rs'); ap.add_argument('--t3out')
    a = ap.parse_args(); t0 = time.time(); PRODM = load(a.brk)
    if a.t3out:
        T3OUT = os.path.expanduser(a.t3out)
    if a.rr:
        return real_rows(a.rr, a.workers)
    if a.real:
        return real(a.real, a.input, a.workers)
    if a.rs:
        return real_sum(a.rs)
    f = max(glob.glob(os.path.join(REG, 'EDGES_SHAPE_%s_V*.tsv' % KIND)), key=lambda p: int(re.search(r'_V(\d+)\.tsv$', p).group(1)))
    cases = [c for c in PL.cases(f) if not a.case or c['case'] == a.case]
    os.makedirs(a.root, exist_ok=False)
    plants = [placed(c, a.root) for c in cases]
    t1 = time.time()
    with Pool(a.workers) as p:
        res = p.map(one, list(zip(cases, plants)), chunksize=1)
    bad = [x for cid, F in res for x in F]
    for x in bad:
        print(x)
    tag = (' with break %s (%s)' % (a.brk, BREAKS[a.brk][0])) if a.brk else ''
    print('T1 SHAPE_%s%s: %d cases planted (%.1f s) and run through %s from %s: %s (%.1f s)' % (KIND, tag, len(cases), t1 - t0, PROD, os.path.basename(f), 'PASS' if not bad else 'FAIL (%d)' % len(bad), time.time() - t0))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
