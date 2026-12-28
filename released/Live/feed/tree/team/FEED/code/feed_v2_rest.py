"""feed_v2_rest (team/FEED, LIVE4, 22 Oct 2026; ARCH_FEED_V3 s5.2 REST lane + shadow budget, s5.5 COMPLETENESS; R2, R3; T3, T12, T13).

THE REST LANE: one process holds the ONE Binance weight budget of this IP.
- Priority (V3 s5.2, LAB1 B5 MUST 1): OI of a coin inside an A01 episode (episode=True) FIRST, then trade fill > depth snapshot > OI > top
  long/short: the fill can wait (REST keeps 48 h), a burst's OI reading cannot.
- Every answer's X-MBX-USED-WEIGHT-1M is read (the IP's spend this minute, both recorders included). When it is at or above HOLD (2,000)
  the lane sends ONLY the trade fill and episode OI until the next minute (V3 [L2 1], [Q2 3]); at or above CEIL (2,300) it sends nothing.
- 429: everything waits Retry-After (or 60 s); 418 (ban): everything waits Retry-After and the alarm is raised; the lane never retries
  inside a Retry-After window.
- Base URL from env FEEDV2_REST_BASE (default https://fapi.binance.com), so TEST1's fake HTTP server can stand in.
THE AGGTRADE FILLER (V3 s5.5): a hole (symbol, first missing id, last missing id, time of the last good trade) is filled from
GET /fapi/v1/aggTrades?symbol=&fromId=&limit=1000 (weight 20, last 48 h only): rows src=rest_fill, E null; a hole whose last good trade is
older than 48 h is UNFILLABLE at once (no request); the GAP row's status is FILLED, PARTIAL (the exchange returned fewer ids) or UNFILLABLE."""
import os, json, time, heapq, itertools, urllib.request, urllib.error
import feed_v2_blocks as B

HOLD = 2000
CEIL = 2300
WALL_MS = 48 * 3600 * 1000
PRIO = {'fill': 0, 'snapshot': 1, 'oi': 2, 'ls': 3}
WEIGHT = {'fill': 20, 'snapshot': 20, 'oi': 1, 'ls': 1}


def base_url():
    return os.environ.get('FEEDV2_REST_BASE', 'https://fapi.binance.com').rstrip('/')


def http_get(url, timeout=10.0):
    """-> (status, headers dict, body text). Never raises on an HTTP status; raises on a network error."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'volat-feed-v2'}), timeout=timeout) as r:
            return r.status, dict(r.headers), r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), (e.read() or b'').decode('utf-8', 'replace')


class Lane(object):
    """submit(kind, path, on_answer, episode=False); step() sends at most one request when the budget allows; returns what it did."""
    def __init__(self, get=http_get, clock_ms=lambda: int(time.time() * 1000), hold=HOLD, ceil=CEIL, base=None, held=None):
        self.held = held                                                    # F4: the answer's stamp is held until its rows are queued
        self.get = get; self.clock_ms = clock_ms; self.hold = hold; self.ceil = ceil; self.base = base or base_url()
        self.q = []; self.seq = itertools.count()
        self.used = 0; self.used_minute = None; self.block_until = 0; self.banned = False
        self.stats = {'sent': 0, 'http_429': 0, 'http_418': 0, 'held': 0, 'errors': 0, 'max_used': 0}

    def submit(self, kind, path, on_answer, episode=False):
        key = -1 if (kind == 'oi' and episode) else PRIO[kind]
        heapq.heappush(self.q, (key, 0, next(self.seq), kind, path, on_answer, episode))

    def _used_now(self, now):
        return self.used if self.used_minute == now // 60000 else 0

    def allowed(self, kind, episode, now):
        if now < self.block_until: return False
        u = self._used_now(now)
        if u + WEIGHT[kind] >= self.ceil: return False
        if u >= self.hold and not (kind == 'fill' or (kind == 'oi' and episode)): return False
        return True

    def step(self):
        now = self.clock_ms()
        if not self.q: return 'idle'
        if now < self.block_until: return 'blocked'
        held = []
        while self.q:
            item = heapq.heappop(self.q)
            if self.allowed(item[3], item[6], now): break
            held.append(item); item = None
        for h in held: heapq.heappush(self.q, h)
        if item is None:
            self.stats['held'] += 1; return 'held'
        _, _, _, kind, path, on_answer, episode = item
        req_ns = time.time_ns()
        try:
            status, headers, body = self.get(self.base + path)
        except Exception as e:
            self.stats['errors'] += 1; heapq.heappush(self.q, item); self.block_until = now + 1000; return 'error'
        resp_ns = self.held.stamp('REST') if self.held is not None else time.time_ns(); resp_mono = time.monotonic_ns(); self.stats['sent'] += 1
        try:
            return self._answered(item, now, status, headers, body, req_ns, resp_ns, resp_mono)
        finally:
            if self.held is not None: self.held.release('REST')

    def _answered(self, item, now, status, headers, body, req_ns, resp_ns, resp_mono):
        _, _, _, kind, path, on_answer, episode = item
        w = headers.get('X-MBX-USED-WEIGHT-1M') or headers.get('x-mbx-used-weight-1m')
        if w is not None:
            self.used = int(w); self.used_minute = now // 60000; self.stats['max_used'] = max(self.stats['max_used'], self.used)
        if status in (429, 418):
            ra = headers.get('Retry-After') or headers.get('retry-after')
            self.block_until = now + 1000 * int(ra or 60)
            self.stats['http_%d' % status] += 1
            if status == 418: self.banned = True
            heapq.heappush(self.q, item)                     # the request is kept and sent after the wait
            return 'throttled_%d' % status
        on_answer(status, body, {'req_sent_ns': req_ns, 'resp_recv_ns': resp_ns, 'resp_recv_mono_ns': resp_mono, 'used_weight': (int(w) if w is not None else None)})
        return 'sent_' + kind


class AggFill(object):
    """fills aggTrade holes through a Lane. gap(symbol, first, last, last_good_T_ms) -> a GAP record dict (status set when done).
    Rows go to on_rows(list of row dicts) with src='rest_fill'."""
    def __init__(self, lane, on_rows, clock_ms=lambda: int(time.time() * 1000), on_done=None):
        self.lane = lane; self.on_rows = on_rows; self.clock_ms = clock_ms; self.gaps = []; self.on_done = on_done or (lambda g: None)

    def gap(self, symbol, first, last, last_good_T_ms):
        g = {'symbol': symbol, 'first': first, 'last': last, 'detected_ms': self.clock_ms(), 'filled': 0, 'status': 'OPEN', 'calls': 0}
        self.gaps.append(g)
        if self.clock_ms() - last_good_T_ms > WALL_MS:
            g['status'] = 'UNFILLABLE'; self.on_done(g); return g   # older than the exchange keeps: Tardis is its fill
        self._ask(g, first); return g

    def _ask(self, g, from_id):
        def answer(status, body, meta, g=g, from_id=from_id):
            g['calls'] += 1
            if status != 200:
                g['status'] = 'PARTIAL' if g['filled'] else 'FAILED'; g['http'] = status; self.on_done(g); return
            got = json.loads(body, parse_float=str, parse_int=str)
            rows = []
            for d in got:
                a = int(d['a'])
                if a > g['last']: break
                r = {'symbol': g['symbol'], 'a': a, 'f': int(d['f']), 'l': int(d['l']), 'T': int(d['T']), 'E': None, 'm': bool(d.get('m'))}
                r['p_m'], r['p_e'] = B.dec(d['p']); r['q_m'], r['q_e'] = B.dec(d['q'])
                r.update({'src': 'rest_fill', 'conn': 'REST', 'raw': json.dumps(d).encode()}); r.update(meta_cols(meta)); rows.append(r)
            if rows: self.on_rows(rows); g['filled'] += len(rows)
            nxt = (rows[-1]['a'] + 1) if rows else None
            if nxt is not None and nxt <= g['last'] and len(got) >= 1000: self._ask(g, nxt)
            else:
                g['status'] = 'FILLED' if g['filled'] == g['last'] - g['first'] + 1 else 'PARTIAL'; self.on_done(g)
        self.lane.submit('fill', '/fapi/v1/aggTrades?symbol=%s&fromId=%d&limit=1000' % (g['symbol'], from_id), answer)


def gap_mark(g):
    """a finished GAP record -> Marks.add arguments (kind, stream, symbol, from_id, to_id, count, detail); the kinds are INTERFACE_FEED_V2
    row 5's: a fill that got nothing back (FAILED) is marked PARTIAL with its HTTP status."""
    kind = 'PARTIAL' if g['status'] == 'FAILED' else g['status']
    detail = 'calls %d' % g['calls'] + (', http %s' % g['http'] if 'http' in g else '') + (', older than 48 h' if g['status'] == 'UNFILLABLE' else '')
    return (kind, 'aggTrade', g['symbol'], g['first'], g['last'], g['filled'], detail)


class DepthResync(object):
    """V3 s5.5: a broken depth chain -> ONE REST snapshot per symbol in flight (a storm of broken diffs asks once); rows go to on_rows as
    depthSnapshot rows with src='rest_snapshot'; on_mark(kind, stream, symbol, from_id, to_id, count, detail) gets RESYNC at the ask."""
    def __init__(self, lane, on_rows, on_mark=lambda *a: None, limit=1000):
        self.lane = lane; self.on_rows = on_rows; self.on_mark = on_mark; self.limit = limit; self.inflight = set(); self.asked = 0; self.coalesced = 0; self.bad = 0

    def broken(self, symbol, last_u, pu):
        if symbol in self.inflight:
            self.coalesced += 1; return False
        self.on_mark('RESYNC', 'depth', symbol, last_u, pu, '', 'snapshot asked')
        return self._ask(symbol, 'rest_snapshot')

    def scheduled(self, symbol):
        """23 Oct (LIVE4, read_book25): a book can only be rebuilt from a snapshot + the diffs after it; a chain that never breaks never
        asked one. So every coin gets one at start and then on a schedule (SnapSchedule); rows src='rest_snapshot_sched', no RESYNC mark."""
        if symbol in self.inflight:
            self.coalesced += 1; return False
        self.scheduled_asked = getattr(self, 'scheduled_asked', 0) + 1
        return self._ask(symbol, 'rest_snapshot_sched')

    def _ask(self, symbol, src):
        self.inflight.add(symbol); self.asked += 1
        def answer(status, body, meta, symbol=symbol):
            self.inflight.discard(symbol)
            if status != 200: return
            d = B.loads(body); d['symbol'] = symbol                         # the answer has no symbol: the lane's request names it
            try: rows = B.BLOCKS['depthSnapshot'].parse(d)
            except (KeyError, TypeError, B.ParseError): self.bad += 1; return
            for r in rows: r.update({'src': src, 'conn': 'REST', 'raw': body if isinstance(body, bytes) else body.encode()}); r.update(meta_cols(meta))
            self.on_rows(rows)
        self.lane.submit('snapshot', '/fapi/v1/depth?symbol=%s&limit=%d' % (symbol, self.limit), answer)
        return True


class SnapSchedule(object):
    """which coins are due a scheduled depth snapshot: the first round spread over first_s from the start (every coin has a book base within
    minutes), then each coin every period_s, spread evenly (84 coins a 3,600 s period = one ask every 43 s, weight 20 each)."""
    def __init__(self, symbols, start, period_s=3600.0, first_s=300.0):
        n = max(1, len(symbols)); self.period_s = period_s
        self.next_at = {x: start + first_s * i / n for i, x in enumerate(symbols)}

    def due(self, now):
        out = [x for x, t in self.next_at.items() if t <= now]
        for x in out:
            t = self.next_at[x] + self.period_s
            self.next_at[x] = t if t > now else now + self.period_s           # a long pause never fires a burst of catch-ups
        return out


def meta_cols(meta):
    """the REST row fields of V3 s4 kept on a filled row (req/resp times as our receive-time columns)."""
    return {'recv_wall_ns': meta['resp_recv_ns'], 'recv_mono_ns': meta.get('resp_recv_mono_ns'), 'other_recv_mono_ns': None, 'frame_seq': None,
            'arrival_seq': None, 'write_wall_ns': None, 'req_sent_ns': meta['req_sent_ns'], 'used_weight': meta['used_weight']}
