#!/usr/bin/env python3
"""oracle_COIN_C5_v2.py (the JUDGE lane P2B, 5 Oct 2026). PAPER F258. EDITION 2 = oracle_COIN_C5_v1.py (3907addb201a7592) read again from
registers/CARD_COIN_C5_V3.md (edition 3: the engine list E the value, no card; the positions P beside, '<S>.positions_off'; the minute
rule beside on S04 and S05 of the value only; rules 1, 8, 16, 18, 20), never from the producer prod_COIN_C5_v2.py nor from its planter.
Edition 1's docstring: STEP 3 (test): THE INDEPENDENT READING OF COIN_C5
coin_history, written from registers/CARD_COIN_C5_V1.md part 3 (rules 1 to 19) and nothing else, never from the producer
prod_COIN_C5_v1.py nor from the planter. Two uses, one rule set (value()):
 (1) T2, the edge cases: parse(plant) reads the plant grammar itself (the C5 items of plant_CO2_v2.py's docstring) into fires with their
     grades and the moments each grade is written; answer(P, settings row, at, coin) gives dict(value, flags, known_at (s from m), stale,
     variants); edges_check_v14.py --card calls them. No flag_states: no flag here.
 (2) T3, a real day: real_rows(D, Y1, FIRES, settings) on Y1's day rows and the fires of D-1 and D, read here as plain rows: {setting or
     variant: {who: value as shown}} for every fire of D.
Values: whole numbers as digits, decimals normalized ('2.0' shows '2'), words; empty 'EMPTY:<reason>'. Variant V-MINUTE (.minute_rule_off).
READING NOTES (what the card leaves to the reading): G1 a fire's Y1 order is (its day, E before P, its place in its list); G2 the minute of a
moment u is floor(u / 60 s) in microseconds since the epoch; G3 known_at = as_of = t for every value (rule 17)."""
import datetime
from decimal import Decimal
US = 1_000_000; MIN = 60 * US; DAY = '20260821'
LAST = ('last_side', 'last_net', 'last_reach', 'last_stop', 'last_known', 'last_known_w', 'last_truncated', 'last_truncated_w', 'last_ungraded', 'last_ungraded_w')
MINUTE = ('last_reach', 'last_stop')
WORD = {'last_known_w': ('KNOWN', 'UNKNOWN'), 'last_truncated_w': ('TRUNCATED', 'WHOLE'), 'last_ungraded_w': ('UNGRADED', 'GRADED')}


def d0(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def dshift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def dayof(u):
    return datetime.datetime.fromtimestamp(u // US, datetime.timezone.utc).strftime('%Y%m%d')


def shown(v):
    if isinstance(v, Decimal):
        s = format(v.normalize(), 'f')
        return '0' if s in ('-0', '') else s
    return str(v)


def parse(plant):
    """the plant into P: m (us), fires [dict(id, lst, coin, t, side, net, reach, stop, entry)], each grade (value, reason, written us), days"""
    P = dict(src=plant, bad=[], fires=[], noday=set()); g = {}; m = (12, 0)
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        try:
            if f[0] == 'm':
                m = (int(f[1]), int(f[2]))
            elif f[0] == 'fire':
                if len(f) != 6 or f[2] not in ('E', 'P') or f[5] not in ('LONG', 'SHORT'):
                    raise ValueError(it)
                P['fires'].append(dict(id=f[1], lst=f[2], coin=f[3], ts=Decimal(f[4]), side=f[5]))
            elif f[0] in ('net', 'reach', 'stop', 'entry'):
                g[(f[0], f[1])] = f[2:]
                if f[2] != 'EMPTY':
                    Decimal(f[2])
            elif f[0] == 'noday' and f[1] in ('D-1', 'D'):
                P['noday'].add(f[1])
            else:
                P['bad'].append(it)
        except (ValueError, IndexError, ArithmeticError):
            P['bad'].append(it)
    P['m'] = d0(DAY) + (m[0] * 60 + m[1]) * MIN
    sec = lambda x: P['m'] + int(Decimal(x) * US)
    for k, f in enumerate(P['fires']):
        f['t'] = sec(f['ts']); f['day'] = dayof(f['t']); f['k'] = k
        def grade(item, dflt, written):
            x = g.get((item, f['id']))
            if x is None:
                return dflt
            if x[0] == 'EMPTY':
                return (None, x[1], f['t'] if item in ('net', 'entry') else written)
            return (Decimal(x[0]), None, sec(x[1]) if item == 'net' and len(x) > 1 else written)
        f['net'] = grade('net', (Decimal('0.25'), None, f['t'] + 3600 * US) if f['lst'] == 'P' else (None, 'NO_CARD', f['t']), f['t'] + 3600 * US)
        f['reach'] = grade('reach', (Decimal(0), None, f['t'] + 14400 * US), f['t'] + 14400 * US)
        f['stop'] = grade('stop', (Decimal(0), None, f['t'] + 14400 * US), f['t'] + 14400 * US)
        f['entry'] = grade('entry', (Decimal(100), None, f['t']), f['t'])
    P['given'] = {dshift(DAY, -1), DAY} - {dshift(DAY, -1) if 'D-1' in P['noday'] else '', DAY if 'D' in P['noday'] else ''}
    return P


def known(written, t, minute=False):
    """rule 8: a grade is known at t when written at or before t; the minute rule beside: its minute at or before t's (G2)"""
    return written <= t if not minute else written // MIN <= t // MIN


def own_of(fires, coin, lst, t, D, before=None):
    """rules 3 and 4: the fires of the list and coin from 00:00 of D-1 to before t; with before (a fire of D), its earlier fires of t too"""
    lo = d0(dshift(D, -1))
    out = []
    for g in fires:
        if g['coin'] != coin or g['lst'] != lst or not (lo <= g['t'] <= t):
            continue
        if g['t'] < t or (before is not None and g['day'] == D and (g['day'], g['k']) < (before['day'], before['k'])):
            out.append(g)
    return out


def value(me, own, t, lst, D, minute=False):
    """one setting's value (as shown) from the own fires at t (rules 5 to 16)"""
    if me in ('since', 'last_side') + LAST or me in LAST:
        if not own:
            return 'EMPTY:FIRST_TODAY'                                                    # rule 5
        tl = max(g['t'] for g in own); last = max((g for g in own if g['t'] == tl), key=lambda g: (g['day'], g['k']))
        if me == 'since':
            return shown(Decimal(t - tl) / Decimal(US))                                   # rule 6
        if me == 'last_side':
            return last['side']                                                           # rule 7
        if me in ('last_net', 'last_reach', 'last_stop', 'last_known', 'last_known_w'):
            v, rs, w = last[{'last_net': 'net', 'last_reach': 'reach', 'last_stop': 'stop'}.get(me, 'net')]
            if not known(w, t, minute):
                x = 'EMPTY:NOT_KNOWN'                                                      # rules 9, 10
            else:
                x = 'EMPTY:' + rs if v is None else shown(v if me != 'last_reach' and me != 'last_stop' else int(v))
            if me in ('last_net', 'last_reach', 'last_stop'):
                return x
            fl = '0' if x == 'EMPTY:NOT_KNOWN' else (x if x.startswith('EMPTY:') else '1')   # rule 11
            if me == 'last_known':
                return fl
            return fl if fl.startswith('EMPTY:') else WORD[me][0 if fl == '1' else 1]       # rule 14
        if me in ('last_truncated', 'last_truncated_w'):
            return '0' if me == 'last_truncated' else 'WHOLE'                              # rules 12, 14
        if me in ('last_ungraded', 'last_ungraded_w'):
            u = last['entry'][0] is None                                                   # rule 13
            return ('1' if u else '0') if me == 'last_ungraded' else WORD[me][0 if u else 1]
    if me == 'today_n':
        return str(sum(1 for g in own if g['t'] >= d0(dayof(t))))                          # rule 15
    if me == 'h4_n':
        return str(sum(1 for g in own if g['t'] >= t - 14400 * US))
    if me == 'ungraded_n':
        return str(sum(1 for g in own if g['entry'][0] is None))
    if me in ('open_n', 'res_n', 'res_net', 'res_win'):
        if lst != 'P':
            return 'EMPTY:NO_CARD'                                                         # rule 16: the engine list has no card
        res = [g for g in own if g['net'][0] is not None and known(g['net'][2], t, minute)]
        opn = [g for g in own if g['net'][0] is not None and not known(g['net'][2], t, minute)]
        if me == 'open_n':
            return str(len(opn))
        if me == 'res_n':
            return str(len(res))
        if me == 'res_net':
            return shown(sum((g['net'][0] for g in res), Decimal(0)))
        if not res:
            return 'EMPTY:NONE_RESOLVED'
        w = sum(1 for g in res if g['net'][0] > 0); n = len(res)
        q, r = divmod(w * 10 ** 4, n); q += 1 if 2 * r >= n else 0
        return shown(Decimal(q) / Decimal(10 ** 4))
    raise ValueError(me)


def answer(P, s, at='m', coin=None):
    """the answer of setting s at 'at' (fire:<id> or fire+<s>[:<E|P>], E the default) (rules 2 to 18, 20)"""
    if P['bad']:
        return None
    D = DAY; me = s['measure']
    if at.startswith('fire:'):
        f = next(g for g in P['fires'] if g['id'] == at[5:]); t, c, lst = f['t'], f['coin'], f['lst']; before = f
    else:
        x, _, l2 = at[5:].partition(':'); t = P['m'] + int(Decimal(x) * US); c = coin or 'ETH'; lst = l2 or 'E'; before = None
    seen = [g for g in P['fires'] if g['day'] in P['given'] or g['day'] not in (dshift(D, -1), D)]
    if {dshift(D, -1), D} - P['given']:
        v = vm = 'EMPTY:NO_INPUT'                                                           # rule 2
    else:
        own = own_of(seen, c, lst, t, D, before)
        v = value(me, own, t, lst, D); vm = value(me, own, t, lst, D, minute=True) if me in MINUTE and lst == 'E' else None
    var = {'V-MINUTE': vm} if me in MINUTE and lst == 'E' else {}
    return dict(value=v, flags=[], known_at=(t - P['m']) / US, stale=False, variants=var)


def real_rows(D, Y1, FIRES, settings):
    """T3: {setting, '<setting>.minute_rule_off' or '<setting>.positions_off': {who: value as shown}} for every fire of D, from Y1's rows
    (S12, S14, S16, S22, and their '.positions_off' rows for the positions) and the fires (who, coin, t0, side, card) of D-1 and D (the
    engine list E, then the positions P), read here as plain rows"""
    fires = []
    for d in (dshift(D, -1), D):
        ix = {k: {r[0]: r for r in Y1[d][k] + Y1[d].get(k + '.positions_off', [])} for k in ('S12', 'S14', 'S16', 'S22')}
        for k, (who, coin, t0, side, card) in enumerate(FIRES[d]):
            gr = lambda n: (lambda r: (None if r[2] is None else Decimal(str(r[2])), r[5], r[3]))(ix[n][who])
            fires.append(dict(id=who, lst=who[0], coin=coin, t=t0, side='LONG' if side > 0 else 'SHORT', day=d, k=k,
                              net=gr('S16'), reach=gr('S12'), stop=gr('S14'), entry=gr('S22')))
    out = {}
    for f in fires:
        if f['day'] != D:
            continue
        own = own_of(fires, f['coin'], f['lst'], f['t'], D, before=f)
        for s in settings:
            me = s['measure']
            if f['lst'] == 'P':
                out.setdefault(s['setting'] + '.positions_off', {})[f['id']] = value(me, own, f['t'], 'P', D)
                continue
            out.setdefault(s['setting'], {})[f['id']] = value(me, own, f['t'], f['lst'], D)
            if me in MINUTE:
                out.setdefault(s['setting'] + '.minute_rule_off', {})[f['id']] = value(me, own, f['t'], f['lst'], D, minute=True)
    return out
