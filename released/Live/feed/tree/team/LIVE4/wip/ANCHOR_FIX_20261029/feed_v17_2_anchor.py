#!/usr/bin/env python3
"""feed_v17_2_anchor (team/FEED, LIVE4, 29 Oct 2026; owner go via LAYERS ).

WHY: the signed Router / RpcRouter take anchor_ns = time.time_ns() - time.monotonic_ns() ONCE at start, and receive lag is
(recv_mono_ns + anchor_ns) - exchange time. macOS monotonic time is not NTP-disciplined, so that sum drifts from true wall time,
~17-20 ms per hour: 173 ms on 27 Oct 08Z -> 1,066 ms on 29 Oct 17:19Z, a false lag that held the gate at PAUSE.
WHAT: reanchor(rec) takes a fresh wall-minus-monotonic offset (wall read between two monotonic reads, midpoint) and writes it to
rec.router.anchor_ns and rec.rpc.anchor_ns. The recorder twin calls it at every health tick (60 s), so the drift never exceeds
about one minute's worth (well under 1 ms). Write lag (monotonic minus monotonic) is not touched.
No heavy imports: unit-testable without pyarrow."""
import time

TARGETS = ('router', 'rpc')


def offset_ns(wall=time.time_ns, mono=time.monotonic_ns):
    """-> wall time minus monotonic time, ns; the wall read sits between two monotonic reads (midpoint)."""
    m0 = mono(); w = wall(); m1 = mono()
    return w - (m0 + m1) // 2


def reanchor(rec, wall=time.time_ns, mono=time.monotonic_ns):
    """write one fresh offset to every target of rec that has anchor_ns -> (offset_ns, number of targets set)."""
    a = offset_ns(wall, mono); n = 0
    for name in TARGETS:
        o = getattr(rec, name, None)
        if o is not None and hasattr(o, 'anchor_ns'):
            o.anchor_ns = a; n += 1
    return a, n
