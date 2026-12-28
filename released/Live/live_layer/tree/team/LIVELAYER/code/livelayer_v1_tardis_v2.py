"""livelayer_v1_tardis_v2.py (BUILD1, 22 Oct 2026) = livelayer_v1_tardis.py e0463696 + has_usdt(days) and minute_counts(coin, day) for
the A1 producer's rules (NO_FILE; the thin rule's base from the day before the replay). v1's text follows.
livelayer_v1_tardis.py (BUILD1, 22 Oct 2026; ARCH_LIVE_LAYER_V3 716edd7f s3.1 'an input adapter, one block per source: (a) replay from
Tardis files, for the tests and the CODE TIE'). ADAPTER (a): the Tardis day files (trades, liquidations) of the coins, replayed into a live
engine (feed / advance) with a WATERMARK per stream.
  rows: trades  -> dict(coin, symbol, id, t_ex_us = timestamp, t_recv_us = local_timestamp, px, qty, buyer_maker = side 'sell')
        liq     -> dict(coin, symbol, contract USDT|USDC, t_ex_us, t_recv_us, side 'SELL'|'BUY'|<raw>, p = ap = price, q = z = amount,
                   px_str, am_str (the file's strings, for the producer's exact dollars))
  files: <root>/binance-futures/<template> (TRADES_FILE as px3s_tardis_v1.FILE; LIQ_FILE the same shape), env LIVELAYER_TARDIS_TRADES /
         LIVELAYER_TARDIS_LIQ override; never listed (the folder is not walked: each file is named and opened).
MODES: 'key' (the CODE TIE, as TEST2's replay): each stream fed in KEY order (trades: exchange time; liq: receive time), watermark = the
  tick: every row is visible when its step closes, so the values equal a batch over the same rows. Rows arrive in the file's receive
  order, so a trade is held in a read-ahead heap until the receive position passes its exchange time + LOOKAHEAD; one received later
  than that is fed late (a LATE row) and COUNTED (late_lookahead), never hidden.
  'receive' (live-like): rows fed in receive order, watermark = the receive position (the follower's), so late rows are LATE rows.
Memory: one open gzip reader a file, rows parsed one at a time; the heap holds LOOKAHEAD seconds of rows. No file is written.
sources(): {file name: sha16} of every file opened (the seal's sources)."""
import csv, datetime, gzip, hashlib, heapq, os

US = 1_000_000
DAY_US = 86_400 * US
TRADES_FILE = os.environ.get('LIVELAYER_TARDIS_TRADES', 'binance-futures_trades_{date}_{symbol}.csv.gz')
LIQ_FILE = os.environ.get('LIVELAYER_TARDIS_LIQ', 'binance-futures_liquidations_{date}_{symbol}.csv.gz')
HDR = ['exchange', 'symbol', 'timestamp', 'local_timestamp', 'id', 'side', 'price', 'amount']
LOOKAHEAD_US = 10 * US


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def iso(day_us):
    return datetime.datetime.fromtimestamp(day_us // US, datetime.timezone.utc).strftime('%Y-%m-%d')


def _trade(coin, sym, r):
    return dict(coin=coin, symbol=sym, id=int(r[4]), t_ex_us=int(r[2]), t_recv_us=int(r[3]), px=float(r[6]), qty=float(r[7]),
                buyer_maker=(r[5] == 'sell'))


def _liq(coin, sym, contract, r):
    side = {'sell': 'SELL', 'buy': 'BUY'}.get(r[5], r[5])
    p = float(r[6]) if r[6] else float('nan'); q = float(r[7]) if r[7] else float('nan')
    return dict(coin=coin, symbol=sym, contract=contract, t_ex_us=int(r[2]) if r[2] else -1, t_recv_us=int(r[3]) if r[3] else -1,
                side=side, p=p, ap=p, q=q, z=q, px_str=r[6], am_str=r[7])


class FileRows:
    """one Tardis file, rows in the file's order, parsed one at a time; bad rows counted and skipped (named in counts)"""

    def __init__(self, path, conv, counts):
        self.path = path; self.conv = conv; self.counts = counts
        self.f = gzip.open(path, 'rt', newline=''); self.rd = csv.reader(self.f)
        head = next(self.rd, None)
        if head is None:
            self.rd = iter(()); return
        if head != HDR:
            raise ValueError('%s: header %r, not %r' % (os.path.basename(path), head, HDR))

    def __iter__(self):
        for r in self.rd:
            try:
                yield self.conv(r)
            except (ValueError, IndexError):
                self.counts['bad_rows'] = self.counts.get('bad_rows', 0) + 1
        self.f.close()


class Replay:
    """adapter (a): coins {coin: (usdt symbol, usdc symbol or None)}, days [YYYYMMDD], t0..t1 the replay span (us)"""

    def __init__(self, root, coins, days, mode='key', lookahead_us=LOOKAHEAD_US):
        if mode not in ('key', 'receive'):
            raise ValueError('mode %r: key or receive' % (mode,))
        self.root = os.path.join(root, 'binance-futures'); self.coins = dict(coins); self.days = list(days); self.mode = mode
        self.look = int(lookahead_us); self.counts = {'bad_rows': 0, 'late_lookahead': 0, 'files_missing': 0}
        self.src = {}; self.missing = []
        self.streams = {'trade': [], 'liq': []}
        for d in self.days:
            date = '%s-%s-%s' % (d[:4], d[4:6], d[6:])
            for coin, (usdt, usdc) in sorted(self.coins.items()):
                self._open('trade', TRADES_FILE.format(date=date, symbol=usdt), lambda r, c=coin, s=usdt: _trade(c, s, r))
                for sym, ct in ((usdt, 'USDT'), (usdc, 'USDC')):
                    if sym:
                        self._open('liq', LIQ_FILE.format(date=date, symbol=sym), lambda r, c=coin, s=sym, k=ct: _liq(c, s, k, r))

    def _open(self, stream, name, conv):
        p = os.path.join(self.root, name)
        if not os.path.isfile(p):
            self.counts['files_missing'] += 1; self.missing.append(name); return
        self.src[name] = sha16_file(p)
        self.streams[stream].append(iter(FileRows(p, conv, self.counts)))

    def sources(self):
        return dict(sorted(self.src.items()))

    def has_usdt(self, days):
        """{(coin, day start us): the coin's USDT liquidations file exists} for the days named (A1 rule 5 NO_FILE)"""
        out = {}
        for d in days:
            date = '%s-%s-%s' % (d[:4], d[4:6], d[6:]); d0 = int(datetime.datetime(int(d[:4]), int(d[4:6]), int(d[6:]),
                                                                                    tzinfo=datetime.timezone.utc).timestamp()) * US
            for coin, (usdt, usdc) in self.coins.items():
                out[(coin, d0)] = os.path.isfile(os.path.join(self.root, LIQ_FILE.format(date=date, symbol=usdt)))
        return out

    def minute_counts(self, coin, d):
        """the A1 reader's minute counts of a coin-day from its trades file (a trade counted in its minute when received by the minute's
        end), or None when the file is absent: the base of the next day's thin rule (prod_reader_liquidations_v6 build_pack)"""
        usdt = self.coins[coin][0]; date = '%s-%s-%s' % (d[:4], d[4:6], d[6:])
        p = os.path.join(self.root, TRADES_FILE.format(date=date, symbol=usdt))
        if not os.path.isfile(p):
            return None
        self.src[os.path.basename(p)] = sha16_file(p)
        d0 = int(datetime.datetime(int(d[:4]), int(d[4:6]), int(d[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US
        c = [0] * 1440
        with gzip.open(p, 'rt', newline='') as f:
            rd = csv.reader(f); next(rd, None)
            for r in rd:
                try:
                    t = int(r[2]); a = int(r[3])
                except (ValueError, IndexError):
                    continue
                m = (t - d0) // (60 * US)
                if 0 <= m < 1440 and a <= d0 + (m + 1) * 60 * US:
                    c[m] += 1
        return c

    def run(self, engine, t0, t1, tick_us=US, on_tick=None):
        """feed every row with key in [t0, t1) and advance the engine to t1 (+ the waits)"""
        key = {'trade': 't_ex_us', 'liq': 't_recv_us'}
        END = object(); heads = {}; heap = {'trade': [], 'liq': []}; seq = [0]

        def pull(stream, upto_recv, now):
            """read rows whose receive time < upto_recv from every file of the stream into its heap (ordered by key, then file order)"""
            for i, it in enumerate(self.streams[stream]):
                h = heads.get((stream, i))
                while h is not END:
                    if h is None:
                        h = next(it, END)
                        continue
                    if h['t_recv_us'] >= upto_recv:
                        break
                    k = h[key[stream]] if self.mode == 'key' else h['t_recv_us']
                    if k < now - 1 and self.mode == 'key':
                        self.counts['late_lookahead'] += 1                   # received after its key passed: fed late, a LATE row
                    seq[0] += 1; heapq.heappush(heap[stream], (k, seq[0], h)); h = None
                heads[(stream, i)] = h

        now = t0
        while now <= t1 + max(engine.w.values()) + tick_us:
            for stream in ('trade', 'liq'):
                ahead = self.look if (self.mode == 'key' and stream == 'trade') else 0
                pull(stream, now + ahead, now - tick_us)
                out = []; hp = heap[stream]
                while hp and hp[0][0] < now:
                    k, _, r = heapq.heappop(hp)
                    if r[key[stream]] < t0 or r[key[stream]] >= t1:
                        continue
                    out.append(r)
                engine.feed(stream, out, now)
            engine.advance(now)
            if on_tick:
                on_tick(now)
            now += tick_us
        return engine
