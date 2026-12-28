"""L2 DRIVER (BED, 15 Oct 2026; c2 on KILL's 06:15:00Z P1 to P3 and 06:26:10Z finding): feeds a trigger from 3 s closes the way the LIVE
engine does, and the way backtest/fires.py _run_layer2 (dada02f71e5b0193) does:
  a SWEEP every 3.2 s of clock time t (continuous: t = t0 + k x 3.2, no float drift over days; reboot_daily: per day t = D0, then
  t += 3.2, the same repeated adds as _run_layer2, so its sweep times are its own); at each sweep a
  coin's price is its LAST close with t_last <= t (a close is stamped at its last trade's time, the t3 convention); the coin is fed only if
  a new close arrived since the last sweep AND t - (its last feed) >= cadence_s; the trigger receives (t, px) with t = the sweep time.
CONTINUOUS by default (KILL 06:26:10Z: the live engine does not reboot daily; its base stream was at feed 25,716 on 21 Jul 08:14): one
trigger and one sweep for all the days given. reboot_daily=True is _run_layer2: per UTC day a new trigger and a sweep from D0 to D1,
warm-seeded with the day before's last 80 cadence-spaced closes (only if at least 40; fires during the seed dropped).
Returns signals: (t, side 'LONG' or 'SHORT', mode, S = the run's total at the fire (log), sigma_gate, h_gate, px fed)."""
import bisect, math
from . import trigger as T
SWEEP_S = 3.2

def spaced(ts, px, cadence_s):
    out = []; last = -1e18
    for t, p in zip(ts, px):
        if t - last >= cadence_s:
            out.append((t, p)); last = t
    return out

def _sweep(tr, ts, px, c, t0, t1, sig, emit_from, exact_k=False):
    """exact_k: sweep times t0 + k x 3.2 (continuous runs over many days, no float drift: KILL 06:32:43Z (2)); else repeated adds
    from t0 (one day, = _run_layer2's sweep times)."""
    i = 0; lastfed = -1e18; t = t0; k = 0
    while t < t1:
        n = bisect.bisect_right(ts, t, lo=i)
        if n != i:
            i = n
            if t - lastfed >= c:
                lastfed = t
                for side, mode, S in T.as_list(tr.update(t, px[n - 1]), tr):
                    if emit_from is None or t >= emit_from:
                        sg = getattr(tr, 'sig_gate', None)
                        sig.append((t, side, mode, S, sg, None if sg is None else tr.m * sg * math.sqrt(tr.H), px[n - 1]))
        k += 1
        t = t0 + k * SWEEP_S if exact_k else t + SWEEP_S

def run(ts, px, variant, st=None, t0=None, t1=None, reboot_daily=False, emit_from=None):
    """ts: close times (s, = t_last_ms / 1000) sorted; px aligned; t0 default = the UTC midnight at or before ts[0]; t1 default = the UTC
    midnight after ts[-1]; signals before emit_from dropped (a warm-up span)."""
    st = st or T.PROD; c = st['cadence_s']; sig = []
    t0 = (math.floor(ts[0] / 86400.0) * 86400.0) if t0 is None else t0
    t1 = (math.floor(ts[-1] / 86400.0) * 86400.0 + 86400.0) if t1 is None else t1
    if not reboot_daily:
        _sweep(T.make(variant, st), ts, px, c, t0, t1, sig, emit_from, exact_k=True)
        return sig
    d = t0
    while d < t1:
        tr = T.make(variant, st)
        lo = bisect.bisect_left(ts, d - 86400.0); j = bisect.bisect_right(ts, d)
        seeds = spaced(ts[lo:j], px[lo:j], c)
        if len(seeds) >= 40:
            for ts_, p_ in seeds[-80:]:
                tr.update(ts_, p_)
        a = bisect.bisect_left(ts, d); b = bisect.bisect_right(ts, d + 86400.0)
        _sweep(tr, ts[a:b], px[a:b], c, d, min(d + 86400.0, t1), sig, emit_from)
        d += 86400.0
    return sig
