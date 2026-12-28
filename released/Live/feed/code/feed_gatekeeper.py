#!/usr/bin/env python3
"""feed_gatekeeper (team/FEED, LIVE4, 22 Oct 2026; ARCH_FEED_V3 s5.11, LAB1 11:47:02Z + 11:55:54Z; the owner 14:20 Berlin: 'every day we will
continue to download things so we need a clear solution').

THE AUTOMATIC BACKFILL GATE. Every bulk download reads team/FEED/stops/BACKFILL_GATE.txt each minute and pauses while its first line is
PAUSE (SCOUT's hl_chain does since 12:16Z). This tool writes that line from the RECORDER'S OWN HEALTH, so nobody has to watch:
- PAUSE when any of the last `stall_rows` (3) health rows has stall_red, or more than `lag_max` (15) of the last `window` (30) rows have
  lag_red (21 Oct: the starved hours were 29-30 of 30 lag_red and 24-30 of 30 stall_red; a calm hour today is 8-11 of 30).
- LAG_IGNORE (V2, LIVE4 22 Oct, LAB1 15:42:40Z): a row counts as lag_red for the gate only when its lag_why names a stream NOT in
  LAG_IGNORE (default bookTicker). bookTicker's p99 tail crosses 1,000 ms in most calm rows on the cable (J474009: p50 119-143 ms, p99
  1,392 ms, while trades p99 355 ms, depth 284 ms, no reconnects); a starved Mac lags trades and depth too (21 Oct, 12:41-13:35Z today),
  and those still count. A lag_red row with no lag_why counts (never blind). stall_red is unchanged: every stream counts.
- RUN again only after `calm_rows` (60) rows in a row with no stall_red and at most `lag_max` lag_red in every 30-row window: one calm hour.
- A health file older than `stale_s` (300 s) means the recorder is down or not writing: PAUSE (downloads never run blind).
- The gate is rewritten ONLY on a change, whole (a new file then os.replace, never a partial line), and every change is logged to
  stops/gate_log.tsv (utc, state, reason). Nothing is ever deleted.
Health source: the old recorder's <journal>/health/feed_<YYYY-MM-DD>.jsonl (fields lag_red / stall_red anywhere in the row); the new
feed's health rows can be added as a second source at P1a.
- V3 (LIVE4 22 Oct, the old recorder stops tonight): the NEW feed's health (feed_v2 health/health_<D>.jsonl) is read first when it is
  fresh; the old recorder's only when the new one is stale or absent; both stale = PAUSE. A new-feed row counts lag when trade, aggTrade
  or depth lag p99 > LAG_BAR_MS (1,000 ms, the old recorder's bar; bookTicker not read), and stall when its connection drops grew by
  >= STALL_DROPS (3) since the row before, or a heavy stream (trade, aggTrade, depth) has 0 frames/s, or the disk stopped.
Run: python3 -B feed_gatekeeper.py --health-dir <dir> --gate <BACKFILL_GATE.txt> [--once] (a LaunchAgent runs it every minute).

V1.3 (Live/feed, LIVE4 31 Oct 2026; ARCHITECTURE.md): this file is V3's ENTRY and its public names; the code is in code/ by layer:
gk_l0_base (the numbers), gk_l1_settings (FEED_V2_HEALTH), gk_l2_inputs (the readers), gk_l3_rules (decide, gate_lag), gk_l4_store
(write_gate), gk_l5_tick (tick = tick_v3). Behaviour EQUAL to V1.2 (tests/gatekeeper/equality_gate_v1.py)."""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))            # V1.3: an entry loaded by path finds its layers
from gk_l0_base import CALM_ROWS, LAG_BAR_MS, LAG_IGNORE, LAG_MAX, LAG_STREAMS, STALE_S, STALL_DROPS, STALL_ROWS, WINDOW  # noqa: E402
from gk_l1_settings import FEED2_HEALTH                                                                             # noqa: E402
from gk_l2_inputs import read_gate                                                                                  # noqa: E402
from gk_l3_rules import decide, find, gate_lag                                                                      # noqa: E402
from gk_l4_store import write_gate                                                                                  # noqa: E402
from gk_l5_tick import feed2_rows, tail_rows, tick_v3 as tick                                                      # noqa: E402

__all__ = ['WINDOW', 'LAG_MAX', 'STALL_ROWS', 'CALM_ROWS', 'STALE_S', 'LAG_IGNORE', 'FEED2_HEALTH', 'LAG_STREAMS', 'LAG_BAR_MS',
           'STALL_DROPS', 'find', 'gate_lag', 'tail_rows', 'feed2_rows', 'decide', 'read_gate', 'write_gate', 'tick', 'main']


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('--health-dir', required=True); ap.add_argument('--gate', required=True)
    ap.add_argument('--once', action='store_true'); ap.add_argument('--period-s', type=float, default=60.0)
    a = ap.parse_args(argv)
    while True:
        state, reason, before = tick(a.health_dir, a.gate)
        print('%s gate %s%s: %s' % (time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), state, '' if state == before else ' (was %s)' % before, reason), flush=True)
        if a.once: return 0
        time.sleep(a.period_s)


if __name__ == '__main__':
    sys.exit(main())
