#!/usr/bin/env python3
"""feed_gatekeeper_v4.py (BUILD1 for LIVE4, the owner; 23 Oct 2026; LAB1 URGENT RULING 13:20:39Z after 5,881 raw trades were lost at
12:11:53Z under load; tester TEST2; NOT INSTALLED: the owner's reinstall line is batched by LIVE4) = feed_gatekeeper.py V3 (LIVE4) with
the LOAD GATE added. V3's rules all stay (stall, lag_red windows, stale health = PAUSE); V4 adds:
DESIGN NOTE
 1 QUESTION: may batch jobs run now without hurting the recorder?
 2 UNIT: one tick a minute -> the first line of team/FEED/stops/BACKFILL_GATE.txt (RUN or PAUSE), changed whole, logged in gate_log.tsv.
 3 KNOWN AT: only the last health rows and this tick's machine sample; nothing later.
 4 INPUTS: feed_v2 health rows (streams.<s>.write_lag_ms.p99 and lag_ms.p99 of the HEAVY streams trade, aggTrade, depth); the 1-minute
   load (os.getloadavg) and CPU idle (iostat, one 1 s sample) of this Mac, kept for the last ticks in <stops>/gate_machine_v4.tsv.
   SETTINGS: WRITE_PAUSE_MS 500, WRITE_RUN_MS 300, LOAD_PAUSE 20, IDLE_PAUSE_PCT 30, LOAD_RUN 12, CALM_TICKS 5, RISE_ROWS 3,
   RISE_FLOOR_MS 500, calm = the last 300 s of rows and samples (at least 5 of each over at least 240 s), health older than 300 s =
   PAUSE (LAB1 13:20:39Z; TEST2's readings 13:42:41Z, adopted). decide_v4 is pure (TEST2's CONTRACT gate_iface_v4); tick runs V3's stall
   and lag-window rules first.
 5 NOT IN IT: no job is stopped or killed by it (jobs wait on the gate themselves: gate_wait_v1.gate_wait at start and between chunks);
   bookTicker is not read (V2 rule); it never touches the recorder.
RULES (V4, the feed first: load alone misleads on macOS, at load 60 the CPU was 57 pct idle):
 PAUSE when V3 says PAUSE, OR the last row's write lag p99 of a heavy stream > WRITE_PAUSE_MS, OR the heavy receive lag p99 rose in each
   of the last RISE_ROWS rows and ends above RISE_FLOOR_MS, OR load > LOAD_PAUSE with idle < IDLE_PAUSE_PCT.
 RUN again (from PAUSE) only when each of the last CALM_TICKS rows has heavy write lag p99 < WRITE_RUN_MS and no stall, and each of the
   last CALM_TICKS machine samples has load < LOAD_RUN (5 calm minutes); from RUN it stays RUN until a PAUSE rule fires.
Run: python3 -B feed_gatekeeper_v4.py --gate <BACKFILL_GATE.txt> [--once]   (FEED_V2_HEALTH = FEED_ROOT/health in the environment)

V1.3 (Live/feed, LIVE4 31 Oct 2026; ARCHITECTURE.md): this file is the SERVICE's entry (com.volat.feed_gatekeeper runs it --once each
minute) and V4's public names; the code is in code/ by layer (gk_l0_base .. gk_l5_tick). V3's decision is one function both ticks
call (gk_l5_tick.v3_decision): V4 no longer swaps V3's read_gate and write_gate for a call (V1.2 _v3_decision). Behaviour EQUAL to
V1.2 (tests/gatekeeper/equality_gate_v1.py).
V1.9 (Live/feed, LIVE4_FEEDNEWS 6 Nov 2026; 'FULLY INDEPENDENT ... NEVER DEPEND ON ANYTHING ELSE'): --health-dir is gone. It
named the old recorder's journal (_feed_ssd/journal_feed/health, retired 30 Oct), read only as V3's fallback when FEED-A's own health was
stale; the service ticks with no journal (tick(None, gate)): FEED-A's health_<D>.jsonl is the one health read, missing or stale = PAUSE."""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)                                                        # an entry loaded by path (TEST2's gate_iface_v4) finds its layers
from gk_l0_base import (CALM_S, CALM_TICKS, FREE_FLAG, IDLE_PAUSE_PCT, IGNORE_FLAG, IGNORE_MAX_S, LAG_STREAMS, LOAD_PAUSE,  # noqa: E402
                        LOAD_RUN, MACHINE, RECORDER_STATE, RISE_FLOOR_MS, RISE_ROWS, STALE_S, WRITE_PAUSE_MS, WRITE_RUN_MS)
from gk_l2_inputs import cpu_idle, machine_sample, read_machine                                                      # noqa: E402
from gk_l3_rules import decide_v4, recv_max, write_max                                                               # noqa: E402
from gk_l4_store import add_machine                                                                                  # noqa: E402
from gk_l5_tick import feed_rows, tick_v4 as tick                                                                   # noqa: E402

HEAVY = LAG_STREAMS                                                             # V1.2's name for V3's LAG_STREAMS (the same streams)
__all__ = ['HERE', 'HEAVY', 'WRITE_PAUSE_MS', 'WRITE_RUN_MS', 'LOAD_PAUSE', 'IDLE_PAUSE_PCT', 'LOAD_RUN', 'CALM_TICKS', 'RISE_ROWS',
           'RISE_FLOOR_MS', 'CALM_S', 'STALE_S', 'MACHINE', 'feed_rows', 'write_max', 'recv_max', 'cpu_idle', 'machine_sample',
           'read_machine', 'add_machine', 'IGNORE_MAX_S', 'FREE_FLAG', 'RECORDER_STATE', 'IGNORE_FLAG', 'decide_v4', 'tick', 'main']


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('--gate', required=True)                     # V1.9: no --health-dir (the old journal)
    ap.add_argument('--once', action='store_true'); ap.add_argument('--period-s', type=float, default=60.0)
    a = ap.parse_args(argv)
    while True:
        state, reason, before = tick(None, a.gate)                                     # V1.9: the live recorder's health only
        print('%s gate V4 %s%s: %s' % (time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), state, '' if state == before else ' (was %s)' % before,
                                       reason), flush=True)
        if a.once:
            return 0
        time.sleep(a.period_s)


if __name__ == '__main__':
    sys.exit(main())
