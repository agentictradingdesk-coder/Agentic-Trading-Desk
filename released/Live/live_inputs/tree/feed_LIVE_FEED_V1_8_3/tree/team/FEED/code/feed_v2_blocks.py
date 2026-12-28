"""feed_v2_blocks (team/FEED, LIVE4, 22 Oct 2026; ARCH_FEED_V3 79bfb3be sections 1, 3, 4, 5.3; PAPER F258).

ONE REGISTERED BLOCK PER STREAM. A block names its stream, its venue, how it is subscribed, its row columns, its dedupe key, and parses one
exchange message into typed rows. Prices and sizes stay EXACT: the exchange's decimal text becomes an int64 mantissa and an int8 power of ten
(V3 s4 'Exact numbers'), so '65432.10' is (6543210, -2) and the text can be rebuilt byte for byte; no float anywhere in a row. Exchange times
are int64 ms as sent; our times are int64 ns (added by the receiver: COMMON_COLUMNS). The catalog (CATALOG_V1.tsv) is generated from the
blocks by feed_v2_catalog.py; T23 keeps the file equal to the code. P1a blocks only (S1-S6, S8, S9, S11); P1b/P1c add blocks, never edit one.
NOT IN IT: no derived value (no bar, no minute, no book), no alarm, no outcome."""
import json

BLOCKS = {}            # stream name -> Block


class ParseError(ValueError):
    pass


def dec(text):
    """the exchange's decimal TEXT -> (mantissa int, exponent int): '65432.10' -> (6543210, -2); '-0.5' -> (-5, -1); '7' -> (7, 0).
    Refuses exponent notation, empty text and anything not a plain decimal (a refused value is a parse error, never a guess).
    '-0.0' becomes (0, -1): the sign of a zero is not kept in the pair (the raw column keeps the text; LAB1 B1 SHOULD)."""
    if not isinstance(text, str): text = str(text)
    s = text.strip()
    if not s: raise ParseError('empty decimal')
    neg = s.startswith('-')
    if neg or s.startswith('+'): s = s[1:]
    if s.count('.') > 1 or not s.replace('.', '').isdigit(): raise ParseError('not a plain decimal: %r' % text)
    whole, _, frac = s.partition('.')
    m = int((whole or '0') + frac)
    e = -len(frac)
    if m >= 1 << 63: raise ParseError('mantissa over int64: %r' % text)   # 23 Oct: Hyperliquid's 24 h volume (a parse error, never a writer crash)
    if e < -18: raise ParseError('more than 18 decimals: %r' % text)
    return (-m if neg else m), e


def undec(m, e):
    """(mantissa, exponent) -> the decimal text dec() read: undec(*dec(t)) == t for every plain decimal t with a leading digit."""
    neg = m < 0; m = abs(m)
    if e >= 0: s = str(m * (10 ** e))
    else:
        d = str(m).rjust(-e + 1, '0'); s = d[:e] + '.' + d[e:]
    return ('-' if neg else '') + s


class Block(object):
    """one stream. columns: [(name, arrow_type, exchange_field, meaning, unit)]; key: the dedupe key columns (V3 s5.3);
    parse(d) -> list of row dicts with exactly the column names (COMMON_COLUMNS are added by the receiver)."""
    def __init__(self, stream, venue, phase, subscribe, columns, key, parse, raw_sealed, known_at='recv_wall_ns: our receive time of the frame', dropped=None):
        self.stream = stream; self.venue = venue; self.phase = phase; self.subscribe = subscribe
        self.dropped = dict(dropped or {})          # R4 (LAB1 B1 MUST): every documented field not kept as a column, with the reason
        self.columns = columns; self.key = key; self.parse = parse; self.raw_sealed = raw_sealed; self.known_at = known_at
        names = [c[0] for c in columns]
        assert len(set(names)) == len(names), stream
        assert all(k in names for k in key), (stream, key)
        assert not (set(self.dropped) & self.parsed_fields()), stream

    def parsed_fields(self):
        return set(f for c in self.columns for f in [c[2]] if f != '-')


def block(b):
    assert b.stream not in BLOCKS, b.stream
    BLOCKS[b.stream] = b
    return b


# the columns every row carries (filled by the receiver, V3 s4 'Fields on every row'); listed here so the catalog holds them once
COMMON_COLUMNS = [
    ('recv_wall_ns', 'int64', '-', 'our receive time of the frame, UTC wall clock', 'ns'),
    ('recv_mono_ns', 'int64', '-', 'our receive time of the frame, monotonic clock (lag statistics survive an NTP step)', 'ns'),
    ('conn', 'string', '-', 'the connection that delivered the kept row (A, B, or a single connection name; REST for REST rows)', '-'),
    ('frame_seq', 'int64', '-', 'the frame number on that connection; events of one batched frame share it', '-'),
    ('other_recv_mono_ns', 'int64', '-', 'arrival of the other connection\'s copy (A + B streams only; null if it never came)', 'ns'),
    ('arrival_seq', 'int64', '-', 'the global arrival order of this process', '-'),
    ('write_wall_ns', 'int64', '-', 'when the batch holding the row was written (R5 measured per row)', 'ns'),
    ('src', 'string', '-', 'ws, rest_fill, rest_poll (OI, top long/short) or rest_snapshot (depth snapshot)', '-'),
    ('req_sent_ns', 'int64', '-', 'REST rows: when the request was sent (null on websocket rows; V3 s4 REST rows, LAB1 B5 MUST 2)', 'ns'),
    ('used_weight', 'int64', '-', 'REST rows: the X-MBX-USED-WEIGHT-1M header of the answer (null on websocket rows)', '-'),
    ('raw', 'binary', '-', 'the payload bytes as received (sealed only for low-volume streams; always in live segments)', '-'),
]


def _sym(d, k='s'):
    s = d.get(k)
    if not isinstance(s, str) or not s: raise ParseError('no symbol')
    return s


def _int(d, k):
    v = d.get(k)
    if v is None: raise ParseError('missing %s' % k)
    return int(v)


def _px(row, name, text):
    row[name + '_m'], row[name + '_e'] = dec(text)


def _pxcols(name, field, meaning, unit):
    return [(name + '_m', 'int64', field, meaning + ': decimal mantissa', unit), (name + '_e', 'int8', field, meaning + ': power of ten', '-')]


# ---------------------------------------------------------------------------------------------------------------- S1 aggTrade
def _p_agg(d):
    r = {'symbol': _sym(d), 'a': _int(d, 'a'), 'f': _int(d, 'f'), 'l': _int(d, 'l'), 'T': _int(d, 'T'), 'E': _int(d, 'E'), 'm': bool(d.get('m'))}
    _px(r, 'p', d['p']); _px(r, 'q', d['q'])
    return [r]

block(Block('aggTrade', 'binance-futures', 'P1a', '<symbol>@aggTrade',
    [('symbol', 'string', 's', 'the contract', '-'), ('a', 'int64', 'a', 'aggregate trade id (steps by 1 per symbol: the id proof)', '-')]
    + _pxcols('p', 'p', 'price', 'quote') + _pxcols('q', 'q', 'quantity', 'base')
    + [('f', 'int64', 'f', 'first raw trade id in the aggregate', '-'), ('l', 'int64', 'l', 'last raw trade id in the aggregate', '-'),
       ('T', 'int64', 'T', 'trade time', 'ms'), ('E', 'int64', 'E', 'event time', 'ms'), ('m', 'bool', 'm', 'buyer is the maker (true = a taker SELL)', '-')],
    ['symbol', 'a'], _p_agg, raw_sealed=False, dropped={'e': 'event type: the block names the stream'}))


# ---------------------------------------------------------------------------------------------------------------- S2 trade (raw)
def _p_trade(d):
    r = {'symbol': _sym(d), 't': _int(d, 't'), 'T': _int(d, 'T'), 'E': _int(d, 'E'), 'm': bool(d.get('m')), 'X': str(d.get('X') or '')}
    _px(r, 'p', d['p']); _px(r, 'q', d['q'])
    return [r]

block(Block('trade', 'binance-futures', 'P1a', '<symbol>@trade',
    [('symbol', 'string', 's', 'the contract', '-'), ('t', 'int64', 't', 'raw trade id (checked for holes; filled only from Tardis)', '-')]
    + _pxcols('p', 'p', 'price', 'quote') + _pxcols('q', 'q', 'quantity', 'base')
    + [('T', 'int64', 'T', 'trade time', 'ms'), ('E', 'int64', 'E', 'event time', 'ms'), ('m', 'bool', 'm', 'buyer is the maker', '-'),
       ('X', 'string', 'X', 'execution type as sent (MARKET, INSURANCE_FUND, ...)', '-')],
    ['symbol', 't'], _p_trade, raw_sealed=False, dropped={'e': 'event type: the block names the stream'}))


# ---------------------------------------------------------------------------------------------------------------- S3 forceOrder
def _p_force(d):
    o = d.get('o')
    if not isinstance(o, dict): raise ParseError('no o')
    r = {'symbol': _sym(o), 'S': str(o.get('S') or ''), 'o_type': str(o.get('o') or ''), 'tif': str(o.get('f') or ''), 'X': str(o.get('X') or ''),
         'T': _int(o, 'T'), 'E': _int(d, 'E')}
    if r['S'] not in ('BUY', 'SELL'): raise ParseError('side %r' % r['S'])
    for n, k in (('p', 'p'), ('ap', 'ap'), ('q', 'q'), ('l', 'l'), ('z', 'z')): _px(r, n, o[k])
    return [r]

block(Block('forceOrder', 'binance-futures', 'P1a', '!forceOrder@arr',
    [('symbol', 'string', 'o.s', 'the contract (USDT and USDC, all symbols)', '-'), ('S', 'string', 'o.S', 'order side: SELL = a long liquidated', '-'),
     ('o_type', 'string', 'o.o', 'order type', '-'), ('tif', 'string', 'o.f', 'time in force', '-'), ('X', 'string', 'o.X', 'order status', '-')]
    + _pxcols('p', 'o.p', 'order price', 'quote') + _pxcols('ap', 'o.ap', 'average price', 'quote') + _pxcols('q', 'o.q', 'original quantity', 'base')
    + _pxcols('l', 'o.l', 'last filled quantity', 'base') + _pxcols('z', 'o.z', 'filled accumulated quantity', 'base')
    + [('T', 'int64', 'o.T', 'order trade time', 'ms'), ('E', 'int64', 'E', 'event time', 'ms')],
    ['symbol', 'T', 'S', 'p_m', 'p_e', 'q_m', 'q_e'], _p_force, raw_sealed=True,
    known_at='recv_wall_ns; a 1-per-second SNAPSHOT per symbol: a lower bound, two connections cannot add the missing prints', dropped={'e': 'event type: the block names the stream'}))


# ---------------------------------------------------------------------------------------------------------------- S4 bookTicker
def _p_bt(d):
    r = {'symbol': _sym(d), 'u': _int(d, 'u'), 'T': _int(d, 'T'), 'E': _int(d, 'E')}
    for n in ('b', 'B', 'a', 'A'): _px(r, n, d[n])
    return [r]

block(Block('bookTicker', 'binance-futures', 'P1a', '<symbol>@bookTicker',
    [('symbol', 'string', 's', 'the contract', '-'), ('u', 'int64', 'u', 'order book update id', '-')]
    + _pxcols('b', 'b', 'best bid price', 'quote') + _pxcols('B', 'B', 'best bid quantity', 'base')
    + _pxcols('a', 'a', 'best ask price', 'quote') + _pxcols('A', 'A', 'best ask quantity', 'base')
    + [('T', 'int64', 'T', 'transaction time', 'ms'), ('E', 'int64', 'E', 'event time', 'ms')],
    ['symbol', 'u'], _p_bt, raw_sealed=False, dropped={'e': 'event type: the block names the stream'}))


# ---------------------------------------------------------------------------------------------------------------- S5 depth diff
def _levels(r, side, lv):
    ms, es, qm, qe = [], [], [], []
    for x in lv or []:
        a, b = dec(x[0]), dec(x[1]); ms.append(a[0]); es.append(a[1]); qm.append(b[0]); qe.append(b[1])
    r[side + '_px_m'], r[side + '_px_e'], r[side + '_q_m'], r[side + '_q_e'] = ms, es, qm, qe

def _p_depth(d):
    r = {'symbol': _sym(d), 'U': _int(d, 'U'), 'u': _int(d, 'u'), 'pu': _int(d, 'pu'), 'T': _int(d, 'T'), 'E': _int(d, 'E')}
    _levels(r, 'b', d.get('b')); _levels(r, 'a', d.get('a'))
    return [r]

block(Block('depth', 'binance-futures', 'P1a', '<symbol>@depth@100ms',
    [('symbol', 'string', 's', 'the contract', '-'), ('U', 'int64', 'U', 'first update id in the event', '-'),
     ('u', 'int64', 'u', 'final update id in the event', '-'), ('pu', 'int64', 'pu', 'final update id of the previous event (pu = last u: the chain proof)', '-'),
     ('T', 'int64', 'T', 'transaction time', 'ms'), ('E', 'int64', 'E', 'event time', 'ms')]
    + [(s + c, t, f, m, u) for s, f in (('b', 'b'), ('a', 'a')) for c, t, m, u in
       (('_px_m', 'list<int64>', 'price levels: decimal mantissas', 'quote'), ('_px_e', 'list<int8>', 'price levels: powers of ten', '-'),
        ('_q_m', 'list<int64>', 'quantities (0 = level removed): decimal mantissas', 'base'), ('_q_e', 'list<int8>', 'quantities: powers of ten', '-'))],
    ['symbol', 'u'], _p_depth, raw_sealed=False,
    known_at='recv_wall_ns; ONE chain (primary connection), never a union of two', dropped={'e': 'event type: the block names the stream'}))


# ---------------------------------------------------------------------------------------------------------------- S6 markPrice 1 s
def _p_mark(d):
    r = {'symbol': _sym(d), 'E': _int(d, 'E'), 'T_next_funding': _int(d, 'T')}
    for n, k in (('p', 'p'), ('i', 'i'), ('P', 'P'), ('r', 'r')): _px(r, n, d[k])
    return [r]

block(Block('markPrice', 'binance-futures', 'P1a', '<symbol>@markPrice@1s',
    [('symbol', 'string', 's', 'the contract', '-')] + _pxcols('p', 'p', 'mark price', 'quote') + _pxcols('i', 'i', 'index price (a spot composite)', 'quote')
    + _pxcols('P', 'P', 'estimated settle price', 'quote') + _pxcols('r', 'r', 'funding rate', 'rate')
    + [('T_next_funding', 'int64', 'T', 'next funding time', 'ms'), ('E', 'int64', 'E', 'event time', 'ms')],
    ['symbol', 'E'], _p_mark, raw_sealed=True, dropped={'e': 'event type: the block names the stream'}))


# ---------------------------------------------------------------------------------------------------------------- S12 ticker (24 h rolling)
# the owner 09:47Z 23 Oct: the last traded price (Tardis derivative_ticker last_price = this stream's c), one connection, all coins.
def _p_ticker(d):
    r = {'symbol': _sym(d), 'E': _int(d, 'E'), 'O': _int(d, 'O'), 'C': _int(d, 'C'), 'F': _int(d, 'F'), 'L': _int(d, 'L'), 'n': _int(d, 'n')}
    for k in ('c', 'Q', 'p', 'P', 'w', 'o', 'h', 'l', 'v', 'q'): _px(r, k, d[k])
    return [r]

block(Block('ticker', 'binance-futures', 'P1a', '<symbol>@ticker',
    [('symbol', 'string', 's', 'the contract', '-')] + _pxcols('c', 'c', 'last traded price', 'quote') + _pxcols('Q', 'Q', 'last traded quantity', 'base')
    + _pxcols('p', 'p', 'price change over the rolling 24 h', 'quote') + _pxcols('P', 'P', 'price change percent over the rolling 24 h', 'percent')
    + _pxcols('w', 'w', 'weighted average price over the rolling 24 h', 'quote') + _pxcols('o', 'o', 'open price of the rolling 24 h', 'quote')
    + _pxcols('h', 'h', 'high price of the rolling 24 h', 'quote') + _pxcols('l', 'l', 'low price of the rolling 24 h', 'quote')
    + _pxcols('v', 'v', 'base volume of the rolling 24 h', 'base') + _pxcols('q', 'q', 'quote volume of the rolling 24 h', 'quote')
    + [('O', 'int64', 'O', 'statistics open time', 'ms'), ('C', 'int64', 'C', 'statistics close time', 'ms'),
       ('F', 'int64', 'F', 'first trade id of the 24 h', '-'), ('L', 'int64', 'L', 'last trade id of the 24 h', '-'),
       ('n', 'int64', 'n', 'number of trades of the 24 h', '-'), ('E', 'int64', 'E', 'event time', 'ms')],
    ['symbol', 'E'], _p_ticker, raw_sealed=False, dropped={'e': 'event type: the block names the stream'}))


# ---------------------------------------------------------------------------------------------------------------- S9 kline 1m (final only)
def _p_kline(d):
    k = d.get('k')
    if not isinstance(k, dict): raise ParseError('no k')
    if not k.get('x'): return []                      # an open candle is not recorded: the final one carries the minute
    r = {'symbol': _sym(d), 't_open': _int(k, 't'), 'T_close': _int(k, 'T'), 'n': _int(k, 'n'), 'E': _int(d, 'E'), 'f': _int(k, 'f'), 'L': _int(k, 'L')}
    for n in ('o', 'h', 'l', 'c', 'v', 'q', 'V', 'Q'): _px(r, n, k[n])
    return [r]

block(Block('kline1m', 'binance-futures', 'P1a', '<symbol>@kline_1m',
    [('symbol', 'string', 's', 'the contract', '-'), ('t_open', 'int64', 'k.t', 'candle open time', 'ms'), ('T_close', 'int64', 'k.T', 'candle close time', 'ms')]
    + [c for n, m in (('o', 'open'), ('h', 'high'), ('l', 'low'), ('c', 'close')) for c in _pxcols(n, 'k.' + n, m, 'quote')]
    + _pxcols('v', 'k.v', 'base volume', 'base') + _pxcols('q', 'k.q', 'quote volume', 'quote')
    + _pxcols('V', 'k.V', 'taker buy base volume', 'base') + _pxcols('Q', 'k.Q', 'taker buy quote volume', 'quote')
    + [('n', 'int64', 'k.n', 'number of trades', '-'), ('f', 'int64', 'k.f', 'first trade id of the minute (a free completeness check)', '-'),
       ('L', 'int64', 'k.L', 'last trade id of the minute (a free completeness check)', '-'), ('E', 'int64', 'E', 'event time', 'ms')],
    ['symbol', 't_open'], _p_kline, raw_sealed=True,
    dropped={'e': 'event type: the block names the stream', 'k.s': 'symbol repeated (s kept)', 'k.i': 'interval: always 1m by the subscription',
             'k.x': 'final flag: only final candles are recorded', 'k.B': 'documented as ignore'}))


# ---------------------------------------------------------------------------------------------------------------- S7 open interest (REST)
def _p_oi(d):
    r = {'symbol': _sym(d, 'symbol'), 'time': _int(d, 'time')}
    _px(r, 'oi', d['openInterest'])
    return [r]

block(Block('openInterest', 'binance-futures', 'P1a', 'REST GET /fapi/v1/openInterest',
    [('symbol', 'string', 'symbol', 'the contract', '-')] + _pxcols('oi', 'openInterest', 'open interest', 'base')
    + [('time', 'int64', 'time', 'server time of the value', 'ms')],
    ['symbol', 'time'], _p_oi, raw_sealed=True, known_at='resp_recv_ns (REST): the answer\'s arrival; req_sent_ns beside it'))


# ---------------------------------------------------------------------------------------------------------------- S8 top long/short (REST, 5 min)
def _p_ls(d):
    r = {'symbol': _sym(d, 'symbol'), 'timestamp': _int(d, 'timestamp')}
    for n, k in (('ratio', 'longShortRatio'), ('long_acc', 'longAccount'), ('short_acc', 'shortAccount')): _px(r, n, d[k])
    return [r]

block(Block('topLongShort', 'binance-futures', 'P1a', 'REST GET /futures/data/topLongShortPositionRatio?period=5m&limit=1',
    [('symbol', 'string', 'symbol', 'the contract', '-')] + _pxcols('ratio', 'longShortRatio', 'top traders long/short position ratio', 'ratio')
    + _pxcols('long_acc', 'longAccount', 'long share', 'share') + _pxcols('short_acc', 'shortAccount', 'short share', 'share')
    + [('timestamp', 'int64', 'timestamp', 'period time', 'ms')],
    ['symbol', 'timestamp'], _p_ls, raw_sealed=True, known_at='resp_recv_ns (REST)'))


# ---------------------------------------------------------------------------------------------------------------- S5 depth snapshot (REST)
def _p_snap(d):
    r = {'symbol': _sym(d, 'symbol'), 'lastUpdateId': _int(d, 'lastUpdateId'), 'E': _int(d, 'E'), 'T': _int(d, 'T')}
    _levels(r, 'b', d.get('bids')); _levels(r, 'a', d.get('asks'))
    return [r]

block(Block('depthSnapshot', 'binance-futures', 'P1a', 'REST GET /fapi/v1/depth?symbol=&limit=1000 (weight 20)',
    [('symbol', 'string', 'symbol', 'the contract (set by the REST lane from the request; the answer does not carry it)', '-'),
     ('lastUpdateId', 'int64', 'lastUpdateId', 'the book state id: diffs with u >= it continue this snapshot', '-'),
     ('E', 'int64', 'E', 'message output time', 'ms'), ('T', 'int64', 'T', 'transaction time', 'ms')]
    + [(s + c, t, f, m, u) for s, f in (('b', 'bids'), ('a', 'asks')) for c, t, m, u in
       (('_px_m', 'list<int64>', 'price levels: decimal mantissas', 'quote'), ('_px_e', 'list<int8>', 'price levels: powers of ten', '-'),
        ('_q_m', 'list<int64>', 'quantities: decimal mantissas', 'base'), ('_q_e', 'list<int8>', 'quantities: powers of ten', '-'))],
    ['symbol', 'lastUpdateId'], _p_snap, raw_sealed=False, known_at='resp_recv_ns (REST); requested at start and on a broken chain'))


# ---------------------------------------------------------------------------------------------------------------- S11 Deribit DVOL
def _p_dvol(d):
    p = d.get('params') or {}; x = p.get('data') or {}
    if 'volatility' not in x: return []
    r = {'index_name': str(x.get('index_name') or ''), 'timestamp': int(x['timestamp'])}
    _px(r, 'vol', x['volatility'])
    return [r]

block(Block('dvol', 'deribit', 'P1a', 'deribit_volatility_index.<btc_usd|eth_usd>',
    [('index_name', 'string', 'params.data.index_name', 'btc_usd or eth_usd', '-')] + _pxcols('vol', 'params.data.volatility', 'DVOL implied volatility index', 'pct')
    + [('timestamp', 'int64', 'params.data.timestamp', 'index time', 'ms')],
    ['index_name', 'timestamp'], _p_dvol, raw_sealed=True,
    dropped={'jsonrpc': 'protocol word', 'method': 'protocol word (subscription)', 'params.channel': 'the subscription name (index_name kept)'}))


def _paths(d, pre=''):
    out = set()
    for k, v in d.items():
        p = pre + k
        if isinstance(v, dict): out |= _paths(v, p + '.')
        else: out.add(p)
    return out


# ---------------------------------------------------------------------------------------------------------------- P1b Hyperliquid (LIVE4, 23 Oct 2026)
# The owner, 23 Oct 05:07Z: the recorder records everything the build needs, Hyperliquid too. One public websocket
# (wss://api.hyperliquid.xyz/ws), subscriptions per coin. Coin names are Hyperliquid's (BTC, kPEPE); 'symbol' holds that name.
def _p_hl_trade(d):
    r = {'symbol': _sym(d, 'coin'), 'side': str(d.get('side') or ''), 'T': _int(d, 'time'), 'tid': _int(d, 'tid'), 'hash': str(d.get('hash') or '')}
    if r['side'] not in ('A', 'B'): raise ParseError('side %r' % r['side'])
    u = d.get('users')
    if not (isinstance(u, list) and len(u) == 2): raise ParseError('users')
    r['buyer'], r['seller'] = str(u[0]), str(u[1])
    _px(r, 'px', d['px']); _px(r, 'sz', d['sz'])
    return [r]

block(Block('hl_trade', 'hyperliquid', 'P1b', '{"type": "trades", "coin": C}',
    [('symbol', 'string', 'coin', 'the Hyperliquid coin name', '-'), ('side', 'string', 'side', 'aggressor: B = buy, A = sell', '-')]
    + _pxcols('px', 'px', 'fill price', 'USD') + _pxcols('sz', 'sz', 'fill size', 'base')
    + [('T', 'int64', 'time', 'fill time', 'ms'), ('tid', 'int64', 'tid', 'trade id (unique, not gap-free)', '-'),
       ('hash', 'string', 'hash', 'the transaction hash', '-'), ('buyer', 'string', 'users[0]', 'the buyer address', '-'),
       ('seller', 'string', 'users[1]', 'the seller address', '-')],
    ['symbol', 'tid'], _p_hl_trade, raw_sealed=False, dropped={'users': 'kept as buyer and seller'}))


def _p_hl_ctx(d):
    c = d.get('ctx')
    if not isinstance(c, dict): raise ParseError('no ctx')
    r = {'symbol': _sym(d, 'coin'), 'T': None}                              # no exchange time: T = our receive ms (set by the receiver)
    for n, k in (('funding', 'funding'), ('oi', 'openInterest'), ('mark', 'markPx'), ('oracle', 'oraclePx'), ('prev_day', 'prevDayPx')):
        _px(r, n, c[k])
    for n, k in (('day_ntl_vlm', 'dayNtlVlm'), ('day_base_vlm', 'dayBaseVlm')):   # text: 20+ significant digits overflow an int64 mantissa
        r[n] = str(c[k])
        if not r[n].replace('.', '', 1).lstrip('-').isdigit(): raise ParseError('not a plain decimal: %r' % r[n])
    for n, k in (('mid', 'midPx'), ('premium', 'premium')):
        if c.get(k) is None: r[n + '_m'] = r[n + '_e'] = None
        else: _px(r, n, c[k])
    ip = c.get('impactPxs')
    if isinstance(ip, list) and len(ip) == 2: _px(r, 'impact_bid', ip[0]); _px(r, 'impact_ask', ip[1])
    else: r['impact_bid_m'] = r['impact_bid_e'] = r['impact_ask_m'] = r['impact_ask_e'] = None
    return [r]

block(Block('hl_ctx', 'hyperliquid', 'P1b', '{"type": "activeAssetCtx", "coin": C}',
    [('symbol', 'string', 'coin', 'the Hyperliquid coin name', '-')]
    + _pxcols('funding', 'ctx.funding', 'funding rate per hour', 'rate') + _pxcols('oi', 'ctx.openInterest', 'open interest', 'base')
    + _pxcols('mark', 'ctx.markPx', 'mark price', 'USD') + _pxcols('oracle', 'ctx.oraclePx', 'oracle price', 'USD')
    + _pxcols('mid', 'ctx.midPx', 'book mid price (null when no book)', 'USD') + _pxcols('premium', 'ctx.premium', 'premium of mark over oracle', 'rate')
    + _pxcols('impact_bid', 'ctx.impactPxs[0]', 'impact bid price', 'USD') + _pxcols('impact_ask', 'ctx.impactPxs[1]', 'impact ask price', 'USD')
    + _pxcols('prev_day', 'ctx.prevDayPx', 'price 24 h ago', 'USD')
    + [('day_ntl_vlm', 'string', 'ctx.dayNtlVlm', '24 h notional volume, the exact text (too many digits for a mantissa)', 'USD'),
       ('day_base_vlm', 'string', 'ctx.dayBaseVlm', '24 h base volume, the exact text', 'base')]
    + [('T', 'int64', '-', 'our receive time in ms (the message has no exchange time)', 'ms')],
    ['symbol', 'T'], _p_hl_ctx, raw_sealed=False, known_at='recv_wall_ns (no exchange time in the message)',
    dropped={'ctx.impactPxs': 'kept as impact_bid and impact_ask'}))


def _p_hl_book(d):
    r = {'symbol': _sym(d, 'coin'), 'T': _int(d, 'time')}
    lv = d.get('levels')
    if not (isinstance(lv, list) and len(lv) == 2): raise ParseError('levels')
    for side, rows in (('bid', lv[0]), ('ask', lv[1])):
        pm, pe, sm, se, nn = [], [], [], [], []
        for x in rows:
            a, b = dec(x['px']); c, e = dec(x['sz']); pm.append(a); pe.append(b); sm.append(c); se.append(e); nn.append(int(x.get('n') or 0))
        r[side + '_px_m'], r[side + '_px_e'], r[side + '_sz_m'], r[side + '_sz_e'], r[side + '_n'] = pm, pe, sm, se, nn
    return [r]

block(Block('hl_book', 'hyperliquid', 'P1b', '{"type": "l2Book", "coin": C}',
    [('symbol', 'string', 'coin', 'the Hyperliquid coin name', '-'), ('T', 'int64', 'time', 'book time', 'ms')]
    + [(s + f, t, 'levels[%d][].%s' % (i, k), '%s levels, best first: %s' % (s, m), u) for i, s in ((0, 'bid'), (1, 'ask'))
       for f, t, k, m, u in (('_px_m', 'list<int64>', 'px', 'price mantissa', 'USD'), ('_px_e', 'list<int8>', 'px', 'price power of ten', '-'),
                             ('_sz_m', 'list<int64>', 'sz', 'size mantissa', 'base'), ('_sz_e', 'list<int8>', 'sz', 'size power of ten', '-'),
                             ('_n', 'list<int64>', 'n', 'orders at the level', '-'))],
    ['symbol', 'T'], _p_hl_book, raw_sealed=False, dropped={'levels': 'kept as the bid_* and ask_* lists'}))


def _p_hl_bbo(d):
    r = {'symbol': _sym(d, 'coin'), 'T': _int(d, 'time')}
    b = d.get('bbo')
    if not (isinstance(b, list) and len(b) == 2): raise ParseError('bbo')
    for side, x in (('bid', b[0]), ('ask', b[1])):            # a side with no order is null: all its columns are null, never a zero
        if x is None:
            r[side + '_px_m'] = r[side + '_px_e'] = r[side + '_sz_m'] = r[side + '_sz_e'] = r[side + '_n'] = None
            continue
        r[side + '_px_m'], r[side + '_px_e'] = dec(x['px']); r[side + '_sz_m'], r[side + '_sz_e'] = dec(x['sz']); r[side + '_n'] = int(x.get('n') or 0)
    return [r]

block(Block('hl_bbo', 'hyperliquid', 'P1b', '{"type": "bbo", "coin": C}',
    [('symbol', 'string', 'coin', 'the Hyperliquid coin name', '-'), ('T', 'int64', 'time', 'block time', 'ms')]
    + [(s + f, t, 'bbo[%d].%s' % (i, k), 'best %s: %s' % (s, m), u) for i, s in ((0, 'bid'), (1, 'ask'))
       for f, t, k, m, u in (('_px_m', 'int64', 'px', 'price mantissa', 'USD'), ('_px_e', 'int8', 'px', 'price power of ten', '-'),
                             ('_sz_m', 'int64', 'sz', 'size mantissa', 'base'), ('_sz_e', 'int8', 'sz', 'size power of ten', '-'),
                             ('_n', 'int64', 'n', 'orders at the level', '-'))],
    ['symbol', 'T'], _p_hl_bbo, raw_sealed=False, dropped={'bbo': 'kept as the bid_* and ask_* columns'}))


def unlisted(stream, item):
    """the field paths of one message that the block neither keeps nor lists as dropped (R4): the receiver counts them per stream in
    the health file, so a field the exchange adds is seen the same day; its bytes are in the raw column meanwhile."""
    b = BLOCKS[stream]
    return sorted(_paths(item) - b.parsed_fields() - set(b.dropped))


def loads(raw):
    """one frame's JSON with every JSON NUMBER kept as its TEXT (so a numeric field such as Deribit's volatility stays exact), the
    combined-stream envelope {'stream':..,'data':..} removed. Returns a dict, or a list for a batched frame."""
    d = json.loads(raw, parse_float=str, parse_int=str)
    if isinstance(d, dict) and 'data' in d and 'stream' in d: d = d['data']
    return d


def parse(stream, raw):
    """one frame of a known stream -> rows (dicts). Unknown stream: KeyError. A bad message: ParseError (the receiver counts it, keeps the raw)."""
    b = BLOCKS[stream]
    d = loads(raw)
    items = d if isinstance(d, list) else [d]
    out = []
    for it in items:
        try:
            rows = b.parse(it)
        except (KeyError, TypeError) as e:
            raise ParseError('%s: %r' % (stream, e))
        out.extend(rows)
    return out
