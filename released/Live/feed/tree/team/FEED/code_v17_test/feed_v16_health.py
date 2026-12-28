"""feed_v16_health (team/FEED, FEED V1_7 TEST build, 26 Oct 2026; FEED_SCOPE_ARCH_V1_6 s5.4 and 5.5, B04, B06, C04): the stream table,
the clock status, the per-row levels and the ONE status reducer (worst wins, dwell before entering, 60 s clear before leaving).
Pure functions plus a small tracker object; the HEALTH process feeds them every 5 s. Stdlib only."""

GREEN, AMBER, RED = 0, 1, 2
NAMES = ('GREEN', 'AMBER', 'RED')
RECOVERY_S = 60

# V1.7 B06: forceOrder's liveness proof is its CONNECTION's frames (data or ping), never liquidation rows; window 120 s = the signed
# recorder's replacement timer for the FORCE connections (feed_v2_main: max(silent_s, silent_s_sparse) = 120 s). AMBER after 120 s
# without a frame, RED after 360 s. No liquidation for hours with timely frames is GREEN.
FORCE_FRAME_WINDOW_S = 120

# stream -> (kind, liveness window s or poll period s, proof): the only source of cadence and liveness rules (s5.4 table)
STREAMS = {
    'aggTrade': ('event', 10, 'frames'), 'trade': ('event', 10, 'frames'), 'forceOrder': ('event', FORCE_FRAME_WINDOW_S, 'frames'),
    'bookTicker': ('event', 10, 'rows'), 'depth': ('event', 10, 'rows'), 'markPrice': ('periodic', 3, 'rows'),
    'ticker': ('periodic', 5, 'rows'), 'kline1m': ('periodic', 10, 'rows'), 'openInterest': ('poll', 30, 'answer'),
    'topLongShort': ('poll', 300, 'answer'), 'topLongShortAccount': ('poll', 300, 'answer'),
    'globalLongShortAccount': ('poll', 300, 'answer'), 'takerLongShort': ('poll', 300, 'answer'),
    'dvol': ('periodic', 10, 'rows'), 'hl_trade': ('event', 60, 'frames'), 'hl_ctx': ('periodic', 60, 'rows'),
    'hl_book': ('periodic', 60, 'rows'),
}
LAG_JUDGED = {s for s, (k, _, _) in STREAMS.items() if k != 'poll' and s not in ('kline1m', 'hl_ctx')}


def clock_level(offset_ms, measured_age_s):
    """CLOCK row (E29): strict limits on the absolute offset; 50.000 GREEN, 50.001 AMBER, 250.000 AMBER, 250.001 RED."""
    if measured_age_s is None or measured_age_s > 30 * 60:
        return RED
    lvl = GREEN
    if measured_age_s > 5 * 60:
        lvl = AMBER
    if offset_ms is None:
        return max(lvl, AMBER)
    a = abs(offset_ms)
    if a > 250:
        return RED
    if a > 50:
        return max(lvl, AMBER)
    return lvl


def liveness_level(stream, seconds_since_proof):
    """STREAM DEAD row: event/periodic: AMBER after 1 window, RED after 3; poll: AMBER after 2 periods, RED after 4.
    Quiet event streams are judged on connection frames only (the caller passes the age of the last frame or ping)."""
    kind, w, _ = STREAMS[stream]
    if kind == 'poll':
        return RED if seconds_since_proof > 4 * w else AMBER if seconds_since_proof > 2 * w else GREEN
    return RED if seconds_since_proof > 3 * w else AMBER if seconds_since_proof > w else GREEN


def lag_level(stream, recv_p99_s):
    """LAG row, on event time; kline (bar age), hl_ctx (no event time) and poll streams are not judged here."""
    if stream not in LAG_JUDGED or recv_p99_s is None:
        return GREEN
    return RED if recv_p99_s > 5 else AMBER if recv_p99_s > 2 else GREEN


def write_lag_level(declare_p99_ms):
    """WRITE LAG row: declare lag (first_declared - recv), R5a 250 ms; a queue backlog shows here, never as LAG."""
    return RED if declare_p99_ms > 1000 else AMBER if declare_p99_ms > 250 else GREEN


class Tracker(object):
    """one alert row on one stream: the raw level must hold for dwell_s to enter; the effective level drops only after the raw level has
    been below it for RECOVERY_S. Start and end lines are emitted by the caller on changes of .level."""

    def __init__(self, dwell_s):
        self.dwell = dwell_s; self.level = GREEN; self._since = {}; self._below_since = None

    def update(self, now_s, raw):
        for l in (AMBER, RED):
            if raw >= l:
                self._since.setdefault(l, now_s)
            else:
                self._since.pop(l, None)
        target = GREEN
        for l in (AMBER, RED):
            if l in self._since and now_s - self._since[l] >= self.dwell:
                target = l
        if target > self.level:
            self.level = target; self._below_since = None
        elif raw < self.level:
            if self._below_since is None:
                self._below_since = now_s
            if now_s - self._below_since >= RECOVERY_S:
                self.level = target; self._below_since = None if target == raw else now_s
        else:
            self._below_since = None
        return self.level


def reduce(levels):
    """the one reducer: worst wins; no rows -> GREEN."""
    return max(levels) if levels else GREEN
