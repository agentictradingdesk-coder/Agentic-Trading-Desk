"""av_l3_rules.py (Live/feed V1.5, LIVE4 31 Oct 2026; layer L3, the availability lane): which hours --auto works on, moved verbatim
from feed_v17_3_avail: every hour of the last AUTO_BACK_H hours whose seal is done (SEALED_<H>.ok) with a stream <out> does not list."""
import os
import time

from av_l0_base import AUTO_BACK_H, B
from av_l2_inputs import done_pairs


def auto_hours(root, out, now_s=None, streams=None):
    """sealed hours of the last AUTO_BACK_H hours with at least one stream not yet listed."""
    now_s = time.time() if now_s is None else now_s
    done = done_pairs(out); hs = []
    for k in range(1, AUTO_BACK_H + 1):
        H = time.strftime('%Y%m%d%H', time.gmtime(now_s - k * 3600))
        if not os.path.exists(os.path.join(root, 'sealed', 'day=%s' % H[:8], 'SEALED_%s.ok' % H)): continue
        if any((st, H) not in done for st in (streams or list(B.BLOCKS))): hs.append(H)
    return sorted(hs)
