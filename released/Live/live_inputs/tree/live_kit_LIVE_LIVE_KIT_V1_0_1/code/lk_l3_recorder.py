"""lk_l3_recorder.py (Live/live_kit V1.0 R1, LIVE4 lane KIT, 6 Nov 2026; ARCHITECTURE.md 6.1, layer L3: pure functions, no disk, no clock):
the recorder routing a live start uses to hold yesterday and today whole from the recorder's sealed hours. ONE quantity in fdaoi
(ll_dayroll_v1 3b54278bfbadc089) and live_inputs (ll_dayroll_v2 57155f0f2e035ca5: "unchanged copies"), so ONE definition here (REVIEW_R1
A10; tests/test_lk_equal_v1.py E14 proves equal answers to both copies). Imports numpy only.
  targets(dd, D, h, stream) -> the set of places a sealed batch of day dd, hour h goes at a start of day D:
      'full' the day store (liquidations, derivative ticker; its trades feed today's spans), 'liq' the liquidation-only store,
      'spans' yesterday's trade minute counts and live spans, 'bins' the 3 s price bins (only the last 2 h of yesterday)
  trade_times(cols, bysym) -> {coin: (t_us, a_us)} by the converter's rule (converter_v2_1.rows_trades: a row with price 0 AND amount 0 is
      not a trade; t = T ms * 1000, a = recv_wall_ns // 1000), as numpy arrays"""
import numpy as np


def targets(dd, D, h, stream):
    if dd == D:
        return {'forceOrder': {'full', 'liq'}, 'trade': {'full', 'bins'}, 'openInterest': {'full'}, 'markPrice': {'full'}}.get(stream, set())
    t = {'forceOrder': {'full', 'liq'}, 'trade': {'spans'}, 'openInterest': {'full'}, 'markPrice': {'full'}}.get(stream, set())
    if stream == 'trade' and h >= 22:
        t = t | {'bins'}
    return t


def trade_times(cols, bysym):
    sym = np.asarray(cols['symbol'], dtype=object)
    pm = np.asarray(cols['p_m'], dtype=np.int64); qm = np.asarray(cols['q_m'], dtype=np.int64)
    T = np.asarray(cols['T'], dtype=np.int64); R = np.asarray(cols['recv_wall_ns'], dtype=np.int64)
    ok = ~((pm == 0) & (qm == 0))
    out = {}
    for s in np.unique(sym[ok]):
        c = bysym.get(s)
        if c is None:
            continue
        k = ok & (sym == s)
        out[c] = (T[k] * 1000, R[k] // 1000)
    return out
