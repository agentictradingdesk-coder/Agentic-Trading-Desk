#!/usr/bin/env python3
"""oracle_D1_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 2 = edition 1 (oracle_D1_v1.py
94c149a4ca15d053, imported whole and unchanged: parse(), answer() and the plant reading, T2) with real_day(D, coins): THE INDEPENDENT
READING OF D1 ON A REAL DAY, written from registers/CARD_D1_V1.md part 3 (rules 1 to 15) and the two source specs, never from the producer
or a reader: each raw Tardis file is opened here with gzip and split here, a row is judged here (G2), its numbers are read here as exact
integers (10^-12 units), the events, the windows, the seen rule and the rounding are computed here, streaming, one pass per file.
real_day(D, coins, workers) gives {name: {coin: [(value as shown, empty reason or None, known_at us, flags)] at the 1,440 minute ends}}
for S01 to S10 and their variants '.quotes_off' and '.seen_at_e_off' of every coin named (roster names: PEPE is 1000PEPEUSDT): the form
prove_D1_v2.py --real compares with day().
READING NOTES: R1 the rows of D-1 stamped before 00:00 of D less 200 s are not read but the last of them, the row before the first one
read (the windows reach 120 s back, the seen rule 30 s more); R2 the reading needs the file order to be the order of the stamps and of the
arrivals (SOURCE_SPEC_book_ticker_V2 F4, quotes F4: no stamp goes back in file order on the 6 days); a file where a stamp or an arrival
goes back stops the reading (an error), never a guess: then the events of a window are a run of the file and an event's arrival is its
row n's; R3 a row with no stamp stands at the row before it (rule 1); R4 a file whose first line is not the eight columns is an error.
  python3 oracle_D1_v2.py 20260917 BTC,PEPE,ICP [workers]   (prints, per setting and coin, the count of values and of each reason)"""
import csv, datetime, gzip, os, sys
from bisect import bisect_right
from collections import Counter
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from oracle_D1_v1 import *                                        # noqa: F401,F403 (parse, answer: T2 unchanged)
import oracle_D1_v1 as V1
import paths_v1 as PT
US = 1_000_000; MIN = 60 * US; GAP = 30 * US; SKIP = 200 * US; X = 10 ** 12; XX = X * X
HEAD = 'exchange,symbol,timestamp,local_timestamp,ask_amount,ask_price,bid_price,bid_amount'
SETS = [(s['setting'], s['form'], int(s['window_s']) * US) for s in csv.DictReader((l for l in open(os.path.join(HERE, '..', 'registers', 'SETTINGS_D1_V1.tsv')) if not l.startswith('#')), delimiter='\t')]


def d0us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def prev_day(D):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) - datetime.timedelta(days=1)).strftime('%Y%m%d')


def fx(s):
    """a decimal text as an exact integer of 10^-12; ValueError when it is not one"""
    if 'e' in s or 'E' in s:
        d = Decimal(s) * X
        if d != d.to_integral_value():
            raise ValueError(s)
        return int(d)
    i, _, f = s.partition('.')
    if len(f) > 12 or not (i.lstrip('-').isdigit() and (f == '' or f.isdigit())):
        raise ValueError(s)
    return int(i + f + '0' * (12 - len(f)))


def judge(f, sym):
    """a line split in its fields -> (t, a, good, (bp, bq, ap, aq) or None, own stamp) by G2"""
    if len(f) != 8 or f[0] != 'binance-futures' or f[1] != sym:
        return None, None, False, None, False
    if not (f[2].isdigit() and f[3].isdigit()) or int(f[2]) <= 0 or int(f[3]) <= 0:
        return None, None, False, None, False
    t, a = int(f[2]), int(f[3])
    try:
        aq, ap, bp, bq = fx(f[4]), fx(f[5]), fx(f[6]), fx(f[7])
    except ValueError:
        return t, a, False, None, True
    ok = min(aq, ap, bp, bq) > 0 and bp < ap and '' not in f[4:8]
    return t, a, ok, (bp, bq, ap, aq) if ok else None, True


def rows_of(path, sym, cut=None):
    """the rows of one file in file order as judged here; with cut, the rows stamped before cut are skipped but the last of them (R1)"""
    with gzip.open(path, 'rt', newline='') as fh:
        h = fh.readline().rstrip('\r\n')
        if h == '':
            return
        if h != HEAD:
            raise ValueError('%s: the header is %r (R4)' % (os.path.basename(path), h[:100]))
        last = None
        for line in fh:
            f = line.rstrip('\r\n').split(',')
            if cut is not None:
                t = int(f[2]) if len(f) == 8 and f[2].isdigit() else None
                if t is None or t < cut:
                    last = f; continue
                if last is not None:
                    yield judge(last, sym)
                cut = None
            yield judge(f, sym)


def real_stream(job):
    """one coin and stream of day D: {(setting, at_e): [(shown, reason, known_at, flags)] at the 1,440 minute ends}"""
    D, coin, sym, st = job
    d0 = d0us(D); Dp = prev_day(D); INF = 1 << 62
    nm = lambda d: os.path.join(PT.STORE, '%s_%s_%s-%s-%s.csv.gz' % ({'bt': 'book_ticker', 'qt': 'quotes'}[st], sym, d[:4], d[4:6], d[6:]))
    has = {Dp: os.path.exists(nm(Dp)), D: os.path.exists(nm(D))}               # rule 8 (a .part file is not the file)
    points = [d0 + k * MIN for k in range(1440)]
    out = {(sid, ae): [] for sid, form, W in SETS for ae in (False, True)}
    S = dict(prev=None, lk=None, lt=None, pi=0)
    et, er, cn, cg, cb, cd = [], [], [], [], [], []; base = [0, 0, 0, 0]; holes = []

    def emit(P):
        pend = [(-INF, INF)] if S['lk'] is None else [(max(S['lk'], S['lt'] + GAP + 1), INF)]
        hs = holes + pend
        for sid, form, W in SETS:
            for ae in (False, True):
                if not has[D] or (P - W - GAP < d0 and not has[Dp]):
                    out[(sid, ae)].append(('EMPTY:NO_FILE', 'NO_FILE', P, '')); continue      # rule 8
                u0 = P if ae else P - W
                if any(a <= P and b >= u0 for a, b in hs):
                    out[(sid, ae)].append(('EMPTY:BOOK_HOLE', 'BOOK_HOLE', P, '')); continue  # rule 6
                lo = bisect_right(et, P - W)                                                   # rule 3 (R2: a run of the file)
                if lo >= len(et):
                    nb = nd = 0; net = gross = 0; ka = P
                else:
                    b0 = [cn[lo - 1], cg[lo - 1], cb[lo - 1], cd[lo - 1]] if lo else base
                    net, gross, nb, nd = cn[-1] - b0[0], cg[-1] - b0[1], cb[-1] - b0[2], cd[-1] - b0[3]; ka = er[-1]
                if nb:
                    out[(sid, ae)].append(('EMPTY:BAD_INPUT', 'BAD_INPUT', P, '')); continue      # rule 7
                if form == 'gross':
                    v = str((2 * gross + XX) // (2 * XX))                                      # rule 4
                else:
                    k = (2 * abs(net) * 10 ** 6 + gross) // (2 * gross) if gross else 0            # rule 5
                    v = '0.000000' if k == 0 else ('-' if net < 0 else '') + '%d.%06d' % divmod(k, 10 ** 6)
                out[(sid, ae)].append((v, None, ka, 'DUPLICATE_ROW:%s' % coin if nd else ''))     # rules 10, 11
        cut = bisect_right(et, P - 61 * US)
        if cut > 2000:
            base[:] = [cn[cut - 1], cg[cut - 1], cb[cut - 1], cd[cut - 1]]
            for x in (et, er, cn, cg, cb, cd):
                del x[:cut]
        holes[:] = [h for h in holes if h[1] >= P - SKIP]

    def feed(rows):
        fprev = None
        for t, a, ok, num, own in rows:
            p = S['prev']
            if not own:
                t, a = (p[0], p[1]) if p is not None else (None, None)                         # rule 1, R3
            dup = ok and fprev is not None and fprev[2] and fprev[0] == t and fprev[1] == a and fprev[3] == num
            fprev = (t, a, ok, num)
            if t is not None:
                k = max(t, a)
                while S['pi'] < 1440 and points[S['pi']] < k:
                    emit(points[S['pi']]); S['pi'] += 1
            if own:
                if S['lk'] is not None and (t < S['lt'] or a < max(0, p[1] if p else 0)):
                    raise ValueError('%s %s: a stamp or an arrival goes back in file order (R2)' % (sym, st))
                k = max(t, a)
                if S['lk'] is None:
                    holes.append((-INF, k - 1))
                else:
                    s = max(S['lk'], S['lt'] + GAP + 1)
                    if s <= k - 1:
                        holes.append((s, k - 1))                                                # rule 6
                S['lk'], S['lt'] = k, t
            if p is not None and t is not None:
                bad = not (ok and p[2])                                                         # rule 7
                if bad:
                    n = g = 0
                else:
                    (bp0, bq0, ap0, aq0), (bp1, bq1, ap1, aq1) = p[3], num
                    b = (bp1 * bq1 if bp1 >= bp0 else 0) - (bp0 * bq0 if bp1 <= bp0 else 0)    # rule 2
                    c = (ap0 * aq0 if ap1 >= ap0 else 0) - (ap1 * aq1 if ap1 <= ap0 else 0)
                    n, g = b + c, abs(b) + abs(c)
                last = (cn[-1], cg[-1], cb[-1], cd[-1]) if cn else tuple(base)
                et.append(t); er.append(a); cn.append(last[0] + n); cg.append(last[1] + g); cb.append(last[2] + bad); cd.append(last[3] + dup)
            S['prev'] = (t, a, ok, num)

    if has[Dp]:
        feed(rows_of(nm(Dp), sym, cut=d0 - SKIP))
    if has[D]:
        feed(rows_of(nm(D), sym))
    while S['pi'] < 1440:
        emit(points[S['pi']]); S['pi'] += 1
    return coin, st, out


def roster_of(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])); mon = (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')
    p = os.path.join(PT.FOR, 'knowledge', 'roster', 'ROSTER_%s.csv' % mon)
    return [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in csv.DictReader(l for l in open(p) if not l.startswith('#'))]


def real_day(D, coins, workers=6):
    sym = dict(roster_of(D)); jobs = [(D, c, sym[c], st) for c in coins for st in ('bt', 'qt')]
    from multiprocessing import Pool
    with Pool(min(workers, len(jobs))) as pool:
        got = pool.map(real_stream, jobs, chunksize=1)
    ref = {}
    for coin, st, out in got:
        for (sid, ae), vals in out.items():
            if st == 'qt' and ae:
                continue
            name = sid + ('.quotes_off' if st == 'qt' else '.seen_at_e_off' if ae else '')
            ref.setdefault(name, {})[coin] = vals
    return ref


if __name__ == '__main__':
    import time
    t0 = time.time(); ref = real_day(sys.argv[1], sys.argv[2].split(','), int(sys.argv[3]) if len(sys.argv) > 3 else 6)
    for s in sorted(ref):
        for c in sorted(ref[s]):
            print(s, c, dict(Counter(v[1] or 'value' for v in ref[s][c])))
    print('oracle_D1_v2 real_day %s: %.1f s' % (sys.argv[1], time.time() - t0))
