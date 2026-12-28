"""ll_fdaoiv_v1.py (LIVE4 V72, 2 Nov 2026; card FREEZE_FLUSH14_V1, def PG_FDAOIV_DEF_V1): the alarm FDAOIV one minute at a time, on minute arrays, by the engine's rules (alarm_design_v3 Ctx on the 5 s clock): as-of 5 s rows, sum of the last 180 rows, own lines by onset_band_v6.edges on the 14 built days before D, constant over D; onset: the minute before is known and not all true; refractory 3,600 s from the coin's last fire. All arrays (coins, 1440).
  ll15(prev, today): the 180 rows at each minute end; lines(hist, q); Fires"""
import numpy as np

M = 1440


def ll15(a):
    """a: (coins, 1440 x days) minute column on the as-of 5 s clock; the 180 rows ending at each minute end: value at T once, 14 minutes before it 12 rows each, the minute T - 900 s 11 rows"""
    n, m = a.shape; out = np.full(a.shape, np.nan); w = np.lib.stride_tricks.sliding_window_view(a, 16, axis=1)
    out[:, 15:] = w[:, :, 15] + 12.0 * w[:, :, 1:15].sum(axis=2) + 11.0 * w[:, :, 0]
    return out


def ar15(p):
    """(|r15|, sign r15) of the minute price p"""
    r = np.full(p.shape, np.nan); r[:, 15:] = (p[:, 15:] - p[:, :-15]) / np.where(p[:, :-15] != 0, p[:, :-15], np.nan)
    return np.abs(r), np.sign(r)


class Fires:
    def __init__(self, coins):
        self.coins = list(coins); self.last = {}; self.prev = np.zeros(len(coins), bool); self.prevk = np.zeros(len(coins), bool)

    def step(self, t, ar, sg, ar_p, ll, ll_p, oi, v5, v5_p):
        """arrays (coins,) at second t -> the coins firing"""
        c = [ar - ar_p, sg, ll - ll_p, oi, v5 - v5_p]; ok = [np.isfinite(x) for x in c]; val = [c[0] > 0, c[1] < 0, c[2] > 0, c[3] < 0, c[4] > 0]
        allm = np.logical_and.reduce([o & v for o, v in zip(ok, val)]); known = np.logical_and.reduce(ok) | np.logical_or.reduce([o & ~v for o, v in zip(ok, val)]); out = []
        for i in np.flatnonzero(allm & self.prevk & ~self.prev):
            c_ = self.coins[i]
            if t - self.last.get(c_, -1e18) >= 3600:
                self.last[c_] = t; out.append(c_)
        self.prev, self.prevk = allm, known
        return out
