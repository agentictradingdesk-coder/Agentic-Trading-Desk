#!/usr/bin/env python3
"""oracle_D1_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF D1 ofi_top on a
planted input, written from registers/CARD_D1_V1.md part 3 (rules 1 to 15) only, never from the producer or a reader: the planted files
are rebuilt here from the plant, a row is judged here, the events, windows, the seen rule and the rounding are computed here with exact
decimals. edges_check_v14.py calls parse() and answer().
THE PLANT (the grammar of plant_Q4_v1.py), items separated by ';', times in seconds relative to the minute end m, D = 2026-08-21:
 roster:A,B | roster:none   (an entry COIN or COIN/BASE: PEPE/1000PEPE is the coin PEPE read as 1000PEPEUSDT)
 | m:HH:MM | top:<COIN>:<bid_px>:<bid_qty>:<ask_px>:<ask_qty>   (the coin's background top on both streams, default 100:10:101:10)
 | bt:<id>:<COIN>:<t>:<bid_px>:<bid_qty>:<ask_px>:<ask_qty>[:<arrival>]   (a book_ticker row; a field may be empty)
 | qt:<id>:<COIN>:<t>:<bid_px>:<bid_qty>:<ask_px>:<ask_qty>[:<arrival>]   (a quotes row)
 | badrow:<bt|qt>:<id>:<COIN>:<t>:<symbol|stamp>   (a line of another symbol, or with an empty timestamp, placed at the arrival t + 0.05 s)
 | gap:<bt|qt>:<COIN>:<from>:<to>   (no background row stamped strictly between) | stop:<bt|qt>:<COIN>:<t>   (none stamped after)
 | file:<COIN>:<bt|qt>:<D|D-1>:<none|empty20|header|part|changed> | day:full
 at: m, or fire+<s> (a fire s seconds after m, s under 60).
THE BACKGROUND: every roster coin has a row on each stream stamped at every whole second of D-1 and D, received 0.05 s after its stamp,
repeating the last good top before it in its file (the coin's top), except at a second where a row of its stream is planted, strictly
inside a gap and after a stop; a planted row is received 0.05 s after its stamp unless its arrival is given; a file holds the rows
received on its day, in arrival order (ties: the stamp, then the background row, then the planting order).
READING NOTES (for step 3): G1 the background is rebuilt only from 600 s before m (or 2 s before the earliest planted moment) to 70 s
after m: the windows reach 120 s back from a moment at most 59 s after m, the seen rule 30 s more, and before the earliest planted moment
every background row repeats the coin's top, so the rows before change no answer; G2 a row judged here is bad when it is of another
symbol, has no stamp, has a value that is not a decimal or is 0 or below, has a side with only one of its price and amount or none,
or is crossed (bid at or above ask), as the card's why 1 to 6; G3 the known_at of an answer is in seconds from m."""
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
US = 1_000_000; DAY = 86_400 * US; GAP = 30 * US; LAG = 50_000
STREAMS = ('bt', 'qt'); FILES = ('none', 'empty20', 'header', 'part', 'changed'); EMPTYF = ('none', 'part')


def us(x):
    d = Decimal(x)
    if d != d or d.is_infinite() or (d * US) != (d * US).to_integral_value():
        raise ValueError(x)
    return int(d * US)


def dec(x):
    try:
        d = Decimal(x)
    except InvalidOperation:
        return None
    return d if d.is_finite() else None


def parse(plant):
    P = dict(roster=None, sym={}, m=(12, 0), top={}, rows=[], gaps=[], stops={}, files={}, full=False, bad=[])
    k = 0
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':'); k += 1
        try:
            if f[0] == 'roster':
                assert len(f) == 2
                P['roster'] = [] if f[1] == 'none' else []
                for c in ([] if f[1] == 'none' else f[1].split(',')):
                    coin, _, base = c.partition('/'); assert coin
                    P['roster'].append(coin); P['sym'][coin] = (base or coin) + 'USDT'
            elif f[0] == 'm':
                P['m'] = (int(f[1]), int(f[2])); assert len(f) == 3 and 0 <= P['m'][0] < 24 and 0 <= P['m'][1] < 60
            elif f[0] == 'top':
                v = tuple(dec(x) for x in f[2:6]); assert len(f) == 6 and all(x is not None and x > 0 for x in v)
                P['top'][f[1]] = tuple(f[2:6])
            elif f[0] in STREAMS:
                assert len(f) in (8, 9)
                t = us(f[3]); a = us(f[8]) if len(f) == 9 and f[8] != '' else t + LAG
                P['rows'].append(dict(st=f[0], id=f[1], coin=f[2], t=t, a=a, v=tuple(f[4:8]), how='', k=k))
            elif f[0] == 'badrow':
                assert len(f) == 6 and f[1] in STREAMS and f[5] in ('symbol', 'stamp')
                t = us(f[4]); P['rows'].append(dict(st=f[1], id=f[2], coin=f[3], t=t, a=t + LAG, v=None, how=f[5], k=k))
            elif f[0] == 'gap':
                assert len(f) == 5 and f[1] in STREAMS; g = (us(f[3]), us(f[4])); assert g[0] < g[1]
                P['gaps'].append((f[1], f[2], g))
            elif f[0] == 'stop':
                assert len(f) == 4 and f[1] in STREAMS; P['stops'][(f[1], f[2])] = us(f[3])
            elif f[0] == 'file':
                assert len(f) == 5 and f[2] in STREAMS and f[3] in ('D', 'D-1') and f[4] in FILES
                P['files'][(f[1], f[2], f[3])] = f[4]
            elif f[0] == 'day':
                assert f[1:] == ['full']; P['full'] = True
            else:
                P['bad'].append(it)
        except (IndexError, ValueError, AssertionError, InvalidOperation):
            P['bad'].append(it)
    return P

from fractions import Fraction
import math
DEFAULT_TOP = ('100', '10', '101', '10')


def good(v):
    """G2: the four values (bid_px, bid_qty, ask_px, ask_qty, strings) are a good top"""
    if v is None:
        return False
    for p, q in ((v[0], v[1]), (v[2], v[3])):
        if p == '' or q == '':
            return False
        x, y = dec(p), dec(q)
        if x is None or y is None or x <= 0 or y <= 0:
            return False
    return Decimal(v[0]) < Decimal(v[2])


def zero(P):
    """00:00 of D in microseconds from m"""
    return -(P['m'][0] * 3600 + P['m'][1] * 60) * US


def exists(P, coin, st, d):
    return P['files'].get((coin, st, d)) not in EMPTYF


def build(P, coin, st):
    """rule 1: the rows read of (coin, stream) in file order, D-1's file then D's: dict(t, a, v, good, dup, own)"""
    key = ('_rows', coin, st)
    if key in P:
        return P[key]
    z = zero(P); pl = [r for r in P['rows'] if r['coin'] == coin and r['st'] == st]
    gaps = [g for s, c, g in P['gaps'] if s == st and c == coin]; stop = P['stops'].get((st, coin))
    lo = min([-600 * US] + [r['t'] for r in pl] + [r['a'] for r in pl] + [g[0] for g in gaps] + ([stop] if stop is not None else [])) - 2 * US
    lo = max(lo, z - DAY); hi = min(70 * US, z + DAY - 1)
    whole = {r['t'] for r in pl if r['how'] == '' and r['t'] % US == 0}
    items = []
    if coin in (P['roster'] or []):
        for s in range(-((-lo) // US), hi // US + 1):
            t = s * US
            if t in whole or any(g0 < t < g1 for g0, g1 in gaps) or (stop is not None and t > stop):
                continue
            items.append(dict(t=t, a=t + LAG, v=None, bg=True, how='', k=0))
    items += [dict(r, bg=False) for r in pl]
    items.sort(key=lambda r: (r['a'], r['t'], 0 if r['bg'] else 1, r['k']))
    rows = []
    for d, inside in (('D-1', lambda a: a < z), ('D', lambda a: a >= z)):
        if not exists(P, coin, st, d) or P['files'].get((coin, st, d)) in ('empty20', 'header'):
            continue
        cur = P['top'].get(coin, DEFAULT_TOP); prev = None
        for r in [x for x in items if inside(x['a'])]:
            v = cur if r['bg'] else r['v']
            ok = good(v) and r['how'] == ''
            if not r['bg'] and ok:
                cur = v
            num = tuple(Decimal(x) for x in v) if ok else None
            dup = ok and prev is not None and prev['good'] and prev['t'] == r['t'] and prev['a'] == r['a'] and prev['num'] == num
            row = dict(t=r['t'], a=r['a'], v=v, num=num, good=ok, dup=dup, own=r['how'] == '')
            rows.append(row); prev = row
    for i, r in enumerate(rows):                       # rule 1: a row with no stamp stands at the row before it
        if not r['own']:
            r['t'], r['a'] = (rows[i - 1]['t'], rows[i - 1]['a']) if i else (None, None)
    P[key] = rows
    return rows


def events(P, coin, st):
    """rule 2: (stamp, received, net, gross, bad, dup) of each row with the row before it"""
    key = ('_ev', coin, st)
    if key not in P:
        rows = build(P, coin, st); ev = []
        for n in range(1, len(rows)):
            p, q = rows[n - 1], rows[n]
            r = None if p['a'] is None or q['a'] is None else max(p['a'], q['a'])
            if p['good'] and q['good']:
                (bp0, bq0, ap0, aq0), (bp1, bq1, ap1, aq1) = p['num'], q['num']
                b = (bp1 * bq1 if bp1 >= bp0 else 0) - (bp0 * bq0 if bp1 <= bp0 else 0)
                a = (ap0 * aq0 if ap1 >= ap0 else 0) - (ap1 * aq1 if ap1 <= ap0 else 0)
                ev.append((q['t'], r, Decimal(b) + Decimal(a), abs(Decimal(b)) + abs(Decimal(a)), False, q['dup']))
            else:
                ev.append((q['t'], r, Decimal(0), Decimal(0), True, q['dup']))
        P[key] = ev
    return P[key]


def seen(P, coin, st, u0, u1):
    """rule 6: the book is seen at every moment u of [u0, u1]: a row of its own stamp, stamped in [u - 30 s, u], received by u.
    Being seen ends only at u0 or one microsecond after a row turns 30 s old: those moments are checked"""
    rs = [r for r in build(P, coin, st) if r['own'] and r['t'] is not None and u0 - GAP <= r['t'] <= u1]
    us_ = [u0] + [r['t'] + GAP + 1 for r in rs if u0 <= r['t'] + GAP + 1 <= u1]
    return all(any(r['t'] <= u and r['a'] <= u and r['t'] >= u - GAP for r in rs) for u in us_)


def r6(n, g):
    """rule 5: n / g rounded once to 6 decimals, half up (a tie away from 0); 0.000000 for g = 0 or a ratio that rounds to 0"""
    if g == 0:
        return '0.000000'
    x = Fraction(n) / Fraction(g); k = math.floor(abs(x) * 10 ** 6 + Fraction(1, 2))
    return '0.000000' if k == 0 else ('-' if x < 0 else '') + '%d.%06d' % divmod(k, 10 ** 6)


def r0(g):
    """rule 4: rounded once to the whole dollar, half up"""
    return str(math.floor(Fraction(g) + Fraction(1, 2)))


def value(P, coin, st, e, W, form, at_e=False):
    """(value as shown, flags, known_at us, stale) of one setting at e (rules 3 to 11)"""
    z = zero(P)
    if not exists(P, coin, st, 'D') or (e - W - GAP < z and not exists(P, coin, st, 'D-1')):
        return 'EMPTY:NO_FILE', [], e, False                                              # rule 8
    if not (seen(P, coin, st, e, e) if at_e else seen(P, coin, st, e - W, e)):
        return 'EMPTY:BOOK_HOLE', [], e, True                                             # rule 6
    win = [x for x in events(P, coin, st) if x[0] is not None and e - W < x[0] <= e and x[1] is not None and x[1] <= e]   # rule 3
    if any(x[4] for x in win):
        return 'EMPTY:BAD_INPUT', [], e, False                                            # rule 7
    net = sum((x[2] for x in win), Decimal(0)); gross = sum((x[3] for x in win), Decimal(0))
    v = r0(gross) if form == 'gross' else r6(net, gross)                                  # rules 4, 5
    fl = ['DUPLICATE_ROW:' + coin] if any(x[5] for x in win) else []                      # rule 11
    return v, fl, max([x[1] for x in win], default=e), False                              # rule 10


def at_us(at):
    return 0 if at == 'm' else us(at.split('+')[1])


def answer(P, s, at='m', coin=None):
    """the answer of setting s (a SETTINGS_D1 row) at 'at' for coin (the first roster coin when none): dict(value, flags, known_at
    (seconds from m), stale, variants); None when the plant does not parse"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in P['files'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})      # rule 14
    e = at_us(at); W = int(s['window_s']) * US
    if not P['roster']:
        return dict(value='EMPTY:NO_ROSTER', flags=[], known_at=e / US, stale=False, variants={})   # rule 13
    c = coin or P['roster'][0]
    v, fl, ka, st = value(P, c, 'bt', e, W, s['form'])
    var = {'V-QUOTES': value(P, c, 'qt', e, W, s['form'])[0], 'V-SEEN_AT_E': value(P, c, 'bt', e, W, s['form'], at_e=True)[0]}   # rules 15, 6
    return dict(value=v, flags=fl, known_at=ka / US, stale=st, variants=var)
