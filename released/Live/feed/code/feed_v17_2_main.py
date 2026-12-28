#!/usr/bin/env python3
"""feed_v17_2_main (team/FEED, TEST build V1_7_2; 26 Oct 2026).

THE RECORDER TWIN V1_7_2: release_v17_1/feed_v17_main (the V1_7 twin: signed recorder + RECV hook + 5 s pulse, imported unchanged from
FEED_RELEASE_V17, default ../release_v17_1) with the live gap fill of feed_v17_2_refill:
- while the signed Recorder.build runs, the signed module's Lane and AggFill are swapped for LaneV172 and AggFillV172 (put back after),
  so the lane, the aggTrade filler and every caller are the twins: one paged window per coin, the refill weight ceiling, the 429/418
  back-off, retries at 30 / 120 / 600 s;
- a KlineFill on the same lane; every live closed kline1m row passes its observe() on the way to the writer (the router's out is wrapped);
- the pulse thread also calls both fillers' tick() (retries).
  python3 -B feed_v17_2_main.py record --settings <settings.json> [--fill-ceil N] [--no-kline-fill]
--fill-ceil absent = the signed ceiling (weight_ceil, today 1,300); the prepared variant is --fill-ceil 1800. The settings file is the
signed one, unchanged (the signed loader refuses unknown keys, so the twin's options are arguments).
RE-ANCHOR (LIVE4 29 Oct): health() sets router/rpc anchor_ns fresh every tick (feed_v17_2_anchor.py).
RULE CHANGE flagged: live kline_rest_fill rows (FEED_SCOPE_ARCH_V1_7 s6 says kline fills are FINAL-only .refill parts).
V1.7 (Live/feed, LIVE4 helper 31 Oct 2026; docs/DESIGN_feed_V1_7_fa.md): this file is the SERVICE's entry (com.volat.feed_v2_v17_2d18
runs it, root installs it); the twin's code is in code/ by layer, moved verbatim from tree/team/FEED/release_v17_2: fa_l0_base (the
signed handles and the numbers), fa_l1_settings (the --fill-ceil bounds), fa_l2_inputs (offset_ns), fa_l3_refill (LaneV172,
AggFillV172, KlineFill), fa_l3_router (router_v16, reanchor), fa_l4_store (RecvHook), fa_l5_recorder (RecorderV17, RecorderV172,
twin_main = V1.6's main); the pulse and RECV formats are code/fd_pulse.py and fd_recvp99.py (byte-equal to the copies V1.6 ran, S08);
the stream registry is code/fa_l0_streams.py. feed_v17_main, feed_v17_2_refill, feed_v17_2_anchor and feed_v16_recvhook are no longer
imported, so FEED_RELEASE_V17 is not read. FEED_SIGNED_CODE (default ../tree/team/FEED/code) names the signed recorder LIBRARY, shared
with FEED-HL; the hourly seal child is still the signed feed_v2_main.py seal from that folder. Behaviour EQUAL to V1.6 (the replay,
tests/fa/equality_gate_v1.py)."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIGNED_LIB = os.path.abspath(os.environ.get('FEED_SIGNED_CODE', os.path.join(HERE, '..', 'tree', 'team', 'FEED', 'code')))
for p in (HERE, SIGNED_LIB):                                              # no module name is in both (the origin test, tests/fa G0)
    if p not in sys.path: sys.path.insert(0, p)
from fa_l5_recorder import twin_main                                      # noqa: E402


def main(argv=None):
    return twin_main(argv)


if __name__ == '__main__':
    sys.exit(main())
