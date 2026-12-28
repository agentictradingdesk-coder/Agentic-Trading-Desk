"""collectors_scenario_v1.py (news_feed V1.2, LIVE4 31 Oct 2026): the collectors' part of the change and refactor gate (ARCHITECTURE.md
section 12.4): every collector of the real source list (48 sources, all 13 'how's, the aggregator's own included) is built by the
edition's own make_collectors and called 4 rounds on a PLANTED NETWORK: urllib.request.urlopen answers from a seeded table keyed by the
URL (the query string of the Federal Register's dated URL ignored), so the old and the new edition get the same bytes in the same order.
Rounds: (1) plain answers; (2) gzip answers with an ETag and Last-Modified; (3) 304 Not Modified where a validator was sent, else a
changed page; (4) failures: HTTP 429, HTTP 500, an answer that is not JSON, an empty answer, by source. Each answer (rows, a list, or the
error's type and words) and every file written under the root (the raw calendar pages) go into the output folder; equality_gate_v1.py
compares the folders of two editions.
usage: python3 -B collectors_scenario_v1.py <code folder> <module: collectors_v1 | l2_collectors> <aggregator.py> <new empty out folder>"""
import email.message
import gzip
import io
import json
import os
import random
import sys
import urllib.error
import urllib.request

IMPL, MODULE, AGG, OUT = sys.argv[1:5]
HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = os.path.join(os.path.dirname(HERE), 'code', 'SOURCES_NEWS_V1.tsv')
NOW_US = 1793404800 * 1_000_000            # 2026-10-30T00:00:00Z (the collectors use now_us only for the calendar page's day)
ROUND = {'n': 1}
CALLS = {}


def key(url):
    return url.split('?')[0] if 'federalregister' in url else url


def body_for(url, rnd, k):
    """a seeded answer for this URL in this round: (status, bytes, headers)"""
    r = random.Random('%s|%d|%d' % (key(url), rnd, k))
    n = r.randint(1, 4)
    if 'exchangeInfo' in url:
        b = {'symbols': [{'symbol': 'S%dUSDT' % i, 'status': r.choice(['TRADING', 'SETTLING']), 'contractType': 'PERPETUAL',
                          'deliveryDate': 4133404800000, 'onboardDate': 1569398400000 + i, 'quoteAsset': 'USDT', 'marginAsset': 'USDT'}
                         for i in range(n + 2)] + [{'status': 'NO SYMBOL'}]}
    elif 'fundingInfo' in url:
        b = [{'symbol': 'S%dUSDT' % i, 'fundingIntervalHours': r.choice([4, 8]), 'adjustedFundingRateCap': '0.02'} for i in range(n)]
    elif 'hyperliquid' in url:
        b = {'universe': [{'name': 'C%d' % i, 'szDecimals': i % 4, 'maxLeverage': r.choice([3, 10, 40]), 'isDelisted': r.choice([True, None])}
                          for i in range(n + 1)]}
    elif 'coinbase' in url:
        b = [{'id': 'P%d-USD' % i, 'status': 'online', 'trading_disabled': r.choice([False, True]), 'quote_currency': 'USD'} for i in range(n)]
    elif 'bybit' in url:
        b = {'result': {'list': [{'title': 'Bybit %d' % i, 'url': 'https://announcements.bybit.com/a/%d' % i,
                                  'publishTime': 1793400000000 + i * 1000 if i % 3 else None, 'dateTimestamp': 1793300000000,
                                  'type': {'key': 'new_crypto'} if i % 2 else 'x', 'tags': ['Spot', 'Listing'] if i % 2 else [],
                                  'description': 'desc %d' % i} for i in range(n)]}}
    elif 'okx' in url:
        b = {'data': [{'details': [{'title': 'OKX %d' % i, 'url': 'https://www.okx.com/help/%d' % i,
                                    'pTime': str(1793400000000 + i) if i % 2 else 1793400000000, 'annType': 'announcements-new-listings'}
                                   for i in range(n)]}]}
    elif 'upbit' in url:
        b = {'success': True, 'data': {'notices': [{'id': 100 + i, 'title': 'Upbit %d' % i,
                                                    'first_listed_at': '2026-10-29T10:0%d:00+09:00' % i} for i in range(n)]}}
    elif 'gdelt' in url:
        b = None
        txt = ''.join('%d %s http://data.gdeltproject.org/gdeltv2/2026103000%02d00.export.CSV.zip\n' % (1000 + i, 'ab' * 8, i * 15)
                      for i in range(n)) + 'bad line\n'
        return 200, txt.encode(), {}
    elif 'binance.com/bapi' in url:
        page = int(url.rsplit('pageNo=', 1)[1])
        arts = [] if page > 1 else [{'releaseDate': 1793400000000 + i * 60000, 'title': 'Binance Will List X%d' % i, 'code': 'c%d' % i}
                                     for i in range(n)]
        b = {'data': {'catalogs': [{'articles': arts}]}}
    elif 'kucoin' in url:
        page = int(url.split('currentPage=')[1])
        b = {'data': {'items': [] if page > 1 else [{'cTime': 1793400000000 + i, 'annType': ['latest-announcements'],
                                                       'annTitle': 'KuCoin %d' % i, 'annUrl': 'https://www.kucoin.com/a/%d' % i}
                                                      for i in range(n)]}}
    elif 'treasury.gov/news-data' in url:
        b = [{'datetime': '2026-10-29T1%d:00:00Z' % i, 'title': 'Treasury %d' % i, 'url': '/news/press-releases/sb%d' % i} for i in range(n)]
    elif 'federalregister' in url:
        b = {'results': [{'publication_date': '2026-10-30', 'type': 'Rule', 'title': 'Rule %d' % i,
                          'html_url': 'https://www.federalregister.gov/d/%d' % i} for i in range(n - 1)]}
    elif 'newyorkfed' in url:
        b = {'repo': {'operations': [{'operationDate': '2026-10-2%d' % i, 'operationType': 'Repo', 'operationId': 'RP%d' % i,
                                      'auctionStatus': 'Results'} for i in range(n)]}}
    elif any(s in url for s in ('bls.gov', 'bea.gov', 'census.gov', 'fomccalendars', 'calendars/mgcgc', 'boj.or.jp')):
        return 200, ('<html><body>calendar %s round %d %d</body></html>' % (url, rnd, r.randint(0, 2))).encode(), {}
    else:                                                       # every RSS feed
        items = ''.join('<item><title><![CDATA[%s headline %d]]></title><link>https://news.example.com/2026/10/%02d/story-%d/?utm_source=rss</link>%s</item>'
                        % (key(url)[8:30], i, 20 + i, i, '' if i % 3 == 2 else '<pubDate>Thu, 29 Oct 2026 1%d:00:00 GMT</pubDate>' % i)
                        for i in range(n + 1))
        return 200, ('<?xml version="1.0"?><rss><channel>%s</channel></rss>' % items).encode(), {}
    return 200, json.dumps(b).encode(), {}


class Resp(io.BytesIO):
    def __init__(self, raw, headers):
        super().__init__(raw)
        self.headers = email.message.Message()
        for k, v in headers.items():
            self.headers[k] = v

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()
        return False


def fake_urlopen(req, timeout=None, **kw):
    url = req.full_url if isinstance(req, urllib.request.Request) else str(req)
    k = CALLS[key(url)] = CALLS.get(key(url), 0) + 1
    rnd = ROUND['n']
    h = dict(req.header_items()) if isinstance(req, urllib.request.Request) else {}
    st, raw, hd = body_for(url, rnd, k)
    if rnd == 4:
        x = random.Random('fail|%s' % key(url)).random()
        if x < 0.25:
            raise urllib.error.HTTPError(url, 429, 'Too Many Requests', email.message.Message(), None)
        if x < 0.45:
            raise urllib.error.HTTPError(url, 500, 'Internal Server Error', email.message.Message(), None)
        if x < 0.65:
            raw = b'<html>not json</html>'
        elif x < 0.8:
            raw = b''
    if rnd in (2, 3):
        hd = dict(hd, **{'ETag': '"e1"', 'Last-Modified': 'Thu, 29 Oct 2026 10:00:00 GMT'})
        if rnd == 3 and ('If-none-match' in h or 'If-None-Match' in h):
            raise urllib.error.HTTPError(url, 304, 'Not Modified', email.message.Message(), None)
        if rnd == 2:
            raw = gzip.compress(raw, mtime=0); hd['Content-Encoding'] = 'gzip'
    return Resp(raw, hd)


def answer(fn):
    try:
        v = fn(NOW_US)
        return {'ok': v}
    except Exception as e:
        return {'error': type(e).__name__, 'words': str(e)[:200], 'code': getattr(e, 'code', None)}


def main():
    urllib.request.urlopen = fake_urlopen
    sys.path.insert(0, IMPL)
    mod = __import__(MODULE)
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'code'))
    os.makedirs(OUT)
    root = os.path.join(OUT, 'root'); os.makedirs(root)
    with open(SOURCES, encoding='utf-8') as f:
        lines = [l.rstrip('\n') for l in f if l.strip() and not l.startswith('#')]
    head = lines[0].split('\t'); sources = []
    for l in lines[1:]:
        s = dict(zip(head, l.split('\t')))
        for k in ('poll_s', 'big', 'silence_s', 'timeout_s'):
            s[k] = int(s[k])
        sources.append(s)
    cols = mod.make_collectors(sources, AGG, '41bc350b2e766a8e', root)
    res = {}
    for rnd in (1, 2, 3, 4):
        ROUND['n'] = rnd
        for s in sources:
            res['%d %s' % (rnd, s['name'])] = answer(cols[s['name']])
    with open(os.path.join(OUT, 'answers.json'), 'w') as g:
        json.dump(res, g, sort_keys=True, indent=0, default=str)
    oks = sum(1 for v in res.values() if 'ok' in v)
    print('COLLECTORS %s %d answers, %d ok, %d errors' % (MODULE, len(res), oks, len(res) - oks))


main()
