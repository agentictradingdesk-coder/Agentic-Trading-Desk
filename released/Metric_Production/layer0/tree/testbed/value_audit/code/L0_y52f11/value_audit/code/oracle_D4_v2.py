#!/usr/bin/env python3
"""oracle_D4_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. Edition 2 = edition 1 (cd: oracle_D4_v1.py) with one line set right before any
use: a line of another symbol keeps its own stamps (the book reader marks it why 64; only why 1, a stamp, has none), so it is a bad row
at its own moment (CARD_D4_V3 E16); a line with an empty timestamp still stands at the row before it (E16a). STEP 3 (test), T2: THE INDEPENDENT READING OF D4 mlofi on a
planted input, written from registers/CARD_D4_V2.md part 3 (rules 1 to 16) only, never from the producer or a reader. The items of
the top-of-book streams are read with oracle_D2_v1.parse() (proven by D2's T2); the book items plant_Q4_v3.py adds are read here:
 book:<COIN>:<bid0>:<step>:<ask0>:<amount>   (the coin's background book: bids bid0 - k step, asks ask0 + k step, k = 0 to 24, each of
   that amount; default 100:0.1:101:10)
 bk:<id>:<COIN>:<t>:<changes>[:<arrival>]   (a book_snapshot_25 row: the book in force, the last good one before it in its file, with the
   levels named changed: changes = <b|a><level>[-<level>]=<price>x<amount>, comma-separated; '=' alone empties the levels; a price with
   no amount, or an amount with no price, is a half level)
 badrow:bk:<id>:<COIN>:<t>:<symbol|stamp> | gap:bk:<COIN>:<from>:<to> | stop:bk:<COIN>:<t> | file:<COIN>:bk:<D|D-1>:<how>   (as for bt)
 at: m, or fire+<s>.
THE BACKGROUND: a book row of every roster coin stamped at every whole second of D-1 and D, received 0.05 s after its stamp, repeating
the last good book before it in its file (the coin's book at the head of each file), but at a second where a bk row is planted, inside a
gap, after a stop; a planted row is received 0.05 s after its stamp unless its arrival is given; a file holds the rows received on its
day in arrival order (ties: the stamp, the background row, the planting order).
READING NOTES: G1 the rows are rebuilt from 600 s before m (or 2 s before the earliest planted moment) to 70 s after m, as oracle_D1_v1
G1; G2 a book row is bad when it is of another symbol, has no stamp, has a half level, a value 0 or below or not a decimal, a filled level
after an empty one, asks not rising or bids not falling, or is crossed (the best bid at or above the best ask); G3 a repeated row (the
reader's dup) has the 100 level values and the stamp of the row before; G4 known_at in seconds from m."""
import math
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import oracle_D1_v1 as G1
import oracle_D2_v1 as G2
US = 1_000_000; DAY = 86_400 * US; GAP = 15 * US; LAG = 50_000; NLEV = 10; DEPTH = 25
DEFAULT_BOOK = ('100', '0.1', '101', '10')


def changes(s):
    out = []
    for ch in s.split(','):
        key, eq, val = ch.partition('=')
        assert eq and key[0] in 'ba'
        a, _, b = key[1:].partition('-'); lv = range(int(a), int(b or a) + 1); assert 0 <= lv[0] <= lv[-1] < DEPTH
        px, x, q = val.partition('x'); assert val == '' or x
        out.append((key[0], list(lv), px, q))
    return out


def parse(plant):
    rest, P4 = [], dict(bk=[], book={}, gaps=[], stops={}, files={}, bad=[])
    for k, it in enumerate([x.strip() for x in plant.split(';') if x.strip()]):
        f = it.split(':')
        try:
            if f[0] == 'book':
                assert len(f) == 6 and all(G1.dec(x) is not None and G1.dec(x) > 0 for x in f[2:6]); P4['book'][f[1]] = tuple(f[2:6])
            elif f[0] == 'bk':
                assert len(f) in (5, 6); t = G1.us(f[3]); a = G1.us(f[5]) if len(f) == 6 and f[5] != '' else t + LAG
                P4['bk'].append(dict(id=f[1], coin=f[2], t=t, a=a, ch=changes(f[4]), how='', k=k))
            elif f[0] == 'badrow' and len(f) > 1 and f[1] == 'bk':
                assert len(f) == 6 and f[5] in ('symbol', 'stamp'); t = G1.us(f[4])
                P4['bk'].append(dict(id=f[2], coin=f[3], t=t, a=t + LAG, ch=[], how=f[5], k=k))
            elif f[0] == 'gap' and len(f) > 1 and f[1] == 'bk':
                assert len(f) == 5; g = (G1.us(f[3]), G1.us(f[4])); assert g[0] < g[1]; P4['gaps'].append((f[2], g))
            elif f[0] == 'stop' and len(f) > 1 and f[1] == 'bk':
                assert len(f) == 4; P4['stops'][f[2]] = G1.us(f[3])
            elif f[0] == 'file' and len(f) > 2 and f[2] == 'bk':
                assert len(f) == 5 and f[3] in ('D', 'D-1') and f[4] in G1.FILES; P4['files'][(f[1], f[3])] = f[4]
            else:
                rest.append(it)
        except (IndexError, ValueError, AssertionError, InvalidOperation):
            P4['bad'].append(it)
    P = G2.parse('; '.join(rest)); P['bad'] += P4['bad']; P['bk4'] = P4
    return P



def bg_book(P, coin):
    b0, st, a0, q = (Decimal(x) for x in P['bk4']['book'].get(coin, DEFAULT_BOOK))
    return (tuple(str(b0 - k * st) for k in range(DEPTH)), tuple(str(q) for k in range(DEPTH)), tuple(str(a0 + k * st) for k in range(DEPTH)), tuple(str(q) for k in range(DEPTH)))


def apply(book, ch):
    bp, bq, ap, aq = (list(x) for x in book)
    for side, lv, px, q in ch:
        for m in lv:
            if side == 'b':
                bp[m], bq[m] = px, q
            else:
                ap[m], aq[m] = px, q
    return tuple(bp), tuple(bq), tuple(ap), tuple(aq)


def good(book):
    """G2"""
    bp, bq, ap, aq = book
    for P_, Q_, up in ((bp, bq, False), (ap, aq, True)):
        seen_empty, last = False, None
        for p, q in zip(P_, Q_):
            if (p == '') != (q == ''):
                return False
            if p == '':
                seen_empty = True; continue
            if seen_empty:
                return False
            x, y = G1.dec(p), G1.dec(q)
            if x is None or y is None or x <= 0 or y <= 0:
                return False
            if last is not None and ((x <= last) if up else (x >= last)):
                return False
            last = x
    return not (bp[0] != '' and ap[0] != '' and Decimal(bp[0]) >= Decimal(ap[0]))


def build(P, coin):
    """rule 1: the book rows read of a coin, in file order: dict(t, a, book, num, good, dup, own)"""
    key = ('_bk', coin)
    if key in P:
        return P[key]
    B = P['bk4']; z = G1.zero(P); pl = [r for r in B['bk'] if r['coin'] == coin]
    gaps = [g for c, g in B['gaps'] if c == coin]; stop = B['stops'].get(coin)
    lo = min([-600 * US] + [r['t'] for r in pl] + [r['a'] for r in pl] + [g[0] for g in gaps] + ([stop] if stop is not None else [])) - 2 * US
    lo = max(lo, z - DAY); hi = min(70 * US, z + DAY - 1)
    whole = {r['t'] for r in pl if r['how'] == '' and r['t'] % US == 0}
    items = []
    if coin in (P['roster'] or []):
        for s in range(-((-lo) // US), hi // US + 1):
            t = s * US
            if t in whole or any(g0 < t < g1 for g0, g1 in gaps) or (stop is not None and t > stop):
                continue
            items.append(dict(t=t, a=t + LAG, bg=True, how='', k=0, ch=[]))
    items += [dict(r, bg=False) for r in pl]
    items.sort(key=lambda r: (r['a'], r['t'], 0 if r['bg'] else 1, r['k']))
    rows = []
    for d, inside in (('D-1', lambda a: a < z), ('D', lambda a: a >= z)):
        how = B['files'].get((coin, d))
        if how in G1.EMPTYF or how in ('empty20', 'header'):
            continue
        cur = bg_book(P, coin); prev = None
        for r in [x for x in items if inside(x['a'])]:
            book = cur if r['bg'] else apply(cur, r['ch'])
            ok = good(book) and r['how'] == ''
            if not r['bg'] and ok:
                cur = book
            num = None
            if ok:
                num = tuple(tuple(Decimal(x) if x != '' else None for x in side[:NLEV]) for side in book)
            levels = tuple(tuple(Decimal(x) if x != '' else None for x in side) for side in book) if ok else None
            dup = ok and prev is not None and prev['good'] and prev['t'] == r['t'] and prev['levels'] == levels
            row = dict(t=r['t'], a=r['a'], num=num, levels=levels, good=ok, dup=dup, own=r['how'] != 'stamp')   # edition 2: why 64 keeps its stamps
            rows.append(row); prev = row
    for i, r in enumerate(rows):
        if not r['own']:
            r['t'], r['a'] = (rows[i - 1]['t'], rows[i - 1]['a']) if i else (None, None)
    P[key] = rows
    return rows


def level_flow(p0, q0, p1, q1, bid):
    """D1 rule 2 at one level; an empty level is a bid at 0 or an ask at an infinite price, amount 0, 0 dollars (O3)"""
    INFP = Decimal('Infinity')
    x0 = p0 if p0 is not None else (Decimal(0) if bid else INFP); x1 = p1 if p1 is not None else (Decimal(0) if bid else INFP)
    d0 = p0 * q0 if p0 is not None else Decimal(0); d1 = p1 * q1 if p1 is not None else Decimal(0)
    if bid:
        return (d1 if x1 >= x0 else 0) - (d0 if x1 <= x0 else 0)
    return (d0 if x1 >= x0 else 0) - (d1 if x1 <= x0 else 0)



def events(P, coin):
    """rule 2: (stamp, received, net, gross, bad, dup) of each row with the row before it"""
    key = ('_ev', coin)
    if key not in P:
        rows = build(P, coin); ev = []
        for n in range(1, len(rows)):
            p, q = rows[n - 1], rows[n]
            r = max(x for x in (p['a'], q['a']) if x is not None) if (p['a'] is not None or q['a'] is not None) else None
            if p['good'] and q['good']:
                net = gross = Decimal(0)
                for m in range(NLEV):
                    b = level_flow(p['num'][0][m], p['num'][1][m], q['num'][0][m], q['num'][1][m], True)
                    a = level_flow(p['num'][2][m], p['num'][3][m], q['num'][2][m], q['num'][3][m], False)
                    net += b + a; gross += abs(b) + abs(a)
                ev.append((q['t'], r, net, gross, False, q['dup']))
            else:
                ev.append((q['t'], r, Decimal(0), Decimal(0), True, q['dup']))
        P[key] = ev
    return P[key]


def seen(P, coin, u0, u1):
    """rule 6 with the 15 s gap, checked at u0 and one microsecond after each row turns 15 s old (as oracle_D1_v1)"""
    rs = [r for r in build(P, coin) if r['own'] and r['t'] is not None and u0 - GAP <= r['t'] <= u1]
    us_ = [u0] + [r['t'] + GAP + 1 for r in rs if u0 <= r['t'] + GAP + 1 <= u1]
    return all(any(r['t'] <= u and r['a'] <= u and r['t'] >= u - GAP for r in rs) for u in us_)


def window(P, coin, e, W, at_e=False):
    """rules 3, 6 to 9: (reason or None, net, gross, known_at, dup)"""
    z = G1.zero(P); B = P['bk4']['files']
    if B.get((coin, 'D')) in G1.EMPTYF or (e - W - GAP < z and B.get((coin, 'D-1')) in G1.EMPTYF):
        return 'NO_FILE', 0, 0, e, False
    if not (seen(P, coin, e, e) if at_e else seen(P, coin, e - W, e)):
        return 'BOOK_HOLE', 0, 0, e, False
    win = [x for x in events(P, coin) if x[0] is not None and e - W < x[0] <= e and x[1] is not None and x[1] <= e]
    if any(x[4] for x in win):
        return 'BAD_INPUT', 0, 0, e, False
    return None, sum((x[2] for x in win), Decimal(0)), sum((x[3] for x in win), Decimal(0)), max([x[1] for x in win], default=e), any(x[5] for x in win)


def coin_answer(P, coin, sid, e, at_e=False):
    """(value as shown, flags, known_at, stale, exact ratio or None)"""
    k = int(sid[1:])
    W = {1: 1, 2: 5, 3: 30, 4: 60, 5: 120}[(k - 1) % 5 + 1] * US if k <= 10 else 60 * US
    rs, net, gross, ka, dup = window(P, coin, e, W, at_e)
    if rs:
        return 'EMPTY:' + rs, [], e, rs == 'BOOK_HOLE', None
    fl = ['DUPLICATE_ROW:' + coin] if dup else []
    if k <= 5:
        x = Fraction(net) / Fraction(gross) if gross else Fraction(0)
        return G1.r6(net, gross), fl, ka, False, x
    if k <= 10:
        return G1.r0(gross), fl, ka, False, None
    if gross == 0:
        return 'EMPTY:NO_FLOW', [], e, False, None
    g5 = window(P, coin, e, 5 * US, at_e)[2]
    return G2.rnd(12 * Fraction(g5) / Fraction(gross), 4), fl, ka, False, None


def answer(P, s, at='m', coin=None):
    """the answer of setting s (a SETTINGS_D4 row) at 'at' for coin (the first roster coin when none) or the market"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in list(P['files'].values()) + list(P['bk4']['files'].values())):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})      # rule 16
    e = G1.at_us(at); sid = s['setting']
    if not P['roster']:
        return dict(value='EMPTY:NO_ROSTER', flags=[], known_at=e / US, stale=False, variants={})   # rule 15
    if sid != 'S12':
        c = coin or P['roster'][0]
        v, fl, ka, st, x = coin_answer(P, c, sid, e)
        return dict(value=v, flags=fl, known_at=ka / US, stale=st, variants={'V-SEEN_AT_E': coin_answer(P, c, sid, e, True)[0]})
    res = {c: coin_answer(P, c, 'S03', e) for c in P['roster']}; vis = [c for c in P['roster'] if res[c][4] is not None]
    if not vis:
        rs = {res[c][0][6:] for c in P['roster']}
        return dict(value='EMPTY:' + (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'), flags=[], known_at=e / US,
                    stale=all(res[c][0] == 'EMPTY:BOOK_HOLE' for c in P['roster']), variants={'V-COV': '0'})
    med = G2.median([res[c][4] for c in vis])
    fl = sorted(['BAD_INPUT:' + c for c in P['roster'] if res[c][0] == 'EMPTY:BAD_INPUT'] + [f for c in vis for f in res[c][1]])
    return dict(value=G2.rnd(med, 6), flags=fl, known_at=max(res[c][2] for c in vis) / US, stale=False, variants={'V-COV': str(len(vis))})
