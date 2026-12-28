"""fa_l0_base.py (Live/feed V1.7, LIVE4 helper 31 Oct 2026; layer L0 of ARCHITECTURE.md, FEED-A the Binance futures recorder): the
signed library's handles and the twin's numbers and names, moved verbatim from tree/team/FEED/release_v17_2 (the copies V1.6 runs):
feed_v17_main.py (PROCESS, SIGNED_RECORDER), feed_v17_2_main.py (SIGNED_LANE, SIGNED_FILL), feed_v17_2_refill.py (COOL_S, RETRY_S, PRIO,
REFILL, MIN_MS), feed_v16_recvhook.py (GRACE_S, EVENT_COL, HOUR_NS), feed_v17_2_anchor.py (TARGETS).
V1.7 changes (tests/fa/verbatim_v1.py lists them): EVENT_COL is the stream registry's (fa_l0_streams.event_col(), the same 11 entries;
D-FA2); the signed modules are imported here once (V1.6 reached them as T17.M, M.RS, M.V: the same module objects).
The signed recorder library (feed_v2_main M, feed_v2_recv V, feed_v2_rest RS, feed_v2_blocks B) is shared with FEED-HL and the hourly
seal child and stays an exact copy in tree/team/FEED/code; it is found on the path the entry or a test sets (feed_v2_main puts its own
folder first on import, as before). SIGNED_RECORDER, SIGNED_LANE and SIGNED_FILL are taken at import, before the twin points
M.Recorder at itself and swaps M.RS.Lane and M.RS.AggFill during build (as V1.6 took them)."""
import feed_v2_main as M, feed_v2_recv as V, feed_v2_rest as RS, feed_v2_blocks as B   # noqa: F401  (the signed library, never copied)
from fa_l0_streams import event_col

PROCESS = 'FEED-A'                                                        # the HEALTH process's name for this recorder
SIGNED_RECORDER = M.Recorder                                              # kept: main() points M.Recorder at the twin
SIGNED_LANE, SIGNED_FILL = M.RS.Lane, M.RS.AggFill

COOL_S = 600                                                              # the refill twins (feed_v17_2_refill)
RETRY_S = (30, 120, 600)
PRIO = dict(RS.PRIO, kfill=RS.PRIO['fill'])
REFILL = ('fill', 'kfill')
MIN_MS = 60000

GRACE_S = 2                                                               # the RECV hook (feed_v16_recvhook)
EVENT_COL = event_col()                                                   # V1.7: the registry's event_col column (D-FA2)
HOUR_NS = 3600 * 10**9

TARGETS = ('router', 'rpc')                                               # the re-anchor (feed_v17_2_anchor)
