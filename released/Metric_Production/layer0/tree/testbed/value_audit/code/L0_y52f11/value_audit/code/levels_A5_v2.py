#!/usr/bin/env python3
"""levels_TEMPLATE_v2.py (the JUDGE, 4 Oct 2026). PAPER F258. EDITION 2 = edition 1 + series_v2 (the market's empty reason as A1 defines it, C9) and no reason NO_COIN_VISIBLE (edition 1 named one A1 does not have). STEP 1, SUB-STEP 1f: THE LEVELS TEMPLATE for a producer built on others
(A2, A4, A5 and the like). Copy it (cp -n levels_TEMPLATE_v2.py levels_<P>_v1.py), set P, fill compute(), run it: python3 levels_<P>_v1.py.
It reads the newest registers/SETTINGS_<P>_V<n>.tsv. For each standard day and each setting it calls compute(D, s, ctx), which returns
  ('coin', V, RE, floors)   V, RE = {coin: 1,440 values}, {coin: 1,440 reasons}: one value per clock minute end m of D (00:00 to 23:59)
  ('market', v, re, floors) v, re = 1,440 values and 1,440 reasons
a reason '' = a value is written; otherwise the empty reason (a coin: A1's NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT; a market of no visible
coin: A1's C9, the coins' common reason, else ALL_COINS_EMPTY, as a1_market gives it; a reason of your own definition, in capitals). Values are numbers (counts, dollars, ratios, z, minutes) or text (a state such
as NO_FUEL). floors: the floors to count minutes over (the READERS floors of the setting's metrics and any floor its definition uses), or ().
levels_common_v1 then measures them exactly as A1's levels are measured (same names, so a card cites them as L:<day>:<scope>:<setting>:<measure>)
and writes registers/LEVELS_<P>_V<n>.tsv. The window of a value ends at m and counts rows received by m, as A1 defines it.
THE SERIES come only through series_v1, never from the old record:
  a1(ctx, D, side, window_s)   A1's coin values (side long or short; window_s 5, 30 or 60; both contracts; the window ending at each minute
                               end), (V, RE): {coin: values}, {coin: reasons}; computed once per day for all six and cached in ctx
  a1_market(ctx, D, side, window_s)  A1's market (the sum of the visible coins), (v, n_visible, re); v is 0 where re is not '': read re
  taker(ctx, D, side, W=60)    taker dollars per coin (side buy or sell) in the W s ending at each minute end, {coin: values}; the
                               liquidation series' visibility applies (use a1's RE for the coin's reason)
  prev(D)                      the day before D (packs exist for the day before each standard day; a memory or a baseline reads it)
Timing: about 1 to 3 s per day for the six A1 series, 3 to 4 s per day for a taker side."""
import csv, glob, os, re, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import series_v2 as SV, levels_common_v1 as LC
REG = os.path.join(HERE, '..', 'registers')
P = 'A5'                                                                        # FILL: the producer id
DAYS = ('20260917', '20260728', '20260819')


def settings_file():
    fs = glob.glob(os.path.join(REG, 'SETTINGS_%s_V*.tsv' % P))
    return max(fs, key=lambda f: int(re.search(r'_V(\d+)\.tsv$', f).group(1)))


def settings():
    return list(csv.DictReader((l for l in open(settings_file()) if not l.startswith('#')), delimiter='\t'))


def prev(D):
    return SV.days_before(D, 1)[0]


def a1(ctx, D, side, window_s=60):
    if ('a1', D) not in ctx:
        S = [dict(setting='%s%d' % (sd, w), side=sd, window_s=str(w), scope='coin', window_ends_at='minute end', aggregate='sum', contracts='USDT+USDC')
             for sd in ('long', 'short') for w in (5, 30, 60)]
        ctx[('a1', D)] = SV.liq(D, S)
    s = ctx[('a1', D)]; k = '%s%d' % (side, int(window_s))
    return {c: o[k][0] for c, o in s.items()}, {c: o[k][2] for c, o in s.items()}


def a1_market(ctx, D, side, window_s=60):
    a1(ctx, D, side, window_s)
    return SV.visible_sum(ctx[('a1', D)], '%s%d' % (side, int(window_s)))


def taker(ctx, D, side, W=60):
    if ('tk', D, side, W) not in ctx:
        ctx[('tk', D, side, W)] = SV.taker(D, side, W)
    return ctx[('tk', D, side, W)]


TK = {'long': 'sell', 'short': 'buy'}                                          # a long liquidated is a forced sell, a short a forced buy (A1 C4)
NOT = {'long': 'NO_TAKER_SELL', 'short': 'NO_TAKER_BUY'}                        # reasons of this definition: no taker dollars of the direction


def coin_share(ctx, D, side):
    """S01, S02: per coin, A1's 60 s liquidation dollars of the side over the coin's taker dollars of the same direction, both windows ending at e, in percent
    (edition 2: percent, since LEVELS keeps 2 places and a fraction showed the market's small non-zero shares as 0)"""
    if ('cs', D, side) not in ctx:
        V, RE = a1(ctx, D, side, 60); T = taker(ctx, D, TK[side], 60); Q, QR = {}, {}
        for c in V:
            re_ = np.asarray(RE[c], dtype=object); ok = re_ == ''
            assert c in T or not ok.any(), 'coin %s visible without taker dollars' % c
            num = np.asarray(V[c], dtype=float); den = np.asarray(T[c], dtype=float) if c in T else np.zeros(1440)
            q = np.full(1440, np.nan); r = re_.copy(); good = ok & (den > 0)
            q[good] = 100.0 * num[good] / den[good]; r[ok & ~(den > 0)] = NOT[side]
            Q[c], QR[c] = q, r
        ctx[('cs', D, side)] = (Q, QR, T)
    return ctx[('cs', D, side)]


def common(reasons):
    """A1 C9: the coins' common reason, else ALL_COINS_EMPTY"""
    u = set(reasons)
    return u.pop() if len(u) == 1 else 'ALL_COINS_EMPTY'


def pair(ctx, D):
    """S07 to S10: per coin the two sides' A1 60 s dollars and the coin's reason (its long reason, else its short reason: visible on both sides)"""
    if ('pair', D) not in ctx:
        VL, RL = a1(ctx, D, 'long', 60); VS, RS = a1(ctx, D, 'short', 60); out = {}
        for c in VL:
            rl, rs = np.asarray(RL[c], dtype=object), np.asarray(RS[c], dtype=object)
            out[c] = (np.asarray(VL[c], dtype=float), np.asarray(VS[c], dtype=float), np.where(rl != '', rl, rs))
        ctx[('pair', D)] = out
    return ctx[('pair', D)]


def two_sided(L, S, measure):
    """one value of S07 to S10 from the long and short dollars: (value, reason)"""
    if measure == 'short over long':
        return (S / L, '') if L > 0 else (np.nan, 'NO_LONG_LIQ' if S > 0 else 'NO_LIQ')
    return (S / (S + L), '') if L + S > 0 else (np.nan, 'NO_LIQ')


def compute(D, s, ctx):
    side, scope, meas, agg = s['side'], s['scope'], s['measure'], s['aggregate']
    if meas == 'forced share':
        Q, QR, T = coin_share(ctx, D, side)
        if scope == 'coin':
            return 'coin', Q, QR, (100,)
        v, nv, re_ = a1_market(ctx, D, side, 60); V, RE = a1(ctx, D, side, 60)
        out, rout = np.full(1440, np.nan), np.array(['' for _ in range(1440)], dtype=object)
        for m in range(1440):
            if re_[m] != '':
                rout[m] = re_[m]; continue
            if agg == 'sums':
                vis = [c for c in V if RE[c][m] == '']
                assert len(vis) == nv[m], 'visible count differs from A1 at %s %d' % (D, m)
                den = sum(float(T[c][m]) for c in vis)
                if den > 0:
                    out[m] = 100.0 * float(v[m]) / den
                else:
                    rout[m] = NOT[side]
            else:
                vals = [Q[c][m] for c in Q if QR[c][m] == '']
                if vals:
                    out[m] = float(np.median(vals))
                else:
                    rout[m] = NOT[side]
        return 'market', out, rout, (100,)
    P2 = pair(ctx, D); fl = (1,) if meas == 'short over long' else (0.5, 1)
    if scope == 'coin':
        Q, QR = {}, {}
        for c, (L, S, R) in P2.items():
            q = np.full(1440, np.nan); r = R.copy()
            for m in range(1440):
                if R[m] == '':
                    q[m], r[m] = two_sided(L[m], S[m], meas)
            Q[c], QR[c] = q, r
        return 'coin', Q, QR, fl
    out, rout = np.full(1440, np.nan), np.array(['' for _ in range(1440)], dtype=object)
    for m in range(1440):
        vis = [c for c in P2 if P2[c][2][m] == '']
        if not vis:
            rout[m] = common([P2[c][2][m] for c in P2]) if P2 else 'NO_ROSTER'; continue
        out[m], rout[m] = two_sided(sum(P2[c][0][m] for c in vis), sum(P2[c][1][m] for c in vis), meas)
    return 'market', out, rout, fl


if __name__ == '__main__':
    assert P != 'XX', 'set P and fill compute() first'
    t0 = time.time(); S = settings(); R = []
    for D in DAYS:
        ctx = {}
        for s in S:
            kind, V, RE, floors = compute(D, s, ctx)
            R += LC.coin_setting(D, s['setting'], V, RE, floors) if kind == 'coin' else LC.market_setting(D, s['setting'], np.asarray(V), np.asarray(RE), floors)
        print('%s done (%.1f s)' % (D, time.time() - t0))
    LC.write(P, R, [settings_file(), SV.__file__, LC.__file__], __file__)
