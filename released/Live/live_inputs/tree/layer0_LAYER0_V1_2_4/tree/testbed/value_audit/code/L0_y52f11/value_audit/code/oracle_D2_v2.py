#!/usr/bin/env python3
"""oracle_D2_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 2 = edition 1 (oracle_D2_v1.py
a006913d429b145d, imported whole and unchanged: parse(), answer(), the plant reading, T2) with real_day(D, coins): THE INDEPENDENT READING
OF D2 ON A REAL DAY, written from registers/CARD_D2_V1.md part 3 (rules 1 to 17) and the two source specs, never from the producer or a
reader: every raw Tardis file of the roster (the market needs every coin) is opened here with gzip and split here, streaming, D-1 then D;
the row in force at each minute end of D-1 and D is the last line read whose stamp and arrival are both at or before it (rule 2, under
oracle_D1_v2's R2: a file whose stamp or arrival goes back stops the reading); it is judged here only when it is in force
(oracle_D1_v2.judge, G2); the values, the median and the robust z are computed here with exact fractions, the history of each minute end
sorted afresh (no window kept).
real_day(D, coins, workers) gives {name: {coin or MARKET: [(value as shown, empty reason or None, known_at us, flags)]}} at the 1,440
minute ends of D, for S01 to S03 of every coin named, S04, S05 and their coverage for the market, and every one '.quotes_off'.
READING NOTES: R1 a minute end of D-1 reads the lines of D-1 only (G1 of edition 1: D-2 is never needed); R2 a line whose stamp fields
are not whole numbers above 0, or of another exchange or symbol, stands at the line before it (rule 1); R3 the reading reads D-1's file
whole (its minute ends are the history of S05).
  python3 oracle_D2_v2.py 20260917 BTC,PEPE,ICP [workers]"""
import csv, datetime, gzip, math, os, sys
from collections import Counter
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from oracle_D2_v1 import *                                        # noqa: F401,F403 (parse, answer: T2 unchanged)
import oracle_D1_v2 as R
import paths_v1 as PT
US = 1_000_000; MIN = 60 * US; DAY = 86_400 * US; GAP = 30 * US; K = Fraction('1.4826'); NEED = 720


def tops(job):
    """one coin and stream: its state at the 2,880 minute ends of D-1 and D: [(reason or None, (bp, bq, ap, aq) or None, arrival)]"""
    D, coin, sym, st = job
    d0 = R.d0us(D); Dp = R.prev_day(D)
    nm = lambda d: os.path.join(PT.STORE, '%s_%s_%s-%s-%s.csv.gz' % ({'bt': 'book_ticker', 'qt': 'quotes'}[st], sym, d[:4], d[4:6], d[6:]))
    has = {Dp: os.path.exists(nm(Dp)), D: os.path.exists(nm(D))}
    pts = [d0 - DAY + k * MIN for k in range(1440)] + [d0 + k * MIN for k in range(1440)]
    out = [None] * 2880; S = dict(i=0, last=None)

    def emit(upto):
        while S['i'] < 2880 and pts[S['i']] < upto:
            u = pts[S['i']]; ud = 1 if u >= d0 else 0
            if not (has[Dp] if ud == 0 else (has[D] and (u - GAP >= d0 or has[Dp]))):
                out[S['i']] = ('NO_FILE', None, u)                                         # rule 5 (R1: the day of u)
            elif S['last'] is None or S['last'][0] < u - GAP:
                out[S['i']] = ('BOOK_HOLE', None, u)                                       # rule 3
            else:
                t, a, f = S['last']; j = R.judge(f, sym)
                out[S['i']] = ('BAD_INPUT', None, u) if not j[2] else (None, j[3], a)     # rules 2, 4
            S['i'] += 1

    for d in (Dp, D):
        if not has[d]:
            if d == Dp:
                emit(d0)                                                                    # D-1's minute ends: NO_FILE
            continue
        with gzip.open(nm(d), 'rt', newline='') as fh:
            h = fh.readline().rstrip('\r\n')
            if h and h != R.HEAD:
                raise ValueError('%s: the header is %r' % (nm(d), h[:80]))
            for line in fh:
                f = line.rstrip('\r\n').split(',')
                if len(f) == 8 and f[0] == 'binance-futures' and f[1] == sym and f[2].isdigit() and f[3].isdigit() and int(f[2]) > 0 and int(f[3]) > 0:
                    t, a = int(f[2]), int(f[3])
                    if S['last'] is not None and S['last'][2] is not None and (t < S['last'][0] or a < S['last'][1]):
                        raise ValueError('%s %s: a stamp or an arrival goes back in file order' % (sym, st))
                else:
                    if S['last'] is None:
                        continue                                                            # R2: the first line read, with no stamp, stands nowhere
                    t, a = S['last'][0], S['last'][1]
                emit(max(t, a))
                S['last'] = (t, a, f)
        if d == Dp:
            emit(d0)
    emit(1 << 62)
    return coin, st, out


def show(x, n):
    k = math.floor(abs(x) * 10 ** n + Fraction(1, 2))
    return ('-' if x < 0 and k else '') + '%d.%0*d' % (k // 10 ** n, n, k % 10 ** n)


def vals(num):
    """rules 7 to 10 from the exact integers of 10^-12 (bp, bq, ap, aq)"""
    bp, bq, ap, aq = num
    mp = Fraction(ap * bq + bp * aq, (bq + aq) * 10 ** 12); mid = Fraction(ap + bp, 2 * 10 ** 12)
    return mp, (mp - mid) / mid * 10 ** 4, Fraction(bp * bq - ap * aq, bp * bq + ap * aq), Fraction(ap - bp, 10 ** 12) / mid * 10 ** 4


def med(xs):
    xs = sorted(xs); n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def real_day(D, coins, workers=12):
    ro = R.roster_of(D); jobs = [(D, c, s, st) for c, s in ro for st in ('bt', 'qt')]
    from multiprocessing import Pool
    with Pool(min(workers, len(jobs))) as pool:
        got = pool.map(tops, jobs, chunksize=1)
    T = {(c, st): o for c, st, o in got}; ref = {}
    for st, suf in (('bt', ''), ('qt', '.quotes_off')):
        for c in coins:
            for k, sid in enumerate(('S01', 'S02', 'S03')):
                col = []
                for i in range(1440, 2880):
                    rs, num, a = T[(c, st)][i]
                    if rs:
                        col.append(('EMPTY:' + rs, rs, a, ''))
                    else:
                        v = vals(num); col.append((show(v[k], (10, 4, 6)[k]), None, a, ''))
                ref.setdefault(sid + suf, {})[c] = col
        mk = []
        for i in range(2880):
            st_ = [(c, T[(c, st)][i]) for c, s in ro]; vis = [(c, x) for c, x in st_ if x[0] is None]
            if not vis:
                rs = {x[0] for c, x in st_}
                mk.append((rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY', None, '', None, all(x[0] == 'BOOK_HOLE' for c, x in st_), 0))
            else:
                mk.append((None, med([vals(x[1])[3] for c, x in vis]), ','.join(sorted('BAD_INPUT:' + c for c, x in st_ if x[0] == 'BAD_INPUT')),
                           max(x[2] for c, x in vis), False, len(vis)))
        s4, s5, cv = [], [], []
        d0 = R.d0us(D)
        for k in range(1440):
            x = mk[1440 + k]; e = d0 + k * MIN; cv.append((str(x[5]), None, e, ''))
            if x[0]:
                s4.append(('EMPTY:' + x[0], x[0], e, '')); s5.append(('EMPTY:' + x[0], x[0], e, '')); continue
            s4.append((show(x[1], 4), None, x[3], x[2]))
            hist = [mk[j][1] for j in range(k + 1, 1440 + k) if mk[j][0] is None]                # rule 12: after e - 24 h, before e
            if len(hist) < NEED:
                s5.append(('EMPTY:THIN_HISTORY', 'THIN_HISTORY', e, '')); continue
            m_ = med(hist); mad = med([abs(h - m_) for h in hist])
            if mad == 0:
                s5.append(('EMPTY:FLAT_HISTORY', 'FLAT_HISTORY', e, '')); continue
            s5.append((show((x[1] - m_) / (K * mad), 4), None, x[3], ''))
        ref.setdefault('S04' + suf, {})['MARKET'] = s4; ref.setdefault('S05' + suf, {})['MARKET'] = s5
        if st == 'bt':
            ref.setdefault('S04.coverage', {})['MARKET'] = cv; ref.setdefault('S05.coverage', {})['MARKET'] = cv
    return ref


if __name__ == '__main__':
    import time
    t0 = time.time(); ref = real_day(sys.argv[1], sys.argv[2].split(','), int(sys.argv[3]) if len(sys.argv) > 3 else 12)
    for s in sorted(ref):
        for c in sorted(ref[s]):
            print(s, c, dict(Counter(v[1] or 'value' for v in ref[s][c])))
    print('oracle_D2_v2 real_day %s: %.1f s' % (sys.argv[1], time.time() - t0))
