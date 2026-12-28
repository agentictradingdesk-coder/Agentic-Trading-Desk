#!/usr/bin/env python3
"""oracle_A7_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF A7 oi_since_wave, written from
registers/CARD_A7_V1.md (part 3, rules 1 to 13) and the plant grammar of code/plant_E_v4.py's docstring, never from the producer or a
reader. The wave's age is A4's own reading (oracle_A4_v1.evaluate on oracle_A1_v1's plant model: A4's settings S04 and S05 of
registers/SETTINGS_A4_V2.tsv); the open interest and the mark are E2's reading (oracle_E2_v1.read: rules 1 to 6 of CARD_E2_V1, any
field). edges_check_v14.py calls parse() and answer(). No flag_states(): A7's flags are E2's DUPLICATE_ROW and the market's BAD_INPUT, whose
three states are E2's cases (E32, E39, E40) and A7's (E70, E74).
READING NOTES: N1 the plant is read twice, by oracle_A1_v1 (A1's items) and by oracle_E2_v1 (the ticker items); N2 a fire reads the last
full minute end at or before it (rule 10)."""
import csv, os
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
import oracle_A1_v1 as OA
import oracle_A4_v1 as A4O
import oracle_E2_v1 as E2
US = E2.US; MIN = 60 * US
A1_ITEMS = ('roster', 'm', 'liq', 'cascade', 'spread', 'trades', 'trade', 'file', 'usdc', 'day')
_S4 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'registers', 'SETTINGS_A4_V2.tsv')
A4SET = {r['setting']: r for r in csv.DictReader((l for l in open(_S4) if not l.startswith('#')), delimiter='\t')}
SIDE_SET = {'long': A4SET['S04'], 'short': A4SET['S05']}


def parse(plant):
    items = [x.strip() for x in plant.split(';') if x.strip()]
    Pa = OA.parse('; '.join(i for i in items if i.split(':')[0] in A1_ITEMS)); Pe = E2.parse(plant)
    return dict(a=Pa, e=Pe, bad=Pa['bad'] + Pe['bad'], roster=Pe['roster'], tfile=Pe['tfile'])


def frac(d):
    return Fraction(Decimal(d))


def r6(q):
    n = q * 10 ** 6; k = int(abs(n) + Fraction(1, 2)); return Fraction(k if n >= 0 else -k, 10 ** 6)


def usd(q):
    return int(Decimal(q.numerator) / Decimal(q.denominator) if q.denominator != 1 else Decimal(q.numerator)) if False else \
        int((Decimal(q.numerator) / Decimal(q.denominator)).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def canon(q):
    s = format(Decimal(q.numerator) / Decimal(q.denominator), 'f')
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def coin_read(P, side, c, base_s):
    """rules 1 to 6 for coin c at the minute end base_s (seconds from m): dict(reason, stale, share, usd, start_usd, ka, dup)"""
    v, fl, ka4, st4, cov = A4O.evaluate(P['a'], SIDE_SET[side], float(base_s))
    if v.startswith('EMPTY:'):
        return dict(reason=v[6:], stale=bool(st4))                                       # rule 1
    a = int(v); tau = int(base_s) * US; ts = tau - (a + 1) * MIN                         # rule 2
    r1, r0 = E2.read(P['e'], c, 'B', 'oi', tau), E2.read(P['e'], c, 'B', 'oi', ts)
    for r in (r1, r0):
        if r['reason']:
            return dict(reason=r['reason'], stale=r['reason'] == 'STALE_VALUE')          # rule 3
    o1, o0 = frac(r1['value']), frac(r0['value']); mk = E2.read(P['e'], c, 'B', 'mark', tau)
    out = dict(reason=None, stale=False, share=None, share_reason=None, usd=None, usd_reason=None, start_usd=None,
               ka=max(int(round(ka4 * US)), r1['a'], r0['a']), dup=bool(r1['dup'] or r0['dup']))
    if o0 == 0:
        out['share_reason'] = 'ZERO_BASE'                                                # rule 4
    else:
        out['share'] = (o1 - o0) / o0                                                    # rule 5
    if mk['reason']:
        out['usd_reason'] = mk['reason']                                                 # rule 6
    else:
        m_ = frac(mk['value']); out['usd'] = (o1 - o0) * m_; out['start_usd'] = o0 * m_; out['ka_usd'] = max(out['ka'], mk['a'])
        out['dup_usd'] = out['dup'] or bool(mk['dup'])
    return out


def usd(q):
    return int((Decimal(q.numerator) / Decimal(q.denominator)).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def kind(s):
    return s['side'], s['measure'], s['scope']


def coin_answer(r, measure):
    """(value string, flags, ka, stale) of a coin setting from coin_read's dict"""
    if r['reason']:
        return 'EMPTY:' + r['reason'], [], None, r['stale']
    if measure == 'share':
        if r['share'] is None:
            return 'EMPTY:' + r['share_reason'], [], None, False
        return canon(r6(r['share'])), ['dup'] if r['dup'] else [], r['ka'], False
    if r['usd'] is None:
        return 'EMPTY:' + r['usd_reason'], [], None, r['usd_reason'] == 'STALE_VALUE'
    return str(usd(r['usd'])), ['dup'] if r['dup_usd'] else [], r['ka_usd'], False


def market_answer(P, s, base_s):
    side, measure, scope = kind(s); vals, left, fl, kas, stl = [], {}, [], [], {}
    for c in P['roster']:
        r = coin_read(P, side, c, base_s)
        if r['reason']:
            left[c] = r['reason']; stl[c] = bool(r['stale']); continue
        if measure in ('share', 'median') and r['share'] is None:
            left[c] = r['share_reason']; continue
        if measure in ('share', 'usd_sum') and r['usd'] is None:
            left[c] = r['usd_reason']; stl[c] = r['usd_reason'] == 'STALE_VALUE'; continue
        vals.append(r); kas.append(r['ka_usd'] if measure != 'median' else r['ka'])
        if (r['dup_usd'] if measure != 'median' else r['dup']):
            fl.append('DUPLICATE_ROW:' + c)
    if not vals:
        rs = set(left.values())
        return 'EMPTY:' + (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'), [], None, bool(left) and all(stl.get(c, False) for c in left), 0
    fl += ['BAD_INPUT:' + c for c, x in left.items() if x == 'BAD_INPUT']
    if measure == 'usd_sum':
        v = str(usd(sum((r['usd'] for r in vals), Fraction(0))))
    elif measure == 'share':
        den = sum((r['start_usd'] for r in vals), Fraction(0))
        if den == 0:
            return 'EMPTY:ZERO_BASE', [], None, False, len(vals)
        v = canon(r6(sum((r['usd'] for r in vals), Fraction(0)) / den))
    else:
        xs = sorted(r['share'] for r in vals); n = len(xs); md = xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2
        v = canon(r6(md))
    return v, sorted(fl), max(kas), False, len(vals)


def answer(P, s, at='m', coin=None):
    if P['bad']:
        return None
    if any(x == 'changed' for x in P['tfile'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    base = 0 if at == 'm' else (int(E2.us(at.split('+')[1])) // MIN) * 60                 # rule 10: the last full minute end
    if not P['roster']:
        return dict(value='EMPTY:NO_ROSTER', flags=[], known_at=base, stale=False, variants={})
    if s['scope'] == 'market':
        v, fl, ka, st, cov = market_answer(P, s, base)
        return dict(value=v, flags=fl, known_at=(ka / US if ka is not None else base), stale=st, variants={'V-COV': str(cov)})
    c = coin or P['roster'][0]; r = coin_read(P, s['side'], c, base); v, fl, ka, st = coin_answer(r, s['measure'])
    return dict(value=v, flags=['DUPLICATE_ROW:' + c] if fl else [], known_at=(ka / US if ka is not None else base), stale=st, variants={})
