#!/usr/bin/env python3
"""oracle_C11_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3, THE INDEPENDENT READING OF C11 level_distance, written from
registers/CARD_C11_V1.md (rules 1 to 12) only, never from the producer prod_C11_v1.py, on C13's independent reading (oracle_C13_v3.py):
exact fractions, every quotient rounded once to 12 decimal places, half up, a tie away from zero; every value recomputed from the day's
minutes by plain loops (no running state). One reading, two uses: values(day, prior) (rules 1 to 10); (1) the edge cases
(edges_check_v14.py --card, T2): parse(plant), answer(P, settings row, at, coin); (2) the real day (T3, a runner job): coin_values(job)
(C13's trades reading of a coin from the trades reader's packs of D - 3 to D at the minute ends of D - 1 and D, then every setting at the
1,440 minute ends of D).
Variants: V-FIRE (<setting>.fire_second_off: the day's minutes through the last minute end strictly before the fire and C13's 60 s ending
at the fire as the newest minute).
READING NOTES (choices the card does not spell out; the producer makes the same): H1 C13 at a minute end of D - 1 is C13 computed for
the day D - 1 (oracle_C8 H1); H2 the previous close of the day's first minute is the prior day's last minute read, and a skipped minute is
passed over (the previous close is the previous minute read)."""
from fractions import Fraction
from decimal import Decimal
import oracle_C13_v3 as O13
US, MIN = O13.US, O13.MIN
STALE = ('TRADES_HOLE', 'THIN_FEED')
parse = O13.parse
_R = {}


def rnd(x):
    s = -1 if x < 0 else 1; a = abs(x) * 10 ** 12; q = a.numerator // a.denominator
    if a - q >= Fraction(1, 2):
        q += 1
    return O13.fmt(Decimal(s * q).scaleb(-12))


def frac(v):
    return Fraction(Decimal(v)) if isinstance(v, Decimal) else Fraction(v)


def values(day, prior):
    """day = [C13 readings of the day's minute ends up to e, oldest first, the last at e]; prior = [those of D - 1]:
    {setting: (shown, flags, known_at, stale)} (rules 1 to 10)"""
    r_e = day[-1]
    if r_e['reason']:
        e = ('EMPTY:' + r_e['reason'], [], None, r_e['reason'] in STALE)
        return {s: e for s in ('S01', 'S02', 'S03', 'S04', 'S05', 'S06', 'S07', 'S08')}
    read = [r for r in day if not r['reason']]; pread = [r for r in prior if not r['reason']]
    hi = max(frac(r['high']) for r in read); lo = min(frac(r['low']) for r in read); cl = frac(r_e['close'])
    fl, ka = sorted(r_e['flags']), max(r['known_at'] for r in read)
    V = lambda x: (rnd(x), fl, ka, False)
    E = lambda rs: ('EMPTY:' + rs, [], None, False)
    out = {'S01': V(100 * (hi - cl) / cl), 'S02': V(100 * (cl - lo) / cl)}
    pc = frac(pread[-1]['close']) if pread else None; trs = []
    for r in read:
        h, l = frac(r['high']), frac(r['low'])
        trs.append(max(h, pc) - min(l, pc) if pc is not None else h - l); pc = frac(r['close'])
    atr = sum(trs) / len(trs)
    out['S03'] = V((hi - cl) / atr) if atr else E('NO_RANGE')
    out['S04'] = V((cl - lo) / atr) if atr else E('NO_RANGE')
    a, b = 100 * (hi - cl) / cl, 100 * (cl - lo) / cl
    out['S05'] = V(a if a <= b else -b)
    if not pread:
        for s in ('S06', 'S07', 'S08'):
            out[s] = E('NO_PRIOR_DAY')
        return out
    phi = max(frac(r['high']) for r in pread); plo = min(frac(r['low']) for r in pread)
    out['S06'] = V(100 * (phi - cl) / cl); out['S07'] = V(100 * (cl - plo) / cl)
    up = next((i for i, r in enumerate(read) if frac(r['high']) > phi), None); dn = next((i for i, r in enumerate(read) if frac(r['low']) < plo), None)
    if up is None and dn is None:
        side = 0
    elif dn is None:
        side = 1
    elif up is None:
        side = -1
    else:
        side = 0 if up == dn else (1 if up > dn else -1)
    out['S08'] = (str(side), fl, ka, False)
    return out


def trades_of(P, c):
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


def answer(P, s, at='m', coin=None):
    """the answer of setting s (a SETTINGS_C11 row) at 'at' (m, or fire+<s>): dict(value, flags, known_at (seconds from m), stale,
    variants); None when the plant does not parse"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in P['files'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    if not P['roster']:
        return dict(value='EMPTY:NO_ROSTER', flags=[], known_at=0.0, stale=False, variants={})
    d0 = O13.d0_of(O13.DAY); m = d0 + O13.mclock(P) * MIN; x = 0 if at == 'm' else O13.sec(at.split('+')[1]); f = m + x
    c = coin or P['roster'][0]
    dayE = [d0 + k * MIN for k in range(1440) if d0 + k * MIN <= m]; prE = [d0 - 1440 * MIN + k * MIN for k in range(1440)]
    R = readings(P, c, prE + dayE)
    v = values([R[t] for t in dayE], [R[t] for t in prE])[s['setting']]; var = {}
    if at != 'm':
        before = f - MIN if (f - d0) % MIN == 0 else f - (f - d0) % MIN
        Rf = readings(P, c, [f])
        var['V-FIRE'] = values([R[t] for t in dayE if t <= before] + [Rf[f]], [R[t] for t in prE])[s['setting']][0]
    return dict(value=v[0], flags=v[1], known_at=((v[2] if v[2] is not None else m) - m) / US, stale=v[3], variants=var)


# ---- T3: the same reading on a real day (a runner job, one coin per process) ----
def coin_values(job):
    """C13's trades reading of a coin from the trades reader's packs of D - 3 to D at the minute ends of D - 1 (the day D - 1) and D
    (the day D); then every setting at each minute end of D, each recomputed from the day's minutes:
    (coin, {setting: [(e, value or None, known_at, stale, reason, flags)]})"""
    coin, sym, D, packs = job
    import os, prod_reader_trades_v1 as RT
    rt = RT.TradesReader(coin, packs=os.path.join(packs, 'trades_v1'), symbol=sym)
    days = [O13.shift(D, k) for k in (-3, -2, -1, 0)]; pk = {d: rt.pack(d) for d in days}
    S = max(pk[d]['meta']['pp'] for d in days)
    tr = {d: (O13.PackTrades(pk[d], S) if pk[d]['meta']['has'] else None) for d in days}
    d0 = O13.d0_of(D); E = [d0 + k * MIN for k in range(1440)]; EP = [d0 - 1440 * MIN + k * MIN for k in range(1440)]
    RP = O13.trades_read(tr, O13.shift(D, -1), EP, coin); RD = O13.trades_read(tr, D, E, coin)
    sc = Decimal(10) ** S
    for r in RP + RD:
        for k in ('close', 'high', 'low'):
            if r[k] is not None:
                r[k] = Decimal(r[k]) / sc
    out = {}
    for j, e in enumerate(E):
        for sid, v in values(RD[:j + 1], RP).items():
            emp = v[0].startswith('EMPTY')
            out.setdefault(sid, []).append((e, None if emp else v[0], v[2] if v[2] is not None else e, v[3], v[0][6:] if emp else None, ','.join(v[1])))
    return coin, out
