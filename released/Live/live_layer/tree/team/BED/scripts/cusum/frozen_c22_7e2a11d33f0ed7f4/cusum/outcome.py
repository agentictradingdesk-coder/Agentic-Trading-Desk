"""L3 OUTCOME (BED, 15 Oct 2026; NEW_ALARMS_DEFS_V1 4 O1, the owner's 'okay' 07:39 Berlin; KILL R6):
for a moment t0 (a bin end of the 3 s series), a direction d (+1 up, -1 down) and a size S (log, > 0):
x(u) = d x (log px(u) - log px(t0)) for every bin end u in (t0, t0 + horizon]; GOES_ON if x first reaches +S, COMES_BACK if it first reaches
-S, NEITHER if neither, CUT if t0 + horizon passes the series' last bin end or a listed gap (a, b) overlaps (t0, t0 + horizon].
Only bins after t0 are read; a bin that reaches both is impossible (one price per bin).
c6 TIE RULE (KILL 06:46:02Z, both codes): a touch is decided on q = round(x / S, 9): GOES_ON when q >= 1, COMES_BACK when q <= -1 (on coarse
ticks the path can sit exactly on +-S and float noise decided; now it counts as a touch).
c6 ONE GAP CLOCK: label_at and label_at_np read the closes' t_last, so their gaps come from reader.gaps_last (t_last more than 40 s apart)."""
import bisect, math

def label(t_end, logpx, t0, d, S, horizon_s=3600, gaps=()):
    """-> (outcome, t_touch or None). t_end sorted ints, logpx aligned; t0 must be one of t_end."""
    if not S > 0 or d not in (1, -1):
        raise ValueError('S must be > 0 and d +1 or -1')
    i0 = bisect.bisect_left(t_end, t0)
    if i0 >= len(t_end) or t_end[i0] != t0:
        raise ValueError(f'{t0} is not a bin end of the series')
    t1 = t0 + horizon_s
    if t1 > t_end[-1]:
        return 'CUT', None
    for a, b in gaps:
        if b > t0 and a < t1:
            return 'CUT', None
    p0 = logpx[i0]
    for j in range(i0 + 1, len(t_end)):
        if t_end[j] > t1:
            break
        q = round(d * (logpx[j] - p0) / S, 9)
        if q >= 1:
            return 'GOES_ON', t_end[j]
        if q <= -1:
            return 'COMES_BACK', t_end[j]
    return 'NEITHER', None

def logs(px):
    return [math.log(p) for p in px]

def label_at(ts, logpx, t, d, S, horizon_s=3600, gaps=()):
    """c2 (KILL P3): for a signal at clock time t (a sweep time, not a bin end): entry = the LAST close with t_last <= t (what the engine
    saw); the path = the closes with t < t_last <= t + horizon. ts = close times (t_last, s) sorted. Same outcomes and CUT rules as label."""
    if not S > 0 or d not in (1, -1):
        raise ValueError('S must be > 0 and d +1 or -1')
    i0 = bisect.bisect_right(ts, t) - 1
    if i0 < 0:
        raise ValueError(f'no close at or before {t}')
    t1 = t + horizon_s
    if t1 > ts[-1]:
        return 'CUT', None
    for a, b in gaps:
        if b > t and a < t1:
            return 'CUT', None
    p0 = logpx[i0]
    for j in range(i0 + 1, len(ts)):
        if ts[j] > t1:
            break
        q = round(d * (logpx[j] - p0) / S, 9)
        if q >= 1:
            return 'GOES_ON', ts[j]
        if q <= -1:
            return 'COMES_BACK', ts[j]
    return 'NEITHER', None

def label_at_np(ts, lp, gaps_a, gaps_b, t, d, S, horizon_s=3600):
    """= label_at, with numpy arrays (ts, lp sorted; gaps as two arrays of starts and ends); the unit test checks it equals label_at."""
    import numpy as np
    i0 = int(np.searchsorted(ts, t, side='right')) - 1
    if i0 < 0:
        raise ValueError(f'no close at or before {t}')
    t1 = t + horizon_s
    if t1 > ts[-1]:
        return 'CUT', None
    if len(gaps_a) and np.any((gaps_b > t) & (gaps_a < t1)):
        return 'CUT', None
    j1 = int(np.searchsorted(ts, t1, side='right'))
    q = np.round(d * (lp[i0 + 1:j1] - lp[i0]) / S, 9)
    a = np.flatnonzero(q >= 1); b = np.flatnonzero(q <= -1)
    if len(a) == 0 and len(b) == 0:
        return 'NEITHER', None
    if len(b) == 0 or (len(a) and a[0] < b[0]):
        return 'GOES_ON', float(ts[i0 + 1 + a[0]])
    return 'COMES_BACK', float(ts[i0 + 1 + b[0]])
