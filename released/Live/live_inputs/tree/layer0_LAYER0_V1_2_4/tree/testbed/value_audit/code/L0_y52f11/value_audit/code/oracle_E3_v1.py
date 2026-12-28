#!/usr/bin/env python3
"""oracle_E3_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF E3 basis, written from
registers/CARD_E3_V1.md (part 3, rules 1 to 14) and the plant grammar of code/plant_E_v2.py's docstring, never from the producer or a
reader: the answer of any E3 setting (registers/SETTINGS_E3_V1.tsv), for a coin or the market, at m or at a fire, with its flags, stamps
and variants. edges_check_v14.py calls parse() and answer(); flag_states() gives the flag conditions of the market settings (S02, S03).
THE MODEL OF A PLANT is oracle_E2_v1.py's (663ca4746f333cba, imported: the rows of D-1 and D, their places, the state a row carries, a
restart's empty fields), read here for a PAIR of fields: the basis is read from the last good row carrying both mark and index (rule 1).
READING NOTES: N1 to N3 of oracle_E2_v1; N4 a row lacking one of the two is passed over back to before the restart that emptied it."""
from fractions import Fraction
from decimal import Decimal
import oracle_E2_v1 as E2
US = E2.US; INF = float('inf'); LEVEL = 61_000_000


def parse(plant):
    return E2.parse(plant)


def carrying2(P, c, d, tau):
    """the last good row of day d's file received by tau carrying both mark and index (rule 1), or None"""
    K = (tau, INF)
    while True:
        r = E2.last_row(P, c, 'B', d, K)
        if r is None:
            return None
        miss = {f for f in ('mark', 'index') if not E2.present(P, c, 'B', f, r['key'])}
        if not miss:
            return r
        rs = [x['r'] for x in P['restarts'] if x['coin'] == c and x['v'] == 'B' and (miss & x['fields']) and x['r'] <= r['key'][0]]
        K = (max(rs) - 1, INF)


def read2(P, c, tau, stale=True):
    """rules 1 to 6: dict(reason, b (exact Fraction bp), a, dup)"""
    d1 = E2.day_of(P, tau); touched = [d1]; V = carrying2(P, c, d1, tau)
    if V is None:
        dp = E2.prev_day(d1); touched.append(dp); V = carrying2(P, c, dp, tau) if E2.fstate(P, c, 'B', dp) != 'none' else None
    st = [E2.fstate(P, c, 'B', d) for d in touched]; out = dict(reason=None, b=None, a=None, dup=False)
    if any(s in ('none', 'part') for s in st):
        return dict(out, reason='NO_FILE')
    if 'broken' in st:
        return dict(out, reason='BAD_INPUT')
    for d in touched:
        for b in E2.planted(P, c, 'B', d):
            if b['kind'] == 'bad' and (V is None or b['key'] > V['key']) and E2.eff_arrival(P, c, 'B', d, b) <= tau:
                return dict(out, reason='BAD_INPUT')
        for x in E2.dup_copies(P, c, 'B', d):
            if x['orig']['kind'] == 'bad' and (V is None or x['key'] > V['key']) and E2.eff_arrival(P, c, 'B', d, x['orig']) <= tau:
                return dict(out, reason='BAD_INPUT')
    if V is None:
        return dict(out, reason='NO_VALUE')
    if stale and tau - V['key'][0] > LEVEL:
        return dict(out, reason='STALE_VALUE', a=V['key'][0])
    mk, ix = Fraction(Decimal(E2.state(P, c, 'B', 'mark', V['key']))), Fraction(Decimal(E2.state(P, c, 'B', 'index', V['key'])))
    return dict(out, b=10000 * (mk - ix) / ix, a=V['key'][0], dup=V['kind'] == 'copy')


def rnd4(q):
    k = int(abs(q) * 10000 + Fraction(1, 2))
    return Fraction(k if q >= 0 else -k, 10000)


def canon(q):
    s = format(Decimal(q.numerator) / Decimal(q.denominator), 'f') if q.denominator != 1 else str(q.numerator)
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '0', '') else s


def speed(P, c, e, W, stale=True):
    r1, r0 = read2(P, c, e, stale), read2(P, c, e - W, stale)
    for r in (r1, r0):
        if r['reason']:
            return dict(reason=r['reason'], v=None, a=None, dup=False)
    return dict(reason=None, v=(r1['b'] - r0['b']) * 60 * US / W, a=r1['a'], dup=r1['dup'] or r0['dup'])


def median(xs):
    s = sorted(xs); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def market(P, e, W):
    ro = P['roster'] or []; res = {c: speed(P, c, e, W) for c in ro}
    vis = [c for c in ro if res[c]['reason'] is None]; out = {c: res[c]['reason'] for c in ro if res[c]['reason']}
    if not vis:
        rs = set(out.values())
        return dict(value='EMPTY:' + (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'), flags=[], ka=e,
                    stale=bool(out) and all(x == 'STALE_VALUE' for x in out.values()), cov=0, res=res)
    fl = sorted(['DUPLICATE_ROW:' + c for c in vis if res[c]['dup']] + ['BAD_INPUT:' + c for c, x in out.items() if x == 'BAD_INPUT'])
    return dict(value=canon(rnd4(median([res[c]['v'] for c in vis]))), flags=fl, ka=max(res[c]['a'] for c in vis), stale=False, cov=len(vis), res=res)


def coin_value(P, c, e, any_age=False):
    r = read2(P, c, e, stale=not any_age)
    if r['reason']:
        return 'EMPTY:' + r['reason'], [], e, r['reason'] == 'STALE_VALUE'
    return canon(rnd4(r['b'])), ['DUPLICATE_ROW:' + c] if r['dup'] else [], r['a'], False


def answer(P, s, at='m', coin=None):
    if P['bad']:
        return None
    if any(x == 'changed' for x in P['tfile'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    x = E2.at_us(at); fire = s['window_ends_at'] == 'fire second'; e = x if fire else 0
    if not P['roster']:
        return dict(value='EMPTY:NO_ROSTER', flags=[], known_at=e / US, stale=False, variants={})
    var = {}
    if s['scope'] == 'market':
        mk = market(P, e, int(s['window_s']) * US); v, fl, ka, st = mk['value'], mk['flags'], mk['ka'], mk['stale']; var['V-COV'] = str(mk['cov'])
    else:
        c = coin or P['roster'][0]; v, fl, ka, st = coin_value(P, c, e)
        var['V-ANY_AGE'] = coin_value(P, c, e, any_age=True)[0]
        if at != 'm':
            var['V-FIRE'] = coin_value(P, c, x)[0]
    return dict(value=v, flags=sorted(fl), known_at=ka / US, stale=st, variants=var)


def flag_states(P, s, at='m'):
    if s['scope'] != 'market' or not P['roster'] or P['bad'] or any(x == 'changed' for x in P['tfile'].values()):
        return []
    W = int(s['window_s']) * US; mk = market(P, 0, W); vis = [c for c in P['roster'] if mk['res'][c]['reason'] is None]
    state = lambda c: 'counted' if c in vis else ('left_out' if vis else 'empty')
    out = set()
    for c in P['roster']:
        if read2(P, c, 0, stale=False)['dup'] or read2(P, c, -W, stale=False)['dup']:
            out.add(('DUPLICATE_ROW', c, state(c)))
        if mk['res'][c]['reason'] == 'BAD_INPUT':
            out.add(('BAD_INPUT', c, state(c)))
    return sorted(out)
