# why: team/RESEARCH/plans/V15_METRIC_CURVES_RESULT_20261101.md; team/RESEARCH/CTXPROD/HANDOVER_V15_FROM_STRATEGY_20261101.md
"""ctxp_xcurves_v1.py (CTXPROD, 2 Nov 2026): STRATEGY's V1.5: the signed change and rolling cut of each V1.3 metric. Numbers and rolling cuts only; the frozen lines stay in the classifier. Formulas: market_metric_curve_v1 430067c18499ccfb, market_rolling_v1 06ee475573632feb, by the arithmetic of ctxp_curves_v1.
Lag: the window, at least 15 min, at most 1 d; an instant uses 1 d. f_sideb is f_side's one measured series, stored once: its row belongs to the classifier."""
import numpy as np
import ctxp_metrics13_v1 as X

M = 1440
# (metric, part, window)
CURVES = (('m_taker', 'size', 60), ('m_taker', 'count', 60), ('b_rel', 'size', 60), ('br_ma', 'count', 10080), ('br_low', 'count', 10080), ('v_down', 'size', 60), ('v_corr', 'size', 60), ('f_conc_l', 'size', 60), ('f_conc_s', 'size', 60), ('f_side', 'size', 60), ('p_usd', 'count', 1440), ('p_add_up', 'count', 1440), ('p_add_down', 'count', 1440), ('fu_disp', 'size', 0), ('b_same', 'count', 240), ('v_down', 'count', 240), ('d_usd', 'size', 60), ('d_imb', 'size', 60), ('d_imb', 'count', 60), ('p_usd', 'size', 60), ('fu_prem', 'size', 60))
ROLLS = (('b_rel', 60), ('v_corr', 60), ('f_conc_l', 60), ('f_conc_s', 60), ('f_side', 60), ('fu_disp', 0), ('m_disp', 240), ('m_disp', 1440), ('m_taker', 1440), ('b_rel', 240), ('b_rel', 1440), ('v_down', 240), ('v_down', 1440), ('v_corr', 240), ('v_corr', 1440), ('s_tail', 1440), ('d_usd', 60), ('d_usd', 1440), ('f_conc_s', 240), ('f_side', 240), ('p_usd', 240), ('fu_prem', 60))
ROLL_FIELDS = (('value', 'float'), ('n_ref', 'whole'), ('first_u', 'whole'), ('last_u', 'whole'), ('p10', 'float'), ('p90', 'float'), ('position', 'float'), ('reason', 'word'))
GROUP_J = ROLLS[:12]


def lag_min(w):
    return 1440 if w == 0 else max(15, min(w, 1440))


def dec(m):
    return 10 if m.startswith('fu_disp') else 6


def tag(m, p, w):
    return '%s_%s_%s' % (m, p, X.TAG[w])


def registry_rows():
    rows = []
    for m, p, w in CURVES:
        t = tag(m, p, w); n = (('n_prev', 'whole'),)
        rows += [('xc_%s_d' % t, 'X1.CTXI', 'float', ('x15', 'c', t, 'd')), ('xc_%s_prev' % t, 'X1.CTXI', 'float', ('x15', 'c', t, 'm_prev')), ('xc_%s_n_prev' % t, 'X1.CTXI', 'whole', ('x15', 'c', t, 'n_prev'))]
    for m, w in ROLLS:
        t = '%s_%s' % (m, X.TAG[w]); g = 'X1.CTXJ' if (m, w) in GROUP_J else 'X1.CTXK'
        rows += [('xr_%s_%s' % (t, f), g, k, ('x15', 'r', t, f)) for f, k in ROLL_FIELDS]
    return rows


def figure(m, p, w, get):
    """(values, n) of the part: size the figure with its n; count 100 x num / den, with den as its n"""
    if p == 'count':
        a, b = get(X.label(m, w, 'num')), get(X.label(m, w, 'den'))
        with np.errstate(invalid='ignore', divide='ignore'):
            return np.where(b > 0, 100.0 * a / np.where(b > 0, b, 1.0), np.nan), b
    return get(X.label(m, w, 'value')), get(X.label(m, w, 'n'))
