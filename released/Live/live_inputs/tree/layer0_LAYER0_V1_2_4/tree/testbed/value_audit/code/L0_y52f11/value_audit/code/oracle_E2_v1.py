#!/usr/bin/env python3
"""oracle_E2_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF E2 open_interest, written from
registers/CARD_E2_V1.md (part 3, rules 1 to 15) and the plant grammar of code/plant_E_v1.py's docstring, never from the producer or a reader:
the answer of any E2 setting (registers/SETTINGS_E2_V1.tsv), for a coin or the market, at m or at a fire, with its flags, stamps and variants.
edges_check_v14.py calls parse() and answer(); flag_states() gives the flag conditions of the market setting (S07). A producer built on E2
(A7) calls read() and change() from its own reading.
THE MODEL OF A PLANT (the grammar's semantics, times in integer microseconds from m): per roster coin and venue, the background rows of D-1
and D (Binance: received 0.05 s after every whole second; Hyperliquid: received at 00:00:01 and every 3 s after), less those a tgap or a
tstop removes and every row of a file planted none, part, header, empty20 or broken; plus the planted rows (bn, hl, bad) and the copies of
dup. A row's place: its arrival, then background before planted, planted in plant order, a copy right after its row. A row carries the
coin's state at its place: the background value (tbg, else open interest 1000) or the last planted message setting the field, unless a
restart emptied the field and no message set it since. A row belongs to the file of the day of its arrival.
READING NOTES (choices the card leaves to the reading): N1 a bad row with no arrival of its own and no row before it in its file is received
from the start of its day; N2 a dup copies the last row (of any kind) received by its moment; N3 a planted row outside D-1 and D is in no file."""
from decimal import Decimal, ROUND_HALF_UP
US = 1_000_000; DAYUS = 86400 * US
LEVEL = {'B': 61_000_000, 'H': 261_300_000}                     # rule 5: the one silence level per stream (F6, HL F6)
FIELDS = {'B': ('oi', 'fr', 'fts', 'mark', 'index', 'last'), 'H': ('oi', 'fr', 'mark', 'index')}
BASE = {'B': dict(oi='1000', fr='0.0001', mark='100', index='100', last='100'), 'H': dict(oi='1000', fr='0.0000125', mark='100', index='100')}
A1_ITEMS = ('liq', 'cascade', 'spread', 'trades', 'trade', 'file', 'usdc')
ORDER = ('NO_FILE', 'BAD_INPUT', 'NO_VALUE', 'STALE_VALUE')     # rule 6


def us(s):
    return int((Decimal(s) * US).to_integral_value())


def fieldset(s, venue):
    out = {}
    for kv in s.split(','):
        k, _, v = kv.partition('=')
        assert k in FIELDS[venue] and v != ''
        Decimal(v); out[k] = v
    return out


def parse(plant):
    P = dict(roster=None, m='12:00', msgs=[], bads=[], dups=[], restarts=[], gaps=[], stops=[], bg={}, tfile={}, f4h=set(), full=False, bad=[], n=0)
    for i, it in enumerate([x.strip() for x in plant.split(';') if x.strip()]):
        f = it.split(':'); P['n'] = i + 1
        try:
            if f[0] == 'roster':
                P['roster'] = [] if f[1] == 'none' else f[1].split(',')
            elif f[0] == 'm':
                P['m'] = f[1] + ':' + f[2]; assert 0 <= int(f[1]) < 24 and 0 <= int(f[2]) < 60
            elif f[0] in ('bn', 'hl'):
                v = 'B' if f[0] == 'bn' else 'H'; t = us(f[2])
                a = us(f[4]) if v == 'B' and len(f) > 4 and f[4] != '' else t
                assert len(f) <= (5 if v == 'B' else 4)
                P['msgs'].append(dict(coin=f[1], v=v, t=t, a=a, seq=1 + i, set=fieldset(f[3], v)))
            elif f[0] == 'bad':
                assert f[2] in ('B', 'H') and f[4] in ('negoi', 'short', 'noarr') and len(f) == 5
                P['bads'].append(dict(coin=f[1], v=f[2], a=us(f[3]), seq=1 + i, bk=f[4]))
            elif f[0] == 'dup':
                assert f[2] in ('B', 'H') and len(f) == 4
                P['dups'].append(dict(coin=f[1], v=f[2], t=us(f[3]), seq=1 + i))
            elif f[0] == 'restart':
                assert f[2] in ('B', 'H') and all(x in FIELDS[f[2]] for x in f[4].split(','))
                P['restarts'].append(dict(coin=f[1], v=f[2], r=us(f[3]), fields=set(f[4].split(','))))
            elif f[0] == 'tgap':
                assert f[2] in ('B', 'H') and us(f[3]) < us(f[4])
                P['gaps'].append((f[1], f[2], us(f[3]), us(f[4])))
            elif f[0] == 'tstop':
                assert f[2] in ('B', 'H'); P['stops'].append((f[1], f[2], us(f[3])))
            elif f[0] == 'tbg':
                assert f[2] in ('B', 'H'); P['bg'].setdefault((f[1], f[2]), {}).update(fieldset(f[3], f[2]))
            elif f[0] == 'tfile':
                assert f[2] in ('B', 'H') and f[3] in ('D', 'D-1') and f[4] in ('none', 'part', 'header', 'empty20', 'broken', 'changed')
                P['tfile'][(f[1], f[2], f[3])] = f[4]
            elif f[0] == 'fund4h':
                P['f4h'].add(f[1])
            elif f[0] == 'day':
                assert f[1] == 'full'; P['full'] = True
            elif f[0] in A1_ITEMS:
                pass                                                   # A1's grammar: liquidations and trades, which E2 does not read
            else:
                P['bad'].append(it)
        except (IndexError, ValueError, AssertionError, ArithmeticError):
            P['bad'].append(it)
    return P


def mclock(P):
    h, mi = P['m'].split(':')
    return (int(h) * 60 + int(mi)) * 60 * US


def dstart(P, d):
    return -mclock(P) - {'D': 0, 'D-1': 1, 'D-2': 2}[d] * DAYUS


def day_of(P, a):
    for d in ('D', 'D-1', 'D-2'):
        if dstart(P, d) <= a < dstart(P, d) + DAYUS:
            return d
    return None


def fstate(P, c, v, d):
    return 'none' if d == 'D-2' else P['tfile'].get((c, v, d), 'ok')


def removed(P, c, v, a):
    return any(cc == c and vv == v and x < a < y for cc, vv, x, y in P['gaps']) or any(cc == c and vv == v and a > t for cc, vv, t in P['stops'])


def grid_last(v, ds, x):
    """the largest background arrival <= x of the day starting at ds, or None"""
    off, step, n = (50_000, US, 86400) if v == 'B' else (US, 3 * US, 28800)
    if x < ds + off:
        return None
    return ds + off + min((x - ds - off) // step, n - 1) * step


def bg_last(P, c, v, d, x):
    """the last background row's arrival <= x in the file of day d, not removed, or None"""
    if c not in (P['roster'] or []) or fstate(P, c, v, d) not in ('ok', 'changed'):
        return None
    ds = dstart(P, d); a = grid_last(v, ds, x)
    while a is not None:
        hit = [g for g in P['gaps'] if g[0] == c and g[1] == v and g[2] < a < g[3]]
        st = [s for s in P['stops'] if s[0] == c and s[1] == v and a > s[2]]
        if not hit and not st:
            return a
        bound = min([g[2] for g in hit] + [s[2] for s in st])
        a = grid_last(v, ds, bound) if bound < a else None
    return None


def planted(P, c, v, d):
    """the planted rows of the file of day d (messages, bad rows): dicts with a key (arrival, seq)"""
    if fstate(P, c, v, d) not in ('ok', 'changed'):
        return []
    out = [dict(m, kind='msg', key=(m['a'], m['seq'])) for m in P['msgs'] if m['coin'] == c and m['v'] == v and day_of(P, m['a']) == d]
    out += [dict(b, kind='bad', key=(b['a'], b['seq'])) for b in P['bads'] if b['coin'] == c and b['v'] == v and day_of(P, b['a']) == d]
    return out


def last_row(P, c, v, d, K, good=True, copies=True):
    """the last row of the file of day d whose place is at or before K = (arrival, seq): a bad row only when good is False"""
    best = None; a = bg_last(P, c, v, d, K[0])
    if a is not None and (a, 0) <= K:
        best = dict(kind='bg', key=(a, 0), a=a)
    for r in planted(P, c, v, d):
        if r['key'] <= K and (r['kind'] != 'bad' or not good) and (best is None or r['key'] > best['key']):
            best = r
    if copies:
        for x in dup_copies(P, c, v, d):
            if x['key'] <= K and (x['orig']['kind'] != 'bad' or not good) and (best is None or x['key'] > best['key']):
                best = x
    return best


def dup_copies(P, c, v, d):
    out = []
    for x in P['dups']:
        if x['coin'] != c or x['v'] != v or day_of(P, x['t']) != d:
            continue
        o = last_row(P, c, v, d, (x['t'], float('inf')), good=False, copies=False)
        if o is not None:
            out.append(dict(kind='copy', orig=o, key=(o['key'][0], o['key'][1] + 0.5), a=o['key'][0]))
    return out


def present(P, c, v, f, K):
    rs = [r['r'] for r in P['restarts'] if r['coin'] == c and r['v'] == v and f in r['fields'] and r['r'] <= K[0]]
    if not rs:
        return True
    r0 = max(rs)
    return any(m['coin'] == c and m['v'] == v and f in m['set'] and m['a'] >= r0 and m['key'] <= K for m in
               [dict(mm, key=(mm['a'], mm['seq'])) for mm in P['msgs']])


def state(P, c, v, f, K):
    ms = [m for m in P['msgs'] if m['coin'] == c and m['v'] == v and f in m['set'] and (m['a'], m['seq']) <= K]
    if ms:
        return max(ms, key=lambda m: (m['a'], m['seq']))['set'][f]
    return P['bg'].get((c, v), {}).get(f, BASE[v][f])


def carrying(P, c, v, f, d, tau):
    """the last good row of the file of day d received by tau that carries f (rule 1), or None"""
    K = (tau, float('inf'))
    while True:
        r = last_row(P, c, v, d, K)
        if r is None:
            return None
        if present(P, c, v, f, r['key']):
            return r
        rs = [x['r'] for x in P['restarts'] if x['coin'] == c and x['v'] == v and f in x['fields'] and x['r'] <= r['key'][0]]
        K = (max(rs) - 1, float('inf'))


def eff_arrival(P, c, v, d, b):
    if b['bk'] != 'noarr':
        return b['a']
    prev = last_row(P, c, v, d, (b['a'], b['seq'] - 0.25), good=False)
    if prev is not None and prev['kind'] == 'bad' and prev['bk'] == 'noarr':
        return eff_arrival(P, c, v, d, prev)
    return prev['key'][0] if prev is not None else dstart(P, d)


def prev_day(d):
    return {'D': 'D-1', 'D-1': 'D-2'}[d]


def read(P, c, v, f, tau, stale=True):
    """rules 1 to 6: dict(reason, value (Decimal), a (the row's arrival), dup) of field f of coin c on venue v at tau"""
    d1 = day_of(P, tau); touched = [d1]
    V = carrying(P, c, v, f, d1, tau)
    if V is None:
        touched.append(prev_day(d1)); V = carrying(P, c, v, f, prev_day(d1), tau) if fstate(P, c, v, prev_day(d1)) != 'none' else None
    st = [fstate(P, c, v, d) for d in touched]
    out = dict(reason=None, value=None, a=None, dup=False)
    if any(s in ('none', 'part') for s in st):
        return dict(out, reason='NO_FILE')
    if 'broken' in st:
        return dict(out, reason='BAD_INPUT')
    for d in touched:
        for b in planted(P, c, v, d):
            if b['kind'] == 'bad' and (V is None or b['key'] > V['key']) and eff_arrival(P, c, v, d, b) <= tau:
                return dict(out, reason='BAD_INPUT')
        for x in dup_copies(P, c, v, d):
            if x['orig']['kind'] == 'bad' and (V is None or x['key'] > V['key']) and eff_arrival(P, c, v, d, x['orig']) <= tau:
                return dict(out, reason='BAD_INPUT')
    if V is None:
        return dict(out, reason='NO_VALUE')
    K = V['key']; val = Decimal(state(P, c, v, f, K))
    if stale and tau - K[0] > LEVEL[v]:
        return dict(out, reason='STALE_VALUE', a=K[0])
    return dict(out, value=val, a=K[0], dup=V['kind'] == 'copy')


def canon(d):
    s = format(d.normalize(), 'f')
    return '0' if s in ('-0', '0') else s


def round4(q):
    """an exact Fraction rounded once, half away from zero, to 4 decimals (rule 8)"""
    from fractions import Fraction
    n = q * 10000; k = int(abs(n) + Fraction(1, 2))
    return Decimal(k if n >= 0 else -k) / Decimal(10000)


def change(P, c, v, e, W, stale=True):
    """rule 8: dict(reason, q (exact Fraction), a, dups) of the percent change over (e - W, e]"""
    from fractions import Fraction
    r1 = read(P, c, v, 'oi', e, stale); r0 = read(P, c, v, 'oi', e - W, stale)
    for r in (r1, r0):
        if r['reason']:
            return dict(reason=r['reason'], q=None, a=None, dup=False)
    if r0['value'] == 0:
        return dict(reason='ZERO_BASE', q=None, a=None, dup=False)
    q = Fraction(100) * (Fraction(r1['value']) - Fraction(r0['value'])) / Fraction(r0['value'])
    return dict(reason=None, q=q, a=r1['a'], dup=r1['dup'] or r0['dup'])


def market(P, e, W=60 * US):
    """rule 10: dict(value, flags, ka, stale, cov, res) of S07 at e"""
    from fractions import Fraction
    ro = P['roster'] or []
    res = {c: change(P, c, 'B', e, W) for c in ro}
    vis = [c for c in ro if res[c]['reason'] is None]; out = {c: res[c]['reason'] for c in ro if res[c]['reason']}
    if not vis:
        rs = set(out.values())
        return dict(value='EMPTY:' + (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'), flags=[], ka=e,
                    stale=bool(out) and all(x == 'STALE_VALUE' for x in out.values()), cov=0, res=res)
    mean = sum((res[c]['q'] for c in vis), Fraction(0)) / len(vis)
    fl = sorted(['DUPLICATE_ROW:' + c for c in vis if res[c]['dup']] + ['BAD_INPUT:' + c for c, x in out.items() if x == 'BAD_INPUT'])
    return dict(value=canon(round4(mean)), flags=fl, ka=max(res[c]['a'] for c in vis), stale=False, cov=len(vis), res=res)


def at_us(at):
    return 0 if at == 'm' else us(at.split('+')[1])


def blanks(s):
    return dict(v='B' if s['venue'] == 'Binance' else 'H', q=s['quantity'], W=int(s['window_s']) * US, scope=s['scope'], end=s['window_ends_at'])


def coin_value(P, S, c, e, any_age=False):
    """(value string, flags, known_at us, stale) of a coin setting at e"""
    if S['q'] == 'level':
        r = read(P, c, S['v'], 'oi', e, stale=not any_age)
        if r['reason']:
            return 'EMPTY:' + r['reason'], [], e, r['reason'] == 'STALE_VALUE'
        return canon(r['value']), ['DUPLICATE_ROW:' + c] if r['dup'] else [], r['a'], False
    if S['q'] == 'carried':
        r = read(P, c, S['v'], 'oi', e, stale=False)
        if r['reason']:
            return 'EMPTY:' + r['reason'], [], e, False
        return ('1' if r['a'] <= e - 60 * US else '0'), ['DUPLICATE_ROW:' + c] if r['dup'] else [], r['a'], False
    ch = change(P, c, S['v'], e, S['W'], stale=not any_age)
    if ch['reason']:
        return 'EMPTY:' + ch['reason'], [], e, ch['reason'] == 'STALE_VALUE'
    return canon(round4(ch['q'])), ['DUPLICATE_ROW:' + c] if ch['dup'] else [], ch['a'], False


def answer(P, s, at='m', coin=None):
    """the answer of setting s (a SETTINGS_E2 row) at 'at' for coin (coin scope; the first roster coin when none) or the market:
    dict(value, flags, known_at (s from m), stale, variants); None when the plant does not parse"""
    if P['bad']:
        return None
    if any(x == 'changed' for x in P['tfile'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    S = blanks(s); x = at_us(at); e = x if S['end'] == 'fire second' else 0
    if not P['roster']:
        return dict(value='EMPTY:NO_ROSTER', flags=[], known_at=e / US, stale=False, variants={})
    var = {}
    if S['scope'] == 'market':
        mk = market(P, e, S['W']); v, fl, ka, st = mk['value'], mk['flags'], mk['ka'], mk['stale']
        var['V-COV'] = str(mk['cov'])
        if at != 'm':
            var['V-FIRE'] = market(P, x, S['W'])['value']
    else:
        c = coin or P['roster'][0]
        v, fl, ka, st = coin_value(P, S, c, e)
        if S['q'] != 'carried':
            var['V-ANY_AGE'] = coin_value(P, S, c, e, any_age=True)[0]
        if S['end'] == 'minute end' and at != 'm':
            var['V-FIRE'] = coin_value(P, S, c, x)[0]
    return dict(value=v, flags=sorted(fl), known_at=ka / US, stale=st, variants=var)


def flag_states(P, s, at='m'):
    """for EG7: (code, coin, state) of every flag condition of the market setting: counted, left_out (others counted) or empty"""
    S = blanks(s)
    if S['scope'] != 'market' or not P['roster'] or P['bad'] or any(x == 'changed' for x in P['tfile'].values()):
        return []
    e = 0; mk = market(P, e, S['W']); vis = [c for c in P['roster'] if mk['res'][c]['reason'] is None]
    state = lambda c: 'counted' if c in vis else ('left_out' if vis else 'empty')
    out = set()
    for c in P['roster']:
        r1 = read(P, c, 'B', 'oi', e, stale=False); r0 = read(P, c, 'B', 'oi', e - S['W'], stale=False)
        if r1['dup'] or r0['dup']:
            out.add(('DUPLICATE_ROW', c, state(c)))
        if mk['res'][c]['reason'] == 'BAD_INPUT':
            out.add(('BAD_INPUT', c, state(c)))
    return sorted(out)
