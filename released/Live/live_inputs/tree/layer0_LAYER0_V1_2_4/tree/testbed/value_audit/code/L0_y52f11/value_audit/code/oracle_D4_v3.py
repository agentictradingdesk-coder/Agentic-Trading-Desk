#!/usr/bin/env python3
"""oracle_D4_v3.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 3 = edition 2 (oracle_D4_v2.py
9a9d4b03886f1667, imported whole and unchanged: parse(), answer() and the plant reading, T2) with real_day(D, coins): THE INDEPENDENT
READING OF D4 ON A REAL DAY, written from registers/CARD_D4_V3.md part 3 (rules 1 to 16) and SOURCE_SPEC_book_snapshot_25_V2, never from
the producer or the reader: each raw Tardis book_snapshot_25 file of the roster (S12 needs every coin) is opened here with gzip and split
here, streaming, D-1 then D; a row is judged here on all its 25 levels a side (G2), its first 10 levels read here as exact integers of
10^-12; the events, the windows, the seen rule (15 s) and the rounding as oracle_D1_v2 (its R1 to R4, with 200 s of D-1 read).
real_day(D, coins, workers) gives {name: {coin or MARKET: [(value as shown, empty reason or None, known_at us, flags)]}} at the 1,440
minute ends of D: S01 to S11 and their '.seen_at_e_off' for the coins named, S12 and its coverage for the market.
  python3 oracle_D4_v3.py 20260917 BTC,PEPE,ICP [workers]"""
import datetime, gzip, os, sys
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from oracle_D4_v2 import *                                        # noqa: F401,F403 (parse, answer: T2 unchanged)
import oracle_D1_v2 as R
import paths_v1 as PT
US = 1_000_000; MIN = 60 * US; GAP = 15 * US; SKIP = 200 * US; XX = 10 ** 24; NL = 10
WIN = [('S%02d' % (i + 1 + 5 * k), ('ratio', 'gross')[k], w * US) for k in range(2) for i, w in enumerate((1, 5, 30, 60, 120))]


def judge(f, sym):
    """a book line in its fields -> (t, a, good, the first 10 levels (bp, bq, ap, aq lists of ints of 10^-12; 0 when empty), own stamp)"""
    if len(f) != 104 or not (f[2].isdigit() and f[3].isdigit()):
        return None, None, False, None, False
    t, a = int(f[2]), int(f[3])
    if f[0] != 'binance-futures' or f[1] != sym:
        return t, a, False, None, True
    lv = {'bp': [], 'bq': [], 'ap': [], 'aq': []}; ok = True
    for side, ip, iq, up in (('b', 6, 7, False), ('a', 4, 5, True)):
        empty = False; last = None
        for m in range(25):
            p, q = f[ip + 4 * m], f[iq + 4 * m]
            if (p == '') != (q == ''):
                ok = False; break
            if p == '':
                empty = True; x = y = 0
            else:
                try:
                    x, y = R.fx(p), R.fx(q)
                except ValueError:
                    ok = False; break
                if empty or x <= 0 or y <= 0 or (last is not None and (x <= last if up else x >= last)):
                    ok = False; break
                last = x
            if m < NL:
                lv[side + 'p'].append(x); lv[side + 'q'].append(y)
        if not ok:
            break
    if ok and lv['bp'][0] and lv['ap'][0] and lv['bp'][0] >= lv['ap'][0]:
        ok = False
    return t, a, ok, (lv['bp'], lv['bq'], lv['ap'], lv['aq']) if ok else None, True


def flow(p, q):
    """CARD_D4 rule 2: (net, gross) of the event from the levels p to q (ints of 10^-24 dollars); an empty ask is at an infinite price"""
    net = gross = 0; INF = 1 << 200
    for m in range(NL):
        b0p, b0q, b1p, b1q = p[0][m], p[1][m], q[0][m], q[1][m]
        a0p, a0q, a1p, a1q = p[2][m], p[3][m], q[2][m], q[3][m]
        b = (b1p * b1q if b1p >= b0p else 0) - (b0p * b0q if b1p <= b0p else 0)
        x0, x1 = (a0p or INF), (a1p or INF)
        c = (a0p * a0q if x1 >= x0 else 0) - (a1p * a1q if x1 <= x0 else 0)
        net += b + c; gross += abs(b) + abs(c)
    return net, gross



def real_coin(job):
    """one coin of day D: {(setting, at_e): [(shown, reason, known_at, flags)]} and the 30 s windows [(reason, net, gross, ka, dup)]"""
    D, coin, sym = job
    d0 = R.d0us(D); Dp = R.prev_day(D); INF = 1 << 62
    nm = lambda d: os.path.join(PT.STORE, 'book_snapshot_25_%s_%s-%s-%s.csv.gz' % (sym, d[:4], d[4:6], d[6:]))
    has = {Dp: os.path.exists(nm(Dp)), D: os.path.exists(nm(D))}
    pts = [d0 + k * MIN for k in range(1440)]
    out = {(s, ae): [] for s in ['S%02d' % i for i in range(1, 12)] for ae in (False, True)}; s30 = []
    S = dict(prev=None, lk=None, lt=None, pi=0)
    et, er, cn, cg, cb, cd = [], [], [], [], [], []; base = [0, 0, 0, 0]; holes = []

    def win(P, W, ae):
        if not has[D] or (P - W - GAP < d0 and not has[Dp]):
            return ('NO_FILE', 0, 0, P, False)
        hs = holes + ([(-INF, INF)] if S['lk'] is None else [(max(S['lk'], S['lt'] + GAP + 1), INF)]); u0 = P if ae else P - W
        if any(a <= P and b >= u0 for a, b in hs):
            return ('BOOK_HOLE', 0, 0, P, False)
        lo = bisect_right(et, P - W)
        if lo >= len(et):
            return (None, 0, 0, P, False)
        b0 = [cn[lo - 1], cg[lo - 1], cb[lo - 1], cd[lo - 1]] if lo else base
        if cb[-1] - b0[2]:
            return ('BAD_INPUT', 0, 0, P, False)
        return (None, cn[-1] - b0[0], cg[-1] - b0[1], er[-1], bool(cd[-1] - b0[3]))

    def emit(P):
        for ae in (False, True):
            for sid, form, W in WIN:
                rs, n, g, ka, dup = win(P, W, ae)
                if rs:
                    out[(sid, ae)].append(('EMPTY:' + rs, rs, P, '')); continue
                v = str((2 * g + XX) // (2 * XX)) if form == 'gross' else r6s(n, g)
                out[(sid, ae)].append((v, None, ka, 'DUPLICATE_ROW:%s' % coin if dup else ''))
            r60 = win(P, 60 * US, ae)
            if r60[0]:
                out[('S11', ae)].append(('EMPTY:' + r60[0], r60[0], P, ''))
            elif r60[2] == 0:
                out[('S11', ae)].append(('EMPTY:NO_FLOW', 'NO_FLOW', P, ''))
            else:
                out[('S11', ae)].append((show(Fraction(12 * win(P, 5 * US, ae)[2], r60[2]), 4), None, r60[3], 'DUPLICATE_ROW:%s' % coin if r60[4] else ''))
        s30.append(win(P, 30 * US, False))
        cut = bisect_right(et, P - 61 * US)
        if cut > 2000:
            base[:] = [cn[cut - 1], cg[cut - 1], cb[cut - 1], cd[cut - 1]]
            for x in (et, er, cn, cg, cb, cd):
                del x[:cut]
        holes[:] = [h for h in holes if h[1] >= P - SKIP]

    def feed(path, cut=None):
        with gzip.open(path, 'rt', newline='') as fh:
            h = fh.readline()
            if not h:
                return
            last = None; fprev = None
            for line in fh:
                f = line.rstrip('\r\n').split(',')
                if cut is not None:
                    t0 = int(f[2]) if len(f) > 2 and f[2].isdigit() else None
                    if t0 is None or t0 < cut:
                        last = f; continue
                    if last is not None:
                        fprev = step(judge(last, sym), tuple(last[4:]), fprev)
                    cut = None
                fprev = step(judge(f, sym), tuple(f[4:]), fprev)

    def step(row, raw, fprev):
        t, a, ok, lv, own = row; p = S['prev']
        if not own:
            t, a = (p[0], p[1]) if p is not None else (None, None)
        dup = ok and fprev is not None and fprev[2] and fprev[0] == t and fprev[3] == raw            # G3: the 100 values and the stamp
        if t is not None:
            k = max(t, a)
            while S['pi'] < 1440 and pts[S['pi']] < k:
                emit(pts[S['pi']]); S['pi'] += 1
        if own:
            if S['lk'] is not None and (t < S['lt'] or (p is not None and a < p[1])):
                raise ValueError('%s: a stamp or an arrival goes back in file order (R2)' % sym)
            k = max(t, a)
            if S['lk'] is None:
                holes.append((-INF, k - 1))
            else:
                s_ = max(S['lk'], S['lt'] + GAP + 1)
                if s_ <= k - 1:
                    holes.append((s_, k - 1))
            S['lk'], S['lt'] = k, t
        if p is not None and t is not None:
            bad = not (ok and p[2])
            n, g = (0, 0) if bad else flow(p[3], lv)
            lst = (cn[-1], cg[-1], cb[-1], cd[-1]) if cn else tuple(base)
            et.append(t); er.append(a); cn.append(lst[0] + n); cg.append(lst[1] + g); cb.append(lst[2] + bad); cd.append(lst[3] + dup)
        S['prev'] = (t, a, ok, lv)
        return (t, a, ok, raw)

    if has[Dp]:
        feed(nm(Dp), cut=d0 - SKIP)
    if has[D]:
        feed(nm(D))
    while S['pi'] < 1440:
        emit(pts[S['pi']]); S['pi'] += 1
    return coin, out, s30



def show(x, n):
    import math
    k = math.floor(abs(x) * 10 ** n + Fraction(1, 2))
    return ('-' if x < 0 and k else '') + '%d.%0*d' % (k // 10 ** n, n, k % 10 ** n)


def r6s(n, g):
    if g == 0:
        return '0.000000'
    k = (2 * abs(n) * 10 ** 6 + g) // (2 * g)
    return '0.000000' if k == 0 else ('-' if n < 0 else '') + '%d.%06d' % divmod(k, 10 ** 6)


def real_day(D, coins, workers=12):
    ro = R.roster_of(D)
    from multiprocessing import Pool
    with Pool(min(workers, len(ro))) as pool:
        got = pool.map(real_coin, [(D, c, s) for c, s in ro], chunksize=1)
    ref = {}; d0 = R.d0us(D)
    for c, out, s30 in got:
        if c in coins:
            for (sid, ae), vals in out.items():
                ref.setdefault(sid + ('.seen_at_e_off' if ae else ''), {})[c] = vals
    s12, cov = [], []
    for k in range(1440):
        P = d0 + k * MIN; res = [(c, s30[k]) for c, out, s30 in got]; vis = [(c, r) for c, r in res if r[0] is None]
        if not vis:
            rs = {r[0] for c, r in res}; x = rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'
            s12.append(('EMPTY:' + x, x, P, '')); cov.append(('0', None, P, '')); continue
        xs = sorted(Fraction(r[1], r[2]) if r[2] else Fraction(0) for c, r in vis); n = len(xs)
        med = xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2
        fl = ','.join(sorted(['BAD_INPUT:' + c for c, r in res if r[0] == 'BAD_INPUT'] + ['DUPLICATE_ROW:' + c for c, r in vis if r[4]]))
        s12.append((show(med, 6), None, max(r[3] for c, r in vis), fl)); cov.append((str(len(vis)), None, P, ''))
    ref['S12'] = {'MARKET': s12}; ref['S12.coverage'] = {'MARKET': cov}
    return ref


if __name__ == '__main__':
    import time
    t0 = time.time(); ref = real_day(sys.argv[1], sys.argv[2].split(','), int(sys.argv[3]) if len(sys.argv) > 3 else 12)
    for s in sorted(ref):
        for c in sorted(ref[s]):
            print(s, c, dict(Counter(v[1] or 'value' for v in ref[s][c])))
    print('oracle_D4_v3 real_day %s: %.1f s' % (sys.argv[1], time.time() - t0))
