"""L6 FLOW (BED, 15 Oct 2026, code c6; KILL 06:40:48Z M2, BED 06:48:00Z): the taker imbalance known at a moment t, from the PX3S columns.
imb(t) = (B - A) / (B + A), B = buy_usd (the buyer took the price), A = sell_usd, summed over the 3 s bins whose END t_end is in
(t - win_s, t] (a bin ending after t is not complete at t: left out). No dollars in the window: NaN (no reading).
M2's CALL at a moment with direction d: GOES_ON when sign(imb) = d, COMES_BACK when sign(imb) = -d, none when imb is 0 or NaN."""
import numpy as np

class Flow:
    def __init__(self, t_end, buy_usd, sell_usd):
        self.te = np.asarray(t_end, float)
        self.cb = np.concatenate([[0.0], np.cumsum(np.asarray(buy_usd, float))])
        self.cs = np.concatenate([[0.0], np.cumsum(np.asarray(sell_usd, float))])

    def imb(self, t, win_s=300):
        """t: a number or an array of moments -> imbalance(s), NaN where the window holds no dollars."""
        t = np.asarray(t, float)
        i1 = np.searchsorted(self.te, t, side='right'); i0 = np.searchsorted(self.te, t - win_s, side='right')
        b = self.cb[i1] - self.cb[i0]; a = self.cs[i1] - self.cs[i0]; tot = b + a
        with np.errstate(invalid='ignore', divide='ignore'):
            return np.where(tot > 0, (b - a) / np.where(tot > 0, tot, 1.0), np.nan)

def call(imb, d):
    """M2's call from one reading: 'GOES_ON', 'COMES_BACK' or '' (no call)."""
    if not imb == imb or imb == 0:
        return ''
    return 'GOES_ON' if (imb > 0) == (d > 0) else 'COMES_BACK'
