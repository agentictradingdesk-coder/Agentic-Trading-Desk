#!/usr/bin/env python3
"""oracle_C10_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3, THE INDEPENDENT READING OF C10 price_legs, written from
registers/CARD_C10_V1.md (rules 1 to 19) only, never from the producer prod_C10_v1.py, on C13's independent reading (oracle_C13_v3.py:
parse, world, trade_rows, trades_read by plain loops): exact fractions, every quotient and median rounded once to 12 decimal places,
half up, a tie away from zero; the chain a plain loop over the minutes. One reading, two uses: dials (rule 2), Chain (rules 3 to 13),
coin_value and market (rules 14 to 16); (1) the edge cases (edges_check_v14.py --card, T2): parse(plant), answer(P, settings row, at,
coin); (2) the real day (T3, a runner job): coin_reading(job) (C13's trades reading of a coin from the trades reader's packs of D - 3 to
D at the minute ends of D - 1 and D) and day_values(readings, D).
Variants: V-FIRE (<setting>.fire_second_off: the chain through the last minute end strictly before the fire, stepped once more with
C13's 60 s ending at the fire under the dial of the windows ending there), V-COV (<setting>.coverage).
READING NOTES (choices the card does not spell out; the producer makes the same): H1 C13 at a minute end of D - 1 is C13 computed for
the day D - 1 (oracle_C8 H1); H2 a dial window reads only the minute ends of D - 1 and D (the inputs), so the first 119 minutes of D - 1
read short windows; H3 the dial's known_at at t is the latest C13 known_at at t of the coins the dial counts there, none when carried;
H4 a leg's pullback at its own extreme minute counts in its run; H5 the swings of the last 8 are those confirmed up to e, the swing
points ordered by their confirmation; H6 at a fire whose last full minute is not stepped (C13 empty there) the chain is the one before."""
from fractions import Fraction
from decimal import Decimal
import oracle_C13_v3 as O13
US, MIN = O13.US, O13.MIN
STALE = ('TRADES_HOLE', 'THIN_FEED')
parse = O13.parse
_R = {}
XS = (Fraction(1, 4), Fraction(1, 2), Fraction(1))


def rnd(x):
    s = -1 if x < 0 else 1; a = abs(x) * 10 ** 12; q = a.numerator // a.denominator
    if a - q >= Fraction(1, 2):
        q += 1
    return O13.fmt(Decimal(s * q).scaleb(-12))


def frac(v):
    return Fraction(Decimal(v)) if isinstance(v, Decimal) else Fraction(v)


def median(xs):
    s = sorted(xs); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def dials(R, ends):
    """rule 2 before carrying: {t: (dial or None, known_at or None)} over the minute ends 'ends' (oldest first, D - 1 and D);
    R = {coin: {t: C13 reading}}; the window maxima taken on the readings' decimals, the quotient exact"""
    cols = {}
    for c, Rc in R.items():
        cols[c] = [(None, None) if Rc[t]['reason'] else (Rc[t]['high'], Rc[t]['low']) for t in ends]
    out = {}
    for i, t in enumerate(ends):
        ws, ka = [], []
        for c, Rc in R.items():
            if Rc[t]['reason']:
                continue
            win = [x for x in cols[c][max(0, i - 119):i + 1] if x[0] is not None]
            hi = max(x[0] for x in win); lo = min(x[1] for x in win)
            ws.append(100 * (frac(hi) - frac(lo)) / frac(Rc[t]['close'])); ka.append(Rc[t]['known_at'])
        d = median(ws) if ws else None
        out[t] = (d, max(ka)) if d else (None, None)
    return out


def fire_dial(Rf):
    """the dial at a fire from C13's windows ending at e, e - 60 s, ...: Rf = {coin: [reading at e - k x 60 s, k = 0 .. 119]}"""
    ws, ka = [], []
    for c, rs in Rf.items():
        if rs[0]['reason']:
            continue
        read = [r for r in rs if not r['reason']]
        ws.append(100 * (max(frac(r['high']) for r in read) - min(frac(r['low']) for r in read)) / frac(rs[0]['close'])); ka.append(rs[0]['known_at'])
    d = median(ws) if ws else None
    return (d, max(ka)) if d else (None, None)
class Chain:
    """rules 3 to 13 for one coin and one swing size X: one step per valued minute (a plain loop over the minutes)"""

    def __init__(self, X, d0):
        self.X, self.d0, self.leg, self.swings, self.legs, self.mins = X, d0, None, [], [], []

    def p(self, cl):
        """rule 6 (0 when the leg has no size: the run's pullback, H4)"""
        L = self.leg
        if L['E'] == L['S']:
            return Fraction(0)
        x = (L['E'] - cl) / (L['E'] - L['S']) if L['dir'] == 1 else (cl - L['E']) / (L['S'] - L['E'])
        return min(max(x, Fraction(0)), Fraction(1))

    def begin(self, t, hi, lo, cl):
        self.leg = dict(dir=1, S=cl, E=cl, tE=t, begun=t, run=Fraction(0), rec=None); self.mins = [(t, hi, lo)]

    def step(self, t, hi, lo, cl, dial):
        L = self.leg; self.mins.append((t, hi, lo))
        if L['dir'] == 1:
            if lo <= L['E'] * (1 - self.X * dial / 100):
                return self.reverse(t, -1, cl)
            if hi > L['E']:
                return self.extreme(t, hi, cl)
        else:
            if hi >= L['E'] * (1 + self.X * dial / 100):
                return self.reverse(t, 1, cl)
            if lo < L['E']:
                return self.extreme(t, lo, cl)
        L['run'] = max(L['run'], self.p(cl))

    def extreme(self, t, x, cl):
        L = self.leg; L['E'], L['tE'] = x, t
        if L['run'] > 0:
            L['rec'] = L['run'] if L['rec'] is None else max(L['rec'], L['run'])
        L['run'] = self.p(cl)

    def reverse(self, t, newdir, cl):
        L = self.leg
        self.swings.append(('H' if L['dir'] == 1 else 'L', L['E'], L['tE'], t))
        if t >= self.d0:
            self.legs.append((100 * abs(L['E'] - L['S']) / L['S'], L['rec']))
        after = [(u, h, l) for u, h, l in self.mins if u > L['tE']]
        x = min(l for u, h, l in after) if newdir == -1 else max(h for u, h, l in after)
        tx = next(u for u, h, l in after if (l if newdir == -1 else h) == x)
        self.leg = dict(dir=newdir, S=L['E'], E=x, tE=tx, begun=t, run=Fraction(0), rec=None); self.leg['run'] = self.p(cl)
        self.mins = [m_ for m_ in self.mins if m_[0] >= tx]

    def values(self, t, cl):
        """the coin quantities at t after its step (rules 5 to 13)"""
        L = self.leg; size = 100 * abs(L['E'] - L['S']) / L['S']
        hs = [s for s in self.swings if s[0] == 'H']; ls = [s for s in self.swings if s[0] == 'L']; st = 0
        if len(hs) >= 2 and len(ls) >= 2:
            st = 1 if hs[-1][1] > hs[-2][1] and ls[-1][1] > ls[-2][1] else (-1 if hs[-1][1] < hs[-2][1] and ls[-1][1] < ls[-2][1] else 0)
        med = median([x for x, r in self.legs]) if self.legs else None
        recs = [r for x, r in self.legs if r is not None]
        last8 = self.swings[-8:]

        def since(kind, better):
            pts = [s for s in last8 if s[0] == kind]
            for i in range(len(pts) - 1, 0, -1):
                if better(pts[i][1], pts[i - 1][1]):
                    return (t - pts[i][2]) // MIN
            return None
        return dict(dir=L['dir'], age=(t - L['begun']) // MIN, size=size, pb=None if L['E'] == L['S'] else self.p(cl), st=st,
                    today=sum(1 for s in self.swings if s[3] >= self.d0), total=len(self.swings), n=len(self.legs), med=med,
                    rel=None if not self.legs or med == 0 else size / med, typ=median(recs) if recs else None,
                    hl=since('L', lambda a, b: a > b), lh=since('H', lambda a, b: a < b))


QS = ('leg dir', 'leg age', 'leg size pct', 'pullback share', 'swing structure', 'swing n today', 'swings total', 'prior legs n',
      'prior legs median size pct', 'leg rel size', 'typical pullback share', 'pullback rel', 'min since higher low', 'min since lower high')


def coin_value(q, v, reason, stale, flags, ka):
    """(shown value, exact or None, flags, known_at, stale, reason) of quantity q from the chain's values v, or the reason"""
    E = lambda r: ('EMPTY:' + r, None, [], None, False, r)
    if reason:
        return 'EMPTY:' + reason, None, [], None, stale, reason
    ints = {'leg dir': 'dir', 'leg age': 'age', 'swing structure': 'st', 'swing n today': 'today', 'swings total': 'total', 'prior legs n': 'n',
            'min since higher low': 'hl', 'min since lower high': 'lh'}
    if q in ints:
        x = v[ints[q]]
        if x is None:
            return E('NO_SWING')
        return str(x), Fraction(x), flags, ka, False, ''
    if q == 'leg size pct':
        x = v['size']
    elif q == 'pullback share':
        if v['pb'] is None:
            return E('NO_RANGE')
        x = v['pb']
    elif q == 'prior legs median size pct':
        if v['med'] is None:
            return E('NO_PRIOR_LEG')
        x = v['med']
    elif q == 'leg rel size':
        if v['rel'] is None:
            return E('NO_PRIOR_LEG')
        x = v['rel']
    elif q == 'typical pullback share':
        if v['typ'] is None:
            return E('NO_PULLBACK')
        x = v['typ']
    else:
        if v['pb'] is None:
            return E('NO_RANGE')
        if not v['typ']:
            return E('NO_PULLBACK')
        x = v['pb'] / v['typ']
    return rnd(x), x, flags, ka, False, ''


def market(q, vals):
    """rule 16: q one of the five market quantities; vals = {coin: coin_value of its quantity}: (shown, flags, known_at, stale, coverage)"""
    vis = [c for c, v in vals.items() if not v[5]]; out = {c: v[5] for c, v in vals.items() if v[5]}
    if not vis:
        rs = set(out.values())
        return 'EMPTY:' + (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'), [], None, all(r in STALE for r in out.values()), 0
    fl = sorted({f for c in vis for f in vals[c][2]} | {'BAD_INPUT:' + c for c, r in out.items() if r == 'BAD_INPUT'})
    xs = [vals[c][1] for c in vis]
    if q == 'up leg share':
        x = Fraction(sum(1 for y in xs if y == 1), len(xs))
    elif q == 'big leg share':
        x = Fraction(sum(1 for y in xs if y > 1), len(xs))
    else:
        x = median(xs)
    return rnd(x), fl, max(vals[c][3] for c in vis), False, len(vis)


def run(series, dl, X, d0, upto):
    """the chain of one coin over series = [(t, C13 reading)] (oldest first) up to the minute end upto: (Chain or None, the dial known,
    the state at upto: (values or None, reason, stale, flags, known_at)), the dial carried (rule 2)"""
    ch, known, last = None, None, None
    for t, r in series:
        if t > upto:
            break
        d, dka = dl[t]
        if d is not None:
            known = d
        if r['reason']:
            last = (None, r['reason'], r['reason'] in STALE, [], None); continue
        if known is None:
            last = (None, 'NO_DIAL', False, [], None); continue
        hi, lo, cl = frac(r['high']), frac(r['low']), frac(r['close'])
        if ch is None:
            ch = Chain(X, d0); ch.begin(t, hi, lo, cl)
        else:
            ch.step(t, hi, lo, cl, known)
        last = (ch.values(t, cl), None, False, sorted(r['flags']), max([r['known_at']] + ([dka] if dka is not None else [])))
    return ch, known, last


def trades_of(P, c):
    """the planted trade rows of coin c, kept for the current plant only"""
    if _R.get('tr_src') != P['src']:
        for k in [k for k in _R if isinstance(k, tuple) and k[0] == 'tr']:
            del _R[k]
        _R['tr_src'] = P['src']
    key = ('tr', P['src'], c)
    if key not in _R:
        _R[key] = {d: (None if rows is None else O13.trade_rows(rows)) for d, rows in O13.world(P)['tr'][c].items()}
    return _R[key]


def readings(P, c, moments):
    """C13's reading of coin c at each moment: a moment of D on the day D, a moment before D on the day D - 1 (H1)"""
    key = ('rd', P['src'], c, tuple(moments))
    if key not in _R:
        tr = trades_of(P, c); d0 = O13.d0_of(O13.DAY); res = {}
        inD = [e for e in moments if e >= d0]; inP = [e for e in moments if e < d0]
        if inD:
            res.update(zip(inD, O13.trades_read(tr, O13.DAY, inD, c)))
        if inP:
            res.update(zip(inP, O13.trades_read(tr, O13.shift(O13.DAY, -1), inP, c)))
        _R[key] = res
    return _R[key]


def state_at(P, upto, fire=None):
    """per (coin, X) the state at the minute end upto, and with a fire the chain stepped once more with the 60 s ending at it"""
    import copy
    key = ('st', P['src'], upto, fire)
    if key in _R:
        return _R[key]
    d0 = O13.d0_of(O13.DAY); ends = [d0 - 1440 * MIN + k * MIN for k in range(2880) if d0 - 1440 * MIN + k * MIN <= upto]
    R = {c: readings(P, c, ends) for c in P['roster']}; dl = dials(R, ends); out, fo = {}, {}
    if fire is not None:
        Rf = {c: readings(P, c, sorted(fire - k * MIN for k in range(120))) for c in P['roster']}
        fd = fire_dial({c: [Rf[c][fire - k * MIN] for k in range(120)] for c in P['roster']})
    for c in P['roster']:
        ser = [(t, R[c][t]) for t in ends]
        for X in XS:
            ch, known, last = run(ser, dl, X, d0, upto); out[(c, X)] = last
            if fire is None:
                continue
            r = Rf[c][fire]; dd = fd[0] if fd[0] is not None else known
            if r['reason']:
                fo[(c, X)] = (None, r['reason'], r['reason'] in STALE, [], None); continue
            if dd is None:
                fo[(c, X)] = (None, 'NO_DIAL', False, [], None); continue
            hi, lo, cl = frac(r['high']), frac(r['low']), frac(r['close']); c2 = copy.deepcopy(ch)
            if c2 is None:
                c2 = Chain(X, d0); c2.begin(fire, hi, lo, cl)
            else:
                c2.step(fire, hi, lo, cl, dd)
            fo[(c, X)] = (c2.values(fire, cl), None, False, sorted(r['flags']), max([r['known_at']] + ([fd[1]] if fd[1] is not None else [])))
    _R[key] = (out, fo)
    return _R[key]


MK = ('pullback share median', 'up leg share', 'big leg share', 'leg rel size median', 'pullback rel median')
OFQ = {'pullback share median': 'pullback share', 'up leg share': 'leg dir', 'big leg share': 'leg rel size', 'leg rel size median': 'leg rel size',
       'pullback rel median': 'pullback rel'}


def shown_of(q, scope, st, coin, roster, X):
    """a coin value (coin_value's tuple) or a market value (market's tuple) from the states st = {(coin, X): last}"""
    if scope == 'coin':
        v, rs, stl, fl, ka = st[(coin, X)]
        return coin_value(q, v, rs, stl, fl, ka)
    return market(q, {c: coin_value(OFQ[q], *st[(c, X)]) for c in roster})


def answer(P, s, at='m', coin=None):
    """the answer of setting s (a SETTINGS_C10 row) at 'at' (m, or fire+<s>): dict(value, flags, known_at (seconds from m), stale,
    variants); None when the plant does not parse"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in P['files'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    if not P['roster']:
        return dict(value='EMPTY:NO_ROSTER', flags=[], known_at=0.0, stale=False, variants={})
    d0 = O13.d0_of(O13.DAY); m = d0 + O13.mclock(P) * MIN; x = 0 if at == 'm' else O13.sec(at.split('+')[1]); f = m + x
    X = Fraction(Decimal(s['swing_x'])); q, scope, c = s['quantity'], s['scope'], coin or P['roster'][0]
    out, _ = state_at(P, m); v = shown_of(q, scope, out, c, P['roster'], X); var = {}
    if scope == 'market':
        var['V-COV'] = str(v[4])
    if at != 'm':
        before = f - MIN if (f - d0) % MIN == 0 else f - (f - d0) % MIN
        var['V-FIRE'] = shown_of(q, scope, state_at(P, before, f)[1], c, P['roster'], X)[0]
    if scope == 'coin':
        return dict(value=v[0], flags=v[2], known_at=((v[3] if v[3] is not None else m) - m) / US, stale=v[4], variants=var)
    return dict(value=v[0], flags=v[1], known_at=((v[2] if v[2] is not None else m) - m) / US, stale=v[3], variants=var)


# ---- T3: the same reading on a real day (a runner job; coin_reading one coin per process) ----
def run_all(series, dl, X, d0):
    """run() keeping the state at every minute end: {t: last}"""
    ch, known, last, res = None, None, None, {}
    for t, r in series:
        d, dka = dl[t]
        if d is not None:
            known = d
        if r['reason']:
            last = (None, r['reason'], r['reason'] in STALE, [], None)
        elif known is None:
            last = (None, 'NO_DIAL', False, [], None)
        else:
            hi, lo, cl = frac(r['high']), frac(r['low']), frac(r['close'])
            if ch is None:
                ch = Chain(X, d0); ch.begin(t, hi, lo, cl)
            else:
                ch.step(t, hi, lo, cl, known)
            last = (ch.values(t, cl), None, False, sorted(r['flags']), max([r['known_at']] + ([dka] if dka is not None else [])))
        res[t] = last
    return res


def coin_reading(job):
    """C13's trades reading of a coin from the trades reader's packs of D - 3 to D at the minute ends of D - 1 (the day D - 1) and of D
    (the day D), prices as Decimal"""
    coin, sym, D, packs = job
    import os, prod_reader_trades_v1 as RT
    rt = RT.TradesReader(coin, packs=os.path.join(packs, 'trades_v1'), symbol=sym)
    days = [O13.shift(D, k) for k in (-3, -2, -1, 0)]; pk = {d: rt.pack(d) for d in days}
    S = max(pk[d]['meta']['pp'] for d in days)
    tr = {d: (O13.PackTrades(pk[d], S) if pk[d]['meta']['has'] else None) for d in days}
    d0 = O13.d0_of(D); E = [d0 + k * MIN for k in range(1440)]; EP = [d0 - 1440 * MIN + k * MIN for k in range(1440)]
    R = dict(zip(EP, O13.trades_read(tr, O13.shift(D, -1), EP, coin))); R.update(zip(E, O13.trades_read(tr, D, E, coin)))
    sc = Decimal(10) ** S
    for r in R.values():
        for k in ('close', 'high', 'low'):
            if r[k] is not None:
                r[k] = Decimal(r[k]) / sc
    return coin, R


SETS = [('S%02d' % (14 * i + j + 1), q, X, 'coin') for i, X in enumerate(XS) for j, q in enumerate(QS)] + \
       [('S%02d' % (43 + 5 * i + j), q, X, 'market') for i, X in enumerate(XS) for j, q in enumerate(MK)]


def chain_job(job):
    """every X's states of one coin at every minute end (a worker)"""
    c, ser, dl, d0 = job
    return c, {X: run_all(ser, dl, X, d0) for X in XS}


def day_values(R, D, pool=None):
    """every C10 setting at the 1,440 minute ends of D: {name: [(coin or MARKET, e, value or None, known_at, stale, reason, flags)]}"""
    d0 = O13.d0_of(D); ends = [d0 - 1440 * MIN + k * MIN for k in range(2880)]; dl = dials(R, ends)
    jobs = [(c, [(t, R[c][t]) for t in ends], dl, d0) for c in R]
    got = dict(pool.map(chain_job, jobs, chunksize=1) if pool else map(chain_job, jobs)); out = {}
    for k in range(1440):
        e = d0 + k * MIN
        for sid, q, X, scope in SETS:
            st = {(c, X): got[c][X][e] for c in R}
            if scope == 'coin':
                for c in R:
                    v = coin_value(q, *st[(c, X)])
                    out.setdefault(sid, []).append((c, e, None if v[5] else v[0], v[3] if v[3] is not None else e, v[4], v[5] or None, ','.join(v[2])))
            else:
                v = market(q, {c: coin_value(OFQ[q], *st[(c, X)]) for c in R}); emp = v[0].startswith('EMPTY')
                out.setdefault(sid, []).append(('MARKET', e, None if emp else v[0], v[2] if v[2] is not None else e, v[3], v[0][6:] if emp else None, ','.join(v[1])))
                out.setdefault(sid + '.coverage', []).append(('MARKET', e, v[4]))
    return out
