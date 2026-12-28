"""feed_v17_2_refill (team/FEED, TEST build V1_7_2; 26 Oct 2026).

Twins of the signed feed_v2_rest Lane and AggFill (subclass / same interface; the signed file is not edited) plus a live kline refill.
1. LaneV172 = signed Lane with ONE more budget rule: refill calls (kind 'fill' aggTrade, 'kfill' kline) may use the weight up to
   fill_ceil (a setting; None = the signed ceil, today 1,300; the prepared variant 1,800 = 75 % of Binance's 2,400 a minute), never past
   it; every other kind keeps hold/ceil exactly as signed. On a 429 or 418 the signed rule blocks EVERY call for Retry-After (or 60 s);
   on top, the refill ceiling falls back to the signed ceil for COOL_S (10 min). Priority: refills first (kfill shares the fill rank).
2. AggFillV172: ONE window per coin. A coin's open gaps are filled by paged calls GET /fapi/v1/aggTrades?fromId=<lowest missing id>
   &limit=1000; a page's rows are kept only when their id is inside an open gap (ids the live stream already brought are never
   re-emitted; the router's merge drops a twin anyway); the next page starts at the lowest id still missing, skipping the live ids
   between gaps. A gap closes FILLED when every id is present, PARTIAL when Binance has no more ids for it (an empty page, or a page
   that ends below the gap) after the retries. A failed answer (HTTP not 200, not 429/418) is retried at 30 s, 120 s, 600 s, then the
   coin's open gaps close PARTIAL. on_done(g) per gap, same record as the signed AggFill (gap_mark works unchanged).
3. KlineFill: per coin the last closed bar seen live (t_open); a closed bar more than one minute later means missed minutes; they are
   fetched with GET /fapi/v1/klines?interval=1m&startTime&endTime (weight 1 to 5) and written LIVE as kline1m rows src=kline_rest_fill
   (E null, recv_wall_ns = the answer's receive time), so they are declared like rest_fill and seen late (CATCH_UP). GAP and FILLED /
   PARTIAL marks with stream kline1m, from_id/to_id = bar open times in ms.
   RULE CHANGE vs FEED_SCOPE_ARCH_V1_7 s6 (kline fills FINAL-only, in a .refill part): here they enter live segments. Needs a ruling.
Stdlib + the signed modules."""
import heapq, json, time

import feed_v2_rest as RS, feed_v2_blocks as B

COOL_S = 600
RETRY_S = (30, 120, 600)
PRIO = dict(RS.PRIO, kfill=RS.PRIO['fill'])
REFILL = ('fill', 'kfill')
MIN_MS = 60000


def kline_weight(limit):
    return 1 if limit < 100 else 2 if limit < 500 else 5 if limit <= 1000 else 10


class LaneV172(RS.Lane):
    fill_ceil = None                                                     # set by the entry from its --fill-ceil (None = signed ceil)

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.cool_until = 0; self.weights = {}; self.stats.update({'fill_sent': 0, 'kfill_sent': 0})

    def submit(self, kind, path, on_answer, episode=False, weight=None):
        key = -1 if (kind == 'oi' and episode) else PRIO[kind]
        if weight is not None: self.weights[path] = weight
        heapq.heappush(self.q, (key, 0, next(self.seq), kind, path, on_answer, episode))

    def _weight(self, kind, path):
        return self.weights.get(path, RS.WEIGHT.get(kind, 20))

    def allowed(self, kind, episode, now, path=None):
        if now < self.block_until: return False
        u = self._used_now(now); w = self._weight(kind, path)
        refill = kind in REFILL
        ceil = self.fill_ceil if (refill and self.fill_ceil is not None and now >= self.cool_until) else self.ceil
        if u + w >= ceil: return False
        if u >= self.hold and not (refill or (kind == 'oi' and episode)): return False
        return True

    def step(self):
        now = self.clock_ms()
        if not self.q: return 'idle'
        if now < self.block_until: return 'blocked'
        held = []; item = None
        while self.q:
            it = heapq.heappop(self.q)
            if self.allowed(it[3], it[6], now, it[4]): item = it; break
            held.append(it)
        for h in held: heapq.heappush(self.q, h)
        if item is None:
            self.stats['held'] += 1; return 'held'
        kind, path = item[3], item[4]
        req_ns = time.time_ns()
        try:
            status, headers, body = self.get(self.base + path)
        except Exception:
            self.stats['errors'] += 1; heapq.heappush(self.q, item); self.block_until = now + 1000; return 'error'
        resp_ns = self.held.stamp('REST') if self.held is not None else time.time_ns(); resp_mono = time.monotonic_ns(); self.stats['sent'] += 1
        if kind in REFILL: self.stats[kind + '_sent'] += 1
        try:
            r = self._answered(item, now, status, headers, body, req_ns, resp_ns, resp_mono)
        finally:
            if self.held is not None: self.held.release('REST')
        if r.startswith('throttled'): self.cool_until = now + COOL_S * 1000
        else: self.weights.pop(path, None)
        return r


class AggFillV172(RS.AggFill):
    def __init__(self, lane, on_rows, clock_ms=lambda: int(time.time() * 1000), on_done=None):
        super().__init__(lane, on_rows, clock_ms=clock_ms, on_done=on_done)
        self.open = {}; self.busy = set(); self.retry = {}                  # symbol -> [gap]; symbols with a call queued; symbol -> (due ms, tries)

    def gap(self, symbol, first, last, last_good_T_ms):
        g = {'symbol': symbol, 'first': first, 'last': last, 'detected_ms': self.clock_ms(), 'filled': 0, 'status': 'OPEN', 'calls': 0, 'next': first}
        self.gaps.append(g)
        if self.clock_ms() - last_good_T_ms > RS.WALL_MS:
            g['status'] = 'UNFILLABLE'; self.on_done(g); return g
        self.open.setdefault(symbol, []).append(g)
        if symbol not in self.busy and symbol not in self.retry: self._ask_coin(symbol)
        return g

    def _ask_coin(self, symbol):
        gs = [g for g in self.open.get(symbol, []) if g['status'] == 'OPEN']
        if not gs: self.open.pop(symbol, None); return
        from_id = min(g['next'] for g in gs); self.busy.add(symbol)
        self.lane.submit('fill', '/fapi/v1/aggTrades?symbol=%s&fromId=%d&limit=1000' % (symbol, from_id),
                         lambda status, body, meta, s=symbol, f=from_id: self._answer(s, f, status, body, meta))

    def _close(self, g, partial=False):
        g['status'] = 'PARTIAL' if partial or g['filled'] < g['last'] - g['first'] + 1 else 'FILLED'; self.on_done(g)

    def _answer(self, symbol, from_id, status, body, meta):
        self.busy.discard(symbol)
        gs = [g for g in self.open.get(symbol, []) if g['status'] == 'OPEN']
        for g in gs:
            if g['next'] <= from_id + 999: g['calls'] += 1
        if status != 200:
            tries = self.retry.get(symbol, (0, 0))[1]
            if tries >= len(RETRY_S):
                for g in gs: g['http'] = status; self._close(g, partial=True)
                self.retry.pop(symbol, None); self.open.pop(symbol, None); return
            self.retry[symbol] = (self.clock_ms() + RETRY_S[tries] * 1000, tries + 1); return
        self.retry.pop(symbol, None)
        got = json.loads(body, parse_float=str, parse_int=str)
        rows = []; top = None
        for d in got:
            a = int(d['a']); top = a
            for g in gs:
                if g['next'] <= a <= g['last']:
                    r = {'symbol': symbol, 'a': a, 'f': int(d['f']), 'l': int(d['l']), 'T': int(d['T']), 'E': None, 'm': bool(d.get('m'))}
                    r['p_m'], r['p_e'] = B.dec(d['p']); r['q_m'], r['q_e'] = B.dec(d['q'])
                    r.update({'src': 'rest_fill', 'conn': 'REST', 'raw': json.dumps(d).encode()}); r.update(RS.meta_cols(meta))
                    rows.append(r); g['filled'] += 1; break
        if rows: self.on_rows(rows)
        full_page = len(got) >= 1000
        for g in gs:
            if top is not None and top >= g['next']: g['next'] = min(top, g['last']) + 1
            if g['next'] > g['last']: self._close(g)
            elif not full_page and (top is None or top < g['last']): self._close(g, partial=True)   # Binance has no more ids for it
        self._ask_coin(symbol)

    def tick(self, now_ms=None):
        now_ms = self.clock_ms() if now_ms is None else now_ms
        for s, (due, _) in list(self.retry.items()):
            if now_ms >= due and s not in self.busy: self._ask_coin(s)

    def open_count(self):
        return sum(1 for gs in self.open.values() for g in gs if g['status'] == 'OPEN')


class KlineFill(object):
    def __init__(self, lane, put, mark=lambda *a, **k: None, clock_ms=lambda: int(time.time() * 1000)):
        self.lane = lane; self.put = put; self.mark = mark; self.clock_ms = clock_ms
        self.last = {}; self.retry = {}; self.done = {}; self.stats = {'gaps': 0, 'bars_filled': 0, 'partial': 0}

    def observe(self, row):
        """every live closed kline1m row passes here before the writer."""
        s, t = row['symbol'], row['t_open']; prev = self.last.get(s)
        if prev is None or t > prev: self.last[s] = t
        if prev is not None and t - prev > MIN_MS:
            a, b = prev + MIN_MS, t - MIN_MS; self.stats['gaps'] += 1
            self.mark('GAP', stream='kline1m', symbol=s, from_id=a, to_id=b, count=(b - a) // MIN_MS + 1, detail='missed closed bars')
            self._ask(s, a, b, 0)

    def _ask(self, s, a, b, tries):
        n = (b - a) // MIN_MS + 1; lim = min(1000, n)
        path = '/fapi/v1/klines?symbol=%s&interval=1m&startTime=%d&endTime=%d&limit=%d' % (s, a, b, lim)
        self.lane.submit('kfill', path, lambda status, body, meta: self._answer(s, a, b, tries, status, body, meta), weight=kline_weight(lim))

    def _answer(self, s, a, b, tries, status, body, meta):
        n = (b - a) // MIN_MS + 1
        if status != 200:
            if tries >= len(RETRY_S):
                self.stats['partial'] += 1; self.mark('PARTIAL', stream='kline1m', symbol=s, from_id=a, to_id=b, count=0, detail='http %s' % status); return
            self.retry[(s, a, b)] = (self.clock_ms() + RETRY_S[tries] * 1000, tries + 1); return
        now = self.clock_ms(); done = self.done.setdefault((s, a, b), set())
        for k in json.loads(body, parse_float=str, parse_int=str):
            t = int(k[0])
            if not (a <= t <= b) or int(k[6]) >= now or t in done: continue          # only missed, closed bars not written yet (retries)
            r = {'symbol': s, 't_open': t, 'T_close': int(k[6]), 'n': int(k[8]), 'E': None, 'f': None, 'L': None}
            for name, i in (('o', 1), ('h', 2), ('l', 3), ('c', 4), ('v', 5), ('q', 7), ('V', 9), ('Q', 10)): B._px(r, name, k[i])
            r.update({'src': 'kline_rest_fill', 'conn': 'REST', 'raw': json.dumps(k).encode()}); r.update(RS.meta_cols(meta))
            self.put('kline1m', r); done.add(t); self.stats['bars_filled'] += 1
        got = len(done)
        if got < n:
            if tries < len(RETRY_S): self.retry[(s, a, b)] = (now + RETRY_S[tries] * 1000, tries + 1)  # a bar not closed or not yet published
            else:
                self.stats['partial'] += 1; self.done.pop((s, a, b), None)
                self.mark('PARTIAL', stream='kline1m', symbol=s, from_id=a, to_id=b, count=got, detail='bars %d of %d' % (got, n))
        else:
            self.mark('FILLED', stream='kline1m', symbol=s, from_id=a, to_id=b, count=got, detail='kline_rest_fill'); self.done.pop((s, a, b), None)

    def tick(self, now_ms=None):
        now_ms = self.clock_ms() if now_ms is None else now_ms
        for (s, a, b), (due, tries) in list(self.retry.items()):
            if now_ms >= due: self.retry.pop((s, a, b)); self._ask(s, a, b, tries)
