"""feed_v16_restrefill (team/FEED, TEST build of FEED_SCOPE_ARCH_V1_6 d033fe8e s6 rows kline 1m, ratios S10-S13, DVOL; B02, B10; 26 Oct 2026).

THE SMALL REST REFILLS of the REFILL lane, one function per source, all the same shape: given the points the live record HAS for one
series and one UTC hour, list the points it should have, ask the venue's history endpoint for that hour, keep only the missing points,
and return {'rows', 'unfillable', 'open'}:
  - rows: exact decimals (the source's decimal TEXT, never a float), src = kline_rest_fill / ratio_hist / dvol_rest_ohlc,
    recv_wall_ns None, feed_known_ns = the answer time; they go to hour=<HH>.refill (FINAL-only, never AS_KNOWN).
  - unfillable: points the venue answered for but did not return (reason rest_missing).
  - open: points not asked yet or refused (HTTP error): retried; the deadline turns them into kline_deadline / ratio_deadline /
    dvol_deadline (feed_v16_final).
Sources: Binance /fapi/v1/klines (1m, limit 1500), /futures/data/<ratio>?period=5m (last 30 days only), Deribit
public/get_volatility_index_data resolution 1 (one OHLC candle per second, its own catalog row, never called a websocket tick).
Requests go through an injected get_json(url) (the signed REST lane on the Mac; tests inject answers). Stdlib only."""
import json, time
import feed_v16_blocks_ratios as RB

B = RB.B
HOUR_MS = 3600 * 1000
KLINE_URL = '/fapi/v1/klines?symbol=%s&interval=1m&startTime=%d&endTime=%d&limit=1500'
RATIO_PATH = dict(RB.PATHS, topLongShort='/futures/data/topLongShortPositionRatio?symbol=%s&period=5m&limit=1')
DVOL_URL = 'https://www.deribit.com/api/v2/public/get_volatility_index_data?currency=%s&start_timestamp=%d&end_timestamp=%d&resolution=1'
RATIO_DAYS = 30


class HttpError(Exception):
    pass


def expected(hour_start_ms, step_ms):
    return list(range(hour_start_ms, hour_start_ms + HOUR_MS, step_ms))


def _result(want, got_rows, key, answered, known, src):
    have = {r[key] for r in got_rows}; seen = set(); rows = []
    for r in got_rows:                                                      # one row per point (pages can overlap)
        if r[key] in want and r[key] not in seen: seen.add(r[key]); rows.append(dict(r, src=src, recv_wall_ns=None, feed_known_ns=known))
    rows.sort(key=lambda r: r[key])
    left = sorted(set(want) - have)
    return {'rows': rows, 'unfillable': [(t, 'rest_missing') for t in left] if answered else [], 'open': [] if answered else left}


def kline_refill(symbol, hour_start_ms, have, get_json, clock_ns=time.time_ns):
    want = set(expected(hour_start_ms, 60000)) - set(have)
    if not want: return {'rows': [], 'unfillable': [], 'open': []}
    try: ans = get_json(KLINE_URL % (symbol, min(want), max(want) + 59999))
    except HttpError: return _result(want, [], 't_open', False, None, 'kline_rest_fill')
    known = clock_ns(); rows = []
    for k in ans:
        r = {'symbol': symbol, 't_open': int(k[0]), 'T_close': int(k[6]), 'n': int(k[8]), 'E': None, 'f': None, 'L': None}
        for n, i in (('o', 1), ('h', 2), ('l', 3), ('c', 4), ('v', 5), ('q', 7), ('V', 9), ('Q', 10)): B._px(r, n, k[i])
        if r['T_close'] < known // 10**6: rows.append(r)                    # a minute still open at answer time is not a final candle
    return _result(want, rows, 't_open', True, known, 'kline_rest_fill')


def ratio_refill(stream, symbol, hour_start_ms, have, get_json, now_ms, clock_ns=time.time_ns):
    want = set(expected(hour_start_ms, 300000)) - set(have)
    if not want: return {'rows': [], 'unfillable': [], 'open': []}
    if hour_start_ms < now_ms - RATIO_DAYS * 86400 * 1000:                  # beyond the venue's 30 days: nothing can be asked
        return {'rows': [], 'unfillable': [(t, 'rest_missing') for t in sorted(want)], 'open': []}
    url = RATIO_PATH[stream].replace('&limit=1', '') % symbol + '&startTime=%d&endTime=%d&limit=500' % (min(want), max(want))
    try: ans = get_json(url)
    except HttpError: return _result(want, [], 'timestamp', False, None, 'ratio_hist')
    known = clock_ns(); body = json.dumps(ans)
    rows = RB.parse_for_request(stream, body, symbol) if stream in RB.STREAMS else B.parse(stream, body)
    if stream not in RB.STREAMS and any(r['symbol'] != symbol for r in rows): raise B.ParseError('%s: answer for another symbol' % stream)
    return _result(want, rows, 'timestamp', True, known, 'ratio_hist')


def dvol_refill(currency, hour_start_ms, have, get_text, clock_ns=time.time_ns):
    """get_text(url) -> the raw JSON text (parsed here with parse_float=str so the decimals stay exact). Follows continuation."""
    want = set(expected(hour_start_ms, 1000)) - set(have)
    if not want: return {'rows': [], 'unfillable': [], 'open': []}
    start, end = min(want), max(want); rows = []; known = None
    while True:
        try: d = json.loads(get_text(DVOL_URL % (currency, start, end)), parse_float=str, parse_int=str)
        except HttpError: return _result(want, [], 'timestamp', False, None, 'dvol_rest_ohlc')
        known = clock_ns(); res = d['result']
        for ts, o, h, l, c in res['data']:
            r = {'index_name': currency.lower() + '_usd', 'timestamp': int(ts)}
            for n, x in (('open', o), ('high', h), ('low', l), ('close', c)): B._px(r, n, x)
            rows.append(r)
        cont = res.get('continuation')
        if cont in (None, 'null') or int(cont) <= start: break
        end = int(cont)                                                     # Deribit pages backwards from end_timestamp
    return _result(want, rows, 'timestamp', True, known, 'dvol_rest_ohlc')
