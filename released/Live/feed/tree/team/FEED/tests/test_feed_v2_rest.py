"""tests of feed_v2_rest (B5) against a FAKE local HTTP server (real sockets, 127.0.0.1): T3 a hole filled, T12 a 429 storm (back-off,
no request inside Retry-After, never 418), T13 a hole older than 48 h UNFILLABLE with no request, the 2,000 hold, the priority order. Seconds."""
import os, sys, json, threading, unittest, urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import feed_v2_rest as R

class Fake(object):
    def __init__(self):
        self.calls = []; self.weight = 100; self.mode = []; self.ids = range(0, 10**6)
        fake = self
        class H(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self):
                u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query)); fake.calls.append((u.path, q))
                if fake.mode:
                    code, ra = fake.mode.pop(0); self.send_response(code); self.send_header('Retry-After', str(ra)); self.end_headers(); return
                if u.path == '/fapi/v1/aggTrades':
                    a0 = int(q['fromId']); n = int(q.get('limit', 500))
                    body = [{'a': a, 'p': '100.10', 'q': '0.5', 'f': a * 2, 'l': a * 2 + 1, 'T': 1792660000000 + a, 'm': a % 2 == 0} for a in range(a0, a0 + n) if a in fake.ids]
                else:
                    body = {'ok': 1}
                b = json.dumps(body).encode(); self.send_response(200); self.send_header('X-MBX-USED-WEIGHT-1M', str(fake.weight)); self.end_headers(); self.wfile.write(b)
        self.srv = ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.base = 'http://127.0.0.1:%d' % self.srv.server_address[1]
    def close(self): self.srv.shutdown()

class Clock(object):
    def __init__(self, ms): self.ms = ms
    def __call__(self): return self.ms

class T(unittest.TestCase):
    def setUp(self): self.f = Fake(); self.c = Clock(1792660000000 + 3600 * 1000)
    def tearDown(self): self.f.close()
    def drain(self, lane, n=50):
        out = []
        for _ in range(n):
            r = lane.step(); out.append(r)
            if r in ('idle',): break
        return out
    def test_T3_hole_filled_exactly(self):
        lane = R.Lane(clock_ms=self.c, base=self.f.base); rows = []
        g = R.AggFill(lane, rows.extend, clock_ms=self.c).gap('BTCUSDT', 100, 2599, 1792660000000 + 99)
        self.drain(lane)
        self.assertEqual([r['a'] for r in rows], list(range(100, 2600))); self.assertEqual((g['status'], g['calls']), ('FILLED', 3))
        r0 = rows[0]; self.assertEqual((r0['src'], r0['p_m'], r0['p_e'], r0['E']), ('rest_fill', 10010, -2, None))
    def test_partial_when_exchange_lacks_ids(self):
        self.f.ids = set(range(0, 150)) | set(range(160, 10**6))
        lane = R.Lane(clock_ms=self.c, base=self.f.base); rows = []
        g = R.AggFill(lane, rows.extend, clock_ms=self.c).gap('BTCUSDT', 100, 199, 1792660000000 + 99); self.drain(lane)
        self.assertEqual(g['status'], 'PARTIAL'); self.assertEqual(len(rows), 90)
    def test_T13_older_than_48h_unfillable_no_request(self):
        lane = R.Lane(clock_ms=self.c, base=self.f.base); rows = []
        g = R.AggFill(lane, rows.extend, clock_ms=self.c).gap('BTCUSDT', 100, 199, self.c.ms - 48 * 3600 * 1000 - 1)
        self.drain(lane); self.assertEqual((g['status'], len(self.f.calls), rows), ('UNFILLABLE', 0, []))
    def test_T12_429_storm_backs_off(self):
        self.f.mode = [(429, 2), (429, 2), (429, 2)]
        lane = R.Lane(clock_ms=self.c, base=self.f.base); got = []
        lane.submit('oi', '/fapi/v1/openInterest?symbol=BTCUSDT', lambda s, b, m: got.append(s))
        self.assertEqual(lane.step(), 'throttled_429'); n = len(self.f.calls)
        self.c.ms += 1500; self.assertEqual(lane.step(), 'blocked'); self.assertEqual(len(self.f.calls), n)    # nothing inside Retry-After
        for _ in range(3):
            self.c.ms += 2000; lane.step()
        self.assertEqual(got, [200]); self.assertEqual((lane.stats['http_429'], lane.stats['http_418'], lane.banned), (3, 0, False))
    def test_418_sets_banned_and_waits(self):
        self.f.mode = [(418, 120)]; lane = R.Lane(clock_ms=self.c, base=self.f.base)
        lane.submit('oi', '/x', lambda *a: None); lane.step(); self.assertTrue(lane.banned)
        self.c.ms += 119000; self.assertEqual(lane.step(), 'blocked')
    def test_hold_at_2000_only_fill_and_episode_oi(self):
        self.f.weight = 2000; lane = R.Lane(clock_ms=self.c, base=self.f.base); seen = []
        lane.submit('ls', '/ls', lambda *a: seen.append('ls')); lane.step()        # sets used = 2000 this minute
        for k, ep in (('snapshot', False), ('oi', False), ('oi', True), ('fill', False)):
            lane.submit(k, '/' + k + str(ep), lambda s, b, m, k=k, ep=ep: seen.append((k, ep)), episode=ep)
        self.drain(lane, 10)
        self.assertEqual(seen, ['ls', ('oi', True), ('fill', False)])                # episode OI first (LAB1 B5 MUST 1); snapshot, plain oi held
        self.c.ms += 60000; self.f.weight = 100; self.drain(lane, 10)
        self.assertEqual(seen[3:], [('snapshot', False), ('oi', False)])           # the next minute: resumed, in priority order
    def test_episode_oi_before_the_fill(self):
        lane = R.Lane(clock_ms=self.c, base=self.f.base); seen = []
        lane.submit('fill', '/f', lambda *a: seen.append('fill')); lane.submit('oi', '/o', lambda *a: seen.append('oi_episode'), episode=True)
        lane.submit('oi', '/p', lambda *a: seen.append('oi'))
        self.drain(lane); self.assertEqual(seen, ['oi_episode', 'fill', 'oi'])
    def test_rest_rows_keep_req_time_and_weight(self):
        self.f.weight = 345; lane = R.Lane(clock_ms=self.c, base=self.f.base); rows = []
        R.AggFill(lane, rows.extend, clock_ms=self.c).gap('BTCUSDT', 1, 3, self.c.ms - 1000); self.drain(lane)
        r = rows[0]; self.assertEqual(r['used_weight'], 345); self.assertTrue(r['req_sent_ns'] <= r['recv_wall_ns']); self.assertIsNotNone(r['recv_mono_ns'])
    def test_priority_order(self):
        lane = R.Lane(clock_ms=self.c, base=self.f.base); seen = []
        for k in ('ls', 'oi', 'snapshot', 'fill'): lane.submit(k, '/' + k, lambda s, b, m, k=k: seen.append(k))
        self.drain(lane); self.assertEqual(seen, ['fill', 'snapshot', 'oi', 'ls'])
    def test_ceiling_blocks_everything(self):
        self.f.weight = 2295; lane = R.Lane(clock_ms=self.c, base=self.f.base); seen = []
        lane.submit('oi', '/a', lambda *a: seen.append(1)); lane.step()
        lane.submit('fill', '/b', lambda *a: seen.append(2)); self.assertEqual(lane.step(), 'held'); self.assertEqual(seen, [1])
    def test_base_from_env(self):
        os.environ['FEEDV2_REST_BASE'] = 'http://x:1/'
        try: self.assertEqual(R.base_url(), 'http://x:1')
        finally: del os.environ['FEEDV2_REST_BASE']

if __name__ == '__main__': unittest.main()
