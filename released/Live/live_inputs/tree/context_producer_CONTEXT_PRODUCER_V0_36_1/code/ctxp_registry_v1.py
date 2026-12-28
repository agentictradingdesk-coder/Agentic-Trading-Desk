# why: team/RESEARCH/plans/PLAN_CONTEXT_PRODUCER_20261101.md
"""ctxp_registry_v1.py (CTXPROD, 1 Nov 2026): the one list of what X1.CTXP writes: code, label, family, whether it is a count, which playground column it
replaces. The builder, the comparer, the cards' index and the delivery table all read this list; S numbers never change once given. A new metric
(coin level too) is one more row here, a card and a kernel; never a new producer."""

PRODUCER = 'CTXP'
PART = 'X1.CTXP'

# label, family, kind ('float' or 'whole'), reference (reader, column) the 0-mismatch check compares with, or None
_ROWS = [('roster_n', 'roster', 'whole', ('mkt', 'roster_n'))]
for h in ('6h', '24h', '7d'):
    _ROWS += [('n_coins_' + h, 'trend', 'whole', ('trend', 'n_coins_' + h)), ('btc_' + h, 'trend', 'float', ('trend', 'btc_' + h)),
              ('med_' + h, 'trend', 'float', ('trend', 'med_' + h)), ('down_share_' + h, 'trend', 'float', ('trend', 'down_share_' + h)),
              ('up_share_' + h, 'trend', 'float', ('trend', 'up_share_' + h)), ('below0_' + h, 'trend', 'float', ('trend', 'below0_' + h))]
_ROWS += [('btc_vol_num', 'btcvol', 'float', ('mkt', 'btc_vol_num')), ('btc_vol_den', 'btcvol', 'float', ('mkt', 'btc_vol_den')),
          ('days_btc_vol_den', 'btcvol', 'whole', ('mkt', 'days_btc_vol_den')), ('btc_vol_regime', 'btcvol', 'float', ('mkt', 'btc_vol_regime')),
          ('btc_7d_compound', 'btcvol', 'float', ('mkt', 'btc_7d')),
          ('liqL_5m', 'liq5', 'float', ('liq5', 'liqL_5m')), ('liqS_5m', 'liq5', 'float', ('liq5', 'liqS_5m')),
          ('n_coins_liq_now', 'liq5', 'whole', ('liq5', 'n_coins')), ('n_liq_min_all', 'liq5', 'whole', ('liq5', 'n_liq_min')),
          ('spread_5m', 'book5', 'float', ('liq5', 'spread_5m')), ('spread_ratio_24h', 'book5', 'float', ('liq5', 'spread_ratio_24h')),
          ('n_spread_min', 'book5', 'whole', ('liq5', 'n_spread_min')), ('n_spread_hist', 'book5', 'whole', ('liq5', 'n_spread_hist')),
          ('depth_5m', 'book5', 'float', ('liq5', 'depth_5m')), ('depth_ratio_24h', 'book5', 'float', ('liq5', 'depth_ratio_24h')),
          ('n_depth_min', 'book5', 'whole', ('liq5', 'n_depth_min')), ('n_depth_hist', 'book5', 'whole', ('liq5', 'n_depth_hist')),
          ('mkt_oi_usd', 'oi', 'float', ('oi', 'mkt_oi_usd')), ('n_coins_oi', 'oi', 'whole', ('oi', 'n_coins_oi')),
          ('oi_age_s', 'oi', 'float', ('oi', 'oi_age_s')), ('mkt_oi_usd_w0', 'oi', 'float', ('oi', 'mkt_oi_usd_w0')),
          ('liqL_usdt_5m', 'oi', 'float', ('oi', 'liqL_usdt_5m')), ('liqS_usdt_5m', 'oi', 'float', ('oi', 'liqS_usdt_5m')),
          ('liqL_oi_bp_5m', 'oi', 'float', ('oi', 'liqL_oi_bp_5m')), ('liqS_oi_bp_5m', 'oi', 'float', ('oi', 'liqS_oi_bp_5m')),
          ('mkt_oi_chg_1h', 'oi', 'float', ('oi', 'mkt_oi_chg_1h')), ('mkt_oi_chg_24h', 'oi', 'float', ('oi', 'mkt_oi_chg_24h')),
          ('mkt_oi_qchg_1h', 'oi', 'float', ('oi', 'mkt_oi_qchg_1h')), ('mkt_oi_qchg_24h', 'oi', 'float', ('oi', 'mkt_oi_qchg_24h')),
          ('n_coins_liq', 'oi', 'whole', ('oi', 'n_coins_liq')), ('n_liq_min_usdt', 'oi', 'whole', ('oi', 'n_liq_min')),
          ('n_chg_1h', 'oi', 'whole', None), ('n_chg_24h', 'oi', 'whole', None),
          ('b15_chg_15m', 'b15', 'float', ('derived', 'mkt basket_15m(m) - basket_15m(m-15)')), ('b15_prior15', 'b15', 'float', ('derived', 'mkt basket_15m(m-15)')),
          ('n_b15_prior15', 'b15', 'whole', ('derived', 'mkt n_basket_15m(m-15)')), ('roster_n_prior15', 'b15', 'whole', ('derived', 'mkt roster_n(m-15)')),
          ('n_btc_moves_all', 'btcroll', 'whole', None), ('btc_vol_num_all', 'btcroll', 'float', None), ('btc_vol_den_all', 'btcroll', 'float', None),
          ('days_btc_vol_den_all', 'btcroll', 'whole', None), ('btc_vol_regime_all', 'btcroll', 'float', None),
          ('btc_vol_den_all_day', 'btcroll', 'float', None), ('btc_vol_regime_all_day', 'btcroll', 'float', None),
          ('n_stale_liq_cells_5m', 'liq5', 'whole', None),
          ('hole_min_5m', 'holes', 'whole', None), ('hole_min_1h', 'holes', 'whole', None), ('hole_min_24h', 'holes', 'whole', None), ('hole_min_7d', 'holes', 'whole', None)]

import ctxp_market_v1 as _MR
# STRATEGY's V1 readings, in two groups of their own: the metric register numbers a producer S01 to S99, and the 68 names above stay as landed
_NOW = [(a, b, c, ('v1', d)) for a, b, c, d in _MR.registry_rows() if not a.startswith(('mr_forced', 'mr_prior', 'mr_btc'))]
_PAST = [(a, b, c, ('v1', d)) for a, b, c, d in _MR.registry_rows() if a.startswith(('mr_forced', 'mr_prior', 'mr_btc'))]
import ctxp_windows_v1 as _WN
import ctxp_curves_v1 as _CV
import ctxp_metrics13_v1 as _M13
import ctxp_xcurves_v1 as _XC
import ctxp_coin_v1 as _CN
PARTS = (PART, 'X1.CTXM', 'X1.CTXR', 'X1.CTXA', 'X1.CTXB', 'X1.CTXC', 'X1.CTXD', 'X1.CTXE', 'X1.CTXF', 'X1.CTXG', 'X1.CTXH', 'X1.CTXI', 'X1.CTXJ', 'X1.CTXK', 'X1.CTXL')
PRODUCERS = {PART: PRODUCER, 'X1.CTXM': 'CTXM', 'X1.CTXR': 'CTXR', 'X1.CTXA': 'CTXA', 'X1.CTXB': 'CTXB', 'X1.CTXC': 'CTXC', 'X1.CTXD': 'CTXD', 'X1.CTXE': 'CTXE', 'X1.CTXF': 'CTXF', 'X1.CTXG': 'CTXG', 'X1.CTXH': 'CTXH', 'X1.CTXI': 'CTXI', 'X1.CTXJ': 'CTXJ', 'X1.CTXK': 'CTXK', 'X1.CTXL': 'CTXL'}
_WIN = {pt: [(a, 'windows', c, ('w11', d)) for a, g, c, d in _WN.registry_rows() if g == pt] for pt in ('X1.CTXA', 'X1.CTXB', 'X1.CTXC', 'X1.CTXD')}
_WIN.update({pt: [(a, 'curves', c, ('v12', d)) for a, g, c, d in _CV.registry_rows() if g == pt] for pt in ('X1.CTXE', 'X1.CTXF')})
_WIN.update({pt: [(a, 'metrics13', c, d) for a, g, c, d in _M13.registry_rows() if g == pt] for pt in ('X1.CTXG', 'X1.CTXH')})
_WIN['X1.CTXL'] = [('oi_close_age_s', 'oiage', 'float', None)]
_WIN['X1.CTCZ'] = [('coin_oi_close_age_s', 'coinage', 'float', None)]
_WIN.update({pt: [(a, 'xcurves', c, d) for a, g, c, d in _XC.registry_rows() if g == pt] for pt in ('X1.CTXI', 'X1.CTXJ', 'X1.CTXK')})
_CG = sorted({g for _, g, _, _ in _CN.registry_rows()})
PARTS = PARTS + tuple(_CG) + ('X1.CTCZ',)
PRODUCERS.update({g: g.split('.')[1] for g in _CG}); PRODUCERS['X1.CTCZ'] = 'CTCZ'
_WIN.update({pt: [(a, 'coin', c, d) for a, g, c, d in _CN.registry_rows() if g == pt] for pt in _CG})
NAMES = [{'code': '%s.S%02d' % (pt, i + 1), 'name': 'S%02d' % (i + 1), 'label': r[0], 'family': r[1], 'kind': r[2], 'reference': r[3], 'part': pt, 'producer': PRODUCERS[pt]} for pt, rows in [(PART, _ROWS), ('X1.CTXM', _NOW), ('X1.CTXR', _PAST)] + sorted(_WIN.items()) for i, r in enumerate(rows)]
BY_LABEL = {n['label']: n for n in NAMES}
BY_CODE = {n['code']: n for n in NAMES}


def select(wanted):
    """the NAMES rows of the given codes or labels (none given: all); an unknown one is a ValueError by name, never skipped"""
    if not wanted:
        return list(NAMES)
    out = []
    for w in wanted:
        n = BY_CODE.get(w) or BY_LABEL.get(w)
        if n is None:
            raise ValueError('UNKNOWN_METRIC %s' % w)
        if n not in out:
            out.append(n)
    return out


def catalog():
    """what the one writer checks the rows against: a candidate supplement, never METRICS_V1 (that lands only inside a labcore release cycle)"""
    return {n['code']: {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'} if n['family'] in ('coin', 'coinage') else {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'market'} for n in NAMES}
