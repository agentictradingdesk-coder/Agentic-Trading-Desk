#!/usr/bin/env python3
"""oracle_E2_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 2 = edition 1 (oracle_E2_v1.py 663ca4746f333cba,
imported whole and unchanged: parse(), answer(), flag_states() and the plant reading, T2) with real_day(D, coins): THE INDEPENDENT READING
OF E2 ON A REAL DAY, written from registers/CARD_E2_V1.md part 3 (rules 1 to 14) and the two source specs, never from the producer or a
reader: each raw Tardis file is opened here with gzip and split here, a row is judged here (rule 3), the value at a moment is found here
(rules 1, 2, 4 to 6), the change, the carry and the market mean are computed here (rules 8 to 10) with exact fractions.
real_day(D, coins, workers) gives {setting: {coin or MARKET: {P: (value as shown, empty reason or None, known_at us or None when empty)}}}
for S01 to S06 of every coin named (roster coin names: PEPE is the symbol 1000PEPEUSDT, kPEPE on Hyperliquid) and S07 over the week's
roster, at the 1,440 minute ends P of D: the form prove_E2_v1.py --real compares with day().
READING NOTES: R1 a file whose bytes are not a gzip of UTF-8 text, or whose first line is not the 11 column names, is broken; a file of no
line at all, or of the header alone, has no rows; R2 rows with the same arrival keep their file order (the last in the file is the last
received); R3 a bad row with no whole arrival of its own is received when the row before it in the file was, from the start of its day
when it is the first.
  python3 oracle_E2_v2.py 20260917 BTC,PEPE,HYPE [workers]   (prints, per setting and coin, the count of values and of each reason)"""
import csv, datetime, gzip, os, re, sys
from bisect import bisect_right
from collections import Counter
from decimal import Decimal, InvalidOperation
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from oracle_E2_v1 import *                                    # edition 1 whole (the plant reading of T2); canon() and round4() of rule 8
import paths_v1 as PT                                         # the roots only (store, forensics)
HDR = ('exchange,symbol,timestamp,local_timestamp,funding_timestamp,funding_rate,predicted_funding_rate,open_interest,last_price,'
       'index_price,mark_price')
EXCH = {'B': 'binance-futures', 'H': 'hyperliquid'}
LVL = {'B': 61_000_000, 'H': 261_300_000}                     # rule 5: 61.0 s (F6), 261.3 s (HL F6)
DIG = re.compile(r'[0-9]+')
MIN_US = 60 * US


def d0us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def dname(t):
    return datetime.datetime.fromtimestamp(t // US, datetime.timezone.utc).strftime('%Y%m%d')


def dprev(D):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) - datetime.timedelta(days=1)).strftime('%Y%m%d')


def fpath(v, sym, D):
    """the raw file of venue v for the roster symbol sym on day D, and the symbol its rows carry"""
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
    """rule 3 on one split line: (good, its own arrival or None, open interest Decimal or None)"""
    arr = int(f[3]) if len(f) > 3 and DIG.fullmatch(f[3]) and int(f[3]) > 0 else None
    if len(f) != 11:
        return False, arr, None
    ok = arr is not None and DIG.fullmatch(f[2]) is not None and int(f[2]) > 0 and f[0] == exch and f[1] == sym
    anyv = False
    for k in range(4, 11):
        s = f[k]
        if s == '':
            continue
        anyv = True
        if k == 4:
            g = DIG.fullmatch(s) is not None and int(s) > 0                          # funding time: a whole number above 0
        else:
            d = fin(s)
            g = d is not None and (k in (5, 6) or (k == 7 and d >= 0) or (k >= 8 and d > 0))   # rates any; oi >= 0; prices > 0
        ok = ok and g
    ok = ok and anyv                                                                  # no value at all: bad
    return ok, arr, (fin(f[7]) if ok and f[7] != '' else None)


def load(v, sym, D):
    """the file of day D (rules 2 and 3, notes R1 to R3): dict(status OK, EMPTY, NO_FILE or BROKEN, oi = [(arrival, line, value, dup)] in
    arrival order with arrs their arrivals, bad = [(line, arrival)])"""
    p, name = fpath(v, sym, D); out = dict(status='NO_FILE', oi=[], arrs=[], bad=[], file=os.path.basename(p))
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
        dup = l in seen; seen.add(l)
        ok, arr, oi = judge(l.split(','), EXCH[v], name)
        eff = arr if arr is not None else prev                                        # R3
        if not ok:
            out['bad'].append((i, eff))
        elif oi is not None:
            out['oi'].append((arr, i, oi, dup))
        prev = eff
    out['oi'].sort(key=lambda r: (r[0], r[1])); out['arrs'] = [r[0] for r in out['oi']]
    return out


class Real:
    """one coin's ticker on one venue, its files loaded once"""

    def __init__(self, v, sym):
        self.v, self.sym, self.f = v, sym, {}

    def file(self, D):
        if D not in self.f:
            self.f[D] = load(self.v, self.sym, D)
        return self.f[D]

    def read(self, tau, stale=True):
        """rules 1 to 6 at tau: (reason or None, value, arrival, dup)"""
        d = dname(tau); F = self.file(d); j = bisect_right(F['arrs'], tau) - 1
        touched, row, rd = [d], (F['oi'][j] if j >= 0 else None), d
        if row is None:
            dp = dprev(d); G = self.file(dp); j = bisect_right(G['arrs'], tau) - 1
            touched.append(dp); row, rd = (G['oi'][j] if j >= 0 else None), dp
        st = [self.file(x)['status'] for x in touched]
        if 'NO_FILE' in st:
            return ('NO_FILE', None, None, False)
        if 'BROKEN' in st:
            return ('BAD_INPUT', None, None, False)
        for x in touched:
            for line, eff in self.file(x)['bad']:
                if (row is None or x != rd or line > row[1]) and eff <= tau:
                    return ('BAD_INPUT', None, None, False)
        if row is None:
            return ('NO_VALUE', None, None, False)
        if stale and tau - row[0] > LVL[self.v]:
            return ('STALE_VALUE', None, row[0], False)
        return (None, row[2], row[0], row[3])


def chg(R, P, W):
    """rule 8: (reason or None, exact percent Fraction, known_at)"""
    r1, r0 = R.read(P), R.read(P - W)
    for r in (r1, r0):
        if r[0]:
            return (r[0], None, None)
    if r0[1] == 0:
        return ('ZERO_BASE', None, None)
    return (None, 100 * (Fraction(r1[1]) - Fraction(r0[1])) / Fraction(r0[1]), r1[2])


def lvl(r):
    return ('EMPTY:' + r[0], r[0], None) if r[0] else (canon(r[1]), None, r[2])


def shownc(c):
    return ('EMPTY:' + c[0], c[0], None) if c[0] else (canon(round4(c[1])), None, c[2])


def real_coin(job):
    D, coin, sym = job; B, H = Real('B', sym), Real('H', sym); d0 = d0us(D); o = {s: {} for s in ('S01', 'S02', 'S03', 'S04', 'S05', 'S06')}
    for k in range(1440):
        P = d0 + k * MIN_US; b = B.read(P); raw = B.read(P, stale=False)
        o['S01'][P] = o['S02'][P] = lvl(b)                                            # rule 7 (S01 at a minute end is the value at P)
        o['S03'][P] = ('EMPTY:' + raw[0], raw[0], None) if raw[0] else (('1' if raw[2] <= P - MIN_US else '0'), None, raw[2])   # rule 9
        o['S04'][P] = shownc(chg(B, P, 600 * US)); o['S05'][P] = lvl(H.read(P)); o['S06'][P] = shownc(chg(H, P, 600 * US))
    return coin, o


def real_mkt(job):
    D, coin, sym = job; B = Real('B', sym); d0 = d0us(D)
    return coin, [chg(B, d0 + k * MIN_US, MIN_US) for k in range(1440)]


def roster_of(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])); mon = (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')
    p = os.path.join(PT.FOR, 'knowledge', 'roster', 'ROSTER_%s.csv' % mon)
    return [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in csv.DictReader(l for l in open(p) if not l.startswith('#'))]


def real_day(D, coins, workers=8):
    ro = roster_of(D); sym = dict(ro); d0 = d0us(D)
    from multiprocessing import Pool
    with Pool(workers) as pool:
        mk = pool.map(real_mkt, [(D, c, s) for c, s in ro], chunksize=1)
        cs = pool.map(real_coin, [(D, c, sym[c]) for c in coins], chunksize=1)
    ref = {}
    for c, o in cs:
        for s, per in o.items():
            ref.setdefault(s, {})[c] = per
    M = {}
    for k in range(1440):
        P = d0 + k * MIN_US; res = [(c, x[k]) for c, x in mk]; vis = [x for c, x in res if x[0] is None]
        if not vis:
            rs = {x[0] for c, x in res}; r = rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'
            M[P] = ('EMPTY:' + r, r, None)                                            # rule 10: the common reason
        else:
            M[P] = (canon(round4(sum((x[1] for x in vis), Fraction(0)) / len(vis))), None, max(x[2] for x in vis))
    ref['S07'] = {'MARKET': M}
    return ref


if __name__ == '__main__':
    import time
    t0 = time.time(); ref = real_day(sys.argv[1], sys.argv[2].split(','), int(sys.argv[3]) if len(sys.argv) > 3 else 8)
    for s in sorted(ref):
        for c in sorted(ref[s]):
            print(s, c, dict(Counter(v[1] or 'value' for v in ref[s][c].values())))
    print('oracle_E2_v2 real_day %s: %.1f s' % (sys.argv[1], time.time() - t0))
