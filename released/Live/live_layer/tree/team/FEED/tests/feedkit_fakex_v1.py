"""feedkit_fakex_v1: a fake Binance USD-M futures exchange for the feed tests (TEST1, ARCH_FEED_V3 s7).

Black-box test fixture. It serves, on localhost:
  - websocket market streams (combined /stream?streams=... and /ws + SUBSCRIBE), the P1a message shapes:
    aggTrade, trade, !forceOrder@arr, bookTicker, depth@100ms, markPrice@1s, kline_1m
  - REST: /fapi/v1/aggTrades (fromId), /fapi/v1/depth, /fapi/v1/openInterest, /fapi/v1/time,
    /futures/data/topLongShortAccountRatio, with an X-MBX-USED-WEIGHT-1M header.
Faults are planted by calling methods (thread-safe flags) while it runs in a background thread.
Everything it sends and every request it answers is logged, so a test measures against the TRUTH.
Stdlib + websockets only (the Mac analyst venv has websockets 17.2, J475001).

(TEST1 13:36Z, B7c) a /ws/<name> path (also /market/ws/...) subscribes by path and gets RAW frames (no envelope),
as Binance sends them; /stream?streams= keeps the envelope.
"""
import asyncio, json, random, threading, time, urllib.parse
from collections import defaultdict
from http import HTTPStatus

import websockets
from websockets.asyncio.server import serve

H48_MS = 48 * 3600 * 1000


def _now_ms():
    return time.time_ns() // 1_000_000


def _fmt(x, nd):
    return f"{x:.{nd}f}"


class FakeCoin:
    def __init__(self, sym, px, seed):
        self.sym = sym
        self.rnd = random.Random(seed)
        self.px = px
        self.next_a = 1000
        self.next_t = 50000
        self.agg_hist = []          # list of dicts (REST truth): a, p, q, f, l, T, m
        self.trade_hist = []        # raw trades: t, p, q, T, m
        self.book_b = {}            # price str -> qty str
        self.book_a = {}
        self.last_u = 7000
        self.bt_u = 900000
        self.kline_open = None
        for i in range(1, 30):
            self.book_b[_fmt(px - i * 0.1, 1)] = _fmt(self.rnd.uniform(0.1, 5), 3)
            self.book_a[_fmt(px + i * 0.1, 1)] = _fmt(self.rnd.uniform(0.1, 5), 3)


class FakeExchange:
    """Start with FakeExchange(coins=[...]).start(); stop with .stop()."""

    def __init__(self, coins=("BTCUSDT", "ETHUSDT", "SOLUSDT"), trades_per_s=50, depth_ms=100, seed=7,
                 time_offset_ms=0, liq_every_s=1.0):
        self.coins = {s: FakeCoin(s, 100.0 + 10 * i, seed + i) for i, s in enumerate(coins)}
        self.trades_per_s = trades_per_s
        self.depth_ms = depth_ms
        self.time_offset_ms = time_offset_ms
        self.liq_every_s = liq_every_s
        self.lock = threading.RLock()
        # planted faults
        self.drop_agg = defaultdict(set)      # coin -> agg ids never sent live
        self.split_agg = defaultdict(set)     # coin -> agg ids sent to ONE subscriber only (alternating; T20)
        self.jitter_ms = 0                    # random per-frame per-connection delay up to this (T20 reorder)
        self.rnd = random.Random(seed)
        self.net_off_until = 0.0              # wall s; refuse + drop all sockets until then
        self.depth_break = set()              # coins whose next diff is skipped (pu chain broken once)
        self.rest_mode = "ok"                 # ok | dead | storm
        self.storm_until = 0.0
        self.retry_after_s = 5
        self.retry_until = 0.0                # the server's current Retry-After window end (wall s)
        self.used_weight_floor = 0            # header reports at least this
        self.rest_age_limit_ms = H48_MS
        self.paused = False
        # truth + logs
        self.conns = {}                       # id -> dict(label, path, opened, closed)
        self._conn_seq = 0
        self.rest_log = []                    # dicts
        self.weight_min = defaultdict(int)    # minute -> weight
        self.sent = defaultdict(int)          # stream kind -> frames sent
        self.liq_sent = []                    # forceOrder payloads sent (truth)
        self.book25_coins = set()             # coins whose true top-25 is logged after every diff (T26)
        self.book25_truth = defaultdict(list) # coin -> [(E, bids25, asks25)]
        self.ws_port = None
        self.rest_port = None
        self._loop = None
        self._thread = None
        self._ws_clients = {}                 # id -> (ws, subs set, label)
        self._raw_ws = {}                     # id -> True when the client came on a /ws/<name> path (raw frames)
        self._fifo = {}                       # id -> monotonic time of the last frame scheduled (jitter keeps FIFO)
        self._stop = None

    # ---------- public controls ----------
    def start(self):
        ready = threading.Event()

        def run():
            self._loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._loop)
            self._loop.run_until_complete(self._main(ready))

        self._thread = threading.Thread(target=run, daemon=True)
        self._thread.start()
        ready.wait(10)
        return self

    def stop(self):
        if self._loop and self._stop:
            self._loop.call_soon_threadsafe(self._stop.set)
        if self._thread:
            self._thread.join(5)

    @property
    def ws_url(self):
        return f"ws://127.0.0.1:{self.ws_port}"

    @property
    def rest_url(self):
        return f"http://127.0.0.1:{self.rest_port}"

    def net_off(self, seconds):
        with self.lock:
            self.net_off_until = time.time() + seconds
        self.drop_all()

    def drop_all(self):
        if self._loop:
            self._loop.call_soon_threadsafe(lambda: asyncio.ensure_future(self._close_all()))

    def plant_agg_hole(self, coin, n):
        """The next n agg ids of coin are never sent live (on any connection). Returns (first, last)."""
        with self.lock:
            c = self.coins[coin]
            first = c.next_a + 5
            self.drop_agg[coin].update(range(first, first + n))
            return first, first + n - 1

    def break_depth(self, coin):
        with self.lock:
            self.depth_break.add(coin)

    def rest_storm(self, seconds, retry_after_s=5):
        with self.lock:
            self.rest_mode = "storm"
            self.storm_until = time.time() + seconds
            self.retry_after_s = retry_after_s

    def plant_frame(self, sub, text):
        """Send one raw text frame (valid JSON or not) to every connection subscribed to `sub` (MUST 1 planting)."""
        async def go():
            for cid, (ws, subs, label) in list(self._ws_clients.items()):
                if sub in subs:
                    await self._safe_send(ws, text)
        if self._loop:
            asyncio.run_coroutine_threadsafe(go(), self._loop).result(5)

    def set_rest(self, mode):
        with self.lock:
            self.rest_mode = mode

    def truth_agg_ids(self, coin):
        with self.lock:
            return [r["a"] for r in self.coins[coin].agg_hist]

    def truth_book(self, coin):
        with self.lock:
            c = self.coins[coin]
            return dict(c.book_b), dict(c.book_a)

    # ---------- internals ----------
    async def _main(self, ready):
        self._stop = asyncio.Event()
        ws_srv = await serve(self._ws_handler, "127.0.0.1", 0, process_request=self._ws_gate,
                             max_size=None, ping_interval=None)
        self.ws_port = ws_srv.sockets[0].getsockname()[1]
        rest_srv = await asyncio.start_server(self._rest_handler, "127.0.0.1", 0)
        self.rest_port = rest_srv.sockets[0].getsockname()[1]
        gen = asyncio.ensure_future(self._generate())
        ready.set()
        await self._stop.wait()
        gen.cancel()
        await self._close_all()
        ws_srv.close()
        rest_srv.close()

    def _ws_gate(self, connection, request):
        if time.time() < self.net_off_until:
            return connection.respond(HTTPStatus.SERVICE_UNAVAILABLE, "network off (planted)\n")
        return None

    async def _close_all(self):
        for cid, (ws, subs, label) in list(self._ws_clients.items()):
            try:
                await ws.close()
            except Exception:
                pass

    async def _ws_handler(self, ws):
        path = ws.request.path
        q = urllib.parse.urlparse(path)
        params = urllib.parse.parse_qs(q.query)
        subs = set()
        if "streams" in params:
            subs.update(params["streams"][0].split("/"))
        label = params.get("conn", ["?"])[0]
        raw = False
        if "/ws/" in q.path:                      # Binance /ws/<name> (also /market/ws/...): subscribed by path, frames RAW
            name = urllib.parse.unquote(q.path.split("/ws/", 1)[1])
            if name:
                subs.add(name)
            raw = True
        with self.lock:
            self._conn_seq += 1
            cid = self._conn_seq
            self.conns[cid] = dict(label=label, path=path, opened=time.time(), closed=None)
        self._ws_clients[cid] = (ws, subs, label)
        self._raw_ws[cid] = raw
        try:
            async for msg in ws:
                try:
                    m = json.loads(msg)
                except Exception:
                    continue
                if m.get("method") == "SUBSCRIBE":
                    subs.update(m.get("params", []))
                    await ws.send(json.dumps({"result": None, "id": m.get("id")}))
                elif m.get("method") == "UNSUBSCRIBE":
                    subs.difference_update(m.get("params", []))
                    await ws.send(json.dumps({"result": None, "id": m.get("id")}))
        except websockets.ConnectionClosed:
            pass
        finally:
            self._ws_clients.pop(cid, None)
            self._raw_ws.pop(cid, None)
            with self.lock:
                self.conns[cid]["closed"] = time.time()

    async def _send(self, stream, data, coin=None, agg_id=None):
        frame = json.dumps({"stream": stream, "data": data})
        frame_raw = None
        targets = [(cid, v) for cid, v in sorted(self._ws_clients.items()) if stream in v[1]]
        if agg_id is not None and agg_id in self.split_agg.get(coin, ()) and len(targets) > 1:
            targets = [targets[agg_id % len(targets)]]
        for cid, (ws, subs, label) in targets:
            f_out = frame
            if self._raw_ws.get(cid):
                if frame_raw is None:
                    frame_raw = json.dumps(data)
                f_out = frame_raw
            d = self.rnd.uniform(0, self.jitter_ms) if self.jitter_ms else 0
            if d:
                # one socket never reorders (TCP): the frame leaves no earlier than the previous one on this socket
                now = time.monotonic()
                due = max(now + d / 1000, self._fifo.get(cid, 0.0))
                self._fifo[cid] = due
                d = (due - now) * 1000
                asyncio.get_running_loop().call_later(d / 1000, lambda w=ws, f=f_out: asyncio.ensure_future(self._safe_send(w, f)))
            else:
                await self._safe_send(ws, f_out)

    @staticmethod
    async def _safe_send(ws, frame):
        try:
            await ws.send(frame)
        except Exception:
            pass

    async def _generate(self):
        tick = 0.01
        last_depth = time.time()
        last_mark = time.time()
        last_liq = time.time()
        last_kl = time.time()
        acc = 0.0
        while True:
            await asyncio.sleep(tick)
            if self.paused:
                continue
            # a network outage is OURS: the venue keeps trading (frames are only undeliverable meanwhile)
            now = time.time()
            acc += self.trades_per_s * tick
            n = int(acc)
            acc -= n
            for _ in range(n):
                for c in self.coins.values():
                    await self._one_trade(c)
            if (now - last_depth) * 1000 >= self.depth_ms:
                last_depth = now
                for c in self.coins.values():
                    await self._one_depth(c)
                    await self._one_bt(c)
            if now - last_mark >= 1.0:
                last_mark = now
                for c in self.coins.values():
                    await self._one_mark(c)
            if now - last_kl >= 0.25:              # Binance pushes the open candle about every 250 ms
                last_kl = now
                for c in self.coins.values():
                    await self._one_kline(c)
            if now - last_liq >= self.liq_every_s:
                last_liq = now
                await self._one_liq()

    def _E(self):
        return _now_ms() + self.time_offset_ms

    async def _one_trade(self, c):
        with self.lock:
            nfills = c.rnd.choice((1, 1, 2, 3))
            c.px = max(1.0, c.px + c.rnd.choice((-0.1, 0, 0.1)))
            p = _fmt(c.px, 1)
            T = self._E()
            m = c.rnd.random() < 0.5
            f = c.next_t
            fills = []
            for k in range(nfills):
                q = _fmt(c.rnd.uniform(0.001, 2.0), 3)
                fills.append(dict(t=c.next_t, p=p, q=q, T=T, m=m))
                c.next_t += 1
            qa = _fmt(sum(float(x["q"]) for x in fills), 3)
            a = c.next_a
            c.next_a += 1
            rec = dict(a=a, p=p, q=qa, f=f, l=c.next_t - 1, T=T, m=m)
            c.agg_hist.append(rec)
            c.trade_hist.extend(fills)
            dropped = a in self.drop_agg.get(c.sym, ())
        s = c.sym.lower()
        if not dropped:
            await self._send(f"{s}@aggTrade", dict(e="aggTrade", E=T, s=c.sym, **rec), coin=c.sym, agg_id=a)
            self.sent["aggTrade"] += 1
        for fl in fills:
            await self._send(f"{s}@trade", dict(e="trade", E=T, T=T, s=c.sym, t=fl["t"], p=fl["p"], q=fl["q"],
                                                  X="MARKET", m=fl["m"]))
            self.sent["trade"] += 1

    async def _one_depth(self, c):
        with self.lock:
            U = c.last_u + 1
            u = U + c.rnd.randint(0, 3)
            pu = c.last_u
            b, a = [], []
            for side, book, sign in (("b", c.book_b, -1), ("a", c.book_a, 1)):
                for _ in range(2):
                    px = _fmt(c.px + sign * c.rnd.randint(1, 25) * 0.1, 1)
                    q = "0.000" if c.rnd.random() < 0.2 else _fmt(c.rnd.uniform(0.1, 5), 3)
                    (b if side == "b" else a).append([px, q])
                    if q == "0.000":
                        book.pop(px, None)
                    else:
                        book[px] = q
            c.last_u = u
            E = self._E()
            if c.sym in self.book25_coins:
                b25 = sorted(c.book_b.items(), key=lambda x: -float(x[0]))[:25]
                a25 = sorted(c.book_a.items(), key=lambda x: float(x[0]))[:25]
                self.book25_truth[c.sym].append((E, b25, a25))
            skip = c.sym in self.depth_break
            if skip:
                self.depth_break.discard(c.sym)
        if skip:
            return
        await self._send(f"{c.sym.lower()}@depth@100ms", dict(e="depthUpdate", E=E, T=E, s=c.sym, U=U, u=u, pu=pu,
                                                              b=b, a=a))
        self.sent["depth"] += 1

    async def _one_bt(self, c):
        with self.lock:
            c.bt_u += 1
            bb = max(c.book_b, key=float) if c.book_b else _fmt(c.px - 0.1, 1)
            ba = min(c.book_a, key=float) if c.book_a else _fmt(c.px + 0.1, 1)
            E = self._E()
            d = dict(e="bookTicker", u=c.bt_u, s=c.sym, b=bb, B=c.book_b.get(bb, "1.000"), a=ba,
                     A=c.book_a.get(ba, "1.000"), T=E, E=E)
        await self._send(f"{c.sym.lower()}@bookTicker", d)
        self.sent["bookTicker"] += 1

    async def _one_mark(self, c):
        E = self._E()
        await self._send(f"{c.sym.lower()}@markPrice@1s", dict(e="markPriceUpdate", E=E, s=c.sym, p=_fmt(c.px, 2),
                                                               i=_fmt(c.px, 2), P=_fmt(c.px, 2), r="0.00010000",
                                                               T=E - E % 28800000 + 28800000))
        self.sent["markPrice"] += 1

    async def _one_kline(self, c, final_only=False):
        E = self._E()
        t0 = E - E % 60000
        if not final_only:
            k = dict(t=t0, T=t0 + 59999, s=c.sym, i="1m", f=0, L=0, o=_fmt(c.px, 1), c=_fmt(c.px, 1), h=_fmt(c.px, 1),
                     l=_fmt(c.px, 1), v="1.000", n=1, x=False, q="1.0", V="0.5", Q="0.5", B="0")
            await self._send(f"{c.sym.lower()}@kline_1m", dict(e="kline", E=E, s=c.sym, k=k))
            self.sent["kline_update"] += 1
        if c.kline_open is not None and c.kline_open != t0:
            k = dict(t=c.kline_open, T=c.kline_open + 59999, s=c.sym, i="1m", f=0, L=0, o=_fmt(c.px, 1),
                     c=_fmt(c.px, 1), h=_fmt(c.px, 1), l=_fmt(c.px, 1), v="1.000", n=1, x=True, q="1.0",
                     V="0.5", Q="0.5", B="0")
            await self._send(f"{c.sym.lower()}@kline_1m", dict(e="kline", E=E, s=c.sym, k=k))
            self.sent["kline"] += 1
        c.kline_open = t0

    async def _one_liq(self):
        with self.lock:
            c = random.choice(list(self.coins.values()))
            E = self._E()
            side = c.rnd.choice(("BUY", "SELL"))
            q = _fmt(c.rnd.uniform(0.01, 3), 3)
            o = dict(s=c.sym, S=side, o="LIMIT", f="IOC", q=q, p=_fmt(c.px, 1), ap=_fmt(c.px, 1), X="FILLED",
                     l=q, z=q, T=E)
            d = dict(e="forceOrder", E=E, o=o)
            self.liq_sent.append(d)
        await self._send("!forceOrder@arr", d)
        self.sent["forceOrder"] += 1

    # ---------- REST ----------
    async def _rest_handler(self, reader, writer):
        try:
            line = await reader.readline()
            if not line:
                return
            method, target, _ = line.decode().split(" ", 2)
            while True:
                h = await reader.readline()
                if h in (b"\r\n", b"\n", b""):
                    break
            status, body, weight, extra = self._rest_answer(target)
            minute = int(time.time() // 60)
            with self.lock:
                self.weight_min[minute] += weight
                used = max(self.weight_min[minute], self.used_weight_floor)
            hdr = [f"HTTP/1.1 {status} X", "Content-Type: application/json", f"Content-Length: {len(body)}",
                   f"X-MBX-USED-WEIGHT-1M: {used}", "Connection: close"] + extra
            writer.write(("\r\n".join(hdr) + "\r\n\r\n").encode() + body)
            await writer.drain()
        except Exception:
            pass
        finally:
            try:
                writer.close()
            except Exception:
                pass

    def _rest_answer(self, target):
        u = urllib.parse.urlparse(target)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        now = time.time()
        entry = dict(t=now, path=u.path, q=q, status=200, in_retry_window=now < self.retry_until)
        with self.lock:
            self.rest_log.append(entry)
            mode = self.rest_mode
            if mode == "storm" and now >= self.storm_until:
                self.rest_mode = mode = "ok"
        if mode == "dead":
            entry["status"] = 503
            return 503, b'{"code":-1,"msg":"dead (planted)"}', 0, []
        if mode == "storm":
            if entry["in_retry_window"]:
                entry["status"] = 418          # a request inside the Retry-After window: the venue bans
                return 418, b'{"code":-1003,"msg":"banned (planted)"}', 0, [f"Retry-After: {self.retry_after_s}"]
            self.retry_until = now + self.retry_after_s
            entry["status"] = 429
            return 429, b'{"code":-1003,"msg":"too many (planted)"}', 0, [f"Retry-After: {self.retry_after_s}"]
        sym = q.get("symbol", "")
        c = self.coins.get(sym)
        if u.path == "/fapi/v1/time":
            return 200, json.dumps({"serverTime": self._E()}).encode(), 1, []
        if c is None:
            entry["status"] = 400
            return 400, b'{"code":-1121,"msg":"Invalid symbol."}', 1, []
        if u.path == "/fapi/v1/aggTrades":
            from_id = int(q.get("fromId", "0"))
            lim = min(int(q.get("limit", "500")), 1000)
            cutoff = self._E() - self.rest_age_limit_ms
            with self.lock:
                rows = [r for r in c.agg_hist if r["a"] >= from_id and r["T"] >= cutoff][:lim]
            return 200, json.dumps(rows).encode(), 20, []
        if u.path == "/fapi/v1/depth":
            with self.lock:
                bids = sorted(c.book_b.items(), key=lambda x: -float(x[0]))
                asks = sorted(c.book_a.items(), key=lambda x: float(x[0]))
                d = dict(lastUpdateId=c.last_u, E=self._E(), T=self._E(), bids=[list(x) for x in bids],
                         asks=[list(x) for x in asks])
            return 200, json.dumps(d).encode(), 20, []
        if u.path == "/fapi/v1/openInterest":
            return 200, json.dumps(dict(openInterest="12345.678", symbol=sym, time=self._E())).encode(), 1, []
        if u.path == "/futures/data/topLongShortAccountRatio":
            return 200, json.dumps([dict(symbol=sym, longShortRatio="1.2", longAccount="0.55",
                                         shortAccount="0.45", timestamp=self._E())]).encode(), 1, []
        entry["status"] = 404
        return 404, b'{"msg":"not found"}', 1, []
