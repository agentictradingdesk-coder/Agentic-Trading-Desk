"""OUTCOME2 (EDGE1's proposed module for BED to adopt, 16 Oct 2026; catalogue K11 'own exit'; CARD_DEFS_GATE_E_EDGE1_V1 K11).
label_at2_np: BED's label_at_np (c-package outcome.py) with TWO sizes: the bet's side reaches +up (in log) first -> 'TARGET', the other
side reaches -down first -> 'STOP', neither within the horizon -> 'TIME'; CUT exactly as label_at_np (t + H past the last close, or a
gap over 40 s inside (t, t + H]). The same tie rule: q = round(d x (lp - lp0) / size, 9) against 1. label_at2_np(..., S, S, H) gives
label_at_np(..., S, H)'s answer with GOES_ON = TARGET, COMES_BACK = STOP, NEITHER = TIME, bit for bit (the test).
EDITION 2 (BED adopts into c22, 16 Oct 2026): label_at2_np raises ValueError on a size of 0 or less (TREE's note), nothing else.
exit_move_np: the move at the exit in log x d: +up's close at TARGET, the STOP close, or the last close at or before t + H at TIME."""
import numpy as np

NAMES = {'GOES_ON': 'TARGET', 'COMES_BACK': 'STOP', 'NEITHER': 'TIME', 'CUT': 'CUT'}


def label_at2_np(ts, lp, gaps_a, gaps_b, t, d, up, down, horizon_s=3600):
    if not (up > 0 and down > 0):                                                 # ed. 2 (TREE 00:04:00Z note; BED 00:28:56Z)
        raise ValueError(f'a size is 0 or less (up {up}, down {down})')
    i0 = int(np.searchsorted(ts, t, side='right')) - 1
    if i0 < 0:
        raise ValueError(f'no close at or before {t}')
    t1 = t + horizon_s
    if t1 > ts[-1]:
        return 'CUT', None
    if len(gaps_a) and np.any((gaps_b > t) & (gaps_a < t1)):
        return 'CUT', None
    j1 = int(np.searchsorted(ts, t1, side='right'))
    x = d * (lp[i0 + 1:j1] - lp[i0])
    a = np.flatnonzero(np.round(x / up, 9) >= 1)
    b = np.flatnonzero(np.round(x / down, 9) <= -1)
    if len(a) == 0 and len(b) == 0:
        return 'TIME', float(ts[j1 - 1]) if j1 - 1 > i0 else None
    if len(b) == 0 or (len(a) and a[0] < b[0]):
        return 'TARGET', float(ts[i0 + 1 + a[0]])
    return 'STOP', float(ts[i0 + 1 + b[0]])


def exit_move_np(ts, lp, gaps_a, gaps_b, t, d, up, down, horizon_s=3600):
    """(label, d x (lp(exit) - lp0)) in log; None when CUT; 0.0 at TIME with no close after t"""
    lab, te = label_at2_np(ts, lp, gaps_a, gaps_b, t, d, up, down, horizon_s)
    if lab == 'CUT':
        return lab, None
    i0 = int(np.searchsorted(ts, t, side='right')) - 1
    if te is None:
        return lab, 0.0
    j = int(np.searchsorted(ts, te, side='right')) - 1
    return lab, float(d * (lp[j] - lp[i0]))
