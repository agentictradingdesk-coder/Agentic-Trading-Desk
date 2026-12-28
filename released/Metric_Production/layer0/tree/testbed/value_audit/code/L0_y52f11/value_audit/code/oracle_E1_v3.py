#!/usr/bin/env python3
"""oracle_E1_v3.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 3 = edition 2 (oracle_E1_v2.py, imported whole and
unchanged: parse(), answer(), flag_states() and the plant reading, T2) with real_day(D, coins, workers): THE INDEPENDENT READING OF E1 ON A
REAL DAY, written from registers/CARD_E1_V1.md part 3 (rules 1 to 17) and the two source specs, never from the producer or a reader: each raw
Tardis file is opened here with gzip and split here, a row is judged here (rule 3), the value at a moment is found here (rules 1, 2, 4 to 6),
the interval, the rate per 8 h, the side, the weighted and plain medians, the robust z and the run are computed here (rules 7 to 14) with
exact fractions. real_day gives {setting: {coin or MARKET: {P: (value as shown, empty reason or None, known_at us or None when empty)}}} for
S01 to S04 of every coin named (roster coin names: PEPE is the symbol 1000PEPEUSDT, kPEPE on Hyperliquid) and S05 to S08 over each moment's
roster, at the 1,440 minute ends P of D: the form prove_E1_v1.py --real compares with day(). The Hyperliquid files of D-22 to D-1 are read
per file in workers for the clock hours only (each file's last value of each field handed to the next day's 00:00 reads).
READING NOTES: R1 a file whose bytes are not a gzip of UTF-8 text, or whose first line is not the 11 column names, is broken; a file of no
line or of the header alone has no rows; R2 rows with the same arrival keep their file order; R3 a bad row with no whole arrival of its
own is received when the row before it in the file was, from the start of its day when it is the first; R4 the hours read are those the
settings of D use: from 02:00 of D-22 (S08 at 00:00 of D reads z back to 01:00 of D-1, whose baseline starts there).
  python3 oracle_E1_v3.py 20260917 BTC,PEPE,HYPE [workers]   (prints, per setting and coin, the count of values and of each reason)"""
import csv, datetime, gzip, os, re, sys
from bisect import bisect_right
from collections import Counter
from decimal import Decimal, InvalidOperation
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from oracle_E1_v2 import *                                    # edition 2 whole (the plant reading of T2)
import paths_v1 as PT                                         # the roots only (store, forensics)
HDR = ('exchange,symbol,timestamp,local_timestamp,funding_timestamp,funding_rate,predicted_funding_rate,open_interest,last_price,'
       'index_price,mark_price')
COL = dict(fts=4, fr=5, pfr=6, oi=7, last=8, index=9, mark=10)
EXCH = {'B': 'binance-futures', 'H': 'hyperliquid'}
LV = {'B': 61_000_000, 'H': 261_300_000}                      # rule 5: 61.0 s (F6), 261.3 s (HL F6)
DIG = re.compile(r'[0-9]+'); MIN_US = 60 * US; HOUR_US = 3600 * US; DEF = Fraction(125, 10 ** 7); KR = Fraction('1.4826')
ORD = ('NO_FILE', 'BAD_INPUT', 'NO_VALUE', 'STALE_VALUE')


def d0us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def dname(t):
    return datetime.datetime.fromtimestamp(t // US, datetime.timezone.utc).strftime('%Y%m%d')


def dshift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def fpath(v, sym, D):
    ymd = '%s-%s-%s' % (D[:4], D[4:6], D[6:])
    if v == 'B':
        return os.path.join(PT.STORE, 'derivative_ticker_%s_%s.csv.gz' % (sym, ymd)), sym
    base = sym[:-4]; name = 'k' + base[4:] if base.startswith('1000') else base          # HL F11: 1000PEPEUSDT is kPEPE
    return os.path.join(os.path.dirname(PT.STORE), 'hyperliquid', 'derivative_ticker_%s_%s.csv.gz' % (name, ymd)), name.upper()


def fin(s):
    try:
        d = Decimal(s)
    except (InvalidOperation, ValueError):
        return None
    return d if d.is_finite() else None


def judge(f, exch, sym):
    """rule 3 on one split line: (good, its own arrival or None)"""
    arr = int(f[3]) if len(f) > 3 and DIG.fullmatch(f[3]) and int(f[3]) > 0 else None
    if len(f) != 11:
        return False, arr
    ok = arr is not None and DIG.fullmatch(f[2]) is not None and int(f[2]) > 0 and f[0] == exch and f[1] == sym
    anyv = False
    for k in range(4, 11):
        s = f[k]
        if s == '':
            continue
        anyv = True
        if k == 4:
            g = DIG.fullmatch(s) is not None and int(s) > 0
        else:
            d = fin(s); g = d is not None and (k in (5, 6) or (k == 7 and d >= 0) or (k >= 8 and d > 0))
        if not g:
            return False, arr
    return ok and anyv, arr


def load(v, sym, D, fields):
    """the file of day D (rules 2 and 3, notes R1 to R3): dict(status, rows {f: [(arrival, line, string, dup)]} in arrival order,
    arrs {f: [arrival]}, bad [(line, arrival)])"""
    p, name = fpath(v, sym, D); out = dict(status='NO_FILE', rows={f: [] for f in fields}, arrs={f: [] for f in fields}, bad=[])
    if not os.path.exists(p):
        return out                                                                    # rule 2: missing, or only a .part file
    try:
        with open(p, 'rb') as fh:
            lines = gzip.decompress(fh.read()).decode('utf-8').split('\n')
    except Exception:
        out['status'] = 'BROKEN'; return out
    if lines and lines[-1] == '':
        lines.pop()
    if lines and lines[0] != HDR:
        out['status'] = 'BROKEN'; return out
    out['status'] = 'OK' if len(lines) > 1 else 'EMPTY'
    seen = set(); prev = d0us(D)
    for i, l in enumerate(lines[1:]):
        dup = l in seen; seen.add(l); sp = l.split(',')
        ok, arr = judge(sp, EXCH[v], name)
        eff = arr if arr is not None else prev                                        # R3
        if not ok:
            out['bad'].append((i, eff))
        else:
            for f in fields:
                s = sp[COL[f]]
                if s != '':
                    out['rows'][f].append((arr, i, s, dup))
        prev = eff
    for f in fields:
        out['rows'][f].sort(key=lambda r: (r[0], r[1])); out['arrs'][f] = [r[0] for r in out['rows'][f]]
    return out


def val(f, s):
    return int(s) if f == 'fts' else Fraction(Decimal(s))


def read_one(F, f, tau):
    """rules 1 to 4 inside the file of tau's day: ('VAL', value, arrival, dup, line) or ('CARRY', a bad row received by tau) or (reason,)"""
    if F['status'] == 'NO_FILE':
        return ('NO_FILE',)
    if F['status'] == 'BROKEN':
        return ('BAD_INPUT',)
    j = bisect_right(F['arrs'][f], tau) - 1
    if j < 0:
        return ('CARRY', any(eff <= tau for line, eff in F['bad']))
    a, line, s, dup = F['rows'][f][j]
    if any(l2 > line and eff <= tau for l2, eff in F['bad']):
        return ('BAD_INPUT',)                                                         # rule 3
    return ('VAL', val(f, s), a, dup, line)


def tail_of(F, fields):
    """what a read of the next day carried into this file needs: status, the last row carrying each field, bad rows after it"""
    last = {f: (F['rows'][f][-1] if F['rows'][f] else None) for f in fields}
    after = {f: (last[f] is not None and any(l2 > last[f][1] for l2, e in F['bad'])) for f in fields}
    return dict(status=F['status'], last={f: (None if last[f] is None else (val(f, last[f][2]), last[f][0], last[f][3])) for f in fields},
                after=after, any_bad=bool(F['bad']))


def resolve(r, tail, f):
    """a raw read with the carry into the day before resolved: (reason,) or ('VAL', value, arrival, dup)"""
    if r[0] != 'CARRY':
        return r
    if tail is None or tail['status'] == 'NO_FILE':
        return ('NO_FILE',)
    if tail['status'] == 'BROKEN':
        return ('BAD_INPUT',)
    if r[1]:
        return ('BAD_INPUT',)
    L = tail['last'][f]
    if L is None:
        return ('BAD_INPUT',) if tail['any_bad'] else ('NO_VALUE',)
    if tail['after'][f]:
        return ('BAD_INPUT',)
    return ('VAL', L[0], L[1], L[2])


def stalecut(r, tau, lv):
    if r[0] == 'VAL' and tau - r[2] > lv:
        return ('STALE_VALUE', r[2])                                                  # rule 5
    return r


def hl_job(job):
    """one Hyperliquid file of one coin: the raw reads at the moments asked and the file's tail"""
    coin, sym, d, taus = job; F = load('H', sym, d, ('fr', 'oi', 'index'))
    return (coin, d), {f: [read_one(F, f, t) for t in taus] for f in ('fr', 'oi', 'index')}, tail_of(F, ('fr', 'oi', 'index'))


def prev_diff(F, f='fts'):
    """for each row j of field f in arrival order: the index of the latest earlier row whose value differs, or -1"""
    rows = F['rows'][f]; out = []; last_diff = -1
    for j in range(len(rows)):
        if j > 0 and rows[j][2] != rows[j - 1][2]:
            last_diff = j - 1
        out.append(last_diff)
    return out


def ehow(r):
    return ('EMPTY:' + r[0], r[0], None)


def bn_coin(job):
    """S01 to S04 of one coin at the 1,440 minute ends of D (rules 1 to 10), from the raw Binance files of D and D-1"""
    coin, sym, D = job; Dp = dshift(D, -1); F = load('B', sym, D, ('fr', 'fts')); G = load('B', sym, Dp, ('fr', 'fts'))
    tg = tail_of(G, ('fr', 'fts')); pdF, pdG = prev_diff(F), prev_diff(G); d0 = d0us(D)
    o = {s: {} for s in ('S01', 'S02', 'S03', 'S04')}
    for k in range(1440):
        P = d0 + k * MIN_US
        rf = stalecut(resolve(read_one(F, 'fr', P), tg, 'fr'), P, LV['B'])
        raw = read_one(F, 'fts', P); rt = stalecut(resolve(raw, tg, 'fts'), P, LV['B'])
        iv = None
        if rt[0] == 'VAL':                                                            # rule 7: the step before R1
            T1 = rt[1]
            if raw[0] == 'VAL':
                j = bisect_right(F['arrs']['fts'], P) - 1; i = pdF[j]
                if i >= 0:
                    T0 = int(F['rows']['fts'][i][2])
                elif G['status'] == 'NO_FILE':
                    iv = ('NO_FILE',)
                elif G['status'] == 'BROKEN':
                    iv = ('BAD_INPUT',)
                else:
                    gs = [int(x[2]) for x in G['rows']['fts'] if int(x[2]) != T1]
                    T0 = gs[-1] if gs else None
            else:
                rows = G['rows']['fts']; i = pdG[len(rows) - 1] if rows else -1
                T0 = int(rows[i][2]) if i >= 0 else None
            if iv is None:
                iv = ('NO_INTERVAL',) if T0 is None else (('BAD_INPUT',) if T1 - T0 <= 0 else ('H', Fraction(T1 - T0, HOUR_US)))
        else:
            iv = (rt[0],)
        if rf[0] != 'VAL':
            o['S01'][P] = o['S02'][P] = ehow(rf)
        else:
            o['S02'][P] = ('LONGS_PAY' if rf[1] > 0 else 'SHORTS_PAY' if rf[1] < 0 else 'NONE', None, rf[2])
            o['S01'][P] = ehow(iv) if iv[0] != 'H' else (canon(round_half_away(rf[1] * 8 / iv[1], 10)), None, max(rf[2], rt[2]))
        o['S03'][P] = ehow(rt) if rt[0] != 'VAL' else (str(rt[1]), None, rt[2])
        o['S04'][P] = ehow(iv) if iv[0] != 'H' else (canon(iv[1]), None, rt[2])
    return coin, o


def mkt(reads, tau, which):
    """rules 11 and 12 at tau over reads {coin: {field: resolved read}}: (reason or None, value Fraction, ka, stale)"""
    fields = ('fr', 'oi', 'index') if which == 'S05' else ('fr',)
    vis, left = {}, {}
    for c, rd in reads.items():
        rr = [stalecut(rd[f], tau, LV['H']) for f in fields]; bad = [r[0] for r in rr if r[0] != 'VAL']
        if bad:
            left[c] = min(bad, key=ORD.index)
        else:
            vis[c] = ({f: r[1] for f, r in zip(fields, rr)}, max(r[2] for r in rr))
    if not vis:
        rs = set(left.values())
        return (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY', None, None, bool(left) and all(x == 'STALE_VALUE' for x in left.values()))
    ka = max(v[1] for v in vis.values())
    if which == 'S06':
        return (None, median([v[0]['fr'] for v in vis.values()]), ka, False)
    pts = sorted((v[0]['fr'] - DEF, v[0]['oi'] * v[0]['index']) for v in vis.values()); W = sum(w for d, w in pts)
    if W == 0:
        return ('ZERO_WEIGHT', None, None, False)
    acc = 0
    for d, w in pts:
        acc += w
        if 2 * acc >= W:
            return (None, d, ka, False)


def roster_of(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])); mon = (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')
    p = os.path.join(PT.FOR, 'knowledge', 'roster', 'ROSTER_%s.csv' % mon)
    if not os.path.exists(p):
        return None
    return [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in csv.DictReader(l for l in open(p) if not l.startswith('#'))]


def real_day(D, coins, workers=8):
    days = [dshift(D, -k) for k in range(22, -1, -1)]; ros = {d: roster_of(d) for d in days}; sym = {}
    for d in days:
        sym.update(dict(ros[d] or []))
    d0 = d0us(D); pts = [d0 + k * MIN_US for k in range(1440)]
    jobs = [(c, sym[c], d, pts if d == D else [d0us(d) + h * HOUR_US for h in range(24)]) for d in days for c in sorted(sym)]
    from multiprocessing import Pool
    with Pool(workers) as pool:
        got = pool.map(hl_job, jobs, chunksize=4)
        bn = pool.map(bn_coin, [(c, sym[c], D) for c in coins], chunksize=1)
    R = {k: (rd, tl) for k, rd, tl in got}
    def reads_at(c, d, i):
        rd, tl = R[(c, d)]; prev = R.get((c, dshift(d, -1)))
        return {f: resolve(rd[f][i], prev[1] if prev else None, f) for f in ('fr', 'oi', 'index')}
    H0 = d0us(days[0]); s05h = []
    for i in range(24 * len(days)):
        h = H0 + i * HOUR_US; d = dname(h); ro = ros[d]
        if i < 2:
            s05h.append(None); continue                                               # R4: never read
        if ro is None:
            s05h.append(('NO_ROSTER', None, None, False)); continue
        j = (h - d0us(d)) // (MIN_US if d == D else HOUR_US)
        s05h.append(mkt({c: reads_at(c, d, j) for c, s in ro}, h, 'S05'))
    zc = {}
    def zat(x, h0):
        if x[0]:
            return (x[0], None, None, x[3])
        if h0 not in zc:
            i0 = (h0 - H0) // HOUR_US; base = [s05h[i0 - j] for j in range(504)]
            assert all(b is not None for b in base), 'an hour before 02:00 of D-22 read'
            vals = [b[1] for b in base if b[0] is None]
            if len(vals) < 504:
                zc[h0] = ('NO_BASELINE', None, None)
            else:
                med = median(vals); mad = median([abs(v - med) for v in vals]); zc[h0] = ('ZERO_SPREAD', None, None) if mad == 0 else (None, med, mad)
        rs, med, mad = zc[h0]
        return (rs, None, None, False) if rs else (None, round_half_away((x[1] - med) / (KR * mad), 4), x[2], False)
    ref = {s: {} for s in ('S01', 'S02', 'S03', 'S04', 'S05', 'S06', 'S07', 'S08')}
    for c, o in bn:
        for s, per in o.items():
            ref[s][c] = per
    M = {s: {} for s in ('S05', 'S06', 'S07', 'S08')}; roD = ros[D] or []
    for k, P in enumerate(pts):
        rd = {c: reads_at(c, D, k) for c, s in roD}
        x5, x6 = mkt(rd, P, 'S05'), mkt(rd, P, 'S06'); h0 = P - P % HOUR_US
        M['S05'][P] = ('EMPTY:' + x5[0], x5[0], None) if x5[0] else (canon(x5[1]), None, x5[2])
        M['S06'][P] = ('EMPTY:' + x6[0], x6[0], None) if x6[0] else (canon(x6[1]), None, x6[2])
        z = zat(x5, h0); M['S07'][P] = ('EMPTY:' + z[0], z[0], None) if z[0] else (canon(z[1]), None, z[2])
        z0 = zat(s05h[(h0 - H0) // HOUR_US], h0)
        if z0[0]:
            M['S08'][P] = ('EMPTY:' + z0[0], z0[0], None)
        elif abs(z0[1]) < 2:
            M['S08'][P] = ('0', None, z0[2])
        else:
            sg = 1 if z0[1] > 0 else -1; n = 0
            for j in range(24):
                hz = zat(s05h[(h0 - j * HOUR_US - H0) // HOUR_US], h0 - j * HOUR_US)
                if hz[0] or sg * hz[1] < 2:
                    break
                n += 1
            M['S08'][P] = (str(sg * n), None, z0[2])
    for s in M:
        ref[s]['MARKET'] = M[s]
    return ref


if __name__ == '__main__':
    import time
    t0 = time.time(); ref = real_day(sys.argv[1], sys.argv[2].split(','), int(sys.argv[3]) if len(sys.argv) > 3 else 8)
    for s in sorted(ref):
        for c in sorted(ref[s]):
            print(s, c, dict(Counter(v[1] or 'value' for v in ref[s][c].values())))
    print('oracle_E1_v3 real_day %s: %.1f s' % (sys.argv[1], time.time() - t0))
