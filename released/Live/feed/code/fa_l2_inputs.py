"""fa_l2_inputs.py (Live/feed V1.7, LIVE4 helper 31 Oct 2026; layer L2, FEED-A): what the twin reads besides the recorder's own inputs:
the clocks. offset_ns moved verbatim from tree/team/FEED/release_v17_2/feed_v17_2_anchor.py (c8804c516f46a495; LIVE4 29 Oct, owner
go via LAYERS 10:20Z): the wall clock read between two monotonic reads, the midpoint, so the anchor's error is half the read time.
Stdlib only."""
import time


def offset_ns(wall=time.time_ns, mono=time.monotonic_ns):
    """-> wall time minus monotonic time, ns; the wall read sits between two monotonic reads (midpoint)."""
    m0 = mono(); w = wall(); m1 = mono()
    return w - (m0 + m1) // 2
