#!/usr/bin/env python3
"""oracle_C8_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (1b5b75fd5ffc9a87) with the planted world built only when a reading is not in the cache (edition 1 rebuilt it at every answer: the self-test of nine checks ran over 175 s); no rule changed. STEP 3, THE INDEPENDENT READING OF C8 candle_anatomy, written from
registers/CARD_C8_V1.md (rules 1 to 16) only, never from the producer prod_C8_v1.py, on C13's independent reading (oracle_C13_v2.py:
parse, world, trade_rows, trades_read, the reading of C13's card rules 1 to 8 by plain loops): exact fractions (fractions.Fraction), each
quotient and each market median rounded once to 12 decimal places, half up, a tie away from zero. Two uses, one reading (c8_value and
market): (1) the edge cases (edges_check_v14.py --card, T2): parse(plant), answer(P, settings row, at, coin), flag_states(P, settings
row, at); (2) the real day (T3, a runner job): coin_reading(coin, D, packs) (C13's trades reading from the trades reader's packs, D - 3
to D, at the 1,440 minute ends of D and at 23:59 of D - 1) and day_values(readings, roster) (every C8 setting at the 1,440 minute ends).
Variants: V-FIRE (<setting>.fire_second_off: the candle of the 60 s ending at the fire, its previous close the close of the 60 s ending
at the fire less 60 s), V-COV (<setting>.coverage: the count of coins with a value).
READING NOTES (choices the card does not spell out; the producer makes the same): H1 C13 at a moment of D - 1 (the previous close of
00:00, a fire's e - 60 s in the first minute of D) is C13 computed for the day D - 1 (its thin state carried from D - 2), as the
producer gets it from prod_C13_v1 on that day; H2 a body share's flags and known_at are those of both C13 rows it reads (e and e - 60 s);
H3 the flag conditions of a coin left out (flag_states): a repeated row in C13's window ending at e (and e - 60 s for the body), the
thin rule's base missing there, or C13's reason BAD_INPUT."""
import datetime
from fractions import Fraction
from decimal import Decimal
import oracle_C13_v2 as O13
US, MIN = O13.US, O13.MIN
STALE = ('TRADES_HOLE', 'THIN_FEED')
parse = O13.parse
_R = {}


def rnd(x):
    """a Fraction rounded once to 12 decimal places, half up, a tie away from zero (rule 6), as the edges file writes it"""
    s = -1 if x < 0 else 1; a = abs(x) * 10 ** 12; q = a.numerator // a.denominator
    if a - q >= Fraction(1, 2):
        q += 1
    return O13.fmt(Decimal(s * q).scaleb(-12))


def frac(v):
    return Fraction(Decimal(v)) if isinstance(v, Decimal) else Fraction(v)


def c8_value(q, r, rp):
    """card rules 3 to 9: the coin value of quantity q from C13's reading r at e and rp at e - 60 s:
    (shown value, exact Fraction or None, flags, known_at, stale, reason)"""
    if r['reason']:
        return 'EMPTY:' + r['reason'], None, [], None, r['reason'] in STALE, r['reason']
    if r['notrade'] == 1:
        return 'EMPTY:NO_TRADE', None, [], None, False, 'NO_TRADE'
    hi, lo, cl = frac(r['high']), frac(r['low']), frac(r['close'])
    fl, ka = list(r['flags']), r['known_at']
    if q == 'range pct':
        x = 100 * (hi - lo) / cl
    elif hi == lo:
        return 'EMPTY:NO_RANGE', None, [], None, False, 'NO_RANGE'
    elif q == 'wick share':
        x = (cl - lo) / (hi - lo)
    else:
        if rp is None or rp['reason']:
            return 'EMPTY:NO_PREV_CLOSE', None, [], None, False, 'NO_PREV_CLOSE'
        x = (cl - frac(rp['close'])) / (hi - lo); fl += list(rp['flags']); ka = max(ka, rp['known_at'])
    return rnd(x), x, sorted(set(fl)), ka, False, ''


def median(xs):
    s = sorted(xs); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def market(q, vals):
    """card rules 10 to 12: vals = {coin: c8_value result}; (shown value, flags, known_at, stale, coverage)"""
    vis = [c for c, v in vals.items() if not v[5]]; out = {c: v[5] for c, v in vals.items() if v[5]}
    if not vis:
        rs = set(out.values())
        return 'EMPTY:' + (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'), [], None, all(r in STALE for r in out.values()), 0
    fl = sorted({f for c in vis for f in vals[c][2]} | {'BAD_INPUT:' + c for c, r in out.items() if r == 'BAD_INPUT'})
    return rnd(median([vals[c][1] for c in vis])), fl, max(vals[c][3] for c in vis), False, len(vis)


def trades_of(P, c):
    key = ('tr', P['src'], c)
    if key not in _R:
        _R[key] = {d: (None if rows is None else O13.trade_rows(rows)) for d, rows in O13.world(P)['tr'][c].items()}
    return _R[key]


def mof(P):
    """(d0, m) of the plant, without building its world"""
    d0 = O13.d0_of(O13.DAY)
    return d0, d0 + O13.mclock(P) * MIN


def readings(P, c, moments):
    """C13's reading of coin c at each moment: a moment of D read on the day D, a moment before D on the day D - 1 (H1)"""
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


def answer(P, s, at='m', coin=None):
    """the answer of setting s (a SETTINGS_C8 row) at 'at' (m, or fire+<s>): dict(value, flags, known_at (seconds from m), stale,
    variants); None when the plant does not parse"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in P['files'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    if not P['roster']:
        return dict(value='EMPTY:NO_ROSTER', flags=[], known_at=0.0, stale=False, variants={})
    m = mof(P)[1]; x = 0 if at == 'm' else O13.sec(at.split('+')[1]); f = m + x
    pts = sorted({m, m - MIN, f, f - MIN}); q = s['quantity']
    ka = lambda k: ((k if k is not None else m) - m) / US

    def coin_at(c, e):
        R = readings(P, c, pts)
        return c8_value(q, R[e], R.get(e - MIN))
    if s['scope'] == 'coin':
        v = coin_at(coin or P['roster'][0], m); var = {}
        if at != 'm':
            var['V-FIRE'] = coin_at(coin or P['roster'][0], f)[0]
        return dict(value=v[0], flags=v[2], known_at=ka(v[3]), stale=v[4], variants=var)
    v = market(q, {c: coin_at(c, m) for c in P['roster']}); var = {'V-COV': str(v[4])}
    if at != 'm':
        var['V-FIRE'] = market(q, {c: coin_at(c, f) for c in P['roster']})[0]
    return dict(value=v[0], flags=v[1], known_at=ka(v[2]), stale=v[3], variants=var)


def flag_states(P, s, at='m'):
    """(code, coin, state) of every flag condition of a market setting at m: counted, left_out (others counted) or empty (H3)"""
    if s['scope'] != 'market' or P['bad'] or not P['roster'] or any(v == 'changed' for v in P['files'].values()):
        return []
    d0, m = mof(P); W = dict(D=O13.DAY, d0=d0); q = s['quantity']; pts = sorted({m, m - MIN})
    vals = {c: c8_value(q, readings(P, c, pts)[m], readings(P, c, pts)[m - MIN]) for c in P['roster']}
    vis = [c for c in P['roster'] if not vals[c][5]]
    state = lambda c: 'counted' if c in vis else ('left_out' if vis else 'empty')
    ends = (m, m - MIN) if q == 'body share' else (m,); out = set()
    for c in P['roster']:
        tr = trades_of(P, c); R = readings(P, c, pts)
        dk = ('dup', P['src'], c, ends)
        if dk not in _R:
            _R[dk] = any(dp and t >= 0 and a >= 0 and e - MIN < t <= e and a <= e for rows in tr.values() if rows for t, a, bad, dp, p in rows for e in ends)
        if _R[dk]:
            out.add(('DUPLICATE_ROW', c, state(c)))
        for e in ends:
            day = W['D'] if e >= W['d0'] else O13.shift(W['D'], -1); k = (e - O13.d0_of(day)) // MIN - 1
            memo = _R.setdefault(('thin', P['src'], c), {})
            st = O13.thin_states(tr, day, 1, memo) if k >= 0 else O13.thin_states(tr, O13.shift(day, -1), 0, memo)
            if st[0] is None:
                out.add(('NO_RATE_BASE', c, state(c)))
        if R[m]['reason'] == 'BAD_INPUT':
            out.add(('BAD_INPUT', c, state(c)))
    return sorted(out)


# ---- T3: the same reading on a real day (a runner job; one coin per process for coin_reading) ----
def coin_reading(job):
    """C13's trades reading of a coin from the trades reader's packs of D - 3 to D: at the 1,440 minute ends of D (the day D) and at
    23:59 of D - 1 (the day D - 1, H1); prices as Decimal"""
    coin, sym, D, packs = job
    import os, prod_reader_trades_v1 as RT
    rt = RT.TradesReader(coin, packs=os.path.join(packs, 'trades_v1'), symbol=sym)
    days = [O13.shift(D, k) for k in (-3, -2, -1, 0)]; pk = {d: rt.pack(d) for d in days}
    S = max(pk[d]['meta']['pp'] for d in days)
    tr = {d: (O13.PackTrades(pk[d], S) if pk[d]['meta']['has'] else None) for d in days}
    d0 = O13.d0_of(D); E = [d0 + k * MIN for k in range(1440)]
    R = dict(zip(E, O13.trades_read(tr, D, E, coin)))
    R[d0 - MIN] = O13.trades_read(tr, O13.shift(D, -1), [d0 - MIN], coin)[0]
    sc = Decimal(10) ** S
    for r in R.values():
        for k in ('close', 'high', 'low'):
            if r[k] is not None:
                r[k] = Decimal(r[k]) / sc
    return coin, R


SETS = (('S01', 'wick share', 'coin'), ('S02', 'body share', 'coin'), ('S03', 'range pct', 'coin'),
        ('S04', 'wick share', 'market'), ('S05', 'body share', 'market'), ('S06', 'range pct', 'market'))


def day_values(readings_by_coin, D):
    """every C8 setting at the 1,440 minute ends of D: {name: [(coin or MARKET, e, value or None, known_at, stale, reason, flags)]}"""
    d0 = O13.d0_of(D); out = {}
    for k in range(1440):
        e = d0 + k * MIN
        for sid, q, scope in SETS:
            vals = {c: c8_value(q, R[e], R.get(e - MIN)) for c, R in readings_by_coin.items()}
            if scope == 'coin':
                for c, v in vals.items():
                    out.setdefault(sid, []).append((c, e, None if v[5] else v[0], v[3] if v[3] is not None else e, v[4], v[5] or None, ','.join(v[2])))
            else:
                v = market(q, vals)
                out.setdefault(sid, []).append(('MARKET', e, None if v[0].startswith('EMPTY') else v[0], v[2] if v[2] is not None else e, v[3],
                                                v[0][6:] if v[0].startswith('EMPTY') else None, ','.join(v[1])))
                out.setdefault(sid + '.coverage', []).append(('MARKET', e, v[4]))
    return out
