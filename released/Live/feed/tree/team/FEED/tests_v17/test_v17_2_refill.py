"""V1_7_2 live gap fill (owner 15:07Z): per-coin aggTrade refill windows, the refill weight ceiling, 429/418 back-off, timed retries, live
kline refill, and a refill row after the seal landing in the .late file (signed writer + signed sealer). Fake Binance REST, fake clock."""
import calendar, json, os, random, shutil, sys, tempfile, unittest, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'code'))
sys.path.insert(0, os.path.join(HERE, '..', 'code_v17_2_test'))
import feed_v2_rest as RS, feed_v17_2_refill as RF                       # noqa: E402

T0 = calendar.timegm((2026, 10, 26, 14, 6, 0)) * 1000


class Clock(object):
    def __init__(self, t): self.t = t
    def ms(self): return self.t


class FakeBinance(object):
    """aggTrades pages from per-coin id ranges (missing ids can be planted), klines, a per-minute weight counter with background weight,
    and planted failures: fail[n] = status for the n-th call (1-based)."""
    def __init__(self, clock, trades, background=0, missing=(), fail=None, retry_after=5, kline_now=None):
        self.clock = clock; self.trades = trades; self.bg = background; self.missing = set(missing); self.fail = fail or {}
        self.retry_after = retry_after; self.calls = []; self.minute = None; self.used = 0; self.max_used_at_fill = 0

    def _weight(self, path, q):
        if path == '/fapi/v1/aggTrades' or path == '/fapi/v1/depth': return 20
        if path == '/fapi/v1/klines': return RF.kline_weight(int(q.get('limit', 500)))
        return 1

    def get(self, url):
        u = urllib.parse.urlparse(url); q = dict(urllib.parse.parse_qsl(u.query)); m = self.clock.t // 60000
        if m != self.minute: self.minute = m; self.used = self.bg
        if u.path in ('/fapi/v1/aggTrades', '/fapi/v1/klines'): self.max_used_at_fill = max(self.max_used_at_fill, self.used)
        self.calls.append((self.clock.t, u.path, q))
        st = self.fail.get(len(self.calls))
        if st in (429, 418): return st, {'Retry-After': str(self.retry_after), 'X-MBX-USED-WEIGHT-1M': str(self.used)}, ''
        self.used += self._weight(u.path, q); h = {'X-MBX-USED-WEIGHT-1M': str(self.used)}
        if st: return st, h, '{"code":-1}'
        if u.path == '/fapi/v1/aggTrades':
            lo, hi = self.trades[q['symbol']]; a = int(q['fromId']); out = []
            while a <= hi and len(out) < int(q['limit']):
                if a >= lo and (q['symbol'], a) not in self.missing:
                    out.append({'a': a, 'p': '1.5', 'q': '2', 'f': a * 3, 'l': a * 3, 'T': T0 - 60000 + (a - lo), 'm': a % 2 == 0})
                a += 1
            return 200, h, json.dumps(out)
        if u.path == '/fapi/v1/klines':
            a, b = int(q['startTime']), int(q['endTime'])
            return 200, h, json.dumps([[t, '1.0', '1.2', '0.9', '1.1', '10', t + 59999, '11', 5, '4', '4.4', '0'] for t in range(a, b + 1, 60000)])
        return 200, h, '{"lastUpdateId": 1, "E": 1, "T": 1, "bids": [], "asks": []}' if u.path == '/fapi/v1/depth' else '{}'


def drive(lane, fills, clock, until, rtt_ms=300, idle_ms=50, other=None):
    """run the lane on the fake clock until until() is true; -> elapsed ms."""
    t_start = clock.t
    while not until():
        r = lane.step()
        clock.t += rtt_ms if (r.startswith('sent') or r.startswith('throttled')) else idle_ms
        for f in fills: f.tick(clock.t) if hasattr(f, 'tick') else None
        if other: other(clock.t)
        if clock.t - t_start > 3600 * 1000: raise AssertionError('not done within an hour')
    return clock.t - t_start


class T(unittest.TestCase):
    def setUp(self):
        self.clock = Clock(T0)

    def make(self, fake, fill_ceil=None, hold=1200, ceil=1300, cls=RF.AggFillV172, lane_cls=RF.LaneV172):
        lane = lane_cls(get=fake.get, clock_ms=self.clock.ms, hold=hold, ceil=ceil, base='http://fake')
        if lane_cls is RF.LaneV172: lane.fill_ceil = fill_ceil
        rows, done = [], []
        fill = cls(lane, rows.extend, clock_ms=self.clock.ms, on_done=done.append)
        return lane, fill, rows, done

    def test_one_call_for_three_gaps_of_a_coin_and_only_missing_ids(self):
        fake = FakeBinance(self.clock, {'BTCUSDT': (100, 900)})
        lane, fill, rows, done = self.make(fake)
        for a, b in ((110, 112), (300, 305), (700, 700)): fill.gap('BTCUSDT', a, b, T0 - 5000)
        drive(lane, [fill], self.clock, lambda: fill.open_count() == 0 and not lane.q)
        self.assertEqual(len([c for c in fake.calls if c[1] == '/fapi/v1/aggTrades']), 1)
        self.assertEqual(sorted(r['a'] for r in rows), [110, 111, 112, 300, 301, 302, 303, 304, 305, 700])
        self.assertEqual([g['status'] for g in done], ['FILLED'] * 3)
        self.assertTrue(all(r['src'] == 'rest_fill' and r['E'] is None and r['recv_wall_ns'] for r in rows))

    def test_pages_a_big_gap_and_skips_live_ids_between_gaps(self):
        fake = FakeBinance(self.clock, {'BTCUSDT': (1, 20000)})
        lane, fill, rows, done = self.make(fake)
        fill.gap('BTCUSDT', 1000, 3499, T0 - 5000); fill.gap('BTCUSDT', 15000, 15009, T0 - 5000)
        drive(lane, [fill], self.clock, lambda: fill.open_count() == 0 and not lane.q)
        froms = [int(c[2]['fromId']) for c in fake.calls if c[1] == '/fapi/v1/aggTrades']
        self.assertEqual(froms, [1000, 2000, 3000, 15000])                    # 3 pages for 2,500 ids, then a jump over 11,500 live ids
        self.assertEqual(len(rows), 2510); self.assertEqual(len(set(r['a'] for r in rows)), 2510)
        self.assertEqual([g['status'] for g in done], ['FILLED', 'FILLED'])

    def test_partial_when_binance_lacks_ids(self):
        fake = FakeBinance(self.clock, {'ETHUSDT': (1, 500)}, missing={('ETHUSDT', 105), ('ETHUSDT', 106)})
        lane, fill, rows, done = self.make(fake)
        g = fill.gap('ETHUSDT', 100, 110, T0 - 5000)
        drive(lane, [fill], self.clock, lambda: fill.open_count() == 0 and not lane.q)
        self.assertEqual((g['status'], g['filled']), ('PARTIAL', 9))
        self.assertEqual(RS.gap_mark(g)[0], 'PARTIAL')

    def test_retry_at_30_120_600_then_partial(self):
        fake = FakeBinance(self.clock, {'SOLUSDT': (1, 500)}, fail={1: 500, 2: 500, 3: 500, 4: 500})
        lane, fill, rows, done = self.make(fake)
        g = fill.gap('SOLUSDT', 10, 20, T0 - 5000)
        drive(lane, [fill], self.clock, lambda: g['status'] != 'OPEN' and not lane.q, idle_ms=1000)
        t = [c[0] - T0 for c in fake.calls]
        self.assertEqual(len(t), 4)
        gaps = [t[i + 1] - t[i] for i in range(3)]
        for got, want in zip(gaps, (30000, 120000, 600000)): self.assertTrue(want <= got <= want + 2000, (gaps,))
        self.assertEqual((g['status'], g['http']), ('PARTIAL', 500))

    def test_retry_then_success_fills(self):
        fake = FakeBinance(self.clock, {'SOLUSDT': (1, 500)}, fail={1: 503})
        lane, fill, rows, done = self.make(fake)
        g = fill.gap('SOLUSDT', 10, 20, T0 - 5000)
        drive(lane, [fill], self.clock, lambda: g['status'] != 'OPEN' and not lane.q, idle_ms=1000)
        self.assertEqual((g['status'], g['filled']), ('FILLED', 11))

    def test_refill_ceiling_never_crossed_and_others_held(self):
        coins = {'C%02dUSDT' % i: (1, 5000) for i in range(84)}
        for ceil_name, fc, limit in (('signed', None, 1300), ('variant', 1800, 1800)):
            self.clock.t = T0
            fake = FakeBinance(self.clock, coins, background=170)
            lane, fill, rows, done = self.make(fake, fill_ceil=fc)
            for s in coins: fill.gap(s, 100, 2600, T0 - 5000)                  # 3 pages a coin: 252 calls x 20 = 5,040 weight
            got_oi = []
            for s in coins: lane.submit('oi', '/fapi/v1/openInterest?symbol=%s' % s, lambda st, b, m: got_oi.append(st))
            drive(lane, [fill], self.clock, lambda: fill.open_count() == 0)
            self.assertLess(fake.max_used_at_fill + 20, limit + 1, ceil_name)     # a refill call is sent only while used + 20 < ceiling
            per_min = {}
            for t, p, q in fake.calls: per_min[t // 60000] = per_min.get(t // 60000, 0) + fake._weight(p, q)
            self.assertLessEqual(max(per_min.values()) + 170, limit + 20, (ceil_name, per_min))

    def test_429_blocks_everything_and_drops_the_refill_ceiling_for_10_minutes(self):
        fake = FakeBinance(self.clock, {'BTCUSDT': (1, 50000)}, fail={2: 429}, retry_after=5)
        lane, fill, rows, done = self.make(fake, fill_ceil=1800)
        fill.gap('BTCUSDT', 1, 4000, T0 - 5000)
        drive(lane, [fill], self.clock, lambda: fill.open_count() == 0 and not lane.q)
        t = [c[0] for c in fake.calls]
        self.assertGreaterEqual(t[2] - t[1], 5000)                             # nothing sent inside Retry-After
        self.assertEqual(lane.stats['http_429'], 1)
        self.assertGreaterEqual(lane.cool_until, t[1] + RF.COOL_S * 1000)
        self.clock.t = t[1] + 6000
        self.assertEqual(lane.allowed('fill', False, self.clock.t, 'x'), True)  # under 1,300 still allowed
        lane.used = 1290; lane.used_minute = self.clock.t // 60000
        self.assertFalse(lane.allowed('fill', False, self.clock.t, 'x'))       # 1,290 + 20 >= 1,300: the variant ceiling is off while cooling
        self.clock.t = lane.cool_until; lane.used_minute = self.clock.t // 60000
        self.assertTrue(lane.allowed('fill', False, self.clock.t, 'x'))        # cooled: 1,290 + 20 < 1,800

    def test_418_ban_stops_all_calls_for_retry_after(self):
        fake = FakeBinance(self.clock, {'BTCUSDT': (1, 50000)}, fail={1: 418}, retry_after=120)
        lane, fill, rows, done = self.make(fake, fill_ceil=1800)
        fill.gap('BTCUSDT', 1, 10, T0 - 5000)
        lane.submit('oi', '/fapi/v1/openInterest?symbol=BTCUSDT', lambda *a: None)
        drive(lane, [fill], self.clock, lambda: fill.open_count() == 0 and not lane.q)
        t = [c[0] for c in fake.calls]
        self.assertTrue(lane.banned); self.assertGreaterEqual(t[1] - t[0], 120000)

    def test_storm_like_today_230_gaps_84_coins(self):
        """the owner's question: how long until every gap of a storm is filled, signed vs twin at 1,300 and 1,800."""
        rnd = random.Random(20261026)
        coins = {}; gaps = []
        names = ['C%02dUSDT' % i for i in range(84)]
        rate = {s: (300 if i < 5 else 40 if i < 20 else 6) for i, s in enumerate(names)}   # ids a second: a few busy coins, many quiet
        for s in names: coins[s] = (1, rate[s] * 180)
        counts = {s: 2 for s in names}                                                     # 168 gaps, then 62 more on the busy coins
        for i in range(62): counts[names[i % 20]] += 1
        for s in names:
            t = 5
            for k in range(counts[s]):
                dur = rnd.randint(2, 10); a = rate[s] * t + 1; b = a + rate[s] * dur - 1; gaps.append((s, a, b)); t += dur + rnd.randint(3, 15)
        self.assertEqual(len(gaps), 230)
        out = {}
        for name, cls, lane_cls, fc in (('signed', RS.AggFill, RS.Lane, None), ('twin_1300', RF.AggFillV172, RF.LaneV172, None),
                                        ('twin_1800', RF.AggFillV172, RF.LaneV172, 1800)):
            self.clock.t = T0
            fake = FakeBinance(self.clock, coins, background=170)
            lane, fill, rows, done = self.make(fake, fill_ceil=fc, cls=cls, lane_cls=lane_cls)
            for s in names: lane.submit('snapshot', '/fapi/v1/depth?symbol=%s&limit=1000' % s, lambda *a: None)   # the resync burst
            for s, a, b in gaps: fill.gap(s, a, b, T0 - 5000)
            ms = drive(lane, [fill], self.clock, lambda: len(done) == len(gaps))
            self.assertEqual(sum(1 for g in done if g['status'] == 'FILLED'), 230, name)
            out[name] = (ms / 1000.0, len([c for c in fake.calls if c[1] == '/fapi/v1/aggTrades']))
        print('\nSTORM 230 gaps / 84 coins, seconds to all filled (aggTrade calls):', json.dumps(out))
        self.assertLess(out['twin_1800'][0], out['twin_1300'][0]); self.assertLess(out['twin_1300'][0], out['signed'][0])
        self.assertLess(out['twin_1300'][1], out['signed'][1])                 # fewer calls: one window per coin
        for name, limit in (('twin_1300', 1300), ('twin_1800', 1800)):          # budget-bound: within one minute of the weight floor
            secs, calls = out[name]; per_min = (limit - 170 - 20) // 20 + 1     # refill calls one minute can hold beside the background
            floor_s = 60.0 * ((calls - 1) // per_min)
            self.assertLessEqual(secs, floor_s + 60.0, (name, secs, floor_s))

    def test_kline_live_refill_missed_closed_bars_once(self):
        fake = FakeBinance(self.clock, {})
        lane = RF.LaneV172(get=fake.get, clock_ms=self.clock.ms, hold=1200, ceil=1300, base='http://fake')
        put, marks = [], []
        kf = RF.KlineFill(lane, lambda st, r: put.append((st, r)), mark=lambda *a, **k: marks.append((a, k)), clock_ms=self.clock.ms)
        m0 = (T0 // 60000) * 60000 - 10 * 60000
        for t in (m0, m0 + 60000, m0 + 5 * 60000): kf.observe({'symbol': 'BTCUSDT', 't_open': t})
        drive(lane, [kf], self.clock, lambda: not lane.q and not kf.retry)
        self.assertEqual([r['t_open'] for _, r in put], [m0 + 2 * 60000, m0 + 3 * 60000, m0 + 4 * 60000])
        self.assertTrue(all(st == 'kline1m' and r['src'] == 'kline_rest_fill' and r['E'] is None and r['recv_wall_ns'] for st, r in put))
        self.assertEqual([a[0] for a, _ in marks], ['GAP', 'FILLED'])
        self.assertEqual(fake.calls[0][2]['limit'], '3')

    def test_kline_unclosed_bar_waits_and_is_not_written_twice(self):
        fake = FakeBinance(self.clock, {})
        lane = RF.LaneV172(get=fake.get, clock_ms=self.clock.ms, hold=1200, ceil=1300, base='http://fake')
        put = []
        kf = RF.KlineFill(lane, lambda st, r: put.append(r['t_open']), clock_ms=self.clock.ms)
        m = (T0 // 60000) * 60000
        kf.observe({'symbol': 'ETHUSDT', 't_open': m - 3 * 60000})
        kf.observe({'symbol': 'ETHUSDT', 't_open': m + 60000})               # bars m-2, m-1, m missed; m is still open at T0
        drive(lane, [kf], self.clock, lambda: not lane.q and not kf.retry, idle_ms=1000)
        self.assertEqual(sorted(put), [m - 2 * 60000, m - 60000, m])          # m written once, after it closed (retry), never twice


class Late(unittest.TestCase):
    """a refill row for hour H received after H's cutoff lands in H's .late_by_<H+1> file, through the signed writer and sealer."""
    def test_refill_after_seal_goes_to_late(self):
        try:
            import feed_v2_segment as S, feed_v2_seal as SL, feed_v2_blocks as B
        except ImportError as e:
            self.skipTest('pyarrow needed: %s' % e)
        d = tempfile.mkdtemp(prefix='late172_')
        try:
            H = '2026102614'; h0 = calendar.timegm((2026, 10, 26, 14, 0, 0)) * 1000
            def row(a, T_ms, recv_ms, src):
                r = B.BLOCKS['aggTrade'].parse({'e': 'aggTrade', 'E': T_ms, 's': 'BTCUSDT', 'a': a, 'p': '1.5', 'q': '2', 'f': a, 'l': a, 'T': T_ms, 'm': False})[0]
                r.update({'recv_wall_ns': recv_ms * 10**6, 'recv_mono_ns': recv_ms * 10**6, 'conn': 'AGG1A' if src == 'ws' else 'REST', 'frame_seq': a,
                          'other_recv_mono_ns': None, 'arrival_seq': a, 'write_wall_ns': None, 'src': src, 'raw': b'{}', 'req_sent_ns': None, 'used_weight': None})
                if src == 'rest_fill': r['E'] = None
                return r
            clk = {'ns': 0}
            for recv_ms, rows in ((h0 + 1000, [row(1, h0 + 500, h0 + 1000, 'ws'), row(3, h0 + 900, h0 + 1000, 'ws')]),
                                  (h0 + 3600 * 1000 + 600000, [row(2, h0 + 700, h0 + 3600 * 1000 + 600000, 'rest_fill')])):   # id 2 refilled at 15:10
                clk['ns'] = recv_ms * 10**6
                w = S.SegmentWriter(d, 'aggTrade', clock_ns=lambda: clk['ns'], fsync_s=0.0)
                for r in rows: w.add(r)
                w.flush(); w.close()
            spill = os.path.join(d, 'spill'); os.makedirs(spill)
            m = SL.seal_hour(d, 'aggTrade', H, '{}', 'test', spill)
            self.assertEqual(m['rows'], 2)                                          # main file: the two live rows
            n = SL.seal_hour(d, 'aggTrade', '2026102615', '{}', 'test', spill)
            self.assertEqual(n['late'], {H: 1})
            import pyarrow.parquet as pq
            lt = pq.read_table(os.path.join(d, 'sealed', 'day=20261026', 'aggTrade', 'hour=14.late_by_2026102615.parquet')).to_pydict()
            self.assertEqual((lt['a'], lt['src']), ([2], ['rest_fill']))
        finally:
            shutil.rmtree(d)


class Wiring(unittest.TestCase):
    """the entry swaps in the twins only while the signed build runs, wraps kline rows, and restores the signed names."""
    def test_entry_build_wiring(self):
        try:
            sys.path.insert(0, os.path.join(HERE, '..', 'release_v17_1')); import feed_v17_2_main as E
        except ImportError as e:
            self.skipTest('pyarrow needed: %s' % e)
        d = tempfile.mkdtemp(prefix='wire172_')
        try:
            st = os.path.join(d, 's.json'); open(st, 'w').write(json.dumps({'root': d, 'symbols': ['BTCUSDT', 'ETHUSDT'], 'seal': False}))
            s = E.M.load_settings(st); E.RecorderV172.fill_ceil = 1800
            r = E.RecorderV172(s); r.build()
            self.assertEqual((type(r.lane).__name__, r.lane.fill_ceil, r.lane.hold, r.lane.ceil), ('LaneV172', 1800, 2000, 2300))
            self.assertEqual((type(r.fill).__name__, type(r.router).__name__, r.router.out.__name__), ('AggFillV172', 'RouterV16', 'out_v172'))
            self.assertEqual((E.M.RS.Lane.__name__, E.M.RS.AggFill.__name__, E.M.V.Router.__name__), ('Lane', 'AggFill', 'Router'))
            got = []; r.writers.put = lambda st_, row: got.append(st_)
            r.kfill.put = r.writers.put
            r.router.out('kline1m', {'symbol': 'BTCUSDT', 't_open': 60000, 'src': 'ws'})
            r.router.out('kline1m', {'symbol': 'BTCUSDT', 't_open': 240000, 'src': 'ws'})
            self.assertEqual(r.kfill.stats['gaps'], 1); self.assertEqual(len([q for q in r.lane.q if q[3] == 'kfill']), 1)
        finally:
            E.RecorderV172.fill_ceil = None; shutil.rmtree(d)


if __name__ == '__main__':
    unittest.main()
