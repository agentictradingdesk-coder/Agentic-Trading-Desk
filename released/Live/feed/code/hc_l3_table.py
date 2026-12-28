"""hc_l3_table.py (Live/feed V1.4, LIVE4 31 Oct 2026; layer L3, the health service): THE health table and its level rules, the one
table health judges with. It is feed_v17_1_health.py moved verbatim: the released feed_v16_health (the stream table, the clock status,
the per-row levels and the ONE status reducer: worst wins, dwell before entering, 60 s clear before leaving) with ONE change, kline1m
liveness on connection frames (the recorder writes a kline row only when a bar closes, so a 10 s rows window raised a false STREAM DEAD
RED every minute; live 26 Oct 14:06Z). V1.3's entry swapped feed_v16_health_proc.H for this table at run time; V1.4 has only this one.
The levels and RECOVERY_S are L0's (imported: H.GREEN, H.NAMES still read here). Pure functions plus a small tracker. Stdlib only.
V1.7 (LIVE4 helper, DESIGN_feed_V1_7_fa.md D-FA3): STREAMS and LAG_JUDGED are the stream registry's (code/fa_l0_streams.py), the same
values in the same order; FORCE_FRAME_WINDOW_S stays here, tied to forceOrder's registry window by tests/fa/test_registry_v1.py."""
from fa_l0_streams import health_rows, lag_judged                     # V1.7: the stream registry (R12)
from hc_l0_base import AMBER, GREEN, NAMES, RECOVERY_S, RED          # noqa: F401  (NAMES: read as H.NAMES by the process and tests)

# V1.7 B06: forceOrder's liveness proof is its CONNECTION's frames (data or ping), never liquidation rows; window 120 s = the signed
# recorder's replacement timer for the FORCE connections (feed_v2_main: max(silent_s, silent_s_sparse) = 120 s). AMBER after 120 s
# without a frame, RED after 360 s. No liquidation for hours with timely frames is GREEN.
FORCE_FRAME_WINDOW_S = 120

# stream -> (kind, liveness window s or poll period s, proof): the only source of cadence and liveness rules (s5.4 table). V1.7: the
# rows are the stream registry's (code/fa_l0_streams.py, column health; the same values in the same order, tests/fa/test_registry_v1.py):
# a stream's health row is a column of its one registry row (R12: no second list to forget). LAG_JUDGED: the registry's health_lag column (kline1m, hl_ctx
# off; never a poll), the same set as V1.6's expression.
STREAMS = health_rows()
LAG_JUDGED = lag_judged()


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
