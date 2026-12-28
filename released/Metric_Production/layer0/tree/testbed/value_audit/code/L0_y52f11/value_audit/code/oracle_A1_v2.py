#!/usr/bin/env python3
"""oracle_A1_v2.py (A1S for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (oracle_A1_v1.py) + CARD RULE 16 of CARD_A1_V4.md, read
from the card alone: the whole market's liquidation stream silent longer than T before the moment of a value makes every value stale.
silent(P, e, T): the planted rows of the roster coins (USDT and USDC, either side, any price or amount, a bad row too) that A1 reads (the
file of their contract and day, D or D-1, written with rows: not none, not empty20), stamped t <= e and received by e; stale when there is
none or e - (the latest t) > T. T is the settings row's market_silence_s. No roster: the rule does not apply. The moment of a value is its
as_of: m for a minute-end setting (also at a fire), the fire for a fire-second setting. Nothing else changes from edition 1.
EDITION 1:
oracle_A1_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 2 (edge cases): THE INDEPENDENT READING OF A1's DEFINITION (DEFINITION_A1_V5)
on a planted input: the answer of any A1 setting, for a coin or the market, at a moment, with its flags, stamps and variants. Written from
the card's clauses, never from the producer or the levels code. Edition 1 widens the reading of edges_check_v6.py (the liq_minute group's
60 s market sums, proven on 58 cases through the old steps 6 to 10) to A1's blanks: W (5, 30, 60 s), SCOPE (coin, market), END (minute
end, fire second), AGG (sum; the largest 30 s sum over the last 600 s), CONTRACTS (USDT and USDC; USDC only). edges_check_v7.py calls
answer(); a producer built on A1 calls a1() and market() from its own reading (oracle_<P>_v1.py).
THE PLANT, items separated by ';', times in seconds relative to the minute end m, the arrival = the stamp when not given:
 roster:A,B | roster:none | m:HH:MM | liq:<id>:<COIN>:<T|C>:<t>:<side>:<price>:<amount>[:<arrival>]
 | cascade:<COIN>:<T|C>:<n>:<side>:<price>:<amount> (n rows spread over -1 to -59 s)
 | spread:<COIN>:<T|C>:<from>:<to>:<every>:<side>:<price>:<amount> (a row each <every> s from <from> to <to>, received at its stamp)
 | trades:<COIN>:stop:<t> | trades:<COIN>:gap:<from>:<to> (no trade stamped in between) | trades:<COIN>:thin | trades:<COIN>:ratios:<r,..> | trades:<COIN>:lag:<s> | trades:<COIN>:lagD:<s> | trades:<COIN>:none:<D|D-1>
 | trade:<id>:<COIN>:<t>:<side>:<price>:<amount>[:<arrival>] (a taker trade row, for producers built on taker flow; A1 ignores it)
 | file:<COIN>:<T|C>:<D|D-1>:<none|empty20|changed> | usdc:<COIN>:expected | day:full
 at: m (the minute end), or fire+<s> (a fire s seconds after m, s under 60).
READING NOTES (choices the card does not spell out, for step 3): S07 follows the owner's B (4 Oct): seen at every moment of the 630 s ending at e, else TRADES_HOLE or THIN_FEED, its A beside (V-SEEN_AT_E); G1 the window of a bad row for S07 is the span its 30 s sums read, (e - 630 s, e];
G2 with USDC only a bad row counts only on the USDC contract; G3 a coin setting with no roster file is empty NO_ROSTER; G4 the grid variant
of S07 samples e, e - 3 s, ... (200 samples)."""
import math
from decimal import Decimal, ROUND_HALF_UP
STALE = ('TRADES_HOLE', 'THIN_FEED')


def parse(plant):
    P = dict(roster=None, m='12:00', liq=[], trades={}, trade=[], files={}, usdc=set(), full=False, bad=[])
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        try:
            if f[0] == 'roster':
                P['roster'] = [] if f[1] == 'none' else f[1].split(',')
            elif f[0] == 'm':
                P['m'] = f[1] + ':' + f[2]; assert 0 <= int(f[1]) < 24 and 0 <= int(f[2]) < 60
            elif f[0] == 'liq':
                assert f[3] in ('T', 'C')
                P['liq'].append(dict(id=f[1], coin=f[2], q=f[3], t=float(f[4]), side=f[5], price=f[6], amount=f[7], arr=float(f[8]) if len(f) > 8 and f[8] != '' else float(f[4])))
            elif f[0] == 'cascade':
                n = int(f[3])
                for k in range(n):
                    t = -1.0 - k * (58.0 / max(n - 1, 1))
                    P['liq'].append(dict(id='c%d' % k, coin=f[1], q=f[2], t=t, side=f[4], price=f[5], amount=f[6], arr=t))
            elif f[0] == 'spread':
                a, b, ev = float(f[3]), float(f[4]), float(f[5]); assert ev > 0 and a <= b; k = 0; t = a
                while t <= b + 1e-9:
                    P['liq'].append(dict(id='s%s%d' % (f[1], k), coin=f[1], q=f[2], t=t, side=f[6], price=f[7], amount=f[8], arr=t)); k += 1; t = a + k * ev
            elif f[0] == 'trades':
                assert f[2] in ('stop', 'thin', 'ratios', 'none', 'lag', 'lagD', 'gap')
                P['trades'][f[1]] = (f[2], ':'.join(f[3:]))
            elif f[0] == 'trade':
                P['trade'].append(dict(id=f[1], coin=f[2], t=float(f[3]), side=f[4], price=f[5], amount=f[6], arr=float(f[7]) if len(f) > 7 and f[7] != '' else float(f[3])))
            elif f[0] == 'file':
                assert f[2] in ('T', 'C') and f[3] in ('D', 'D-1') and f[4] in ('none', 'empty20', 'changed')
                P['files'][(f[1], f[2], f[3])] = f[4]
            elif f[0] == 'usdc':
                assert f[2] == 'expected'; P['usdc'].add(f[1])
            elif f[0] == 'day':
                P['full'] = True
            else:
                P['bad'].append(it)
        except (IndexError, ValueError, AssertionError):
            P['bad'].append(it)
    return P


def rule_c(ratios):
    on, good = False, 0
    for r in ratios:
        if r < 0.01:
            on, good = True, 0
        elif on:
            good = good + 1 if r >= 0.20 else 0
            if good >= 5:
                on, good = False, 0
    return on


def num(s):
    try:
        v = float(s)
    except ValueError:
        return None
    return v if v == v and v not in (float('inf'), float('-inf')) else None


def good(r):
    p, a = num(r['price']), num(r['amount'])
    return r['side'] in ('sell', 'buy') and p is not None and a is not None and p > 0 and a > 0


def rnd(x):
    return str(int(x.quantize(Decimal(1), rounding=ROUND_HALF_UP)))


def setting(s):
    """a settings row of A1 -> the reading's blanks"""
    return dict(sd='sell' if s['side'] == 'long' else 'buy', W=float(s['window_s']), scope=s['scope'], end=s['window_ends_at'],
                mx=s['aggregate'].startswith('max'), qs=('C',) if s['contracts'] == 'USDC only' else ('T', 'C'))


def mclock(P):
    h, mi = P['m'].split(':')
    return int(h) * 60 + int(mi)


def span(S):
    return S['W'] + (600.0 if S['mx'] else 0.0)


def norate(P, c):
    tr = P['trades'].get(c, ('ok', ''))
    return (tr[0] == 'none' and tr[1] == 'D-1') or (tr[0] == 'lag' and float(tr[1]) >= 61)


def kept(P, r):
    """card rule 16 reads the rows A1 reads: a planted row is in the file of its contract and day (D or D-1), written with rows"""
    tod = mclock(P) * 60 + r['t']
    day = 'D' if tod >= 0 else 'D-1'
    return -86400 <= tod < 86400 and P['files'].get((r['coin'], r['q'], day)) not in ('none', 'empty20')


def silent(P, e, T):
    """card rule 16: True when no row of a roster coin (USDT or USDC, either side, any price or amount, a bad row too) stamped t <= e and
    received by e has e - t <= T: the market's latest such t is more than T before e, or there is none; no roster: False"""
    if not P['roster']:
        return False
    ts = [r['t'] for r in P['liq'] if r['coin'] in P['roster'] and kept(P, r) and r['t'] <= e and r['arr'] <= e]
    return not ts or e - max(ts) > T

def coin_reason(P, c, e, S, strict=True):
    """'' when coin c counts at e (card rules 5, 6, 9), else the first reason that applies: NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT;
    S07 (strict, owner's B of 4 Oct): also out when the coin was not seen at every moment of the 630 s ending at e"""
    tr = P['trades'].get(c, ('ok', ''))
    B = S['mx'] and strict
    if P['files'].get((c, 'T', 'D')) == 'none' or (mclock(P) * 60 + e - span(S) < 0 and P['files'].get((c, 'T', 'D-1')) == 'none'):
        return 'NO_FILE'
    if S['qs'] == ('C',) and (c not in P['usdc'] or P['files'].get((c, 'C', 'D')) == 'none'):
        return 'NO_FILE'
    gap = (float(tr[1].split(':')[0]), float(tr[1].split(':')[1])) if tr[0] == 'gap' else None
    if (tr[0] == 'none' and tr[1] == 'D') or (tr[0] == 'stop' and float(tr[1]) < e - 60) or (tr[0] in ('lag', 'lagD') and float(tr[1]) > 60) \
            or (gap and gap[0] + 60 < e < gap[1]) or (gap and B and gap[1] - gap[0] > 60 and max(gap[0] + 60, e - 630) < min(gap[1], e)):
        return 'TRADES_HOLE'
    k = int(-math.floor(e / 60.0)) if e < 0 else 0
    if tr[0] == 'ratios':
        rr = [float(x) for x in tr[1].split(',')]; rr = rr[:len(rr) - k] if k else rr
    if tr[0] == 'thin' or (tr[0] == 'ratios' and rule_c(rr)) or (tr[0] == 'lagD' and max(0, 61 - math.ceil(float(tr[1]))) / 200 < 0.01) \
            or (B and tr[0] == 'ratios' and any(rule_c(rr[:len(rr) - j]) for j in range(1, min(12, len(rr))))):
        return 'THIN_FEED'
    for r in P['liq']:
        if r['coin'] == c and r['q'] in S['qs'] and e - span(S) < r['t'] <= e and r['arr'] <= e and not good(r):
            return 'BAD_INPUT'
    return ''


def dupes(rows):
    seen, d = set(), set()
    for r in rows:
        key = (r['coin'], r['q'], r['t'], r['side'], r['price'], r['amount'])
        if key in seen:
            d.add(r['coin'])
        seen.add(key)
    return d


def coin_value(P, c, e, S, arrival=False, grid=False, strict=True):
    """(value, raw Decimal or None, flags, known_at, stale, reason, arrivals counted) of coin c at e"""
    rs = coin_reason(P, c, e, S, strict)
    if rs:
        return 'EMPTY:' + rs, None, [], e, rs in STALE, rs, []
    rows = [r for r in P['liq'] if r['coin'] == c and r['q'] in S['qs'] and r['side'] == S['sd'] and good(r)]
    if S['mx']:
        cand = [e - 3.0 * k for k in range(200)] if grid else [max(r['t'], r['arr']) for r in rows] + [e - 600 + 1e-6, e]
        best, win = Decimal(0), []
        for u in sorted(set(cand)):
            if e - 600 < u <= e:
                w = [r for r in rows if u - 30 < r['t'] <= u and r['arr'] <= u]
                tot = sum((Decimal(r['price']) * Decimal(r['amount']) for r in w), Decimal(0))
                if tot > best:
                    best, win = tot, w
    else:
        win = [r for r in rows if (e - S['W'] < r['arr'] <= e) if arrival] if arrival else [r for r in rows if e - S['W'] < r['t'] <= e and r['arr'] <= e]
        best = sum((Decimal(r['price']) * Decimal(r['amount']) for r in win), Decimal(0))
    fl = (['USDC_MISSING:' + c] if 'T' in S['qs'] and c in P['usdc'] and P['files'].get((c, 'C', 'D')) == 'none' else []) + \
         (['NO_RATE_BASE:' + c] if norate(P, c) else []) + ['DUPLICATE_ROW:' + x for x in dupes(win)]
    return rnd(best), best, sorted(fl), max([r['arr'] for r in win], default=e), False, '', [r['arr'] for r in win]


def market_value(P, e, S, variant=''):
    """(value, flags, known_at, stale, coins visible, results) of the market at e (C9, C10, C16, C18, C19)"""
    ro = P['roster'] or []
    if P['roster'] == []:
        return 'EMPTY:NO_ROSTER', [], e, False, 0, {}
    res = {c: coin_value(P, c, e, S, arrival=(variant == 'arrival')) for c in ro}
    vis = [c for c in ro if not res[c][5]]; out = {c: res[c][5] for c in ro if res[c][5]}
    if not vis:
        rs = set(out.values())
        return 'EMPTY:' + (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'), [], e, all(v in STALE for v in out.values()), 0, res
    if variant == 'strict' and out:
        rs = set(out.values())
        return 'EMPTY:' + (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'), [], e, False, len(vis), res
    tot = sum((res[c][1] for c in vis), Decimal(0))
    fl = sorted([f for c in vis for f in res[c][2]] + ['BAD_INPUT:' + c for c, v in out.items() if v == 'BAD_INPUT'])
    return rnd(tot), fl, max([a for c in vis for a in res[c][6]], default=e), False, len(vis), res


def at_seconds(at):
    return 0.0 if at == 'm' else float(at.split('+')[1])


def answer(P, s, at='m', coin=None):
    """the answer of setting s (a SETTINGS_A1 row) at 'at' for coin (coin scope; the first roster coin when none) or the market:
    dict(value, flags, known_at, stale, variants); None when the plant does not parse"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in P['files'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    S = setting(s); x = at_seconds(at); e = x if S['end'] == 'fire second' else 0.0; var = {}
    if S['scope'] == 'market':
        v, fl, ka, st, cov, _ = market_value(P, e, S)
        var = {'V-COV': str(cov), 'V-STRICT': market_value(P, e, S, 'strict')[0], 'V-ARRIVAL': market_value(P, e, S, 'arrival')[0]}
        if S['end'] == 'minute end' and at != 'm':
            var['V-FIRE'] = market_value(P, x, S)[0]
    else:
        if P['roster'] == []:
            return dict(value='EMPTY:NO_ROSTER', flags=[], known_at=e, stale=False, variants={})
        c = coin or (P['roster'] or [''])[0]
        v, raw, fl, ka, st, rs, _ = coin_value(P, c, e, S)
        if S['end'] == 'minute end' and at != 'm':
            var['V-FIRE'] = coin_value(P, c, x, S)[0]
        if S['mx']:
            var['V-GRID'] = coin_value(P, c, e, S, grid=True)[0]
            var['V-SEEN_AT_E'] = coin_value(P, c, e, S, strict=False)[0]
    return dict(value=v, flags=fl, known_at=ka, stale=bool(st) or silent(P, e, float(s['market_silence_s'])), variants=var)


def a1(P, side, W, scope, e, coin=None, contracts='USDT+USDC', end='minute end', aggregate='sum'):
    """A1's value for a producer built on it: (value string, raw Decimal or None, flags, known_at, stale, reason, arrivals) for a coin, or
    (value, flags, known_at, stale, coins visible, results) for the market, at the moment e (seconds relative to m)"""
    S = setting(dict(side=side, window_s=str(W), scope=scope, window_ends_at=end, aggregate=aggregate, contracts=contracts))
    return market_value(P, e, S) if scope == 'market' else coin_value(P, coin, e, S)


def flag_states(P, s, at='m'):
    """for EG7: (code, coin, state) of every flag condition of a market setting: counted, left_out (others counted) or empty"""
    S = setting(s); e = at_seconds(at) if S['end'] == 'fire second' else 0.0
    if S['scope'] != 'market' or not P['roster']:
        return []
    v, fl, ka, st, cov, res = market_value(P, e, S)
    vis = [c for c in P['roster'] if not res[c][5]]
    state = lambda c: 'counted' if c in vis else ('left_out' if vis else 'empty')
    out = set()
    for c in P['roster']:
        if 'T' in S['qs'] and c in P['usdc'] and P['files'].get((c, 'C', 'D')) == 'none':
            out.add(('USDC_MISSING', c, state(c)))
        if norate(P, c):
            out.add(('NO_RATE_BASE', c, state(c)))
        rows = [r for r in P['liq'] if r['coin'] == c and r['q'] in S['qs'] and e - S['W'] < r['t'] <= e and r['arr'] <= e]
        if dupes(rows):
            out.add(('DUPLICATE_ROW', c, state(c)))
        if res[c][5] == 'BAD_INPUT':
            out.add(('BAD_INPUT', c, state(c)))
    return sorted(out)
