"""pt_l3_units_v2.py (Live/paper_trading V2_0, L3, REPLAY for STRATEGY, 22 Nov 2026): THE FILL, LEVELS, FIRST TOUCH AND NET IN UNITS
(SCOPE 5, one definition each; pure: no file, no clock). Bins: te (bin end, us, rising), px (last price), hi, lo.
  fill_at(FV, coin, te, tl, px, hi, lo, t_d, side, delay_us) -> (status, i): THE LAB'S ONE FILL (STRATEGY 22 Nov 2026): fill_v2.fill of the
      released e_fill (FV, imported by pinned path and sha256 by the caller, never copied), called as the entry ruler calls it:
      fill(price view, t_d + DELAY_S, side, 'taker') with fill_v2's own delay (3 s), wait (60 s), stale (60 s) and gap (40 s) rules;
      the fill bin i is the first close whose LAST TRADE time is strictly after t_d + DELAY_S + 3 s. status: FILLED, NO_DATA, STALE,
      NO_FILL, GAP (fill_v2's words). The withdrawn rule (STRATEGY's hand rule 'the first bin ending after decision + 9 s') is gone.
  walk(...) is THE FIRST TOUCH, one function other tools import (agent CURVE).
  levels(fill_px, side, unit_pct, target_u, stop_u) -> (stop, target): 1 unit = fill_px x unit_pct / 100; stop 1 unit against, target k with
  walk(...) -> (reason, i, exit_px): bins after the fill bin, in te order, up to the fill te + window: a gap longer than hole_us = PATH_HOLE;
      long: stop when lo <= stop, target when hi >= target (short mirrored); both in one bin = STOP (a tie goes against us); exit at the level.
      Not touched: TIME at the last bin with te <= fill te + window, at its px; no bins to the window end: SUPPORT_UNAVAILABLE when the
      support ended before it (a day outside the window or not built), else PATH_END.
  net_units(side, fill_px, exit_px, unit_pct, cost_pct) = side x (exit / fill - 1) x 100 / unit_pct - cost_pct / unit_pct"""


def fill_at(FV, coin, te, tl, px, hi, lo, t_d, side, delay_us):
    import numpy as np
    pv = FV.PriceView(coin, np.asarray(te, np.int64), np.asarray(tl, np.int64), px, hi, lo)
    f = FV.fill(pv, int(t_d) + int(delay_us), side, 'taker')
    return f.status, (f.i if f.status == 'FILLED' else None)


def levels(fill_px, side, unit_pct, target_u, stop_u):
    u = fill_px * unit_pct / 100.0
    return fill_px - side * stop_u * u, fill_px + side * target_u * u


def walk(te, px, hi, lo, i_fill, side, unit_pct, target_u, stop_u, window_us, hole_us, support_end_us):
    fte, fpx = te[i_fill], px[i_fill]
    stop, tgt = levels(fpx, side, unit_pct, target_u, stop_u)
    end, prev, last = fte + window_us, fte, i_fill
    for i in range(i_fill + 1, len(te)):
        if te[i] > end:
            break
        if te[i] - prev > hole_us:
            return 'PATH_HOLE', i, None
        prev, last = te[i], i
        hit_stop = lo[i] <= stop if side > 0 else hi[i] >= stop
        hit_tgt = hi[i] >= tgt if side > 0 else lo[i] <= tgt
        if hit_stop:
            return 'STOP', i, stop
        if hit_tgt:
            return 'TARGET', i, tgt
    if len(te) == 0 or te[-1] < end:
        return ('SUPPORT_UNAVAILABLE' if support_end_us < end else 'PATH_END'), None, None
    return 'TIME', last, px[last]


def net_units(side, fill_px, exit_px, unit_pct, cost_pct):
    return side * (exit_px / fill_px - 1.0) * 100.0 / unit_pct - cost_pct / unit_pct
