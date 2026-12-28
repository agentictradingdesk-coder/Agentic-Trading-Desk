#!/usr/bin/env python3
"""d2d_rows_v1.py (D2D for the JUDGE, 6 Oct 2026, board item 15a, PAPER F258): THE ROWS of the day-to-day review. Read only.
It reads the built days' part files <folder>/<P>.tsv.gz of the final folders (6 to 19 Jul <D>_r3, 20 Jul 20260720_r2, 21 Jul
20260721_r4; each row: name, coin, as_of_us, value, known_at_us, stale, empty_reason, flags) and measures, for the flags of
FLAG_HISTORY.tsv (d2d_series_v1.py, checked by its sha16), the inputs the cards name, row by row. Nothing is written into a day.
  H  HEALTH's counts measured on its input <P>.<S> of each flagged HEALTH name, on every day the input is built (CARD_HEALTH_V5.md
     1881fe975f642393 rules 2, 5, 6, 7, lines 249 to 255): at the 1,440 minute ends of the day, coverage (with a value: no empty
     reason; 0 is a value), zero (the value 0; a word is never 0), zero_share (zero / coverage, 4 decimals, half up), stale (stale 1),
     stale_or_empty (empty or stale, each once), longest_gap (the most minute ends in a row without a value), empty by reason; a minute
     end with no row counts as without a value and empty (named 'absent').
  N  A1 S10 and S11 (USDC long and short, 60 s) non-zero values per coin and day (LEVELS group (a): its min_count_off variant needs
     2,016 non-zero values in its window, work_INV/REPORT_INV_V1.md ecd93efe41a8b17c line 67).
  I  row checks on 20 and 21 Jul, every coin: A1 (SETTINGS_A1_V3: S01, S03, S05 the long sums over 5, 30, 60 s ending at the minute
     end, S08 the long 60 s sum at the minute end, S10 its USDC part; the short S02, S04, S06, S09, S11 the same): S01 <= S03 <= S05,
     S05 = S08, S10 <= S08, and the short alike; A6 (CARD_A6_V3 rule 10: the windows of 1, 2, 3, 5 percent nest) S01 <= S03 <= S05 <= S07
     and each other side and unit alike; COIN_C1B (dials 0.5, 1, 2, 3) S01 <= S02 <= S03 <= S04 and alike; A5 (SETTINGS_A5_V2) S01 =
     A1 S08 / B1 S02, S02 = A1 S09 / B1 S01, S08 = A1 S09 / A1 S08, S10 = A1 S09 / (A1 S08 + A1 S09), to its 6 decimals; COIN_C2 S01 =
     A1 S08 (SETTINGS_COIN_C2_V1: 'A1's S08 of the coin, passed through'); TRUTH_COPIES (CARD_TRUTH_COPIES_V7.md b4894fa76b60bef9 line
     48, rules 7, 8) S20 to S33 = COIN_C2 S01 to S14 and S34 to S55 = COIN_C3 S01 to S22 at the row of the fire coin's minute end m_r =
     e less (e mod 60 s): value and reason equal.
  E  the rows of each flagged EVENT name (pooled coin '*') on 20 and 21 Jul: rows, values, empties by reason, coins, min, median, max.
WRITES, every file opened 'x', into the new folder --out: HEALTH_INPUTS.tsv, A1_NONZERO.tsv, CHECKS.tsv, EVENTS.tsv, SUMMARY.txt.
USE python3 d2d_rows_v1.py --flags <FLAG_HISTORY.tsv> --flags-sha16 <s> --root <l0b home> --out <new folder> [--workers 8]
  [--folders F,F,...] (a small run: fewer folders; the 20 and 21 Jul checks run when 20260720_r2 and 20260721_r4 are named)
"""
import sys, os, gzip, hashlib, math, collections, time, calendar, datetime
from decimal import Decimal, ROUND_HALF_UP

FOLDERS = ['202607%02d_r3' % d for d in range(6, 20)] + ['20260720_r2', '20260721_r4']
LAST2 = ('20260720_r2', '20260721_r4')
MIN_US = 60 * 10 ** 6
NEST = {'A6': [('S01', 'S03', 'S05', 'S07'), ('S02', 'S04', 'S06', 'S08'), ('S09', 'S11', 'S13', 'S15'), ('S10', 'S12', 'S14', 'S16')],
        'COIN_C1B': [('S01', 'S02', 'S03', 'S04'), ('S05', 'S06', 'S07', 'S08'), ('S09', 'S10', 'S11', 'S12'), ('S13', 'S14', 'S15', 'S16')]}
COPY_SRC = {}
for i in range(14):
    COPY_SRC['S%02d' % (20 + i)] = ('COIN_C2', 'S%02d' % (1 + i))
for i in range(22):
    COPY_SRC['S%02d' % (34 + i)] = ('COIN_C3', 'S%02d' % (1 + i))
HMETRICS = ('coverage', 'zero', 'zero_share', 'stale', 'stale_or_empty', 'longest_gap')


def sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def opt(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def d0_us(D):
    return calendar.timegm(datetime.date(int(D[:4]), int(D[4:6]), int(D[6:8])).timetuple()) * 10 ** 6


def num(v):
    try:
        x = float(v)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def rows_of(path, want_names=None, want_keys=None):
    """{(name, coin): {k or as_of_us: (value, stale, reason, flags)}} of the rows wanted; k = the minute end index when on the grid"""
    out = collections.defaultdict(dict); D = None
    with gzip.open(path, 'rt') as fh:
        for line in fh:
            if line.startswith('#'):
                i = line.find(' day ')
                if i > 0:
                    D = line[i + 5:i + 13]
                continue
            f = line.rstrip('\n').split('\t')
            if f[0] == 'name' or len(f) < 8:
                continue
            if want_names is not None and f[0] not in want_names:
                continue
            if want_keys is not None and (f[0], f[1]) not in want_keys:
                continue
            out[(f[0], f[1])][int(f[2])] = (f[3], f[5], f[6], f[7])
    return D, out


def scan(job):
    """one part file, one pass: job = (folder, P, path, spec); spec: hkeys {(S, coin)}, nz {S}, grid {names} (every coin, values by
    minute end), keep {(name, coin): set(as_of_us) or None}, ev {names}; returns small results"""
    folder, P, path, spec = job; t0 = time.time()
    D = folder[:8]; d0 = d0_us(D)
    hk = spec.get('hkeys') or set(); nzs = spec.get('nz') or set(); grid = spec.get('grid') or set()
    keep = spec.get('keep') or {}; ev = spec.get('ev') or set()
    H = {k: [bytearray(1440), bytearray(1440), collections.Counter()] for k in hk}   # kind per minute (0 absent, 1 value, 2 zero, 3 empty), stale
    NZ = collections.Counter(); NZN = collections.Counter(); G = collections.defaultdict(lambda: [None] * 1440)
    K = collections.defaultdict(dict); EV = collections.defaultdict(list); n = 0; off = 0
    if not os.path.exists(path):
        return {'folder': folder, 'P': P, 'missing': True}
    with gzip.open(path, 'rt') as fh:
        for line in fh:
            if line[0] == '#':
                continue
            f = line.rstrip('\n').split('\t')
            if len(f) < 8 or f[0] == 'name':
                continue
            n += 1; name, coin = f[0], f[1]
            key = (name, coin)
            if key in hk or name in nzs or name in grid:
                a = int(f[2]) - d0
                if a % MIN_US or not 0 <= a < 1440 * MIN_US:
                    off += 1
                else:
                    k = a // MIN_US
                    if key in hk:
                        h = H[key]
                        if f[6]:
                            h[0][k] = 3; h[2][f[6]] += 1
                        else:
                            x = num(f[3]); h[0][k] = 2 if (x is not None and x == 0) else 1
                        if f[5] == '1':
                            h[1][k] = 1
                    if name in nzs and not f[6]:
                        x = num(f[3]); NZN[key] += 1
                        if x is not None and x != 0:
                            NZ[key] += 1
                    if name in grid:
                        G[key][k] = ('E:' + f[6]) if f[6] else f[3]
            if key in keep:
                w = keep[key]
                if w is None or int(f[2]) in w:
                    K[key][int(f[2])] = (f[3], f[6], f[5])
            if name in ev:
                EV[name].append((coin, f[2], f[3], f[6]))
    res = {'folder': folder, 'P': P, 'rows': n, 'off_grid': off, 'seconds': round(time.time() - t0, 1)}
    hout = {}
    for key, (kind, st, rs) in H.items():
        cov = sum(1 for x in kind if x in (1, 2)); zero = sum(1 for x in kind if x == 2)
        absent = sum(1 for x in kind if x == 0); stale = sum(st)
        soe = sum(1 for k in range(1440) if kind[k] in (0, 3) or st[k])
        lg = run = 0
        for x in kind:
            run = run + 1 if x in (0, 3) else 0
            lg = max(lg, run)
        zs = str((Decimal(zero) / Decimal(cov)).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)) if cov else ''
        hout[key] = {'coverage': cov, 'zero': zero, 'zero_share': zs, 'stale': stale, 'stale_or_empty': soe, 'longest_gap': lg,
                     'absent': absent, 'empty': dict(rs)}
    res['H'] = hout; res['NZ'] = dict(NZ); res['NZN'] = dict(NZN); res['G'] = dict(G); res['K'] = {k: v for k, v in K.items()}
    res['EV'] = dict(EV)
    return res


def fnum(s):
    return None if s in (None, '') else num(s)


def d6(x):
    """a ratio to 6 decimals, half away from zero, as a string compared to the producer's text (A5 rounds once)"""
    return Decimal(repr(x)).quantize(Decimal('0.000001'), rounding=ROUND_HALF_UP)


def health_specs(flags):
    """{P: {(S, coin)}} and the list of (row, P, S, coin, metric, reason) of the HEALTH flags"""
    spec = collections.defaultdict(set); lst = []
    for r in flags:
        if r['producer'] != 'HEALTH':
            continue
        p = r['name'].split('.')
        if len(p) >= 4 and p[-2] == 'empty':
            P, S, m, R = p[0], '.'.join(p[1:-2]), 'empty', p[-1]
        else:
            P, S, m, R = p[0], '.'.join(p[1:-1]), p[-1], ''
        spec[P].add((S, r['coin'])); lst.append((r['row'], P, S, r['coin'], m, R))
    return spec, lst


def read_flags(path, want):
    s = sha16(path)
    if s != want:
        raise SystemExit('STOP %s: sha16 %s, %s expected' % (path, s, want))
    lines = open(path).read().split('\n'); hdr = lines[0].split('\t')
    return [dict(zip(hdr, l.split('\t'))) for l in lines[1:] if l]


def copies_needed(root, flags):
    """phase 1: the TRUTH_COPIES rows of the flagged copy names on 20 and 21 Jul, and the source rows they need {(P, S): {coin: set(m_r)}}"""
    names = sorted(set(r['name'] for r in flags if r['producer'] == 'TRUTH_COPIES'))
    rows = {}; need = collections.defaultdict(lambda: collections.defaultdict(set))
    for F in LAST2:
        d0 = d0_us(F[:8]); D, got = rows_of(os.path.join(root, F, 'TRUTH_COPIES.tsv.gz'), want_names=set(names))
        for (name, coin), byas in got.items():
            src = COPY_SRC.get(name.split('.')[0])
            for a, (v, st, rs, fl) in byas.items():
                mr = a - ((a - d0) % MIN_US)
                rows.setdefault((F, name), []).append((coin, a, mr, v, rs))
                if src and rs != 'OFF_ROSTER':
                    need[src][coin].add(mr)
    return names, rows, need


def nest_check(G, P, F):
    out = []
    for chain in NEST[P]:
        coins = sorted(set(c for (n, c) in G if n == chain[0]))
        for coin in coins:
            arrs = [G.get((n, coin)) for n in chain]
            if any(a is None for a in arrs):
                continue
            chk = bad = 0; ex = []
            for k in range(1440):
                v = [fnum(a[k]) if a[k] is not None and not str(a[k]).startswith('E:') else None for a in arrs]
                if any(x is None for x in v):
                    continue
                chk += 1
                if not all(v[i] <= v[i + 1] for i in range(3)):
                    bad += 1
                    if len(ex) < 3:
                        ex.append('%02d:%02d %s' % (k // 60, k % 60, '<='.join(arrs[i][k] for i in range(4))))
            out.append(('NEST', P, '<='.join(chain), coin, F[:8], chk, bad, ' | '.join(ex)))
    return out


def val(a, k):
    x = a[k] if a is not None else None
    return None if x is None or str(x).startswith('E:') else fnum(x)


def a1_check(G, F):
    out = []
    coins = sorted(set(c for (n, c) in G if n == 'S08'))
    rels = [('A1_LONG_NEST', ('S01', 'S03', 'S05')), ('A1_SHORT_NEST', ('S02', 'S04', 'S06')), ('A1_USDC_LONG', ('S10', 'S08')),
            ('A1_USDC_SHORT', ('S11', 'S09'))]
    for coin in coins:
        for nm, ch in rels + [('A1_S05_EQ_S08', ('S05', 'S08')), ('A1_S06_EQ_S09', ('S06', 'S09'))]:
            arrs = [G.get((n, coin)) for n in ch]; chk = bad = 0; ex = []
            for k in range(1440):
                v = [val(a, k) for a in arrs]
                if any(x is None for x in v):
                    continue
                chk += 1
                ok = (v[0] == v[1]) if nm.endswith('EQ_S08') or nm.endswith('EQ_S09') else all(v[i] <= v[i + 1] for i in range(len(v) - 1))
                if not ok:
                    bad += 1
                    if len(ex) < 3:
                        ex.append('%02d:%02d %s' % (k // 60, k % 60, ' '.join('%s=%s' % (n, arrs[i][k]) for i, n in enumerate(ch))))
            out.append(('A1', 'A1', nm, coin, F[:8], chk, bad, ' | '.join(ex)))
    return out


def ratio_ok(a5, num_, den, kind):
    """A5's value against its exact rule from whole-dollar inputs: the exact dollars lie within half a dollar of each whole dollar;
    the share rounded once to 6 significant digits (CARD_A5_V3 rules 3, 7): inside the interval widened by 5 parts in a million"""
    if kind == 'sum':
        den = num_ + den
    if den is None or den <= 0.5:
        return None
    lo = max(num_ - 0.5, 0.0) / (den + 0.5) if kind != 'sum' else max(num_ - 0.5, 0.0) / (den + 1.0)
    hi = (num_ + 0.5) / (den - 0.5) if kind != 'sum' else (num_ + 0.5) / max(den - 1.0, 0.5)
    return lo * (1 - 5e-6) - 1e-300 <= a5 <= hi * (1 + 5e-6)


def a5_check(GA5, GA1, GB1, F):
    out = []
    spec = [('S01', ('A1', 'S08'), ('B1', 'S02'), 'over'), ('S02', ('A1', 'S09'), ('B1', 'S01'), 'over'),
            ('S08', ('A1', 'S09'), ('A1', 'S08'), 'over'), ('S10', ('A1', 'S09'), ('A1', 'S08'), 'sum')]
    src = {'A1': GA1, 'B1': GB1}
    coins = sorted(set(c for (n, c) in GA5 if n == 'S01'))
    for S, (pn, sn), (pd, sd), kind in spec:
        for coin in coins:
            a, nu, de = GA5.get((S, coin)), src[pn].get((sn, coin)), src[pd].get((sd, coin))
            if a is None or nu is None or de is None:
                continue
            chk = bad = 0; ex = []
            for k in range(1440):
                x, n_, d_ = val(a, k), val(nu, k), val(de, k)
                if x is None or n_ is None or d_ is None:
                    continue
                ok = ratio_ok(x, n_, d_, kind)
                if ok is None:
                    continue
                chk += 1
                if not ok:
                    bad += 1
                    if len(ex) < 3:
                        ex.append('%02d:%02d A5 %s=%s %s %s=%s %s %s=%s' % (k // 60, k % 60, S, a[k], pn, sn, nu[k], pd, sd, de[k]))
            out.append(('A5', 'A5', S, coin, F[:8], chk, bad, ' | '.join(ex)))
    return out


def c2_check(GC2, GA1, F):
    out = []
    for (n, coin), a in sorted(GC2.items()):
        if n != 'S01':
            continue
        b = GA1.get(('S08', coin)); chk = bad = 0; ex = []
        if b is None:
            out.append(('COIN_C2_S01_EQ_A1_S08', 'COIN_C2', 'S01', coin, F[:8], 0, 0, 'no A1 S08 rows')); continue
        for k in range(1440):
            chk += 1
            x, y = a[k], b[k]
            same = (x == y) or (x is not None and y is not None and not str(x).startswith('E:') and not str(y).startswith('E:') and fnum(x) == fnum(y))
            if not same:
                bad += 1
                if len(ex) < 3:
                    ex.append('%02d:%02d COIN_C2 %s A1 %s' % (k // 60, k % 60, x, y))
        out.append(('COIN_C2_S01_EQ_A1_S08', 'COIN_C2', 'S01', coin, F[:8], chk, bad, ' | '.join(ex)))
    return out


def copy_check(rows, K):
    """rows {(F, name): [(coin, as_of, m_r, value, reason)]}; K {F: {(P, S, coin): {as_of: (value, reason, stale)}}}"""
    out = []
    for (F, name), rs in sorted(rows.items()):
        src = COPY_SRC.get(name.split('.')[0]); chk = bad = off = 0; ex = []
        for coin, a, mr, v, r in rs:
            if r == 'OFF_ROSTER':
                off += 1; continue
            s = K.get(F, {}).get((src[0], src[1], coin), {}).get(mr)
            chk += 1
            if s is None or s[0] != v or s[1] != r:
                bad += 1
                if len(ex) < 3:
                    ex.append('%s %s copy %s %s source %s' % (coin, a, v or '-', r or '-', s))
        out.append(('COPY', 'TRUTH_COPIES', name, '*', F[:8], chk, bad, ('OFF_ROSTER %d; ' % off if off else '') + ' | '.join(ex)))
    return out


def main():
    t0 = time.time()
    fp, fs, root, out = opt('--flags'), opt('--flags-sha16'), opt('--root'), opt('--out')
    workers = int(opt('--workers', '8'))
    folders = opt('--folders').split(',') if opt('--folders') else FOLDERS     # a small run names fewer folders
    if not (fp and fs and root and out):
        raise SystemExit(__doc__)
    os.makedirs(out)
    flags = read_flags(fp, fs)
    hspec, hlist = health_specs(flags)
    cnames, crows, cneed = copies_needed(root, flags)
    evn = collections.defaultdict(set)
    for r in flags:
        if r['coin'] == '*' and r['producer'] in ('TRUTH_COPIES', 'TRUTH_NET', 'Y1', 'Y2'):
            evn[r['producer']].add(r['name'])
    jobs = []
    for F in folders:
        last = F in LAST2
        for P in sorted(set(hspec) | {'A1'} | ({'B1', 'A5', 'COIN_C2', 'COIN_C3', 'A6', 'COIN_C1B'} | set(evn) if last else set())):
            spec = {'hkeys': hspec.get(P, set())}
            if P == 'A1':
                spec['nz'] = {'S10', 'S11'}
                if last:
                    spec['grid'] = {'S%02d' % i for i in range(1, 12)}
            if last and P == 'B1':
                spec['grid'] = {'S01', 'S02'}
            if last and P == 'A5':
                spec['grid'] = {'S01', 'S02', 'S08', 'S10'}
            if last and P == 'COIN_C2':
                spec['grid'] = {'S01'}
            if last and P in ('A6', 'COIN_C1B'):
                spec['grid'] = {'S%02d' % i for i in range(1, 17)}
            if last and P in ('COIN_C2', 'COIN_C3'):
                spec['keep'] = {(S, c): ms for (PP, S), byc in cneed.items() if PP == P for c, ms in byc.items()}
            if last and P in evn:
                spec['ev'] = evn[P]
            jobs.append((F, P, os.path.join(root, F, P + '.tsv.gz'), spec))
    jobs.sort(key=lambda j: -(os.path.getsize(j[2]) if os.path.exists(j[2]) else 0))
    res = []
    if workers > 1:
        import multiprocessing as mp
        with mp.get_context('spawn').Pool(workers) as pool:
            for r in pool.imap_unordered(scan, jobs):
                res.append(r); print('SCANNED %s %s rows %s in %s s' % (r['folder'], r['P'], r.get('rows'), r.get('seconds'))); sys.stdout.flush()
    else:
        res = [scan(j) for j in jobs]
    by = {(r['folder'], r['P']): r for r in res}
    log = ['d2d_rows_v1.py %s; flags %s %s; root %s; folders %s' % (sha16(os.path.abspath(__file__)), fp, fs, root, ' '.join(folders))]
    log += ['MISSING %s %s' % k for k, r in sorted(by.items()) if r.get('missing')]
    with open(os.path.join(out, 'HEALTH_INPUTS.tsv'), 'x') as fh:
        fh.write('producer\tsetting\tcoin\tday\t%s\tabsent\tempty\n' % '\t'.join(HMETRICS))
        for P in sorted(hspec):
            for (S, coin) in sorted(hspec[P]):
                for F in folders:
                    r = by.get((F, P))
                    if not r or r.get('missing'):
                        continue
                    h = r['H'].get((S, coin))
                    if h is None:
                        continue
                    fh.write('\t'.join([P, S, coin, F[:8]] + [str(h[m]) for m in HMETRICS] + [str(h['absent']), ';'.join('%s:%d' % kv for kv in sorted(h['empty'].items()))]) + '\n')
    with open(os.path.join(out, 'A1_NONZERO.tsv'), 'x') as fh:
        fh.write('setting\tcoin\tday\tvalues\tnon_zero\n')
        for F in folders:
            r = by.get((F, 'A1'))
            if r and not r.get('missing'):
                for key in sorted(r['NZN']):
                    fh.write('%s\t%s\t%s\t%d\t%d\n' % (key[0], key[1], F[:8], r['NZN'][key], r['NZ'].get(key, 0)))
    checks = []
    K = {}
    for F in LAST2:
        g = lambda P: (by.get((F, P)) or {}).get('G') or {}
        checks += a1_check(g('A1'), F) + nest_check(g('A6'), 'A6', F) + nest_check(g('COIN_C1B'), 'COIN_C1B', F)
        checks += a5_check(g('A5'), g('A1'), g('B1'), F) + c2_check(g('COIN_C2'), g('A1'), F)
        K[F] = {}
        for P in ('COIN_C2', 'COIN_C3'):
            for (S, c), d in ((by.get((F, P)) or {}).get('K') or {}).items():
                K[F][(P, S, c)] = d
    checks += copy_check(crows, K)
    with open(os.path.join(out, 'CHECKS.tsv'), 'x') as fh:
        fh.write('check\tproducer\tname\tcoin\tday\tchecked\tviolations\texamples\n')
        for c in checks:
            fh.write('\t'.join(str(x) for x in c) + '\n')
    with open(os.path.join(out, 'EVENTS.tsv'), 'x') as fh:
        fh.write('producer\tname\tday\trows\tvalues\tempties\tcoins\tmin\tmedian\tmax\n')
        for F in LAST2:
            for P in sorted(evn):
                r = by.get((F, P)) or {}
                for name in sorted(evn[P]):
                    ev = (r.get('EV') or {}).get(name, [])
                    vs = sorted(x for x in (fnum(v) for c, a, v, rs in ev if not rs) if x is not None)
                    em = collections.Counter(rs for c, a, v, rs in ev if rs)
                    md = (vs[len(vs) // 2] if len(vs) % 2 else (vs[len(vs) // 2 - 1] + vs[len(vs) // 2]) / 2.0) if vs else ''
                    fh.write('\t'.join(str(x) for x in [P, name, F[:8], len(ev), len(vs), ';'.join('%s:%d' % kv for kv in sorted(em.items())),
                                                         len(set(c for c, a, v, rs in ev)), vs[0] if vs else '', md, vs[-1] if vs else '']) + '\n')
    with open(os.path.join(out, 'SUMMARY.txt'), 'x') as fh:
        fh.write('\n'.join(log) + '\n')
        fh.write('HEALTH flags %d on %d input series; copies %d names; events %s\n' % (len(hlist), sum(len(v) for v in hspec.values()), len(cnames), dict((k, len(v)) for k, v in evn.items())))
        cc = collections.Counter((c[0], c[1]) for c in checks); cb = collections.Counter((c[0], c[1]) for c in checks if c[6])
        for k in sorted(cc):
            fh.write('CHECK %s %s: %d series, %d with violations, %d values checked, %d violations\n' % (k[0], k[1], cc[k], cb[k],
                     sum(c[5] for c in checks if (c[0], c[1]) == k), sum(c[6] for c in checks if (c[0], c[1]) == k)))
        fh.write('SCANNED %d files, %d rows, in %.1f s\n' % (len(res), sum(r.get('rows') or 0 for r in res), time.time() - t0))
    print(open(os.path.join(out, 'SUMMARY.txt')).read())


if __name__ == '__main__':
    main()
