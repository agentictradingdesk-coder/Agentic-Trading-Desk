"""feed_v16_blocks_ratios (team/FEED, TEST build of FEED_SCOPE_ARCH_V1_6 d033fe8e, D5 / O6; 26 Oct 2026).

THREE NEW POLLED BLOCKS, added beside the signed feed_v2_blocks (imported unchanged; new blocks, never an edit to one):
  S11 topLongShortAccount    GET /futures/data/topLongShortAccountRatio?symbol=&period=5m&limit=1
  S12 globalLongShortAccount GET /futures/data/globalLongShortAccountRatio?symbol=&period=5m&limit=1
  S13 takerLongShort         GET /futures/data/takerlongshortRatio?symbol=&period=5m&limit=1
O6 (Mac, 26 Oct ~11:45Z): all three answer HTTP 200 with no key. S11/S12 rows carry symbol, longAccount, longShortRatio, shortAccount,
timestamp. S13 rows carry buySellRatio, buyVol, sellVol, timestamp and NO symbol: the symbol comes from the request (parse_for_request).
S13's newest period was one 5 minute period behind S11/S12 at the call: the row's own timestamp is kept, nothing is shifted.
Numbers stay exact (mantissa, power of ten) like every signed block. Importing this module registers the blocks in feed_v2_blocks.BLOCKS
of THIS process only; no signed file changes and nothing runs until sign-off and the owner's install."""
import os, sys

sys.path.insert(0, os.environ.get('FEED_SIGNED_CODE', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code')))
import feed_v2_blocks as B

PERIOD = '5m'
STREAMS = ('topLongShortAccount', 'globalLongShortAccount', 'takerLongShort')
PATHS = {
    'topLongShortAccount': '/futures/data/topLongShortAccountRatio?symbol=%s&period=5m&limit=1',
    'globalLongShortAccount': '/futures/data/globalLongShortAccountRatio?symbol=%s&period=5m&limit=1',
    'takerLongShort': '/futures/data/takerlongshortRatio?symbol=%s&period=5m&limit=1',
}
EVENT_FIELD = {s: 'timestamp' for s in STREAMS}      # the exchange time column (the signed recv/seal maps hold 'topLongShort': 'timestamp')
SILENT_EXEMPT = STREAMS                              # polled: silence is judged by the poll, not by the stream


def _p_account(d):
    r = {'symbol': B._sym(d, 'symbol'), 'timestamp': B._int(d, 'timestamp')}
    for n, k in (('ratio', 'longShortRatio'), ('long_acc', 'longAccount'), ('short_acc', 'shortAccount')): B._px(r, n, d[k])
    return [r]


def _p_taker(d):
    if 'symbol' in d: raise B.ParseError('takerLongShort: unexpected symbol field (O6 says none; check the endpoint)')
    r = {'symbol': None, 'timestamp': B._int(d, 'timestamp')}
    for n, k in (('ratio', 'buySellRatio'), ('buy_vol', 'buyVol'), ('sell_vol', 'sellVol')): B._px(r, n, d[k])
    return [r]


def _account_cols(who):
    return ([('symbol', 'string', 'symbol', 'the contract', '-')]
            + B._pxcols('ratio', 'longShortRatio', who + ' long/short account ratio', '-')
            + B._pxcols('long_acc', 'longAccount', who + ' share of accounts net long', '-')
            + B._pxcols('short_acc', 'shortAccount', who + ' share of accounts net short', '-')
            + [('timestamp', 'int64', 'timestamp', 'period start time', 'ms')])


for _s, _who in (('topLongShortAccount', 'top trader'), ('globalLongShortAccount', 'all accounts')):
    if _s not in B.BLOCKS:
        B.block(B.Block(_s, 'binance-futures', 'P1b', 'REST GET ' + PATHS[_s].split('?')[0] + '?period=5m&limit=1', _account_cols(_who),
                        ['symbol', 'timestamp'], _p_account, raw_sealed=True, known_at='resp_recv_ns (REST)'))
if 'takerLongShort' not in B.BLOCKS:
    B.block(B.Block('takerLongShort', 'binance-futures', 'P1b', 'REST GET /futures/data/takerlongshortRatio?period=5m&limit=1',
                    [('symbol', 'string', '-', 'the contract, FROM THE REQUEST (the answer has no symbol, O6)', '-')]
                    + B._pxcols('ratio', 'buySellRatio', 'taker buy volume / taker sell volume', '-')
                    + B._pxcols('buy_vol', 'buyVol', 'taker buy volume in the period', 'base')
                    + B._pxcols('sell_vol', 'sellVol', 'taker sell volume in the period', 'base')
                    + [('timestamp', 'int64', 'timestamp', 'period start time', 'ms')],
                    ['symbol', 'timestamp'], _p_taker, raw_sealed=True, known_at='resp_recv_ns (REST)'))


def parse_for_request(stream, raw, req_symbol):
    """one REST answer for ONE requested symbol -> rows. S13: symbol filled from the request. S11/S12: a row whose symbol is not the
    requested one is a ParseError (never stored under the wrong coin). The Poller twin calls this instead of B.parse for these streams."""
    if stream not in STREAMS: raise KeyError(stream)
    if not isinstance(req_symbol, str) or not req_symbol: raise B.ParseError('no request symbol')
    rows = B.parse(stream, raw)
    for r in rows:
        if r['symbol'] is None: r['symbol'] = req_symbol
        elif r['symbol'] != req_symbol: raise B.ParseError('%s: answer symbol %r for request %r' % (stream, r['symbol'], req_symbol))
    return rows
