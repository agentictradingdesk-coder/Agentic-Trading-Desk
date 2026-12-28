#!/usr/bin/env python3
"""series_v2.py (the JUDGE, 4 Oct 2026). PAPER F258. EDITION 2 = edition 1 + visible_sum gives the market's empty reason as A1 defines it (DEFINITION_A1_V5 C9: no roster coin visible = the coins' common reason, else ALL_COINS_EMPTY); edition 1 wrote NO_COIN_VISIBLE, a reason A1 does not have (found by the A4 step 1 agent, 4 Oct 2026). At an empty minute the total is 0 and only the reason says it is empty: read the reason. STEP 1, SUB-STEP 1f, THE SHARED SERIES a producer built on others computes from:
per roster coin and per clock minute end m of a day (the 1,440 ends 00:00 to 23:59; m = the end of the minute, a row counts when stamped in
(m - W, m] and received by m), always through the stream's reader, never from the old record.
 liq(D, settings): producer A1's values (levels_liq_v8.w_coin: the definition of DEFINITION_A1_V5), {coin: {setting: (values, values with late
   rows, empty reason)}}, for any settings rows of A1's columns (side, window_s, scope, window_ends_at, aggregate, contracts).
 visible_sum(series, sid): the market of a coin setting as A1 defines it (C9): the sum of the visible coins, the number visible, and the reason:
   '' when a coin is visible, else the coins' common reason, else ALL_COINS_EMPTY.
 taker(D, side, W): each coin's taker dollars of the side (buy: the taker bought, sell: the taker sold) in the W ending at m, received by m,
   exact (prod_reader_trades_v1.py units), {coin: values}; with the same visibility as A1 (the liquidation reader's alive and thin rule).
 days_before(D, k): the k days before D (a baseline that needs past days asks for them; their packs build on first use).
  import series_v1 as SV; s = SV.liq('20260917', [dict(setting='S12', side='long', window_s='60', scope='coin', window_ends_at='minute end', aggregate='sum', contracts='USDT+USDC')])"""
import os, sys
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import source_liq_minute_expect_v2 as X
import levels_liq_v8 as LV
import prod_reader_trades_v1 as TR
US = 1_000_000; MIN = 60 * US


def roster(D):
    return X.roster(D)


def days_before(D, k):
    return [X.shift(D, -i) for i in range(k, 0, -1)]


def liq(D, settings, workers=4):
    S = [dict(s, setting=s.get('setting', 'X%d' % i)) for i, s in enumerate(settings)]
    with Pool(workers) as p:
        res = p.map(LV.w_coin, [(c, sy, D, S) for c, sy in X.roster(D)], chunksize=2)
    return {c: o for c, d, o, ff in res}


def visible_sum(series, sid):
    vis = {c: o[sid][2] == '' for c, o in series.items()}
    n = np.sum(list(vis.values()), 0)
    total = np.sum([np.where(vis[c], series[c][sid][0], 0.0) for c in series], 0)
    RS = np.array([series[c][sid][2] for c in series]); same = (RS == RS[0]).all(0)
    reason = np.where(n > 0, '', np.where(same, RS[0], 'ALL_COINS_EMPTY'))
    return total, n, reason


def _taker_coin(job):
    coin, sym, D, side, W = job; d0 = X.d0_us(D); Dp = X.shift(D, -1); tr = TR.TradesReader(coin, symbol=sym)
    vals = np.zeros(1440)
    for dd in (Dp, D):
        pk = tr.pack(dd)
        if not pk['meta']['has'] or len(pk['t']) == 0:
            continue
        t, arr, sd, units, bad = pk['t'], pk['arr'], pk['side'], pk['units'], pk['bad']
        k = -((d0 - t) // MIN); ok = (sd == (1 if side == 'buy' else -1)) & ~bad & (k >= 0) & (k <= 1439)
        kk = np.clip(k, 0, 1439); ok &= (t > d0 + kk * MIN - W * US) & (arr <= d0 + kk * MIN)
        vals += np.bincount(k[ok], units[ok].astype(np.float64), 1440) / tr.scale(dd)
    return coin, vals


def taker(D, side, W=60, workers=4):
    with Pool(workers) as p:
        res = p.map(_taker_coin, [(c, sy, D, side, W) for c, sy in X.roster(D)], chunksize=2)
    return dict(res)
