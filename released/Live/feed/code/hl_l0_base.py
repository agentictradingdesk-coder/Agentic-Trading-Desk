"""hl_l0_base.py (Live/feed V1.6, LIVE4 31 Oct 2026; layer L0 of ARCHITECTURE.md, FEED-HL the Hyperliquid recorder): the recorder's
numbers and names, moved verbatim from tree/team/FEED/code/feed_hl_v1.py (42001bf996b0a859, the copy V1.5 ran): the websocket and info
URLs, the channel -> block map, the streams (HL_STREAMS: V1.5's name STREAMS is the health table's in code/, S02), the ping / silent / health periods and Hyperliquid's subscription limit.
V1.6 (by design, DESIGN_feed_V1_6_hl.md D-HL2): the literals feed_hl_v1 wrote inline (the connection name, the lock, the id state, the
coin list state, the marks file and line, the health file, the ping text) are named here once, the same bytes, so a new exchange's copy
(xx_l0_base.py) changes them in one place.
The signed recorder library (feed_v2_main M, feed_v2_recv V, feed_v2_blocks B) is shared with FEED-A and stays an exact copy in
tree/team/FEED/code; it is found on the path the entry or a test sets (feed_v2_main puts its own folder first on import, as before)."""
import feed_v2_main as M, feed_v2_recv as V, feed_v2_blocks as B          # the signed library (tree/team/FEED/code, never copied)

WS_URL = 'wss://api.hyperliquid.xyz/ws'
INFO_URL = 'https://api.hyperliquid.xyz/info'
CHANNELS = {'trades': 'hl_trade', 'activeAssetCtx': 'hl_ctx', 'l2Book': 'hl_book', 'bbo': 'hl_bbo'}
HL_STREAMS = ('hl_trade', 'hl_ctx', 'hl_book', 'hl_bbo')                            # V1.6: V1.5's STREAMS (the health's table defines STREAMS, guard S02)
PING_S, SILENT_S, HEALTH_S = 30.0, 60.0, 60.0
# Hyperliquid's published limits per IP (docs: hyperliquid.gitbook.io, For developers > API > Rate limits and user limits; LAB1 05:14Z
# MUST 3): at most 100 websocket connections, 1,000 websocket subscriptions, 2,000 messages sent a minute over all connections. This
# process: 1 connection, 4 subscriptions a coin (288 for 72 coins), a ping every 30 s. main() refuses more than HL_MAX_SUBS.
HL_MAX_SUBS = 1000
CONN_NAME = 'HL1'                                                         # V1.6: the names below were literals in feed_hl_v1
LOCK_FILE = 'hl.lock'
IDS_STATE = 'last_ids_hl.json'
COINS_STATE = 'hl_coins.json'
MARKS_FILE = 'hl_marks_%s.tsv'
MARK_LINE = '%d\t%s\thl\t\t\t\t\t%s\n'
HEALTH_FILE = 'hl_health_%s.jsonl'
PING_TEXT = '{"method":"ping"}'
# V1.10 (LIVE4 26 Nov 2026, D004: everything the offer models read, live): Hyperliquid's websocket l2Book pushes only every ~12 s (tested
# 26 Nov 16:4xZ: a fresh connection, 5 coins, with and without nSigFigs: 12.0-12.4 s), while the research book (node l2Book files) is
# ~0.3 s old at a minute end. The info endpoint's l2Book answers a fresh book every call. One call per coin, all at once, BOOK_POLL_LEAD_S before each
# minute end, written as hl_book rows with src 'rest' (the block's own parse; req_sent_ns kept): 5 coins = 10 weight a minute of 1,200.
BOOK_POLL_COINS = ('BTC', 'ETH', 'SOL', 'HYPE', 'ZEC')
BOOK_POLL_LEAD_S = 0.3
BOOK_POLL_TIMEOUT_S = 2.0
BOOK_POLL_CONN = 'HLREST'
