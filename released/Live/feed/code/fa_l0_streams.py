"""fa_l0_streams.py (Live/feed V1.7, LIVE4 helper 31 Oct 2026; layer L0, FEED-A; docs/DESIGN_feed_V1_7_fa.md section 3): THE STREAM
REGISTRY, the one table of the feed's streams and services (ARCHITECTURE.md 19, R12-R14). Before V1.7 a Binance stream was listed in up
to 15 tables in 7 files (the signed feed_v2_recv, feed_v2_seal, feed_v2_main, feed_v2_read, feed_v16_recvhook; code/hc_l3_table,
code/gk_l0_base; the lane's plist). Here each stream is ONE row of STREAM_ROWS and each service ONE row of SERVICE_ROWS; every other
table is a function of these rows, with the same values:
  read from here (code/, bin/):  hc_l3_table.STREAMS and LAG_JUDGED (health_rows, lag_judged), gk_l0_base.LAG_STREAMS and LAG_IGNORE and
                                 the gate's health file (gate_heavy, gate_ignore, gate_health_file), feed_v17_1_health_main.build's
                                 sources (health_sources), fa_l0_base.EVENT_COL (event_col), bin/render_v1.py SERVICES and the lane's
                                 --streams (service_labels, lane_streams), tests/test_feed_home_v1.py's plist count
  copies that must equal it:     the signed library's tables (never edited outside its own edition) and the RECV hook copies in tree/:
                                 tests/fa/test_registry_v1.py compares each one with its function here (value for value; order where
                                 the code depends on it) and fails on one difference (guard S10)
R13: the hourly seal (the signed feed_v2_main.py seal) seals list(feed_v2_blocks.BLOCKS); sealed_streams() is that list, in that order
(the guard), so a stream in the registry that the signed blocks do not register is caught before it is recorded and never sealed.
Stdlib only, no imports of ours: health, the gate and render import it without the recorder's packages. Pure functions of the rows."""
from typing import NamedTuple, Optional, Tuple


class Stream(NamedTuple):
    """one stream. A column left at its default means: not in that table."""
    stream: str                                  # the block name (feed_v2_blocks.BLOCKS key; the live part and sealed file name)
    venue: str                                   # Block.venue
    recorder: str                                # the process that records it ('' = no service records it: a health row only)
    health: Optional[Tuple[str, int, str]] = None  # hc_l3_table.STREAMS: (kind event|periodic|poll, window or period s, proof frames|rows|answer)
    health_lag: bool = True                      # judged by the LAG row (hc_l3_table.LAG_JUDGED; never for polls)
    exch_time: Optional[str] = None              # the exchange time column: feed_v2_recv.EXCH_TIME = feed_v2_seal.EXCH_TIME (the seal's hour)
    event_col: Optional[str] = None              # the RECV hook's event time field (feed_v16_recvhook.EVENT_COL)
    wire: Optional[str] = None                   # Binance's stream name after the symbol ('@aggTrade') or the raw all-market name ('!forceOrder@arr')
    short: Optional[str] = None                  # the connection name prefix (feed_v2_main.SHORT)
    chunk: Optional[int] = None                  # coins per connection (feed_v2_main.DEFAULTS chunks)
    ws_order: Optional[int] = None               # place in feed_v2_main.DEFAULTS ws_streams (on by default); None = off
    market: bool = False                         # served only on /market (feed_v2_recv.MARKET_PATH_STREAMS)
    ab: bool = False                             # recorded on two connections A + B (feed_v2_recv.AB_STREAMS)
    ab_window_s: Optional[float] = None          # its own A/B merge window (feed_v2_recv.AB_WINDOW_S)
    dealt: bool = False                          # coins dealt i % parts over the chunks (feed_v2_main.DEALT)
    cap: Optional[int] = None                    # the writers' queue cap (feed_v2_recv.DEFAULT_CAPS)
    shed_rank: Optional[int] = None              # 1 = shed first (feed_v2_recv.SHED_ORDER)
    never_shed: bool = False                     # spooled, never shed (feed_v2_recv.NEVER_SHED)
    id_col: Optional[str] = None                 # the id proof column (feed_v2_recv.ID_COL = feed_v2_seal.ID_COL; the trade streams)
    silence: Optional[str] = None                # 'exempt' (feed_v2_main.SILENT_EXEMPT) or 'sparse' (SPARSE_STREAMS)
    writer_order: Optional[int] = None           # REST or RPC stream: its place after the websocket streams in Recorder.build's writers
    poll: Optional[Tuple[str, str, str]] = None  # a Poller of Recorder.build: (lane kind, path with %s for the symbol, settings key of its period)
    gate_heavy: Optional[int] = None             # a heavy stream of the gate (gk_l0_base.LAG_STREAMS), in this order
    gate_ignore: bool = False                    # its lag never holds the gate (gk_l0_base.LAG_IGNORE)
    lane: Optional[int] = None                   # place in the availability lane's --streams (its plist)


BN, DB, HL = 'binance-futures', 'deribit', 'hyperliquid'
# ONE ROW PER STREAM (adding a stream is one row here, then the signed edition's block: docs/DESIGN_feed_V1_7_fa.md section 7)
STREAM_ROWS = (
    Stream('aggTrade', BN, 'FEED-A', ('event', 10, 'frames'), exch_time='T', event_col='E', wire='@aggTrade', short='AGG', chunk=20,
           ws_order=1, market=True, ab=True, cap=200000, never_shed=True, id_col='a', gate_heavy=2),
    Stream('trade', BN, 'FEED-A', ('event', 10, 'frames'), exch_time='T', event_col='E', wire='@trade', short='TRD', chunk=20, ws_order=2,
           ab=True, cap=200000, never_shed=True, id_col='t', gate_heavy=1, lane=1),
    Stream('forceOrder', BN, 'FEED-A', ('event', 120, 'frames'), exch_time='T', event_col='E', wire='!forceOrder@arr', ws_order=3,
           market=True, ab=True, cap=20000, never_shed=True, silence='sparse', lane=3),
    Stream('bookTicker', BN, 'FEED-A', ('event', 10, 'rows'), exch_time='T', event_col='E', wire='@bookTicker', short='BOOK', chunk=12,
           ws_order=4, ab_window_s=30.0, dealt=True, cap=50000, shed_rank=3, gate_ignore=True, lane=2),
    Stream('depth', BN, 'FEED-A', ('event', 10, 'rows'), exch_time='T', event_col='E', wire='@depth@100ms', short='DEP', chunk=10,
           ws_order=5, cap=50000, shed_rank=2, gate_heavy=3),
    Stream('markPrice', BN, 'FEED-A', ('periodic', 3, 'rows'), exch_time='E', event_col='E', wire='@markPrice@1s', short='MARK', chunk=50,
           ws_order=6, market=True, cap=20000, shed_rank=4, lane=4),
    Stream('ticker', BN, 'FEED-A', ('periodic', 5, 'rows'), exch_time='E', event_col='E', wire='@ticker', short='TICK', chunk=100,
           ws_order=8, market=True, cap=20000, shed_rank=1),
    Stream('kline1m', BN, 'FEED-A', ('periodic', 10, 'frames'), health_lag=False, exch_time='t_open', event_col='E', wire='@kline_1m',
           short='KL', chunk=50, ws_order=7, market=True, cap=5000),
    Stream('openInterest', BN, 'FEED-A', ('poll', 30, 'answer'), exch_time='time', cap=20000, silence='exempt', writer_order=2,
           poll=('oi', '/fapi/v1/openInterest?symbol=%s', 'oi_period_s'), lane=5),
    Stream('topLongShort', BN, 'FEED-A', ('poll', 300, 'answer'), exch_time='timestamp', cap=5000, silence='exempt', writer_order=3,
           poll=('ls', '/futures/data/topLongShortPositionRatio?symbol=%s&period=5m&limit=1', 'ls_period_s')),
    Stream('topLongShortAccount', BN, '', ('poll', 300, 'answer')),           # health rows of the TEST build feed_v16_blocks_ratios
    Stream('globalLongShortAccount', BN, '', ('poll', 300, 'answer')),        # (code_v17_test): no service records them
    Stream('takerLongShort', BN, '', ('poll', 300, 'answer')),
    Stream('depthSnapshot', BN, 'FEED-A', exch_time='T', cap=2000, silence='exempt', writer_order=1),
    Stream('dvol', DB, 'FEED-A', ('periodic', 10, 'rows'), exch_time='timestamp', event_col='timestamp', cap=1000, writer_order=4),
    Stream('hl_trade', HL, 'FEED-HL', ('event', 60, 'frames'), exch_time='T', event_col='T'),
    Stream('hl_ctx', HL, 'FEED-HL', ('periodic', 60, 'rows'), health_lag=False, exch_time='T'),
    Stream('hl_book', HL, 'FEED-HL', ('periodic', 60, 'rows'), exch_time='T', event_col='T'),
    Stream('hl_bbo', HL, 'FEED-HL', ('event', 60, 'frames'), exch_time='T'),   # V1.8: the fast touch, about 0.13 s
)
WRITER_IF = {'dvol': 'dvol'}                     # a writer stream that exists only when this settings key is true (Recorder.build)


class Service(NamedTuple):
    """one launchd service of the feed home (bin/render_v1.py renders a plist per row, from its installed template)."""
    label: str                                   # the launchd label = the template file name
    role: str                                    # the process name (a recorder's name is the health's process row: FEED-A, FEED-HL)
    entry: str                                   # the script it runs, in this home
    health_prefix: Optional[str] = None          # a recorder: its health file <health_dir>/<prefix><D>.jsonl (the health reads it)
    gated: bool = False                          # the gatekeeper judges this recorder's health rows (one recorder: FEED-A)


SERVICE_ROWS = (
    Service('com.volat.feed_v2_v17_2d18', 'FEED-A', 'code/feed_v17_2_main.py', health_prefix='health_', gated=True),
    Service('com.volat.feed_hl_v17', 'FEED-HL', 'code/feed_v17_hl_main.py', health_prefix='hl_health_'),
    Service('com.volat.feed_health_v17_1', 'health', 'code/feed_v17_1_health_main.py'),
    Service('com.volat.feed_gatekeeper', 'gatekeeper', 'code/feed_gatekeeper_v4.py'),
    Service('com.volat.feed_avail_v17_3_5', 'lane', 'code/feed_v17_3_avail.py'),
)
HEALTH_DEFAULT_PREFIX = 'health_'                # hc_l5_process.Health: a source given as a folder alone reads <folder>/health_<D>.jsonl


# ---------------------------------------------------------------------------------------------------------------- what each table is
def rows_of(recorder):
    """the rows a recorder records, in registry order"""
    return [r for r in STREAM_ROWS if r.recorder == recorder]


def sealed_streams():
    """every recorded stream in registry order = list(feed_v2_blocks.BLOCKS): what the hourly seal seals (R13)"""
    return [r.stream for r in STREAM_ROWS if r.recorder]


def block_venue():
    return {r.stream: r.venue for r in STREAM_ROWS if r.recorder}


def exch_time():
    """feed_v2_recv.EXCH_TIME and feed_v2_seal.EXCH_TIME"""
    return {r.stream: r.exch_time for r in STREAM_ROWS if r.exch_time is not None}


def event_col():
    """feed_v16_recvhook.EVENT_COL: the event time field the RECV hook counts per receipt hour"""
    return {r.stream: r.event_col for r in STREAM_ROWS if r.event_col is not None}


def recv_suffix():
    """feed_v2_recv.SUFFIX: the wire name without its first character ('@' or '!') -> the block (block_of)"""
    return {r.wire[1:]: r.stream for r in STREAM_ROWS if r.wire is not None}


def main_suffix():
    """feed_v2_main.SUFFIX: the per-symbol streams' suffix (the raw all-market stream has none: plan() names it)"""
    return {r.stream: r.wire for r in STREAM_ROWS if r.wire is not None and r.wire.startswith('@')}


def short():
    return {r.stream: r.short for r in STREAM_ROWS if r.short is not None}


def chunks():
    return {r.stream: r.chunk for r in STREAM_ROWS if r.chunk is not None}


def ws_default():
    """feed_v2_main.DEFAULTS['ws_streams'], in its order"""
    return [r.stream for r in sorted((r for r in STREAM_ROWS if r.ws_order is not None), key=lambda r: r.ws_order or 0)]


def market_path():
    return tuple(r.stream for r in STREAM_ROWS if r.market)


def ab_streams():
    return tuple(r.stream for r in STREAM_ROWS if r.ab)


def ab_window_s():
    return {r.stream: r.ab_window_s for r in STREAM_ROWS if r.ab_window_s is not None}


def ab_merged():
    """feed_v2_read.AB_MERGED: the streams a split recorder writes in two parts (A + B now, or ready for it with their own window)"""
    return tuple(r.stream for r in STREAM_ROWS if r.ab or r.ab_window_s is not None)


def dealt():
    return tuple(r.stream for r in STREAM_ROWS if r.dealt)


def default_caps():
    return {r.stream: r.cap for r in STREAM_ROWS if r.cap is not None}


def shed_order():
    """feed_v2_recv.SHED_ORDER: shed first to last"""
    return tuple(r.stream for r in sorted((r for r in STREAM_ROWS if r.shed_rank is not None), key=lambda r: r.shed_rank or 0))


def never_shed():
    return tuple(r.stream for r in STREAM_ROWS if r.never_shed)


def id_col():
    """feed_v2_recv.ID_COL = feed_v2_seal.ID_COL"""
    return {r.stream: r.id_col for r in STREAM_ROWS if r.id_col is not None}


def trade_streams():
    """feed_v2_main.TRADE_STREAMS and the id streams Recorder.build seeds: the streams with an id proof"""
    return tuple(r.stream for r in STREAM_ROWS if r.id_col is not None)


def silent_exempt():
    return tuple(r.stream for r in STREAM_ROWS if r.silence == 'exempt')


def sparse_streams():
    return tuple(r.stream for r in STREAM_ROWS if r.silence == 'sparse')


def writer_extra():
    """the REST and RPC streams Recorder.build adds after the websocket streams, in order: [(stream, settings key it needs or None)]"""
    return [(r.stream, WRITER_IF.get(r.stream)) for r in sorted((r for r in STREAM_ROWS if r.writer_order is not None), key=lambda r: r.writer_order or 0)]


def pollers():
    """Recorder.build's Pollers: [(lane kind, stream, path, settings key of the period)]"""
    return [(r.poll[0], r.stream, r.poll[1], r.poll[2]) for r in STREAM_ROWS if r.poll is not None]


def health_rows():
    """hc_l3_table.STREAMS: stream -> (kind, window or period s, proof), in registry order"""
    return {r.stream: r.health for r in STREAM_ROWS if r.health is not None}


def lag_judged():
    """hc_l3_table.LAG_JUDGED: health streams judged by the LAG row (never a poll)"""
    return {r.stream for r in STREAM_ROWS if r.health is not None and r.health[0] != 'poll' and r.health_lag}


def gate_heavy():
    """gk_l0_base.LAG_STREAMS: the heavy streams the gate reads, in the gate's order"""
    return tuple(r.stream for r in sorted((r for r in STREAM_ROWS if r.gate_heavy is not None), key=lambda r: r.gate_heavy or 0))


def gate_ignore():
    """gk_l0_base.LAG_IGNORE: lag of these streams never holds the gate"""
    return tuple(r.stream for r in STREAM_ROWS if r.gate_ignore)


def lane_streams():
    """the availability lane's --streams (its plist): the comma list, in its order"""
    return ','.join(r.stream for r in sorted((r for r in STREAM_ROWS if r.lane is not None), key=lambda r: r.lane or 0))


def service_labels():
    """bin/render_v1.py SERVICES: one plist per service, in this order"""
    return tuple(s.label for s in SERVICE_ROWS)


def health_sources(health_dir):
    """feed_v17_1_health_main.build's sources: {recorder: health_dir, or (health_dir, its file prefix) when not the default}"""
    return {s.role: (health_dir if s.health_prefix == HEALTH_DEFAULT_PREFIX else (health_dir, s.health_prefix))
            for s in SERVICE_ROWS if s.health_prefix is not None}


def gate_health_file():
    """the health file the gatekeeper reads: '<prefix>%s.jsonl' of the one gated recorder"""
    gated = [s for s in SERVICE_ROWS if s.gated]
    assert len(gated) == 1 and gated[0].health_prefix, 'the gate judges exactly one recorder: %s' % [s.role for s in gated]
    return gated[0].health_prefix + '%s.jsonl'
