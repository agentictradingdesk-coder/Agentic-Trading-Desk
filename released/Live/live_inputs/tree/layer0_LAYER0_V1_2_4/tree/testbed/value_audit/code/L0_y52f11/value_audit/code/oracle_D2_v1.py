#!/usr/bin/env python3
"""oracle_D2_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF D2 top_of_book on a
planted input, written from registers/CARD_D2_V1.md part 3 (rules 1 to 17) only, never from the producer or a reader. The plant is read
with oracle_D1_v1.parse() (the grammar of plant_Q4_v1.py, proven by D1's T2) after expand() has written out the two items plant_Q4_v2.py
adds:
 every:<bt|qt>:<COIN>:<from>:<to>:<step>:<bid_px>:<bid_qty>:<ask_px>:<ask_qty>   (a planted row stamped at from, from + step, ... up to
   to, seconds from m, each received 0.05 s after its stamp)
 hist3:<bt|qt>:<COIN>   (three every items: at each minute end m - j min, j = 1 to 1439, the coin's top in force has the bid 100 x 10 and
   the ask 101.1 x 10 for j = 1, 4, ..., 101.2 x 10 for j = 2, 5, ..., 101 x 10 for j = 3, 6, ...: rows 30 s before those minute ends)
edges_check_v14.py calls parse() and answer().
THE READING IS LAZY: no day of rows is built. The rows read of a coin and stream (rule 1) are its planted rows and its background rows (a
row at every whole second of D-1 and D, received 0.05 s after its stamp, in the file of its arrival day, but at a planted second, inside
a gap, after a stop, or in a file with no rows); the row in force at a moment u (rule 2) is the later in file order of the last background
row and the last planted row stamped by u and received by u; a background row's top is the last good planted top before it in its file
(else the coin's top); a row with no stamp stands at the row before it (rule 1). File order: D-1's file first, then the arrival, the
stamp, the background before the planted, the planting order.
READING NOTES: G1 the day of a moment is the day of its own: a minute end of D-1 in the history of S05 needs the file of D-1 (and the file
of D-2 never: rule 12 reads after e - 24 h, rule 5's 30 s stay inside D-1); G2 a row is judged as in oracle_D1_v1 (another symbol or no
stamp, a value not a decimal or 0 or below, a side with one of its two or none, crossed); G3 known_at is in seconds from m."""
import math
from bisect import bisect_left, bisect_right
from decimal import Decimal
from fractions import Fraction
import oracle_D1_v1 as G
US = 1_000_000; MIN = 60 * US; DAY = 86_400 * US; GAP = 30 * US; LAG = 50_000; K = Fraction('1.4826'); NEED = 720
INF = 1 << 62


def expand(plant):
    out = []
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        try:
            if f[0] == 'every':
                assert len(f) == 10 and f[1] in G.STREAMS
                a, b, s = G.us(f[3]), G.us(f[4]), G.us(f[5]); assert s > 0 and a <= b
                n = 0
                while a + n * s <= b:
                    out.append('%s:ev%d_%d:%s:%s:%s' % (f[1], len(out), n, f[2], Decimal(a + n * s) / US, ':'.join(f[6:10]))); n += 1
                continue
            if f[0] == 'hist3':
                assert len(f) == 3 and f[1] in G.STREAMS
                for a, ask in ((-86310, '101.1'), (-86370, '101.2'), (-86250, '101')):
                    out.append('every:%s:%s:%d:%d:180:100:10:%s:10' % (f[1], f[2], a, {-86310: -90, -86370: -150, -86250: -210}[a], ask))
                continue
        except (AssertionError, ValueError, IndexError):
            out.append('nonsense:' + it); continue
        out.append(it)
    return '; '.join(out) if not any(x.startswith('every:') for x in out) else expand('; '.join(out))


def parse(plant):
    P = G.parse(expand(plant))
    P['_st'] = {}
    return P


class Stream:
    """the rows read of one coin and stream, lazily (rule 1)"""

    def __init__(self, P, coin, st):
        self.z = z = G.zero(P); self.coin = coin
        self.top = P['top'].get(coin, G.DEFAULT_TOP)
        self.has = {0: G.exists(P, coin, st, 'D-1'), 1: G.exists(P, coin, st, 'D')}          # a file there (NO_FILE: rule 5)
        self.rows_in = {d: self.has[d] and P['files'].get((coin, st, ('D-1', 'D')[d])) not in ('empty20', 'header') for d in (0, 1)}
        self.bg = coin in (P['roster'] or [])
        self.gaps = [g for s, c, g in P['gaps'] if s == st and c == coin]; self.stop = P['stops'].get((st, coin))
        pl = [dict(r) for r in P['rows'] if r['coin'] == coin and r['st'] == st]
        self.whole = {r['t'] for r in pl if r['how'] == '' and r['t'] % US == 0}
        for r in pl:
            r['f'] = 0 if r['a'] < z else 1
            r['key'] = (r['f'], r['a'], r['t'], 1, r['k'])
            r['good'] = G.good(r['v']) and r['how'] == ''
        pl = sorted([r for r in pl if self.rows_in[r['f']] and z - DAY <= r['a'] < z + DAY], key=lambda r: r['key'])
        self.pl = pl; self.keys = [r['key'] for r in pl]
        self.goodtop = {0: [], 1: []}                                                        # per file: (key, top) of the good planted rows
        for r in pl:
            if r['good']:
                self.goodtop[r['f']].append((r['key'], r['v']))
        for r in pl:                                                                         # rule 1: a row with no stamp stands at the row before it
            r['own'] = r['how'] == ''
            if not r['own']:
                p = self.before(r['key'])
                r['t'], r['a'] = (p['t'], p['a']) if p is not None else (None, None)

    def bg_ok(self, s):
        """the background row of the whole second s exists"""
        t = s * US; f = 0 if t + LAG < self.z else 1
        return self.bg and self.z - DAY <= t + LAG < self.z + DAY and self.rows_in[f] and t not in self.whole \
            and not any(g0 < t < g1 for g0, g1 in self.gaps) and not (self.stop is not None and t > self.stop)

    def bg_down(self, s):
        """the largest whole second s' <= s whose background row exists, or None"""
        lo = (self.z - DAY) // US
        while s >= lo:
            t = s * US
            if not self.bg or t + LAG < self.z - DAY:
                return None
            if self.bg_ok(s):
                return s
            g = [g0 for g0, g1 in self.gaps if g0 < t < g1]
            if g:
                s = min(s - 1, math.floor(min(g) / US)); continue
            if self.stop is not None and t > self.stop:
                s = min(s - 1, math.floor(self.stop / US)); continue
            f = 0 if t + LAG < self.z else 1
            if not self.rows_in[f]:
                s = min(s - 1, math.floor((self.z - LAG - 1) / US)) if f == 1 else lo - 1; continue
            s -= 1
        return None

    def bg_row(self, s):
        t = s * US; f = 0 if t + LAG < self.z else 1; key = (f, t + LAG, t, 0, 0)
        g = self.goodtop[f]; i = bisect_left(g, (key,)) - 1
        return dict(t=t, a=t + LAG, v=g[i][1] if i >= 0 else self.top, good=True, own=True, key=key)

    def before(self, key):
        """the row read with the largest key below key (rule 1's row before), or None"""
        f, a, t = key[0], key[1], key[2]
        s = math.floor((a - LAG) / US)
        while s is not None and (0 if s * US + LAG < self.z else 1, s * US + LAG, s * US, 0, 0) >= key:
            s -= 1
        if s is not None and (0 if s * US + LAG < self.z else 1) > f:
            s = math.floor((self.z - LAG - 1) / US)
        s = self.bg_down(s) if s is not None else None
        cands = [self.bg_row(s)] if s is not None else []
        i = bisect_left(self.keys, key) - 1
        if i >= 0:
            cands.append(self.pl[i])
        return max(cands, key=lambda r: r['key']) if cands else None

    def finish(self):
        self.pa = [r['a'] if r['a'] is not None else -INF for r in self.pl]
        self.maxneg = max([0] + [r['t'] - r['a'] for r in self.pl if r['t'] is not None])

    def in_force(self, u):
        """rule 2: the last row read stamped at or before u and received by u"""
        s = self.bg_down(math.floor((u - LAG) / US))
        cands = [self.bg_row(s)] if s is not None else []
        i = bisect_right(self.pa, u) - 1
        while i >= 0 and (self.pl[i]['t'] is None or self.pl[i]['t'] > u):
            i -= 1
        if i >= 0:
            cands.append(self.pl[i])
        return max(cands, key=lambda r: r['key']) if cands else None

    def seen(self, u):
        """rule 3: a row read (good or bad, its own stamp) stamped in [u - 30 s, u] and received by u"""
        s = self.bg_down(math.floor((u - LAG) / US))
        if s is not None and s * US >= u - GAP:
            return True
        i = bisect_right(self.pa, u) - 1
        while i >= 0 and self.pa[i] >= u - GAP - self.maxneg:
            r = self.pl[i]
            if r['own'] and u - GAP <= r['t'] <= u:
                return True
            i -= 1
        return False


def stream(P, coin, st):
    k = (coin, st)
    if k not in P['_st']:
        s = Stream(P, coin, st); s.finish(); P['_st'][k] = s
    return P['_st'][k]


def coin_state(P, coin, st, u):
    """(reason or None, the row in force) of a coin at the moment u (rules 2 to 6; G1: the day of u)"""
    S = stream(P, coin, st)
    need = ([1] + ([0] if u - GAP < S.z else [])) if u >= S.z else [0]
    if not all(S.has[d] for d in need):
        return 'NO_FILE', None                                                           # rule 5
    if not S.seen(u):
        return 'BOOK_HOLE', None                                                         # rule 3
    r = S.in_force(u)
    if r is None:
        return 'BOOK_HOLE', None
    return ('BAD_INPUT', r) if not r['good'] else (None, r)                              # rule 4


def values(r):
    """rules 7 to 10, exact: microprice, micro_dev, ob_imb, spread"""
    bp, bq, ap, aq = (Fraction(Decimal(x)) for x in r['v'])
    mp = (ap * bq + bp * aq) / (bq + aq); mid = (ap + bp) / 2
    return mp, (mp - mid) / mid * 10 ** 4, (bp * bq - ap * aq) / (bp * bq + ap * aq), (ap - bp) / mid * 10 ** 4


def rnd(x, n):
    k = math.floor(abs(x) * 10 ** n + Fraction(1, 2))
    return ('-' if x < 0 and k else '') + '%d.%0*d' % (k // 10 ** n, n, k % 10 ** n)


def median(xs):
    xs = sorted(xs); n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def market(P, st, u):
    """rule 11: (reason or None, exact median spread, flags, known_at, stale, coverage)"""
    key = ('_mk', st, u)
    if key not in P:
        res = {c: coin_state(P, c, st, u) for c in P['roster']}; vis = [c for c in P['roster'] if res[c][0] is None]
        if not vis:
            rs = {res[c][0] for c in P['roster']}
            P[key] = (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY', None, [], u, all(res[c][0] == 'BOOK_HOLE' for c in P['roster']), 0)
        else:
            P[key] = (None, median([values(res[c][1])[3] for c in vis]), sorted('BAD_INPUT:' + c for c in P['roster'] if res[c][0] == 'BAD_INPUT'),
                      max(res[c][1]['a'] for c in vis), False, len(vis))
    return P[key]


def spread_z(P, st, e):
    """rule 12: (value as shown, known_at, stale)"""
    x = market(P, st, e)
    if x[0] is not None:
        return 'EMPTY:' + x[0], e, x[4]
    z = G.zero(P); n0 = math.floor((e - DAY - z) / MIN) + 1; n1 = math.ceil((e - z) / MIN) - 1
    hist = [v[1] for v in (market(P, st, z + n * MIN) for n in range(n0, n1 + 1)) if v[0] is None]
    if len(hist) < NEED:
        return 'EMPTY:THIN_HISTORY', e, False
    med = median(hist); mad = median([abs(v - med) for v in hist])
    if mad == 0:
        return 'EMPTY:FLAT_HISTORY', e, False
    return rnd((x[1] - med) / (K * mad), 4), x[3], False


def answer(P, s, at='m', coin=None):
    """the answer of setting s (a SETTINGS_D2 row) at 'at' for coin (coin scope; the first roster coin when none) or the market"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in P['files'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})      # rule 16
    e = G.at_us(at)
    if not P['roster']:
        return dict(value='EMPTY:NO_ROSTER', flags=[], known_at=e / US, stale=False, variants={})   # rule 15
    sid = s['setting']
    if s['scope'] == 'coin':
        c = coin or P['roster'][0]; out = {}
        for st in ('bt', 'qt'):
            rs, r = coin_state(P, c, st, e)
            if rs:
                out[st] = ('EMPTY:' + rs, e, rs == 'BOOK_HOLE')
            else:
                v = values(r); out[st] = ((rnd(v[0], 10), rnd(v[1], 4), rnd(v[2], 6))[int(sid[1:]) - 1], r['a'], False)
        return dict(value=out['bt'][0], flags=[], known_at=out['bt'][1] / US, stale=out['bt'][2], variants={'V-QUOTES': out['qt'][0]})
    if sid == 'S04':
        m = {st: market(P, st, e) for st in ('bt', 'qt')}
        show = {st: ('EMPTY:' + m[st][0]) if m[st][0] else rnd(m[st][1], 4) for st in m}
        return dict(value=show['bt'], flags=m['bt'][2] if m['bt'][0] is None else [], known_at=m['bt'][3] / US, stale=m['bt'][4],
                    variants={'V-QUOTES': show['qt'], 'V-COV': str(m['bt'][5])})
    zb, zq = spread_z(P, 'bt', e), spread_z(P, 'qt', e)
    return dict(value=zb[0], flags=[], known_at=zb[1] / US, stale=zb[2], variants={'V-QUOTES': zq[0], 'V-COV': str(market(P, 'bt', e)[5])})
