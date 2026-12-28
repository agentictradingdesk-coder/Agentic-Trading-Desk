"""l2_net.py (news_feed V1.2, LIVE4 31 Oct 2026): LAYER 2, THE ONLY CODE OF THE TOOL THAT TOUCHES THE NETWORK (ARCH_NEWS_FEED_V2 sec 2,
3), and only when the process (news_feed.py main) runs it: the tests inject their own collectors.
Every collector is callable(now_us) and returns, for announcement, desk, policy, calendar and GDELT-time sources, a list of dicts
{published (ISO text or ''), title, link, time_conf (PUBLISHER, DATE_ONLY, NONE), symbols, summary}; for list sources (kind list_diff)
the whole list {symbol: {field: value}}. A collector RAISES to say the poll failed (an HTTP error, a timeout, an answer that does not parse,
an empty answer from a source that always has items).
  list sources: binance_futures (fapi exchangeInfo), binance_funding (fapi fundingInfo), hyperliquid (POST info meta), coinbase_products.
  venue announcements: bybit, okx, upbit.
  calendar_raw: the official calendar page kept raw under <root>/raw/calendars/<name>/<D>_<sha16>.html (written whole: the input record);
        one row when the page changes (title '<name> calendar page <sha16>'); tool 2 parses it.
  gdelt_time: GDELT lastupdate.txt, the time of the newest batch only; one row per new batch (published = the batch's own stamp).
  ntp_offset_ms: our clock minus an NTP server's (sec 6, read once an hour).
The aggregator's own collectors (rss, binance, kucoin, treasury, fedreg, nyfed) are loaded by l2_collectors.py.
Network manners (sec 2): timeout from the source row (10 s), gzip, conditional GET (ETag / If-Modified-Since) where offered, at most 100 KB/s
for the whole process; backoff on 429 and 5xx is the feed's (the error's .code).
Each function is the V1.1 function of the same name (collectors_v1.py 17a6be49d8a98d30), moved. Imports layer 0 only."""
import datetime
import gzip
import json
import os
import re
import socket
import struct
import threading
import time
import urllib.error
import urllib.request

from l0_base import UTC, sha16_bytes, write_whole_bytes

UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) volat-forensics/1.0 news_feed', 'Accept-Encoding': 'gzip'}
MAX_BYTES_S = 100 * 1024
FUTURES_FIELDS = ('status', 'contractType', 'deliveryDate', 'onboardDate', 'underlyingType', 'quoteAsset', 'marginAsset')
FUNDING_FIELDS = ('fundingIntervalHours', 'adjustedFundingRateCap', 'adjustedFundingRateFloor')
HL_FIELDS = ('szDecimals', 'maxLeverage', 'onlyIsolated', 'isDelisted', 'marginTableId')
COINBASE_FIELDS = ('status', 'trading_disabled', 'cancel_only', 'post_only', 'limit_only', 'auction_mode', 'quote_currency')
GDELT_TS = re.compile(r'/(\d{14})\.')


class EmptyAnswer(Exception):
    pass


def iso_ms(ms):
    return datetime.datetime.fromtimestamp(ms / 1000.0, UTC).strftime('%Y-%m-%dT%H:%M:%SZ')


# ------------------------------------------------------------------ one fetch for every collector of this file
class Net:
    """GET/POST with gzip, conditional GET, a byte budget (100 KB/s for the whole process) and counters"""

    def __init__(self, max_bytes_s=MAX_BYTES_S):
        self.max = max_bytes_s; self.lock = threading.Lock(); self.window = []; self.etag = {}; self.bytes = {}

    def _pace(self, n):
        with self.lock:
            now = time.time()
            self.window = [(t, b) for t, b in self.window if now - t < 1.0]
            used = sum(b for _, b in self.window)
            self.window.append((now, n))
        if used + n > self.max:
            time.sleep(min(5.0, (used + n - self.max) / float(self.max)))

    def fetch(self, name, url, timeout=10, body=None, cond=True):
        h = dict(UA)
        if cond and url in self.etag:
            et, lm, last = self.etag[url]
            if et:
                h['If-None-Match'] = et
            if lm:
                h['If-Modified-Since'] = lm
        data = None
        if body is not None:
            data = body.encode('utf-8'); h['Content-Type'] = 'application/json'
        req = urllib.request.Request(url, data=data, headers=h, method='POST' if body is not None else 'GET')
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read(); enc = r.headers.get('Content-Encoding', ''); et = r.headers.get('ETag'); lm = r.headers.get('Last-Modified')
        except urllib.error.HTTPError as e:
            if e.code == 304 and url in self.etag:
                return self.etag[url][2]                                  # not modified: the last body
            raise
        self._pace(len(raw))
        self.bytes[name] = self.bytes.get(name, 0) + len(raw)
        if enc == 'gzip':
            raw = gzip.decompress(raw)
        if cond and (et or lm):
            self.etag[url] = (et, lm, raw)
        return raw


NET = Net()


def _json(raw):
    try:
        return json.loads(raw)
    except ValueError as e:
        raise ValueError('answer is not JSON: %s' % e)


# ------------------------------------------------------------------ list sources (sec 3)
def binance_futures(src):
    def f(now_us):
        d = _json(NET.fetch(src['name'], src['url'], src['timeout_s']))
        syms = d.get('symbols') if isinstance(d, dict) else None
        if not syms:
            raise EmptyAnswer('no symbols')
        return {s['symbol']: {k: s.get(k) for k in FUTURES_FIELDS if k in s} for s in syms if s.get('symbol')}
    return f


def binance_funding(src):
    def f(now_us):
        d = _json(NET.fetch(src['name'], src['url'], src['timeout_s']))
        if not isinstance(d, list) or not d:
            raise EmptyAnswer('no funding rows')
        return {s['symbol']: {k: s.get(k) for k in FUNDING_FIELDS if k in s} for s in d if s.get('symbol')}
    return f


def hyperliquid(src):
    def f(now_us):
        d = _json(NET.fetch(src['name'], src['url'], src['timeout_s'], body=src.get('body') or '{"type":"meta"}', cond=False))
        uni = d.get('universe') if isinstance(d, dict) else None
        if not uni:
            raise EmptyAnswer('no universe')
        return {u['name']: {k: u.get(k) for k in HL_FIELDS if k in u} for u in uni if u.get('name')}
    return f


def coinbase_products(src):
    def f(now_us):
        d = _json(NET.fetch(src['name'], src['url'], src['timeout_s']))
        if not isinstance(d, list) or not d:
            raise EmptyAnswer('no products')
        return {p['id']: {k: p.get(k) for k in COINBASE_FIELDS if k in p} for p in d if p.get('id')}
    return f


LIST_COLLECTORS = {'binance_futures': binance_futures, 'binance_funding': binance_funding, 'hyperliquid': hyperliquid,
                   'coinbase_products': coinbase_products}


# ------------------------------------------------------------------ venue announcements
def bybit(src):
    def f(now_us):
        d = _json(NET.fetch(src['name'], src['url'], src['timeout_s']))
        lst = ((d.get('result') or {}).get('list') or []) if isinstance(d, dict) else []
        if not lst:
            raise EmptyAnswer('no announcements')
        out = []
        for a in lst:
            t = a.get('publishTime') or a.get('dateTimestamp')
            kind = (a.get('type') or {}).get('key') if isinstance(a.get('type'), dict) else ''
            out.append(dict(published=iso_ms(t) if isinstance(t, (int, float)) else '', title=('[%s] ' % kind if kind else '') + (a.get('title') or ''),
                            link=a.get('url') or '', time_conf='PUBLISHER' if isinstance(t, (int, float)) else 'NONE',
                            symbols='', summary=('tags: %s. ' % ', '.join(a.get('tags')) if a.get('tags') else '') + (a.get('description') or '')))
        return out
    return f


def okx(src):
    def f(now_us):
        d = _json(NET.fetch(src['name'], src['url'], src['timeout_s']))
        out = []
        for blk in (d.get('data') or []) if isinstance(d, dict) else []:
            for a in blk.get('details') or []:
                t = a.get('pTime')
                t = int(t) if isinstance(t, str) and t.isdigit() else t
                out.append(dict(published=iso_ms(t) if isinstance(t, (int, float)) else '',
                                title=('[%s] ' % a['annType'] if a.get('annType') else '') + (a.get('title') or ''), link=a.get('url') or '',
                                time_conf='PUBLISHER' if isinstance(t, (int, float)) else 'NONE', symbols='', summary=''))
        if not out:
            raise EmptyAnswer('no announcements')
        return out
    return f


def upbit(src):
    def f(now_us):
        d = _json(NET.fetch(src['name'], src['url'], src['timeout_s']))
        data = d.get('data') if isinstance(d, dict) else None
        lst = ((data.get('notices') or data.get('list')) if isinstance(data, dict) else data) or []   # LIVE5: the announcements URL answers data.notices
        if not lst:
            raise EmptyAnswer('no notices')
        out = []
        for a in lst:
            t = a.get('created_at') or a.get('first_listed_at') or a.get('listed_at') or ''   # LIVE5: first_listed_at = first publication (listed_at moves on edits)
            out.append(dict(published=t, title=a.get('title') or '', link='https://upbit.com/service_center/notice?id=%s' % a.get('id', ''),
                            time_conf='PUBLISHER' if t else 'NONE', symbols='', summary=''))
        return out
    return f


VENUE_COLLECTORS = {'bybit': bybit, 'okx': okx, 'upbit': upbit}


# ------------------------------------------------------------------ S7 calendars kept raw, S8 GDELT time
def calendar_raw(src, root):
    def f(now_us):
        raw = NET.fetch(src['name'], src['url'], src['timeout_s'], cond=False)
        if not raw:
            raise EmptyAnswer('empty page')
        h = sha16_bytes(raw); D = datetime.datetime.fromtimestamp(now_us // 1_000_000, UTC).strftime('%Y%m%d')
        d = os.path.join(root, 'raw', 'calendars', src['name']); os.makedirs(d, exist_ok=True)
        p = os.path.join(d, '%s_%s.html' % (D, h))
        if not os.path.exists(p):
            write_whole_bytes(p, raw)
        return [dict(published='', title='%s calendar page %s' % (src['name'], h), link='%s#sha16=%s' % (src['url'], h),
                     time_conf='NONE', symbols='', summary='kept raw: raw/calendars/%s/%s_%s.html (%d bytes)' % (src['name'], D, h, len(raw)))]
    return f


def gdelt_time(src):
    def f(now_us):
        txt = NET.fetch(src['name'], src['url'], src['timeout_s'], cond=False).decode('utf-8', 'replace')
        out = []
        for l in txt.splitlines():
            parts = l.split()
            if len(parts) < 3:
                continue
            m = GDELT_TS.search(parts[2])
            if not m:
                continue
            ts = datetime.datetime.strptime(m.group(1), '%Y%m%d%H%M%S').replace(tzinfo=UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
            out.append(dict(published=ts, title='gdelt batch %s %s' % (m.group(1), parts[2].rsplit('/', 1)[-1]), link=parts[2],
                            time_conf='PUBLISHER', symbols='', summary='size %s' % parts[0]))
        if not out:
            raise EmptyAnswer('no batch lines')
        return out
    return f


# ------------------------------------------------------------------ the clock offset (sec 6: read once an hour)
def ntp_offset_ms(server='time.apple.com', timeout=3.0):
    """our clock minus the NTP server's, in ms (SNTP, one UDP packet)"""
    pkt = b'\x1b' + 47 * b'\0'
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(timeout)
    try:
        t0 = time.time(); s.sendto(pkt, (server, 123)); data, _ = s.recvfrom(48); t3 = time.time()
    finally:
        s.close()
    secs, frac = struct.unpack('!II', data[40:48])
    srv = secs - 2208988800 + frac / 2.0 ** 32
    return round(((t0 + t3) / 2.0 - srv) * 1000.0, 1)
