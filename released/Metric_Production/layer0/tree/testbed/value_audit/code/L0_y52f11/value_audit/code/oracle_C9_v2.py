#!/usr/bin/env python3
"""oracle_C9_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 with the planted trade rows kept for one plant at a time (edition 1 kept every plant's, about 50 MB a coin, and was killed for memory in the 3.9 GB workspace before its first answer); no rule changed. STEP 3, THE INDEPENDENT READING OF C9 range_register, written from
registers/CARD_C9_V1.md (rules 1 to 16) only, never from the producer prod_C9_v1.py, on C13's independent reading (oracle_C13_v2.py:
parse, world, trade_rows, trades_read by plain loops): exact fractions (fractions.Fraction), every quotient and median rounded once to 12
decimal places, half up, a tie away from zero. One reading, two uses: window(rows) (rules 1 to 5, 7, 8, 10, 11 over a coin's C13 rows of
the window) and dial / market (rules 6, 12, 13); (1) the edge cases (edges_check_v14.py --card, T2): parse(plant), answer(P, settings
row, at, coin), flag_states(P, settings row, at); (2) the real day (T3, a runner job): coin_reading(job) (C13's trades reading of a coin
from the trades reader's packs of D - 3 to D at the 1,440 minute ends of D and the last 239 of D - 1, and its windows) and
day_values(by_coin, D).
Variants: V-FIRE (<setting>.fire_second_off: the same rules over C13's windows ending at e, e - 60 s, ..., e - (W - 1) x 60 s, the dial
too), V-COV (<setting>.coverage: the count of coins with a value).
READING NOTES (choices the card does not spell out; the producer makes the same): H1 C13 at a moment of D - 1 is C13 computed for the
day D - 1, as in oracle_C8; H2 a window's minutes are read oldest first, a run being consecutive minutes that touch; H3 the flag
conditions of a coin left out (flag_states): DUPLICATE_ROW or NO_RATE_BASE on a valued C13 row of its window, SHORT_WINDOW when a
minute of its window other than e is skipped, BAD_INPUT when C13's reason at e is BAD_INPUT; H4 the width dials of a coin carry its own
window's flags, its known_at the latest of its window's and the dial's coins'."""
from fractions import Fraction
from decimal import Decimal
import oracle_C13_v2 as O13
US, MIN = O13.US, O13.MIN
STALE = ('TRADES_HOLE', 'THIN_FEED')
parse = O13.parse
TENTH = Fraction(1, 10)
_R = {}


def rnd(x):
    """a Fraction rounded once to 12 decimal places, half up, a tie away from zero (rule 9), as the edges file writes it"""
    s = -1 if x < 0 else 1; a = abs(x) * 10 ** 12; q = a.numerator // a.denominator
    if a - q >= Fraction(1, 2):
        q += 1
    return O13.fmt(Decimal(s * q).scaleb(-12))


def frac(v):
    return Fraction(Decimal(v)) if isinstance(v, Decimal) else Fraction(v)


def window(rows, coin):
    """rows = [(minute end, C13 reading)] of a W window, oldest first, the last at e: dict(reason, stale, width (exact), pos (exact or
    NO_RANGE), th, tl, msh, msl, flags, known_at, w120 (the exact width pct, for the dial)), or the reason when C13 is empty at e"""
    e, re_ = rows[-1]
    if re_['reason']:
        return dict(reason=re_['reason'], stale=re_['reason'] in STALE)
    read = [(t, r) for t, r in rows if not r['reason']]
    hi = max(frac(r['high']) for t, r in read); lo = min(frac(r['low']) for t, r in read); cl = frac(re_['close'])
    fl = {f for t, r in read for f in r['flags']} | ({'SHORT_WINDOW:' + coin} if len(read) < len(rows) else set())
    bh, bl = hi - TENTH * (hi - lo), lo + TENTH * (hi - lo); th = tl = 0; inh = inl = False
    for t, r in rows:
        h = not r['reason'] and frac(r['high']) >= bh; l_ = not r['reason'] and frac(r['low']) <= bl
        th += h and not inh; tl += l_ and not inl; inh, inl = h, l_
    msh = (e - max(t for t, r in read if frac(r['high']) == hi)) // MIN
    msl = (e - max(t for t, r in read if frac(r['low']) == lo)) // MIN
    return dict(reason=None, stale=False, width=100 * (hi - lo) / cl, pos=None if hi == lo else (cl - lo) / (hi - lo), th=th, tl=tl,
                msh=msh, msl=msl, flags=sorted(fl), known_at=max(r['known_at'] for t, r in read))


def median(xs):
    s = sorted(xs); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def dial(w120s):
    """rule 6: w120s = {coin: window dict at W 120}: (the dial Fraction or None, its known_at)"""
    v = [w for w in w120s.values() if not w['reason']]
    if not v:
        return None, None
    d = median([w['width'] for w in v])
    return (d if d != 0 else None), max(w['known_at'] for w in v)


def coin_value(q, w, dl):
    """(shown value, exact, flags, known_at, stale, reason) of quantity q from the coin's window w and the dial dl = (dial, known_at)"""
    if w['reason']:
        return 'EMPTY:' + w['reason'], None, [], None, w['stale'], w['reason']
    fl, ka = w['flags'], w['known_at']
    if q == 'width pct':
        x = w['width']
    elif q == 'pos':
        if w['pos'] is None:
            return 'EMPTY:NO_RANGE', None, [], None, False, 'NO_RANGE'
        x = w['pos']
    elif q == 'width dials':
        if dl[0] is None:
            return 'EMPTY:NO_DIAL', None, [], None, False, 'NO_DIAL'
        x = w['width'] / dl[0]; ka = max(ka, dl[1])
    else:
        n = {'touches high': w['th'], 'touches low': w['tl'], 'min since high': w['msh'], 'min since low': w['msl']}[q]
        return str(n), Fraction(n), fl, ka, False, ''
    return rnd(x), x, fl, ka, False, ''


def market(q, vals):
    """rules 12, 13: q = pos median, width dials median or tight share; vals = {coin: coin_value of pos or width dials}:
    (shown value, flags, known_at, stale, coverage)"""
    vis = [c for c, v in vals.items() if not v[5]]; out = {c: v[5] for c, v in vals.items() if v[5]}
    if not vis:
        rs = set(out.values())
        return 'EMPTY:' + (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'), [], None, all(r in STALE for r in out.values()), 0
    fl = sorted({f for c in vis for f in vals[c][2]} | {'BAD_INPUT:' + c for c, r in out.items() if r == 'BAD_INPUT'})
    xs = [vals[c][1] for c in vis]
    x = Fraction(sum(1 for v in xs if v < 1), len(xs)) if q == 'tight share' else median(xs)
    return rnd(x), fl, max(vals[c][3] for c in vis), False, len(vis)


QW = {}   # setting id -> (quantity, W, scope), filled from the settings rows given to answer()


_T = {}


def trades_of(P, c):
    """the planted trade rows of coin c, kept for the current plant only (the readings stay cached)"""
    if _T.get('src') != P['src']:
        _T.clear(); _T['src'] = P['src']
    if c not in _T:
        _T[c] = {d: (None if rows is None else O13.trade_rows(rows)) for d, rows in O13.world(P)['tr'][c].items()}
    return _T[c]


def mof(P):
    d0 = O13.d0_of(O13.DAY)
    return d0, d0 + O13.mclock(P) * MIN


def readings(P, c, moments):
    """C13's reading of coin c at each moment: a moment of D on the day D, a moment before D on the day D - 1 (H1)"""
    key = (P['src'], c, tuple(sorted(set(moments))))
    if key not in _R:
        tr = trades_of(P, c); d0 = mof(P)[0]; res = {}
        inD = sorted(e for e in set(moments) if e >= d0); inP = sorted(e for e in set(moments) if e < d0)
        if inD:
            res.update(zip(inD, O13.trades_read(tr, O13.DAY, inD, c)))
        if inP:
            res.update(zip(inP, O13.trades_read(tr, O13.shift(O13.DAY, -1), inP, c)))
        _R[key] = res
    return _R[key]


def windows_at(P, e, pts):
    """{coin: {W: window}} of every roster coin for the window ending at e"""
    out = {}
    for c in P['roster']:
        R = readings(P, c, pts)
        out[c] = {W: window([(e - k * MIN, R[e - k * MIN]) for k in range(W - 1, -1, -1)], c) for W in (60, 120, 240)}
    return out


def values_at(P, s, e, pts, coin):
    """the shown answer of setting s at e: (shown, flags, known_at, stale, coverage or None)"""
    q, W, scope = s['quantity'], int(s['window_min']), s['scope']
    ws = windows_at(P, e, pts); dl = dial({c: ws[c][120] for c in ws})
    if scope == 'coin':
        v = coin_value(q, ws[coin][W], dl)
        return v[0], v[2], v[3], v[4], None
    sub = 'pos' if q == 'pos median' else 'width dials'
    v = market(q, {c: coin_value(sub, ws[c][W], dl) for c in ws})
    return v[0], v[1], v[2], v[3], v[4]


def answer(P, s, at='m', coin=None):
    """the answer of setting s (a SETTINGS_C9 row) at 'at' (m, or fire+<s>): dict(value, flags, known_at (seconds from m), stale,
    variants); None when the plant does not parse"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in P['files'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    if not P['roster']:
        return dict(value='EMPTY:NO_ROSTER', flags=[], known_at=0.0, stale=False, variants={})
    m = mof(P)[1]; x = 0 if at == 'm' else O13.sec(at.split('+')[1]); f = m + x
    pts = sorted({m - k * MIN for k in range(240)} | {f - k * MIN for k in range(240)}); c = coin or P['roster'][0]
    v = values_at(P, s, m, pts, c); var = {}
    if s['scope'] == 'market':
        var['V-COV'] = str(v[4])
    if at != 'm':
        var['V-FIRE'] = values_at(P, s, f, pts, c)[0]
    return dict(value=v[0], flags=v[1], known_at=((v[2] if v[2] is not None else m) - m) / US, stale=v[3], variants=var)


def flag_states(P, s, at='m'):
    """(code, coin, state) of every flag condition of a market setting at m: counted, left_out (others counted) or empty (H3)"""
    if s['scope'] != 'market' or P['bad'] or not P['roster'] or any(v == 'changed' for v in P['files'].values()):
        return []
    m = mof(P)[1]; pts = sorted({m - k * MIN for k in range(240)}); W = int(s['window_min'])
    ws = windows_at(P, m, pts); dl = dial({c: ws[c][120] for c in ws}); sub = 'pos' if s['quantity'] == 'pos median' else 'width dials'
    vis = [c for c in P['roster'] if not coin_value(sub, ws[c][W], dl)[5]]
    state = lambda c: 'counted' if c in vis else ('left_out' if vis else 'empty')
    out = set()
    for c in P['roster']:
        R = readings(P, c, pts); ends = [m - k * MIN for k in range(W)]
        for code in ('DUPLICATE_ROW', 'NO_RATE_BASE'):
            if any(code + ':' + c in R[t]['flags'] for t in ends if not R[t]['reason']):
                out.add((code, c, state(c)))
        if any(R[t]['reason'] for t in ends[1:]):
            out.add(('SHORT_WINDOW', c, state(c)))
        if R[m]['reason'] == 'BAD_INPUT':
            out.add(('BAD_INPUT', c, state(c)))
    return sorted(out)


# ---- T3: the same reading on a real day (a runner job; coin_reading one coin per process) ----
QS = ('width pct', 'width dials', 'pos', 'touches high', 'touches low', 'min since high', 'min since low')
SETS = [('S%02d' % (7 * i + j + 1), q, W, 'coin') for i, W in enumerate((60, 120, 240)) for j, q in enumerate(QS)] + \
       [('S%02d' % (22 + 3 * i + j), q, W, 'market') for i, W in enumerate((60, 120, 240)) for j, q in enumerate(('pos median', 'width dials median', 'tight share'))]


def coin_reading(job):
    """C13's trades reading of a coin from the trades reader's packs of D - 3 to D at the 1,440 minute ends of D (the day D) and the
    last 239 minute ends of D - 1 (the day D - 1, H1); then its windows at 60, 120 and 240 at each minute end of D"""
    coin, sym, D, packs = job
    import os, prod_reader_trades_v1 as RT
    rt = RT.TradesReader(coin, packs=os.path.join(packs, 'trades_v1'), symbol=sym)
    days = [O13.shift(D, k) for k in (-3, -2, -1, 0)]; pk = {d: rt.pack(d) for d in days}
    S = max(pk[d]['meta']['pp'] for d in days)
    tr = {d: (O13.PackTrades(pk[d], S) if pk[d]['meta']['has'] else None) for d in days}
    d0 = O13.d0_of(D); E = [d0 + k * MIN for k in range(1440)]; EP = [d0 - k * MIN for k in range(239, 0, -1)]
    R = dict(zip(E, O13.trades_read(tr, D, E, coin))); R.update(zip(EP, O13.trades_read(tr, O13.shift(D, -1), EP, coin)))
    for r in R.values():
        for k in ('close', 'high', 'low'):
            if r[k] is not None:
                r[k] = Fraction(r[k], 10 ** S)
    return coin, {e: {W: window([(e - k * MIN, R[e - k * MIN]) for k in range(W - 1, -1, -1)], coin) for W in (60, 120, 240)} for e in E}


def day_values(by_coin, D):
    """every C9 setting at the 1,440 minute ends of D: {name: [(coin or MARKET, e, value or None, known_at, stale, reason, flags)]}"""
    d0 = O13.d0_of(D); out = {}
    for k in range(1440):
        e = d0 + k * MIN; ws = {c: W[e] for c, W in by_coin.items()}; dl = dial({c: ws[c][120] for c in ws})
        for sid, q, W, scope in SETS:
            if scope == 'coin':
                for c in ws:
                    v = coin_value(q, ws[c][W], dl)
                    out.setdefault(sid, []).append((c, e, None if v[5] else v[0], v[3] if v[3] is not None else e, v[4], v[5] or None, ','.join(v[2])))
            else:
                sub = 'pos' if q == 'pos median' else 'width dials'
                v = market(q, {c: coin_value(sub, ws[c][W], dl) for c in ws}); emp = v[0].startswith('EMPTY')
                out.setdefault(sid, []).append(('MARKET', e, None if emp else v[0], v[2] if v[2] is not None else e, v[3], v[0][6:] if emp else None, ','.join(v[1])))
                out.setdefault(sid + '.coverage', []).append(('MARKET', e, v[4]))
    return out
