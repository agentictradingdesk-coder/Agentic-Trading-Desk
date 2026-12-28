#!/usr/bin/env python3
"""oracle_C13_v3.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (27bea52fad3c003b) with two plant items for the producers
built on C13 (C10, C11), no rule of C13 changed: px:<COIN>:<from>:<to>:<price> (the coin's background trades stamped in [m + from, m + to]
at that price; the last px item naming a stamp wins) and band:<COIN>:<from>:<to>:<lo>:<hi> (in [m + from, m + to] the background trade at
second s of its minute is at lo when s mod 3 is 0, at hi when s mod 3 is 1, its level otherwise: so a minute of the band has high hi,
low lo and the close of its second 59). The same items in code/plant_Q1_v2.py. Edition 2: oracle_C13_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (3882e5a731469d5f) with every reading kept in the cache, so the self-test of edges_check (nine checks) reads each plant once; no rule changed. Edition 1: STEP 3, THE INDEPENDENT READING OF C13 minute_price, written from
registers/CARD_C13_V1.md (rules 1 to 18) only, never from the producer prod_C13_v1.py: plain loops over explicit rows. Two uses, one reading
(trades_read and book_read):
 (1) the edge cases (edges_check_v14.py --card, T2): parse(plant) and answer(P, settings row, at, coin) give dict(value, flags, known_at,
     stale, variants); the planted world (every row of every file the planter writes) is generated HERE from the plant grammar of
     code/plant_Q1_v1.py (its docstring), apart from the planter;
 (2) the real day (T3, a runner job): coin_day(coin, D, ...) on the rows the proven readers give (prod_reader_trades_v1,
     prod_reader_book_ticker_v2, prod_reader_quotes_v2), at the 1,440 minute ends.
Variants: V-FIRE (<setting>.fire_second_off: at a fire, the window ending at the fire; for S05 the row in force at the fire), V-QUOTES
(S05.quotes_off: rules 9 to 13 on the quotes file). No flag_states: every C13 setting is a coin's, and EG7 is about a coin left out of a
market sum. Values: a price as its exact decimal, normalized ('100', '101.05', '0.01'); S04 '0' or '1'; empty 'EMPTY:<reason>'.
READING NOTES (choices the card does not spell out; the producer makes the same, the edge cases and T3 check them):
 G1 the carried price of rule 5 is the last GOOD row's (a bad row has no price); with no good row stamped and received by e the coin
    reads as not seen, TRADES_HOLE;
 G2 rule 3's order across the two files of 00:00: the stamp first, then D-1's file before D's, then the line;
 G3 rule 12: a bad book row stands for e only with both stamps whole (the reader writes -1 for a stamp it cannot read); a bad row of
    D's file comes after every row of D-1's file;
 G4 alive (rule 6) and the thin rule's minute counts read every row of the trades files that has both stamps, good or bad (the
    liquidation reader's live spans and counts read every row); a trades row without both stamps is in no window."""
import bisect, datetime, statistics
from decimal import Decimal, InvalidOperation
US = 1_000_000; MIN = 60 * US; DAYUS = 86_400 * US; BOOK_MAX = 30 * US
DAY = '20260821'
STALE = ('TRADES_HOLE', 'THIN_FEED', 'BOOK_HOLE')
_A, _W = {}, {}


def d0_of(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def num(s):
    """a decimal string -> its Decimal when it is a finite number, else None"""
    try:
        v = Decimal(s)
    except (InvalidOperation, TypeError, ValueError):
        return None
    return v if v.is_finite() else None


def fmt(v):
    return format(v.normalize(), 'f') if isinstance(v, Decimal) else str(v)


def sec(s):
    v = num(s)
    if v is None:
        raise ValueError(s)
    return int((v * US).to_integral_value())


def parse(plant):
    P = dict(roster=None, m='12:00', trades={}, trade=[], book=[], quote=[], bookfeed={}, files={}, full=False, px=[], band=[], bad=[], src=plant)
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        try:
            if f[0] == 'roster':
                assert len(f) == 2; P['roster'] = [] if f[1] == 'none' else f[1].split(',')
            elif f[0] == 'm':
                assert len(f) == 3 and 0 <= int(f[1]) < 24 and 0 <= int(f[2]) < 60; P['m'] = f[1] + ':' + f[2]
            elif f[0] == 'trades':
                assert f[2] in ('stop', 'thin', 'ratios', 'none', 'lag', 'lagD', 'gap')
                arg = ':'.join(f[3:])
                if f[2] in ('stop', 'lag', 'lagD'):
                    sec(arg)
                elif f[2] == 'gap':
                    assert len(f) == 5; sec(f[3]); sec(f[4])
                elif f[2] == 'ratios':
                    assert all(float(x) >= 0 for x in arg.split(','))
                elif f[2] == 'none':
                    assert arg in ('D', 'D-1', 'D-2')
                P['trades'][f[1]] = (f[2], arg)
            elif f[0] == 'trade':
                assert len(f) in (7, 8); sec(f[3]); arr = f[7] if len(f) == 8 and f[7] != '' else f[3]; sec(arr)
                P['trade'].append(dict(id=f[1], coin=f[2], t=f[3], side=f[4], price=f[5], amount=f[6], arr=arr))
            elif f[0] in ('book', 'quote'):
                assert len(f) in (6, 7); sec(f[3]); arr = f[6] if len(f) == 7 and f[6] != '' else f[3]; sec(arr)
                P[f[0]].append(dict(id=f[1], coin=f[2], t=f[3], bid=f[4], ask=f[5], arr=arr))
            elif f[0] == 'px':
                assert len(f) == 5 and num(f[4]) is not None and num(f[4]) > 0; sec(f[2]); sec(f[3]); P['px'].append((f[1], f[2], f[3], f[4]))
            elif f[0] == 'band':
                assert len(f) == 6 and num(f[4]) is not None and num(f[5]) is not None and 0 < num(f[4]) < num(f[5]); sec(f[2]); sec(f[3])
                P['band'].append((f[1], f[2], f[3], f[4], f[5]))
            elif f[0] == 'bookfeed':
                assert len(f) == 4 and f[2] == 'stop'; sec(f[3]); P['bookfeed'][f[1]] = f[3]
            elif f[0] == 'file':
                assert len(f) == 5 and f[2] in ('TR', 'BT', 'QU') and f[3] in ('D', 'D-1', 'D-2') and f[4] in ('none', 'empty20', 'changed')
                P['files'][(f[1], f[2], f[3])] = f[4]
            elif f[0] == 'day':
                assert f[1:] == ['full']; P['full'] = True
            else:
                P['bad'].append(it)
        except (IndexError, ValueError, AssertionError):
            P['bad'].append(it)
    if P['roster'] is None:
        P['roster'] = []
    return P


def mclock(P):
    h, mi = P['m'].split(':')
    return int(h) * 60 + int(mi)


def _dname(D, d):
    return {D: 'D', shift(D, -1): 'D-1', shift(D, -2): 'D-2'}[d]


def trades_file(P, c, d, m):
    """the trades file of (c, d) as the grammar says the planter writes it: None (no file), [] (a 20-byte empty gzip) or the rows
    (t, a, side, price, amount, id) in file order: the background, the plant's changes, the planted trades stamped in d"""
    D = DAY; dn = _dname(D, d); how = P['trades'].get(c, ('', '')); fs = P['files'].get((c, 'TR', dn))
    if fs == 'none' or (how[0] == 'none' and how[1] == dn):
        return None
    if fs == 'empty20':
        return []
    us = lambda s: m + sec(s)
    a0 = d0_of(d); rate, lag = 60, 50_000
    if how[0] == 'ratios' and d != D:
        rate = 200
    if how[0] == 'lag':
        lag = sec(how[1])
    if how[0] == 'lagD':
        rate, lag = (60, sec(how[1])) if d == D else (200, 50_000)
    times = [a0 + k * MIN + (MIN * j) // rate for k in range(1440) for j in range(rate)]
    if how[0] == 'stop':
        times = [x for x in times if x <= us(how[1])]
    elif how[0] == 'thin':
        times = [x for x in times if not (m - 600 * US <= x < m)] + ([m - 20 * US] if a0 <= m - 20 * US < a0 + DAYUS else [])
    elif how[0] == 'ratios':
        rs = [float(x) for x in how[1].split(',')]; n = len(rs)
        if any(a0 <= m - (n - i) * MIN < a0 + DAYUS for i in range(n)):
            times = [x for x in times if not (m - n * MIN <= x < m)]
            for i, r in enumerate(rs):
                start = m - (n - i) * MIN; k = round(r * 200)
                if a0 <= start < a0 + DAYUS:
                    times += [start + (MIN * j) // k for j in range(k)]
    elif how[0] == 'gap':
        g0, g1 = us(how[1].split(':')[0]), us(how[1].split(':')[1])
        times = [x for x in times if not (g0 < x < g1)]
    pxr = [(m + sec(a), m + sec(b), pr) for cc, a, b, pr in P['px'] if cc == c]
    bdr = [(m + sec(a), m + sec(b), lo, hi) for cc, a, b, lo, hi in P['band'] if cc == c]

    def price_at(x):
        p = '100'
        for a, b, pr in pxr:
            if a <= x <= b:
                p = pr
        for a, b, lo, hi in bdr:
            if a <= x <= b and (x // US) % 60 % 3 < 2:
                p = (lo, hi)[(x // US) % 60 % 3]
        return p
    rows = [(x, x + lag, 'buy', price_at(x) if (pxr or bdr) else '100', '1', '') for x in sorted(times)]
    pl = [(us(r['t']), us(r['arr']), r['side'], r['price'], r['amount'], r['id']) for r in P['trade'] if r['coin'] == c]
    return sorted(rows + [r for r in pl if a0 <= r[0] < a0 + DAYUS], key=lambda r: r[0])     # stable: background first at one stamp


def book_file(P, c, d, kind, m):
    """the book_ticker (BT) or quotes (QU) file of (c, d): None, [] or the rows (t, a, bid, ask) in file order: the background (a row
    every whole second, bid 99.95, ask 100.05, received 2 ms late; book_ticker's stops at bookfeed) and the planted rows received in d,
    ordered by arrival, then stamp, a background row before a planted one, planted rows in the order planted"""
    D = DAY; dn = _dname(D, d); fs = P['files'].get((c, kind, dn))
    if fs == 'none':
        return None
    if fs == 'empty20':
        return []
    a0 = d0_of(d); stop = m + sec(P['bookfeed'][c]) if kind == 'BT' and c in P['bookfeed'] else None
    rows = [(x + 2000, x, 0, 0, '99.95', '100.05') for x in range(a0, a0 + DAYUS, US) if stop is None or x <= stop]
    for i, r in enumerate(P['book' if kind == 'BT' else 'quote']):
        if r['coin'] == c:
            t, a = m + sec(r['t']), m + sec(r['arr'])
            if a0 <= a < a0 + DAYUS:
                rows.append((a, t, 1, i, r['bid'], r['ask']))
    rows.sort(key=lambda r: r[:4])
    return [(t, a, b, k) for a, t, _, _, b, k in rows]


def world(P):
    """the planted files of every roster coin, generated from the plant (one kept at a time)"""
    if P['src'] in _W:
        return _W[P['src']]
    D = DAY; Dp, Dpp = shift(D, -1), shift(D, -2); d0 = d0_of(D); m = d0 + mclock(P) * MIN
    W = dict(D=D, d0=d0, m=m, tr={}, bt={}, qu={})
    for c in P['roster']:
        W['tr'][c] = {d: trades_file(P, c, d, m) for d in (Dpp, Dp, D)}
        W['bt'][c] = {d: book_file(P, c, d, 'BT', m) for d in (Dp, D)}
        W['qu'][c] = {d: book_file(P, c, d, 'QU', m) for d in (Dp, D)}
    _W.clear(); _W[P['src']] = W
    return W


def trade_rows(rows):
    """planted trades rows -> the reading's (t, a, bad, dup, price): bad as the card's rule 6 says; dup an id seen before in the file"""
    out, seen = [], set()
    for t, a, side, price, amount, rid in rows:
        p, q = num(price), num(amount)
        bad = side not in ('buy', 'sell') or p is None or q is None or p <= 0 or q <= 0
        dup = rid != '' and rid in seen
        seen.add(rid)
        out.append((t, a, bad, dup, None if bad else p))
    return out


def book_rows(rows):
    """planted book rows -> the reading's (t, a, bad, bid, ask): a row is bad when a price is not a positive number or bid >= ask"""
    out = []
    for t, a, b, k in rows:
        pb, pa = num(b), num(k)
        bad = pb is None or pa is None or pb <= 0 or pa <= 0 or pb >= pa
        out.append((t, a, bad, pb, pa))
    return out


def counts(rows, d):
    """the minute counts of day d (the thin rule's input): the rows with both stamps stamped in minute i of d and received by its end;
    good or bad (G4)"""
    d0 = d0_of(d); c = [0] * 1440
    for r in rows:
        t, a = r[0], r[1]
        if t < 0 or a < 0:
            continue
        i = (t - d0) // MIN
        if 0 <= i < 1440 and a <= d0 + (i + 1) * MIN:
            c[i] += 1
    return c


def thin_states(tr, d, depth, memo):
    """(the state of each minute of d or None, the base is missing, the end state (on, good)): A1 R8 rule C on the minute counts of d
    over the median count of d - 1 (under 1% starts it, 5 minutes in a row at 20% or more end it), the state carried in from d - 1
    computed depth days back (card rule 6: it carries over midnight)"""
    key = (d, depth)
    if key in memo:
        return memo[key]
    on, good = False, 0
    if depth > 0:
        prev = thin_states(tr, shift(d, -1), depth - 1, memo)
        if prev[0] is not None:
            on, good = prev[2]
    cur, prv = tr.get(d), tr.get(shift(d, -1))
    base = statistics.median(counts(prv, shift(d, -1))) if prv is not None else 0
    if cur is None or base <= 0:
        memo[key] = (None, True, (on, good))
        return memo[key]
    st = []
    for x in counts(cur, d):
        r = x / base
        if r < 0.01:
            on, good = True, 0
        elif on:
            good = good + 1 if r >= 0.20 else 0
            if good >= 5:
                on, good = False, 0
        st.append(on)
    memo[key] = (st, False, (on, good))
    return memo[key]


def trades_read(tr, D, E, coin):
    """card rules 1 to 8 at each moment of E (sorted, microseconds, inside D): per moment dict(reason, close, high, low, notrade,
    known_at, flags). tr = {day: None (no file) or [(t, a, bad, dup, price)] in file order} for D - 2, D - 1 and D. One pass over the
    rows: a row (t, a) makes the coin alive at every e in [max(t, a), t + 60 s] and lies in the window of every e in [max(t, a), t + 60 s)"""
    d0 = d0_of(D); Dp = shift(D, -1); n = len(E)
    alive, badw, dup = [False] * n, [False] * n, [False] * n
    best, hi, lo, ka, car = [None] * n, [None] * n, [None] * n, [None] * n, [None] * n
    for rank, d in ((0, Dp), (1, D)):
        for i, (t, a, bad, dp, p) in enumerate(tr.get(d) or []):
            if t < 0 or a < 0:
                continue
            j0 = bisect.bisect_left(E, max(t, a))
            for j in range(j0, bisect.bisect_right(E, t + MIN)):
                alive[j] = True
            for j in range(j0, bisect.bisect_left(E, t + MIN)):
                if bad:
                    badw[j] = True
                    continue
                if best[j] is None or (t, rank, i) > best[j][0]:
                    best[j] = ((t, rank, i), p)
                hi[j] = p if hi[j] is None or p > hi[j] else hi[j]
                lo[j] = p if lo[j] is None or p < lo[j] else lo[j]
                ka[j] = a if ka[j] is None or a > ka[j] else ka[j]
                dup[j] = dup[j] or bool(dp)
            if not bad and j0 < n and (car[j0] is None or (t, rank, i) > car[j0][0]):
                car[j0] = ((t, rank, i), p, a)
    run = None
    for j in range(n):
        if car[j] is not None and (run is None or car[j][0] > run[0]):
            run = car[j]
        car[j] = run
    memo = {}; th = thin_states(tr, D, 1, memo); thp = thin_states(tr, Dp, 0, memo)
    out = []
    for j, e in enumerate(E):
        k = (e - d0) // MIN - 1
        st = th if k >= 0 else thp
        thin = bool(st[0][k]) if st[0] is not None else False
        if tr.get(D) is None or (e - MIN < d0 and tr.get(Dp) is None):
            rs = 'NO_FILE'
        elif not alive[j] or (best[j] is None and car[j] is None):
            rs = 'TRADES_HOLE'
        elif thin:
            rs = 'THIN_FEED'
        elif badw[j]:
            rs = 'BAD_INPUT'
        else:
            rs = None
        if rs:
            out.append(dict(reason=rs, close=None, high=None, low=None, notrade=None, known_at=e, flags=[]))
            continue
        fl = (['DUPLICATE_ROW:' + coin] if best[j] is not None and dup[j] else []) + (['NO_RATE_BASE:' + coin] if st[0] is None else [])
        if best[j] is not None:
            out.append(dict(reason=None, close=best[j][1], high=hi[j], low=lo[j], notrade=0, known_at=ka[j], flags=sorted(fl)))
        else:
            out.append(dict(reason=None, close=car[j][1], high=car[j][1], low=car[j][1], notrade=1, known_at=car[j][2], flags=sorted(fl)))
    return out


def book_read(bk, D, E, coin):
    """card rules 9 to 13 at each moment of E (sorted, microseconds, inside D): per moment dict(reason, mid, known_at, flags).
    bk = {day: None (no file) or a file}, a file being (n, rows(), price(i)): rows() yields (i, t, a, bad) in file order, price(i) gives
    (bid, ask). The top in force at e: the last good row of D's file, in file order, with t <= e and a <= e; when none, D - 1's (G3)."""
    Dp = shift(D, -1); n = len(E); fD = bk.get(D)
    g, b = [-1] * n, [-1] * n
    if fD is not None:
        for i, t, a, bad in fD[1]():
            if t < 0 or a < 0:
                continue
            j0 = bisect.bisect_left(E, max(t, a))
            if j0 < n:
                if bad:
                    b[j0] = max(b[j0], i)
                else:
                    g[j0] = max(g[j0], i)
        for j in range(1, n):
            g[j] = max(g[j], g[j - 1]); b[j] = max(b[j], b[j - 1])
    out = []
    for j, e in enumerate(E):
        if fD is None:
            out.append(dict(reason='NO_FILE', mid=None, known_at=e, flags=[])); continue
        if g[j] >= 0:
            src, i, skipped = fD, g[j], b[j] > g[j]
        else:
            fP = bk.get(Dp)
            if fP is None:
                out.append(dict(reason='NO_FILE', mid=None, known_at=e, flags=[])); continue
            src, i, skipped = fP, -1, b[j] >= 0
            for k, t, a, bad in fP[3](e):
                if t < 0 or a < 0 or max(t, a) > e:
                    continue
                if bad:
                    skipped = True; continue
                i = k; break
            if i < 0:
                out.append(dict(reason='BOOK_HOLE', mid=None, known_at=e, flags=[])); continue
        t, a, bid, ask = src[2](i)
        if e - t > BOOK_MAX:
            out.append(dict(reason='BOOK_HOLE', mid=None, known_at=e, flags=[])); continue
        out.append(dict(reason=None, mid=(bid + ask) / 2, known_at=a, flags=['SKIPPED_BAD_ROW:' + coin] if skipped else []))
    return out


def listfile(rows):
    """a planted book file [(t, a, bad, bid, ask)] as book_read takes it: (n, rows forward, row i, rows backward from the end)"""
    if rows is None:
        return None
    return (len(rows), lambda: ((i, r[0], r[1], r[2]) for i, r in enumerate(rows)), lambda i: (rows[i][0], rows[i][1], rows[i][3], rows[i][4]),
            lambda e: ((i, rows[i][0], rows[i][1], rows[i][2]) for i in range(len(rows) - 1, -1, -1)))


def reading(P, coin, E):
    """the planted world's readings of a coin at the moments E: (trades, book_ticker, quotes)"""
    W = world(P); key = (P['src'], coin, tuple(E))
    if key in _A:
        return _A[key]
    tr = {d: (None if rows is None else trade_rows(rows)) for d, rows in W['tr'][coin].items()}
    bt = {d: listfile(None if rows is None else book_rows(rows)) for d, rows in W['bt'][coin].items()}
    qu = {d: listfile(None if rows is None else book_rows(rows)) for d, rows in W['qu'][coin].items()}
    _A[key] = (trades_read(tr, W['D'], E, coin), book_read(bt, W['D'], E, coin), book_read(qu, W['D'], E, coin))
    return _A[key]


QTY = {'close': 'close', 'high': 'high', 'low': 'low', 'no trade': 'notrade'}


def shown(S, r):
    """a reading as the edges file writes a value"""
    if r['reason']:
        return 'EMPTY:' + r['reason']
    return fmt(r['mid'] if S['quantity'] == 'mid' else r[QTY[S['quantity']]])


def answer(P, s, at='m', coin=None):
    """the answer of setting s (a SETTINGS_C13 row) at 'at' (m, or fire+<s>) for coin (the first roster coin when none):
    dict(value, flags, known_at (seconds from m), stale, variants); None when the plant does not parse"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in P['files'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    if not P['roster']:
        return dict(value='EMPTY:NO_ROSTER', flags=[], known_at=0.0, stale=False, variants={})
    c = coin or P['roster'][0]
    W = world(P); m = W['m']; x = 0 if at == 'm' else sec(at.split('+')[1]); E = sorted({m, m + x})
    trd, bkd, qud = reading(P, c, E)
    pick = lambda rs: rs[E.index(m)], lambda rs: rs[E.index(m + x)]
    S = s; mid = S['quantity'] == 'mid'
    src = bkd if mid else trd
    r = pick[0](src); var = {}
    if at != 'm':
        var['V-FIRE'] = shown(S, pick[1](src))
    if mid:
        var['V-QUOTES'] = shown(S, pick[0](qud))
    return dict(value=shown(S, r), flags=sorted(r['flags']) if not r['reason'] else [], known_at=(r['known_at'] - m) / US,
                stale=r['reason'] in STALE, variants=var)


# ---- T3: the same reading on a real day, the rows given by the proven readers' packs (a runner job; one coin per process) ----
CH = 500_000


class PackTrades:
    """a trades pack (prod_reader_trades_v1) as the reading's rows (t, a, bad, dup, price), the price on the scale 10^S, chunk by chunk"""

    def __init__(self, pk, S):
        self.pk, self.f = pk, 10 ** (S - pk['meta']['pp'])

    def __iter__(self):
        z = self.pk
        for s in range(0, len(z['t']), CH):
            sl = slice(s, s + CH)
            yield from zip(z['t'][sl].tolist(), z['arr'][sl].tolist(), z['bad'][sl].tolist(), z['dup'][sl].tolist(),
                           [x * self.f for x in z['px'][sl].tolist()])


def packfile(pk):
    """a book pack (prod_reader_book_ticker_v2 or prod_reader_quotes_v2) as book_read takes a file; None for NO_FILE"""
    if pk['meta']['status'] == 'NO_FILE':
        return None
    t, a, bad, n, sc = pk['t'], pk['arr'], pk['bad'], len(pk['t']), Decimal(10) ** pk['meta']['pp']

    def fwd():
        for s in range(0, n, CH):
            yield from zip(range(s, min(s + CH, n)), t[s:s + CH].tolist(), a[s:s + CH].tolist(), bad[s:s + CH].tolist())

    def back(e):
        for s in range(n, 0, -CH):
            lo = max(0, s - CH)
            yield from reversed(list(zip(range(lo, s), t[lo:s].tolist(), a[lo:s].tolist(), bad[lo:s].tolist())))
    return (n, fwd, lambda i: (int(t[i]), int(a[i]), Decimal(int(pk['bid_px'][i])) / sc, Decimal(int(pk['ask_px'][i])) / sc), back)


def coin_day(coin, D, store=None, packs=None, symbol=None):
    """T3: the reading of every C13 setting of a coin at the 1,440 minute ends of D, from the readers' packs:
    {name: [(as_of_us, value, known_at_us, stale, reason, flags)]} for S01 to S05 and S05.quotes_off"""
    import os, prod_reader_trades_v1 as RT, prod_reader_book_ticker_v2 as RB, prod_reader_quotes_v2 as RQ, paths_v1 as PT
    store = store or PT.STORE; packs = packs or PT.PACKS; sym = symbol or coin + 'USDT'
    d0 = d0_of(D); E = [d0 + k * MIN for k in range(1440)]; days = [shift(D, -2), shift(D, -1), D]
    rt = RT.TradesReader(coin, store=store, packs=os.path.join(packs, 'trades_v1'), symbol=sym)
    pk = {d: rt.pack(d) for d in days}; S = max(pk[d]['meta']['pp'] for d in days)
    tr = {d: (PackTrades(pk[d], S) if pk[d]['meta']['has'] else None) for d in days}
    trd = trades_read(tr, D, E, coin); del tr, pk
    sc = Decimal(10) ** S
    for r in trd:
        for k in ('close', 'high', 'low'):
            if r[k] is not None:
                r[k] = Decimal(r[k]) / sc
    res = {}
    for name, R, sub in (('S05', RB.BookTickerReader, 'book_ticker_v2'), ('S05.quotes_off', RQ.QuotesReader, 'quotes_v2')):
        rd = R(coin, store=store, packs=os.path.join(packs, sub), symbol=sym)
        bk = {D: packfile(rd.pack(D))}; bk[shift(D, -1)] = None
        first = book_read(bk, D, E, coin)
        if bk[D] is not None and any(r["reason"] == "NO_FILE" for r in first):
            bk[shift(D, -1)] = packfile(rd.pack(shift(D, -1)))  # D - 1 only where no row of D stands (G3)
            first = book_read(bk, D, E, coin); rd.forget(shift(D, -1))
        rd.forget(D); res[name] = first
    out = {}
    for sid, q in (('S01', 'close'), ('S02', 'high'), ('S03', 'low'), ('S04', 'notrade')):
        out[sid] = [(e, None if r['reason'] else fmt(r[q]), r['known_at'], r['reason'] in STALE, r['reason'], ','.join(r['flags']))
                    for e, r in zip(E, trd)]
    for name, rs in res.items():
        out[name] = [(e, None if r['reason'] else fmt(r['mid']), r['known_at'], r['reason'] in STALE, r['reason'], ','.join(r['flags']))
                     for e, r in zip(E, rs)]
    return out
